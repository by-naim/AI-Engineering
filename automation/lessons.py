"""Load the curriculum and generate its public, progress-free Markdown view."""
import argparse
import json
from pathlib import Path
from urllib.parse import quote

from automation.curriculum import ROOT

MODE_LABELS = {"quick": "Quick Revision", "standard": "Standard Learning", "deep": "Deep Learning Session"}
GENERATED = "<!-- Generated from curriculum JSON. Do not edit. -->"


def load_modules(root=ROOT):
    roadmap = json.loads((root / "curriculum/roadmap.json").read_text(encoding="utf-8"))
    return [
        (module["id"], [
            json.loads((root / "curriculum/lessons" / (topic["id"] + ".json")).read_text(encoding="utf-8"))
            for topic in module["topics"]
        ])
        for module in roadmap["modules"]
    ]


def lesson_path(topic_id):
    return f"docs/curriculum/{topic_id.rsplit('-', 1)[0]}/{topic_id}.md"


def lesson_url(topic_id, ref):
    return f"https://github.com/by-naim/AI-Engineering/blob/{quote(ref, safe='/')}/{lesson_path(topic_id)}"


def duration(seconds):
    if seconds is None:
        return "Runtime not confirmed"
    minutes, seconds = divmod(seconds, 60)
    return f"{minutes}:{seconds:02d}"


def link(label, url):
    label = str(label).replace("[", r"\[").replace("]", r"\]")
    return f"[{label}](<{url}>)"


def video_lines(video):
    out = [f"- {link(video['title'], video['url'])} · {video['creator']} · {duration(video.get('duration_seconds'))}"]
    out += [f"  - {section}" for section in video.get("sections", [])]
    if video.get("coverage_note"):
        out.append(f"  - Scope: {video['coverage_note']}")
    return out


def render_lesson(module_id, lesson, previous=None, following=None):
    tid = lesson["topic_id"]
    res = lesson["resources"]
    practice = lesson["practice"]
    quiz = lesson["assessment"]
    out = [GENERATED, "", f"# {lesson['title']}", "",
           f"Module: {module_id.replace('-', ' ').title()} · Topic ID: `{tid}`", "",
           "[Module index](index.md) · [Curriculum index](../index.md)", "",
           "This page is a learning guide, not evidence of learner completion.", ""]

    def section(title, values, default="None listed."):
        out.extend([f"## {title}", "", *([f"- {v}" for v in values] or [default]), ""])

    section("Estimated time", [f"{label}: {lesson['estimated_minutes'][key]} min"
                              for key, label in MODE_LABELS.items()])
    section("Learning objectives", lesson["objectives"])
    prereqs = lesson.get("prerequisites", [])
    section("Prerequisites", prereqs, "No formal prerequisite listed." if not previous else
            f"No formal prerequisite listed. Suggested warm-up: {link(previous['title'], previous['topic_id'] + '.md')}.")
    section("Mathematical concepts", lesson.get("mathematics", []),
            "No separate math notes listed; follow the lesson resources where applicable.")
    def videos():
        out.extend(["## Primary video", "", *video_lines(res["primary_video"]), ""])
        if res["alternative_videos"]:
            out.extend(["## Optional alternatives", "", *[line for v in res["alternative_videos"] for line in video_lines(v)], ""])

    def readings():
        section("Official documentation", [link(r["title"], r["url"]) for r in res["readings"]])

    practice_first = module_id == "machine-learning" or lesson.get("practice_first", False)
    if practice_first:
        out.extend(["**Practice first.** Attempt the concept questions and the core implementation without a tutorial. "
                    "Use official documentation to unblock yourself; watch the primary video only if needed. "
                    "Optional exercises and conceptual videos are not completion requirements.", ""])
    else:
        videos()
        readings()
    section("Practice data", [
        (link(d["title"], d["url"]) if d.get("url") else d["title"]) +
        (f": {d['instructions']}" if d.get("instructions") else "")
        for d in res["datasets"]
    ])
    section("Practical implementation", practice["tasks"])
    if res.get("practice_exercises"):
        section("Optional practice exercises", [link(r["title"], r["url"]) for r in res["practice_exercises"]])
    section("Acceptance criteria", practice["acceptance_criteria"])
    section("Conceptual questions", quiz["concept"])
    if quiz.get("objective"):
        section("Multiple-choice practice", [f"{q['prompt']} " + " · ".join(
            f"{chr(65 + i)}. {choice}" for i, choice in enumerate(q["choices"])
        ) for q in quiz["objective"]])
    section("Interview questions", quiz["interview"])
    section("Independent coding challenges", quiz["coding"])
    if practice_first:
        readings()
        videos()
    if following:
        out += [f"Next in this module: {link(following['title'], following['topic_id'] + '.md')}", ""]
    out += [f"[Source JSON](../../../curriculum/lessons/{tid}.json)", ""]
    return "\n".join(out)


def generated_files(root=ROOT):
    files = {}
    top = [GENERATED, "", "# AI Engineering Curriculum", "",
           "Generated learning material; [resources and verification](../../RESOURCE_INDEX.md).", ""]
    for module_id, lessons in load_modules(root):
        title = module_id.replace("-", " ").title()
        top.append(f"- [{title}]({module_id}/index.md) ({len(lessons)} lessons)")
        nav = [GENERATED, "", f"# {title}", "", "[Curriculum index](../index.md)", ""]
        for i, lesson in enumerate(lessons):
            tid = lesson["topic_id"]
            nav.append(f"- [{lesson['title']}]({tid}.md)")
            files[lesson_path(tid)] = render_lesson(
                module_id, lesson, lessons[i-1] if i else None,
                lessons[i+1] if i+1 < len(lessons) else None,
            )
        files[f"docs/curriculum/{module_id}/index.md"] = "\n".join([*nav, ""])
    files["docs/curriculum/index.md"] = "\n".join([*top, ""])
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check for missing, altered or obsolete generated pages")
    args = parser.parse_args()
    files = generated_files()
    for path, content in files.items():
        target = ROOT / path
        if args.check:
            if not target.is_file() or target.read_text(encoding="utf-8") != content:
                raise SystemExit(f"Generated page missing or stale: {path}")
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")
    for target in (ROOT / "docs/curriculum").rglob("*.md"):
        if target.relative_to(ROOT).as_posix() not in files and target.read_text(encoding="utf-8").startswith(GENERATED):
            if args.check:
                raise SystemExit(f"Obsolete generated page: {target.relative_to(ROOT)}")
            target.unlink()
    print(f"{len(files)} curriculum pages {'checked' if args.check else 'generated'}")


if __name__ == "__main__":
    main()

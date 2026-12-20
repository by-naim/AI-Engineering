"""Build the public learning dashboard from explicitly approved public aggregates."""
import argparse
from collections import Counter
from datetime import date, datetime, timedelta
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
DHAKA = ZoneInfo("Asia/Dhaka")
ACCOUNT = "by-naim"
API = "https://api.github.com/repos/by-naim/AI-Engineering/commits/"
EVIDENCE_DIRS = frozenset({
    "01-foundations", "02-machine-learning", "learning", "notes", "practice", "projects",
})
SOURCE_TYPES = frozenset({
    ".c", ".cpp", ".go", ".h", ".hpp", ".ipynb", ".java", ".jl", ".js",
    ".md", ".py", ".r", ".rs", ".sql", ".ts",
})
SKIP_DIRS = frozenset({
    ".cph", ".github", ".ipynb_checkpoints", "assets", "build", "data", "datasets",
    "dist", "docs", "generated", "node_modules", "outputs", "reports", "vendor",
})
SKIP_NAMES = frozenset({"readme", "changelog", "license", "package-lock", "migration"})
AUTOMATION = re.compile(
    r"\[bot\]|dependabot|renovate|github.actions|\bautomation\b|\bbot\b",
    flags=re.I,
)
AUTO_SUBJECT = re.compile(
    r"^(?:merge(?:\s|$)|(?:auto(?:mated)?|ci|build|release)(?:[(:\s]|$)|"
    r"(?:chore\s*[:(]\s*)?(?:regenerate|rebuild|sync|bump)(?:\s|$))",
    flags=re.I,
)
GENERATED_TEXT = re.compile(
    rb"do not edit|automatically generated|auto.generated|@generated|"
    rb"generated (?:by|from|file)|exported (?:by|from) (?:jupyter|nbconvert)",
    flags=re.I,
)
MAX_EVIDENCE_BYTES = 2 * 1024 * 1024


def git(root, *args, required=True):
    result = subprocess.run(
        ["git", "-C", str(root), *args],
        capture_output=True, check=required, timeout=30,
    )
    return result.stdout if result.returncode == 0 else None


def eligible_path(raw):
    path = PurePosixPath(raw)
    parts = [p.casefold() for p in path.parts]
    return (
        len(parts) > 1
        and parts[0] in EVIDENCE_DIRS
        and path.suffix.casefold() in SOURCE_TYPES
        and path.stem.casefold() not in SKIP_NAMES
        and not any(part.startswith(".") or part in SKIP_DIRS for part in parts)
        and not path.name.casefold().endswith((".min.js", ".generated.py", ".generated.ts"))
    )


def notebook_sources(value):
    try:
        cells = json.loads(value)["cells"]
        sources = []
        for cell in cells:
            source = cell["source"]
            if isinstance(source, list):
                if not all(isinstance(line, str) for line in source):
                    return None
                source = "".join(source)
            if not isinstance(source, str):
                return None
            kind = cell.get("cell_type")
            if kind in ("code", "markdown") and source.strip():
                sources.append((kind, source.strip()))
        return tuple(sources)
    except (KeyError, UnicodeError, TypeError, ValueError, AttributeError):
        return None


def blob(root, revision, path):
    # Read committed regular files only. Do not follow symlinks or inspect the worktree.
    entry = git(root, "ls-tree", "-z", revision, "--", ":(literal)" + path)
    if not entry:
        return b""
    if not entry.startswith((b"100644 blob ", b"100755 blob ")):
        return None
    spec = revision + ":" + path
    size = git(root, "cat-file", "-s", spec, required=False)
    if size is None or int(size) > MAX_EVIDENCE_BYTES:
        return None
    return git(root, "cat-file", "blob", spec)


def genuine_path_change(root, sha, parent, path):
    new = blob(root, sha, path)
    old = blob(root, parent, path) if parent else b""
    if not new or old is None or b"\x00" in new or GENERATED_TEXT.search(new[:2048]):
        return False
    if path.casefold().endswith(".ipynb"):
        new_cells = notebook_sources(new)
        old_cells = notebook_sources(old) if old else ()
        return bool(new_cells) and old_cells is not None and new_cells != old_cells
    try:
        new_text = new.decode("utf-8")
        old_text = old.decode("utf-8")
    except UnicodeError:
        return False
    # Blank lines, trailing whitespace and newline normalization do not earn activity.
    meaningful = lambda v: tuple(line.strip() for line in v.splitlines() if line.strip())
    return bool(meaningful(new_text)) and meaningful(new_text) != meaningful(old_text)


def github_owner_commit(sha):
    """Require GitHub's account attribution; Git author names/emails alone aren't trust."""
    if not re.fullmatch(r"[0-9a-f]{40}", sha):
        return False
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "AI-Engineering-learning-dashboard",
    }
    token = os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = "Bearer " + token
    request = Request(API + sha, headers=headers)
    try:
        with urlopen(request, timeout=15) as response:
            commit = json.load(response)
    except HTTPError as error:
        if error.code == 404:
            return False
        raise RuntimeError("GitHub could not verify activity attribution.") from None
    except (URLError, OSError, ValueError):
        raise RuntimeError("GitHub could not verify activity attribution.") from None
    author = commit.get("author") or {}
    committer = commit.get("committer") or {}
    return (
        commit.get("sha") == sha
        and author.get("login", "").casefold() == ACCOUNT
        and author.get("type") == "User"
        and committer.get("type") != "Bot"
        and ("login" not in committer or not AUTOMATION.search(committer["login"]))
    )


def public_commit_counts(root, first, last, verify_author=None):
    if git(root, "rev-parse", "--is-shallow-repository").strip() != b"false":
        raise RuntimeError("Opted-in GitHub activity requires a full checkout (fetch-depth: 0).")
    verifier = verify_author or github_owner_commit
    raw = git(root, "log", "--no-merges", "--format=%H%x00%P%x00%aI%x00%an%x00%ae%x00%cn%x00%ce%x00%s", "HEAD")
    counts = Counter()
    for line in raw.decode("utf-8", errors="replace").splitlines():
        columns = line.split("\0")
        if len(columns) != 8:
            continue
        sha, parent, timestamp, name, email, committer, committer_email, subject = columns
        if (
            len(parent.split()) > 1
            or AUTO_SUBJECT.search(subject)
            or any(AUTOMATION.search(x) for x in (name, email, committer, committer_email))
        ):
            continue
        try:
            at = datetime.fromisoformat(timestamp)
        except ValueError:
            continue
        if at.tzinfo is None:
            continue
        day = at.astimezone(DHAKA).date()
        if not first <= day <= last:
            continue
        files = git(
            root, "diff-tree", "--root", "--no-commit-id", "--no-renames", "--diff-filter=AM",
            "--name-only", "-r", "-z", sha,
        )
        paths = files.decode("utf-8", errors="replace").strip("\0").split("\0")
        if any(eligible_path(path) and genuine_path_change(root, sha, parent, path)
               for path in paths if "\ufffd" not in path):
            if verifier(sha):
                counts[day] += 1
    return counts


def approved_config(root, module_totals):
    config = json.loads((root / "dashboard/public_config.json").read_text(encoding="utf-8"))
    if not isinstance(config, dict) or set(config) != {
        "publish_github_activity", "approved_module_completed"
    }:
        raise ValueError("Invalid public dashboard approval configuration.")
    publish = config["publish_github_activity"]
    approved = config["approved_module_completed"]
    if type(publish) is not bool:
        raise ValueError("publish_github_activity must be true or false.")
    if approved is not None and (
        not isinstance(approved, dict)
        or set(approved) != set(module_totals)
        or any(type(n) is not int or not 0 <= n <= module_totals[k]
               for k, n in approved.items())
    ):
        raise ValueError("Approved module counts must cover each module within its public total.")
    return publish, approved


def build_data(root=ROOT, today=None, verify_author=None):
    today = today or datetime.now(DHAKA).date()
    roadmap = json.loads((root / "curriculum/roadmap.json").read_text(encoding="utf-8"))
    totals = {m["id"]: len(m["topics"]) for m in roadmap["modules"]}
    publish, approved = approved_config(root, totals)
    first = today - timedelta(days=364)
    counts = public_commit_counts(root, first, today, verify_author) if publish else {}
    return {
        "schema_version": 1,
        "timezone": "Asia/Dhaka",
        "as_of": today.isoformat(),
        "sharing_enabled": publish,
        "days": [
            {"date": (first + timedelta(days=i)).isoformat(),
             "count": counts.get(first + timedelta(days=i), 0)}
            for i in range(365)
        ],
        "modules": [
            {"id": key, "title": key.replace("-", " ").title(),
             "completed": approved[key] if approved is not None else None, "total": total}
            for key, total in totals.items()
        ],
    }


def render_svg(data):
    visible = data["sharing_enabled"]
    days = data["days"]
    offset = date.fromisoformat(days[0]["date"]).weekday()
    subtitle = ("GitHub learning commits · last 365 days · Asia/Dhaka"
                if visible else "Activity counts are not shared · Asia/Dhaka")
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="716" height="158" '
        'viewBox="0 0 716 158" role="img" aria-labelledby="title description">',
        '<title id="title">Learning activity</title>',
        f'<desc id="description">{subtitle}.</desc>',
        """<style>
        .back{fill:#fff}.ink{fill:#1f2328}.muted{fill:#59636e}
        .l0{fill:#eff2f5}.l1{fill:#aceebb}.l2{fill:#4ac26b}.l3{fill:#2da44e}.l4{fill:#116329}
        text{font-family:system-ui,sans-serif}
        @media(prefers-color-scheme:dark){
          .back{fill:#0d1117}.ink{fill:#e6edf3}.muted{fill:#9198a1}
          .l0{fill:#212830}.l1{fill:#0e4429}.l2{fill:#006d32}.l3{fill:#26a641}.l4{fill:#39d353}
        }</style>""",
        '<rect class="back" width="716" height="158" rx="12"/>',
        '<text class="ink" x="16" y="23" font-size="15" font-weight="600">Learning activity</text>',
        f'<text class="muted" x="16" y="41" font-size="10">{subtitle}</text>',
    ]
    for i, entry in enumerate(days):
        row, column = (i + offset) % 7, (i + offset) // 7
        day, total = entry["date"], max(0, entry["count"])
        label = f"{day}: {total} qualifying commit{'s' if total != 1 else ''}" if visible else day
        lines.append(
            f'<rect class="l{min(total, 4) if visible else 0}" '
            f'x="{16 + 13 * column}" y="{48 + 13 * row}" width="10" height="10" '
            f'rx="2"><title>{label}</title></rect>'
        )
    if visible:
        lines.append('<text class="muted" x="594" y="146" font-size="9">Less</text>')
        for i in range(5):
            lines.append(f'<rect class="l{i}" x="{620+i*12}" y="138" width="9" height="9" rx="2"/>')
        lines.append('<text class="muted" x="680" y="146" font-size="9">More</text>')
    lines.append('</svg>')
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    data = build_data()
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "activity.json").write_text(
        json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8"
    )
    (args.output / "heatmap.svg").write_text(render_svg(data), encoding="utf-8")


if __name__ == "__main__":
    main()

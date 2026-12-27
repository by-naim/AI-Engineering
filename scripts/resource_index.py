"""Build the resource index from the ordered roadmap and lesson JSON files."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def render(root=ROOT):
    curriculum = json.loads((root / 'curriculum/roadmap.json').read_text(encoding='utf-8'))
    lessons = root / 'curriculum/lessons'
    modules = []
    for mod in curriculum['modules']:
        modules.append((mod['id'], [
            json.loads((lessons / (topic['id'] + '.json')).read_text(encoding='utf-8'))
            for topic in mod['topics']
        ]))
    all_lessons = [d for _, rows in modules for d in rows]
    total = len(all_lessons)
    recorded = sum(bool(d['resources']['primary_video']) for d in all_lessons)
    verified = sum(bool((d['resources']['primary_video'] or {}).get('verified')) for d in all_lessons)
    playable = sum(bool((d['resources']['primary_video'] or {}).get('playback_verified')) for d in all_lessons)
    readings = sum(bool(d['resources']['readings']) and all(r.get('verified') for r in d['resources']['readings']) for d in all_lessons)
    exercises = sum(bool(d['resources'].get('practice_exercises')) for d in all_lessons)
    ready = sum(d['status'] == 'ready' for d in all_lessons)
    out = ['# Resource Index', '', 'Generated from the roadmap and lesson JSON. Run `python scripts/resource_index.py` after editing lessons.', '',
           f'- Primary direct videos recorded: **{recorded}/{total}**',
           f'- Primary video metadata verified: **{verified}/{total}**',
           f'- Primary video playback tested: **{playable}/{total}**',
           f'- Lessons with verified reading links: **{readings}/{total}**',
           f'- Resource-ready lessons: **{ready}/{total}**',
           f'- Lessons with optional external practice exercises: **{exercises}/{total}**', '',
           'Metadata checks do not establish playback in every region. Ready refers to the learning package, not learner completion. Video is optional when you can already solve the exercise.', '']

    def esc(s):
        return str(s).replace('|', r'\|').replace('\n', ' ')

    for name, rows in modules:
        out += [f'## {name}', '',
                '| Lesson | Primary direct video | Alternatives | Readings | Data / Exercises | Status |',
                '| --- | --- | --- | --- | --- | --- |']
        for d in rows:
            r = d['resources']
            p = r['primary_video']
            def link(v, with_creator=False):
                name = esc(v['title'])
                if with_creator and v.get('creator'):
                    name += ' — ' + esc(v['creator'])
                return f"[{name}]({v['url']})"
            primary = link(p, True) if p else 'Pending'
            alternatives = '; '.join(link(v) for v in r['alternative_videos']) or '—'
            docs = '; '.join(link(v) + ('' if v.get('verified') else ' (pending)') for v in r['readings']) or 'Pending'
            data = '; '.join(
                f"[{esc(x['title'])}]({x['url']})" + ('' if x.get('verified') else ' (pending)')
                if x.get('url') else 'Local practice data'
                for x in r['datasets']
            ) or 'Pending'
            optional = '; '.join(link(v) for v in r.get('practice_exercises', []))
            if optional:
                data += '; ' + optional + ' (optional)'
            status = 'Ready' if d['status'] == 'ready' else 'Review pending' if p else 'Video pending'
            tid = d['topic_id']
            out.append(f"| [`{tid}` {esc(d['title'])}](curriculum/lessons/{tid}.json) | {primary} | {alternatives} | {docs} | {data} | {status} |")
        out.append('')
    return '\n'.join(out)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    path = ROOT / 'RESOURCE_INDEX.md'
    report = render()
    if args.check:
        if not path.exists() or path.read_text(encoding='utf-8') != report:
            raise SystemExit('RESOURCE_INDEX.md is out of date')
    else:
        path.write_text(report, encoding='utf-8')


if __name__ == '__main__':
    main()

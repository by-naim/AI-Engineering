import json
import re
import unittest
from collections import defaultdict
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from scripts.resource_index import render

ROOT = Path(__file__).resolve().parents[1]


def youtube_id(url):
    u = urlsplit(url)
    if u.scheme != 'https':
        return None
    if u.hostname in {'www.youtube.com', 'youtube.com', 'm.youtube.com'} and u.path == '/watch':
        vid = parse_qs(u.query).get('v', [''])[0]
    elif u.hostname == 'youtu.be' and len(u.path.split('/')) == 2:
        vid = u.path[1:]
    else:
        return None
    return vid if re.fullmatch(r'[A-Za-z0-9_-]{11}', vid) else None


class ResourceQualityTests(unittest.TestCase):
    def test_scope_and_index(self):
        plan = json.loads((ROOT / 'curriculum/roadmap.json').read_text())
        self.assertEqual(len(plan['modules']), 10)
        self.assertEqual(sum(len(m['topics']) for m in plan['modules']), 175)
        self.assertEqual((ROOT / 'RESOURCE_INDEX.md').read_text(encoding='utf-8'), render())

    def test_resources_and_readiness(self):
        videos = defaultdict(list)
        for p in (ROOT / 'curriculum/lessons').glob('*.json'):
            with self.subTest(lesson=p.stem):
                d = json.loads(p.read_text(encoding='utf-8'))
                r = d['resources']
                primary = r['primary_video']
                self.assertTrue(r['readings'] and r['datasets'])
                self.assertTrue(all(x.get('instructions') or x.get('url') for x in r['datasets']))
                minutes = d['estimated_minutes']
                self.assertTrue(0 < minutes['quick'] <= minutes['standard'] <= minutes['deep'])
                ids = []
                for v in ([primary] if primary else []) + r['alternative_videos']:
                    id_ = youtube_id(v['url'])
                    self.assertIsNotNone(id_, v['url'])
                    ids.append(id_)
                    videos[id_].append((p.stem, v))
                    if v.get('verification_date'):
                        self.assertRegex(v['verification_date'], r'^\d{4}-\d{2}-\d{2}$')
                        self.assertTrue(v['creator'] and v['language'] and v['verification_scope'])
                        self.assertTrue(v['coverage_note'] and v['purpose'])
                        if v.get('duration_seconds') is not None:
                            self.assertGreater(v['duration_seconds'], 0)
                        if (v.get('duration_seconds') or 0) > 2700:
                            self.assertTrue(v.get('sections'), f'No segment for long video: {p.stem}')
                self.assertEqual(len(ids), len(set(ids)), 'Duplicate watch video within one lesson')
                if d['status'] == 'ready':
                    self.assertTrue(primary and primary.get('verified') and primary.get('verification_date'))
                    self.assertTrue(all(x.get('verified') and x.get('verification_scope') for x in r['readings']))
        for vid, refs in videos.items():
            if len(refs) > 1:
                sections = [tuple(v.get('sections', [])) for _, v in refs]
                self.assertTrue(all(sections), (vid, [p for p, _ in refs]))
                self.assertEqual(len(set(sections)), len(sections), (vid, [p for p, _ in refs]))

    def test_completed_resource_library_has_no_pending_lessons(self):
        paths = sorted((ROOT / 'curriculum/lessons').glob('*.json'))
        self.assertEqual(len(paths), 175)
        for path in paths:
            with self.subTest(lesson=path.stem):
                d = json.loads(path.read_text(encoding='utf-8'))
                self.assertEqual(d['status'], 'ready')
                self.assertTrue(d['resources']['primary_video']['verification_date'])
                self.assertTrue(d['practice']['acceptance_criteria'])

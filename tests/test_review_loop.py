"""Replay independent reviewer reports against regenerated developer snapshots."""
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from camera_round import prepare
from skill.contracts.validate import main, validate
from skill.scripts.discover_project import discover
from skill.scripts.check_permissions import inspect


ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / 'tests/fixtures/camera-loop'


def load(path):
    return json.loads(path.read_text())


class ReviewLoop(unittest.TestCase):
    def test_camera_rounds(self):
        request = load(ROOT / 'examples/camera/pre-input.json')
        plan = load(REPORTS / 'pre.json')
        self.assertEqual(validate(request, plan), {'validation': 'VALID_PAIR'})
        with TemporaryDirectory() as tmp:
            for rev, expected in [('R1', 'FAIL'), ('R2', 'UNVERIFIED'), ('R3', 'PASS')]:
                with self.subTest(revision=rev):
                    folder = Path(tmp) / rev
                    post = prepare(folder, request, plan, rev)
                    self.assertEqual(validate(post), {'validation': 'VALID_INPUT'})
                    scan = discover(folder / 'project', post)
                    self.assertIn('camera', scan['candidate_checks'])
                    check = inspect(folder / 'settings.json', 'Profile', 'Release',
                                    folder / 'Release/Profile.app')
                    self.assertEqual(check['build']['camera_key'],
                                     'MISSING' if rev == 'R1' else 'PRESENT')
                    report = load(REPORTS / (rev + '.json'))
                    self.assertEqual(validate(post, report), {'validation': 'VALID_PAIR'})
                    self.assertEqual(report['verdict'], expected)
                    if rev == 'R1':
                        outcomes = {r['criterion_id']: r['outcome'] for r in report['results']}
                        self.assertEqual(outcomes.pop('CAM-01'), 'VIOLATED')
                        self.assertEqual(set(outcomes.values()), {'UNKNOWN'})
                    if rev == 'R2':
                        self.assertFalse(any(e['kind'] == 'RUNTIME' for e in report['evidence']))
                    if rev == 'R3':
                        runtime = next(e for e in report['evidence'] if e['kind'] == 'RUNTIME')
                        runtime['snapshot'] = 'R0'
                        self.assertEqual(validate(post, report)['code'], 'INVALID_OUTPUT')

    def test_error_boundary(self):
        with TemporaryDirectory() as tmp:
            request = ROOT / 'examples/camera/pre-input.json'
            output = Path(tmp) / 'response.json'
            self.assertEqual(main([request, output])['code'], 'EXECUTION_FAILED')
            output.write_text('{')
            self.assertEqual(main([request, output])['code'], 'INVALID_OUTPUT')
            self.assertEqual(main([request, REPORTS / 'pre.json']), {'validation': 'VALID_PAIR'})

"""Offline simulations. Live source checks belong in the review workflow."""
import json
import unittest
from pathlib import Path

from skill.contracts.validate import validate

CAMERA = Path(__file__).resolve().parents[1] / 'examples/camera'


class CameraSources(unittest.TestCase):
    def setUp(self):
        self.request = json.loads((CAMERA / 'post-input.json').read_text())
        self.report = json.loads((CAMERA / 'post-output.json').read_text())

    def test_mandatory_sources(self):
        plan = self.request['pre_review']
        self.assertEqual(plan, json.loads((CAMERA / 'pre-output.json').read_text()))
        sources = {s['id']: s for s in plan['sources']}
        for rule in plan['requirements']:
            if rule['kind'] in ('PLATFORM', 'APP_REVIEW'):
                self.assertTrue(rule['source_ids'])
                for ref in rule['source_ids']:
                    self.assertTrue(sources[ref]['url'].startswith('https://developer.apple.com/'))
                    self.assertIn(ref, self.report['verified_source_ids'])

    def test_purpose_string_source_unavailable(self):
        self.report['verified_source_ids'].remove('AR')
        self.assertEqual(validate(self.request, self.report)['code'], 'INVALID_OUTPUT')
        wording = next(r for r in self.report['results'] if r['criterion_id'] == 'CAM-02')
        wording.update(outcome='UNKNOWN', reason='Could not recheck the rule',
                       missing_evidence=['Official text of guideline 5.1.1(ii)'])
        self.assertEqual(validate(self.request, self.report)['code'], 'INVALID_OUTPUT')
        self.report['verdict'] = 'UNVERIFIED'
        self.assertEqual(validate(self.request, self.report), {'validation': 'VALID_PAIR'})

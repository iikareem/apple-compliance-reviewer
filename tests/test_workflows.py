"""Exercise the command boundary used by both workflows."""
import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / 'skill'
CAMERA = ROOT / 'examples' / 'camera'


class WorkflowValidation(unittest.TestCase):
    def invoke(self, *files, success=True):
        result = subprocess.run([sys.executable, 'contracts/validate.py', *files],
                                cwd=SKILL, text=True, capture_output=True)
        self.assertEqual(result.returncode, 0 if success else 1, result.stderr)
        return json.loads(result.stdout)

    def test_mode_pairs(self):
        for mode, other in [('pre', 'post'), ('post', 'pre')]:
            with self.subTest(mode=mode):
                request = CAMERA / f'{mode}-input.json'
                response = CAMERA / f'{mode}-output.json'
                self.assertEqual(self.invoke(request), {'validation': 'VALID_INPUT'})
                self.assertEqual(self.invoke(request, response), {'validation': 'VALID_PAIR'})
                error = self.invoke(request, CAMERA / f'{other}-output.json', success=False)
                self.assertEqual(error['code'], 'INVALID_OUTPUT')

    def test_new_upload_needs_additional_review(self):
        request = CAMERA / 'post-input.json'
        report = json.loads((CAMERA / 'post-output.json').read_text())
        report['evidence'][0]['observation'] = 'Authorized capture now uploads the avatar'
        report['additional_requirements'].append(dict(
            id='UPLOAD', category='privacy', kind='APP_REVIEW', source_ids=[],
            description='Determine which disclosure requirements apply to the upload'))
        report['additional_criteria'].append(dict(
            id='UPLOAD-01', requirement_id='UPLOAD', required_evidence=['STATIC'],
            expectation='Verify disclosure against actual data use',
            tests=['Compare upload behavior with disclosures']))
        report['results'].append(dict(
            criterion_id='UPLOAD-01', outcome='UNKNOWN', reason='New data flow',
            evidence_ids=['STATIC'], recommended_fix=None,
            missing_evidence=['Current Apple section and disclosure text']))
        with TemporaryDirectory() as directory:
            response = Path(directory) / 'review.json'
            response.write_text(json.dumps(report))
            error = self.invoke(request, response, success=False)
            self.assertEqual(error['code'], 'INVALID_OUTPUT')
            report['verdict'] = 'UNVERIFIED'
            response.write_text(json.dumps(report))
            self.assertEqual(self.invoke(request, response), {'validation': 'VALID_PAIR'})

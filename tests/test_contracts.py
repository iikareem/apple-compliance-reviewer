import json
import unittest
from pathlib import Path

from skill.contracts.validate import SCHEMAS, Draft202012Validator, check, validate

CASES = Path(__file__).resolve().parents[1] / 'examples/camera'


def load(name):
    return json.loads((CASES / (name + '.json')).read_text())


class Contracts(unittest.TestCase):
    def setUp(self):
        self.req = load('post-input')
        self.out = load('post-output')
        self.results = self.out['results']

    def expect(self, code=None):
        result = validate(self.req, self.out)
        if code:
            check('error', result)
            self.assertEqual(result['code'], code)
        else:
            self.assertEqual(result, {'validation': 'VALID_PAIR'})

    def test_examples(self):
        for schema in SCHEMAS.values():
            Draft202012Validator.check_schema(schema)
        self.expect()
        self.req, self.out = load('pre-input'), load('pre-output')
        self.expect()

    def test_bad_requests(self):
        for field in ('mode', 'scope', 'snapshot', 'pre_review'):
            self.req = load('post-input')
            del self.req[field]
            self.expect('INVALID_INPUT')
        self.req['mode'] = 'AUTO'
        self.expect('UNSUPPORTED_MODE')

    def test_bad_references(self):
        for field, value in [('criterion_id', 'CAM-02'), ('criterion_id', 'X'),
                             ('evidence_ids', ['missing']), ('evidence_ids', [])]:
            self.results[0] = dict(load('post-output')['results'][0], **{field: value})
            self.expect('INVALID_OUTPUT')
        self.results.pop(0)
        self.expect('INVALID_OUTPUT')

    def test_bad_plan(self):
        plan = self.req['pre_review']
        plan['criteria'][0]['requirement_id'] = 'missing'
        self.expect('INVALID_INPUT')
        plan['criteria'][0] = load('pre-output')['criteria'][0]
        plan['sources'][0]['id'] = 'AR'
        self.expect('INVALID_INPUT')

    def test_revision(self):
        self.out['snapshot'] = 'R2'
        self.expect('INVALID_OUTPUT')
        self.out['snapshot'] = 'R3'
        self.out['evidence'][2]['snapshot'] = 'R0'
        self.expect('INVALID_OUTPUT')

    def test_missing_runtime_and_blocker(self):
        self.results[2]['evidence_ids'] = ['STATIC']
        self.expect('INVALID_OUTPUT')
        self.results[2].update(outcome='UNKNOWN', missing_evidence=['device test'],
                               reason='No matching run')
        self.expect('INVALID_OUTPUT')
        self.out['verdict'] = 'UNVERIFIED'
        self.expect()
        self.results[0].update(outcome='VIOLATED', recommended_fix='Add purpose string',
                               reason='Key absent')
        self.out['evidence'][1]['observation'] = 'Missing key'
        self.results[1].update(outcome='UNKNOWN', reason='No wording to inspect',
                               missing_evidence=['message'])
        self.expect('INVALID_OUTPUT')
        self.out['verdict'] = 'FAIL'
        self.expect()

    def test_nonblocking(self):
        self.results[3].update(outcome='VIOLATED', recommended_fix='Preserve edits')
        self.expect()
        self.out['verdict'] = 'FAIL'
        self.expect('INVALID_OUTPUT')

    def test_exclusion(self):
        for result in self.results:
            result.update(outcome='INAPPLICABLE', reason='No camera path',
                          evidence_ids=['STATIC'])
        self.expect()
        self.results[0]['evidence_ids'] = []
        self.expect('INVALID_OUTPUT')

    def test_unverified_sources(self):
        self.out['verified_source_ids'] = ['AV']
        self.expect('INVALID_OUTPUT')

    def test_new_criteria_without_pre(self):
        plan = self.req['pre_review']
        self.req['pre_review'] = {'absence_reason': 'Existing change'}
        self.expect('INVALID_OUTPUT')
        for field in ('requirements', 'sources', 'criteria'):
            self.out['additional_' + field] = plan[field]
        self.expect()

    def test_error_response(self):
        self.out = dict(schema_version='1.0', status='ERROR',
                        code='TOOL_UNAVAILABLE', message='No validator')
        self.expect('TOOL_UNAVAILABLE')
        self.out['verdict'] = 'PASS'
        self.expect('INVALID_OUTPUT')

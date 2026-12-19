"""Check scenario outcomes against both contracts. Labels come from the matrix."""
from pathlib import Path
import re
import unittest

from skill.contracts.validate import validate

ROOT = Path(__file__).resolve().parents[1]


class Coverage(unittest.TestCase):
    def test_domain_contracts(self):
        rows = (ROOT / 'COVERAGE.md').read_text().splitlines()
        covered = set()
        for row in rows:
            if not row.startswith('| ['):
                continue
            link, authority, *cases = [v.strip() for v in row.strip('|').split('|')]
            key, path = re.fullmatch(r'\[([\w-]+)\]\((.+)\)', link).groups()
            self.assertNotIn(key, covered)
            covered.add(key)
            self.assertEqual(len(cases), 4)
            guide = (ROOT / path).read_text()
            self.assertIn(key, guide)
            self.assertIn(path.removeprefix('skill/'), (ROOT / 'skill/SKILL.md').read_text())
            # A synthetic source record exercises linkage, without claiming live verification.
            url = re.search(r'https://developer.apple.com/[^)\s]+', guide).group()
            common = dict(schema_version='1.0', task_id=key, scope=key)
            pre = dict(common, mode='PRE_REVIEW')
            request = dict(pre, task_description=cases[0], requirements=[], relevant_files=[])
            plan = dict(pre, status='COMPLETED', risks=[], missing_information=[],
                        requirements=[dict(id='RULE', kind=authority, category=key,
                                           description=cases[0], source_ids=['DOC'])],
                        criteria=[dict(id=key, requirement_id='RULE', expectation=cases[0],
                                       required_evidence=['BUILD' if authority == 'PLATFORM' else 'RUNTIME'],
                                       tests=['Inspect synthetic case'])],
                        sources=[dict(id='DOC', url=url, section=key, retrieved_on='2026-12-19')])
            self.assertEqual(validate(request, plan), {'validation': 'VALID_PAIR'})
            labels = ['MET', 'VIOLATED', 'INAPPLICABLE', 'UNKNOWN']
            for label, case in zip(labels, cases):
                with self.subTest(criterion=key, outcome=label):
                    self.assertTrue(case)
                    post = dict(common, mode='POST_REVIEW', snapshot='fixture')
                    evidence = [] if label == 'UNKNOWN' else [
                        dict(id='OBS', snapshot='fixture', location='COVERAGE.md',
                             observation=case, kind=plan['criteria'][0]['required_evidence'][0])]
                    req = dict(post, base_snapshot='base', pre_review=plan, changed_files=[],
                               test_evidence=evidence, task_description=cases[0])
                    result = dict(criterion_id=key, outcome=label, reason=case,
                                  evidence_ids=['OBS'] if evidence else [],
                                  missing_evidence=[] if evidence else [case],
                                  recommended_fix=cases[0] if label == 'VIOLATED' else None)
                    verdict = 'PASS' if authority == 'GUIDANCE' else {
                        'VIOLATED': 'FAIL', 'UNKNOWN': 'UNVERIFIED'}.get(label, 'PASS')
                    report = dict(post, status='COMPLETED', verdict=verdict, results=[result],
                                  additional_sources=[], additional_requirements=[],
                                  additional_criteria=[], verified_source_ids=['DOC'], evidence=evidence)
                    self.assertEqual(validate(req, report), {'validation': 'VALID_PAIR'})
                    report['verdict'] = 'FAIL' if verdict == 'PASS' else 'PASS'
                    self.assertEqual(validate(req, report)['code'], 'INVALID_OUTPUT')
        self.assertGreaterEqual(len(covered), 14)

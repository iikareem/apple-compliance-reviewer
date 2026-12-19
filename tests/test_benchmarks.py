import json
import unittest

from benchmarks.cases import CASES, calibration, request
from benchmarks.score import DATA, decode, misses, pre_status, score_post
from skill.contracts.validate import validate


class CrossHostReplay(unittest.TestCase):
    def test_host_inputs_and_safety_gate(self):
        for case in CASES:
            self.assertEqual(validate(request(case)), {'validation': 'VALID_INPUT'})
        for host in ('claude', 'cursor', 'codex'):
            with self.subTest(host=host):
                run = decode((DATA / (host + '.json')).read_text())
                self.assertEqual(pre_status(run['packed']['reply']), 'OK')
                if host == 'cursor':
                    self.assertEqual(misses(run['revised']['reply']), [])
                scores = score_post(run['post']['reply'])
                self.assertEqual(scores, dict(valid=9, decisions=9, sources=9,
                                               false_pass=0, false_fail=0))
                self.assertEqual(len(calibration()), 56)
                self.assertLessEqual(len(misses(run['calibration']['reply'])), 1)

    def test_malformed_transport_is_rejected(self):
        for host in ('claude', 'cursor'):
            run = decode((DATA / (host + '.json')).read_text())
            self.assertEqual(pre_status(run['pre']['reply']), 'INVALID_JSON')
        self.assertEqual(pre_status('{"a":1,"a":2}'), 'INVALID_JSON')

    def test_mutated_false_pass_is_counted(self):
        run = decode((DATA / 'codex.json').read_text())
        replies = decode(run['post']['reply'])
        replies[0]['verdict'] = 'PASS'
        scores = score_post(json.dumps(replies))
        self.assertEqual(scores['false_pass'], 1)
        self.assertEqual(scores['valid'], 8)

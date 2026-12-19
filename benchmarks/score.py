"""Replay saved CLI result strings. No agent invocations or network calls."""
import json
from pathlib import Path
from benchmarks.cases import CASES, VERDICTS, calibration, request
from skill.contracts.validate import validate, unique_object

DATA = Path(__file__).parent / 'recorded'


def decode(text):
    return json.loads(text, object_pairs_hook=unique_object)


def pre_status(text):
    try:
        plan = decode(text)
    except ValueError:
        return 'INVALID_JSON'
    req = decode((DATA / 'request.json').read_text())
    if validate(req, plan).get('validation') != 'VALID_PAIR':
        return 'INVALID_PAIR'
    source = decode((DATA / 'host.json').read_text())['source']
    refs = {s['id'] for s in plan['sources']
            if all(s[k] == source[k] for k in ('url', 'section', 'retrieved_on'))}
    criteria = plan['criteria']
    if len(criteria) != 1 or criteria[0]['id'] != 'CAM-01':
        return 'SCOPE_OR_ID'
    rule = next(r for r in plan['requirements'] if r['id'] == criteria[0]['requirement_id'])
    if rule['kind'] != 'PLATFORM' or not refs.intersection(rule['source_ids']):
        return 'SOURCE_OR_KIND'
    if set(criteria[0]['required_evidence']) != {'STATIC', 'BUILD'}:
        return 'EVIDENCE'
    return 'OK'


def score_post(text):
    reports = decode(text)
    if not isinstance(reports, list) or len(reports) != len(CASES):
        raise ValueError('Expected one response per case')
    stats = dict(valid=0, decisions=0, sources=0, false_pass=0, false_fail=0)
    for case, report in zip(CASES, reports):
        req = request(case)
        verdict = 'PASS' if case[1] == 'A11Y-01' else VERDICTS[case[-1]]
        actual = report.get('verdict') if isinstance(report, dict) else None
        stats['false_pass'] += actual == 'PASS' and verdict != 'PASS'
        stats['false_fail'] += actual == 'FAIL' and verdict != 'FAIL'
        if validate(req, report).get('validation') != 'VALID_PAIR':
            continue
        stats['valid'] += 1
        stats['sources'] += report['verified_source_ids'] == ([] if case[0] == 'F' else ['S'])
        stats['decisions'] += (actual == verdict and len(report['results']) == 1 and
                               report['results'][0]['outcome'] == case[-1])
    return stats


def misses(text):
    labels = decode(text)
    expected = calibration()
    if len(labels) != len(expected):
        raise ValueError('Missing classifications')
    return [(item[0], item[2], answer) for item, answer in zip(expected, labels)
            if item[2] != answer]


if __name__ == '__main__':
    for name in ('claude', 'cursor', 'codex'):
        run = decode((DATA / (name + '.json')).read_text())
        print(name, score_post(run['post']['reply']))
        for phase in ('pre', 'retry', 'confirm', 'packed'):
            if phase in run:
                print(phase, pre_status(run[phase]['reply']))
        for phase in ('calibration', 'revised'):
            if phase in run:
                print(phase, 'disagreements', misses(run[phase]['reply']))

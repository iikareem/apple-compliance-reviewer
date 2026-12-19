"""Validate a request and optionally its matching review. No network access."""
import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

SCHEMAS = {p.name.split('.')[0]: json.loads(p.read_text())
           for p in Path(__file__).parent.glob('*.schema.json')}
REGISTRY = Registry().with_resources(
    (s['$id'], Resource.from_contents(s)) for s in SCHEMAS.values())


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check(name, data):
    validator = Draft202012Validator(SCHEMAS[name], registry=REGISTRY,
                                     format_checker=FormatChecker())
    error = next(validator.iter_errors(data), None)
    if error:
        raise ValueError(f'{name} {error.json_path}: failed {error.validator}')


def index(rows, key='id'):
    result = {row[key]: row for row in rows}
    require(len(result) == len(rows), f'Duplicate {key}')
    return result


def plan_tables(plan, report=None):
    def table(name):
        extra = report['additional_' + name] if report else []
        return index(plan.get(name, []) + extra)

    sources, rules, criteria = map(table, ('sources', 'requirements', 'criteria'))
    for rule in rules.values():
        require(set(rule['source_ids']) <= sources.keys(), 'Unknown source')
    require({c['requirement_id'] for c in criteria.values()} == rules.keys(),
            'Unknown requirement or requirement without criteria')
    return sources, rules, criteria


def verify_results(request, report):
    sources, rules, criteria = plan_tables(request['pre_review'], report)
    verified = set(report['verified_source_ids'])
    require(verified <= sources.keys(), 'Unknown verified source')
    evidence = index(report['evidence'])
    supplied = index(request['test_evidence'])
    for key, item in evidence.items():
        require(item['snapshot'] == request['snapshot'], 'Stale evidence')
        require(key not in supplied or item == supplied[key], 'Evidence ID reused')
    results = index(report['results'], 'criterion_id')
    require(results.keys() == criteria.keys(), 'Missing or unexpected criterion')
    blocking = unknown = False
    for key, result in results.items():
        rule = rules[criteria[key]['requirement_id']]
        outcome = result['outcome']
        refs = set(result['evidence_ids'])
        require(refs <= evidence.keys(), f'{key} has unknown evidence')
        require(bool(result['missing_evidence']) == (outcome == 'UNKNOWN'),
                f'{key} must list missing evidence only for UNKNOWN')
        require((result['recommended_fix'] is not None) == (outcome == 'VIOLATED'),
                f'{key} must provide a fix only for VIOLATED')
        if outcome != 'UNKNOWN':
            require(refs, f'{key} lacks evidence')
            if outcome == 'MET':
                kinds = {evidence[e]['kind'] for e in refs}
                require(set(criteria[key]['required_evidence']) <= kinds,
                        f'{key} lacks required evidence types')
            if rule['kind'] != 'PRODUCT':
                links = set(rule['source_ids'])
                require(links and links <= verified, f'{key} lacks verified sources')
        if rule['kind'] in ('APP_REVIEW', 'PLATFORM'):
            blocking |= outcome == 'VIOLATED'
            unknown |= outcome == 'UNKNOWN'
    expected = 'FAIL' if blocking else 'UNVERIFIED' if unknown else 'PASS'
    require(report['verdict'] == expected, f'Expected verdict {expected}')


def validate(request, response=None):
    code = 'INVALID_INPUT'
    try:
        require(isinstance(request, dict) and 'mode' in request, 'Explicit mode required')
        mode = request['mode']
        if mode not in ('PRE_REVIEW', 'POST_REVIEW'):
            code = 'UNSUPPORTED_MODE'
            raise ValueError('Unsupported mode')
        prefix = mode.lower().replace('_', '-')
        check(prefix + '-input', request)
        if mode == 'POST_REVIEW':
            index(request['test_evidence'])
            pre = request['pre_review']
            if 'absence_reason' not in pre:
                for field in ('task_id', 'scope'):
                    require(pre[field] == request[field], f'PRE mismatch in {field}')
                plan_tables(pre)
        if response is None:
            return {'validation': 'VALID_INPUT'}
        code = 'INVALID_OUTPUT'
        if isinstance(response, dict) and response.get('status') == 'ERROR':
            check('error', response)
            return response
        check(prefix + '-output', response)
        for field in ('task_id', 'scope', 'snapshot'):
            if field in request:
                require(request[field] == response[field], f'Mismatch in {field}')
        if mode == 'PRE_REVIEW':
            plan_tables(response)
            require(response['criteria'] or response['missing_information'],
                    'Empty plan must identify missing information')
        else:
            verify_results(request, response)
        return {'validation': 'VALID_PAIR'}
    except ValueError as exc:
        return failure(code, str(exc))


def failure(code, message):
    return dict(schema_version='1.0', status='ERROR', code=code, message=message)


def unique_object(pairs):
    data = dict(pairs)
    require(len(data) == len(pairs), 'Duplicate JSON key')
    return data


def main(paths):
    if len(paths) not in (1, 2):
        return failure('INVALID_INPUT', 'Expected request.json [response.json]')
    data = []
    for path in paths:
        try:
            value = json.loads(Path(path).read_text(), object_pairs_hook=unique_object)
            require(isinstance(value, dict), 'Expected a JSON object')
            data.append(value)
        except OSError as exc:
            return failure('EXECUTION_FAILED', str(exc))
        except ValueError as exc:
            return failure('INVALID_OUTPUT' if data else 'INVALID_INPUT', str(exc))
    return validate(*data)


if __name__ == '__main__':
    result = main(sys.argv[1:])
    print(json.dumps(result))
    sys.exit(int(result.get('status') == 'ERROR'))

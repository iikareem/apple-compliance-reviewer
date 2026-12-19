"""Read a selected privacy manifest or CocoaPods lockfile. No project execution."""
import argparse
import json
import plistlib
import re
from pathlib import Path
from xml.parsers.expat import ExpatError

LIMIT = 2 * 1024 * 1024
POD = re.compile(r'^  - ([A-Za-z0-9_.+/-]+) \(([^()\s]+)\):?$')


def read(path):
    if path.is_symlink() or not path.is_file() or path.stat().st_size > LIMIT:
        raise ValueError('Unavailable or oversized input')
    return path.read_bytes()


def strings(value):
    return (isinstance(value, list)
            and all(isinstance(x, str) and x.strip() for x in value))


def manifest(path):
    try:
        data = plistlib.loads(read(path))
    except (OSError, ValueError, TypeError, OverflowError, RecursionError, ExpatError,
            plistlib.InvalidFileException):
        return {'state': 'UNREADABLE'}
    if not isinstance(data, dict):
        return {'state': 'INVALID_ROOT'}
    issues = []
    tracking = data.get('NSPrivacyTracking')
    domains = data.get('NSPrivacyTrackingDomains', [])
    if 'NSPrivacyTracking' in data and not isinstance(tracking, bool):
        issues.append('INVALID_TRACKING_FLAG')
    if not strings(domains):
        issues.append('INVALID_DOMAINS')
    elif tracking is True and not domains:
        issues.append('TRACKING_WITHOUT_DOMAINS')
    elif domains and tracking is not True:
        issues.append('DOMAINS_WITHOUT_TRACKING')

    counts = {}
    for field, suffix in [('NSPrivacyAccessedAPIType', 'Reasons'),
                          ('NSPrivacyCollectedDataType', 'Purposes')]:
        rows = data.get(field + 's', [])
        if not isinstance(rows, list):
            issues.append('INVALID_' + field + 's')
            continue
        counts[field + 's'] = len(rows)
        for i, row in enumerate(rows):
            prefix = f'{field}s[{i}]'
            if not isinstance(row, dict):
                issues.append(prefix + '.INVALID_ENTRY')
                continue
            if not isinstance(row.get(field), str) or not row[field].strip():
                issues.append(prefix + '.MISSING_OR_INVALID_TYPE')
            if not row.get(field + suffix) or not strings(row[field + suffix]):
                issues.append(prefix + '.INVALID_' + suffix)
            if suffix == 'Purposes':
                for flag in ['Linked', 'Tracking']:
                    if not isinstance(row.get(field + flag), bool):
                        issues.append(prefix + '.INVALID_' + flag)
                if row.get(field + 'Tracking') is True and tracking is not True:
                    issues.append(prefix + '.CHECK_TRACKING_CONSISTENCY')
    return dict(state='PARSED', expected_filename=path.name == 'PrivacyInfo.xcprivacy',
                tracking=tracking if isinstance(tracking, bool) else None,
                counts=counts, issues=issues[:20], issue_count=len(issues))


def pods(path):
    try:
        lines = read(path).decode().splitlines()
    except (OSError, ValueError):
        return {'state': 'UNREADABLE'}
    names = []
    active = False
    for line in lines:
        if line == 'PODS:':
            active = True
        elif active and line and not line.startswith(' '):
            break
        elif active and line.startswith('  - '):
            match = POD.fullmatch(line)
            if match:
                names.append(match.groups())
            else:
                return {'state': 'UNSUPPORTED_FORMAT'}
    if not active or not names:
        return {'state': 'UNRESOLVED'}
    return dict(state='OBSERVED', resolved=names[:40], truncated=len(names) > 40)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest', type=Path)
    parser.add_argument('--pod-lock', type=Path)
    args = parser.parse_args()
    if not (args.manifest or args.pod_lock):
        parser.error('Supply --manifest or --pod-lock')
    result = {}
    if args.manifest:
        result['manifest'] = manifest(args.manifest)
    if args.pod_lock:
        result['pods'] = pods(args.pod_lock)
    print(json.dumps(result, separators=(',', ':')))

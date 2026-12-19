"""Observe the Apple sign-in key in a caller-selected entitlement plist."""
import argparse
import json
import plistlib
from pathlib import Path
from xml.parsers.expat import ExpatError

KEY = 'com.apple.developer.applesignin'


def inspect(path, signed=False):
    """The caller verifies the provenance of any signed export independently."""
    result = dict(kind='BUILD' if signed else 'STATIC', location=path.name,
                  key=KEY, state='UNREADABLE')
    try:
        if path.is_symlink() or not path.is_file() or path.stat().st_size > 2 * 1024 * 1024:
            return result
        values = plistlib.loads(path.read_bytes())
    except (OSError, TypeError, ValueError, OverflowError, ExpatError, plistlib.InvalidFileException):
        return result
    if not isinstance(values, dict):
        return result
    entries = values.get(KEY)
    if KEY not in values:
        result['state'] = 'MISSING'
    elif not isinstance(entries, list) or not all(isinstance(v, str) for v in entries):
        result['state'] = 'UNEXPECTED_TYPE'
    elif not entries or any(not v.strip() for v in entries):
        result['state'] = 'EMPTY'
    elif any('$(' in v or '${' in v for v in entries):
        result['state'] = 'UNRESOLVED'
    else:
        result['state'] = 'PRESENT'
        result['default_only'] = entries == ['Default']
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plist', type=Path)
    parser.add_argument('--signed', action='store_true',
                        help='Caller confirmed this export belongs to the matching signed app')
    args = parser.parse_args()
    print(json.dumps(inspect(args.plist, args.signed), separators=(',', ':')))

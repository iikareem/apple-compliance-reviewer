"""Read-only targeted iOS permission checks for selected artifacts."""
import argparse
import json
import plistlib
from pathlib import Path
from xml.parsers.expat import ExpatError

KEY = 'NSCameraUsageDescription'
KEYS = {
    'camera': KEY,
    'tracking': 'NSUserTrackingUsageDescription',
    'microphone': 'NSMicrophoneUsageDescription',
    'location': 'NSLocationWhenInUseUsageDescription',
    'location-always': 'NSLocationAlwaysAndWhenInUseUsageDescription',
    'photos': 'NSPhotoLibraryUsageDescription',
    'photos-add': 'NSPhotoLibraryAddUsageDescription',
    'contacts': 'NSContactsUsageDescription',
    'bluetooth': 'NSBluetoothAlwaysUsageDescription',
    'bluetooth-legacy': 'NSBluetoothPeripheralUsageDescription',
}
LIMIT = 2 * 1024 * 1024


def read(path):
    if path.is_symlink() or not path.is_file() or path.stat().st_size > LIMIT:
        raise ValueError('Unavailable or oversized file')
    return path.read_bytes()


def value_state(values, key):
    if key not in values:
        return 'MISSING'
    value = values[key]
    if not isinstance(value, str):
        return 'INVALID_TYPE'
    if not value.strip():
        return 'EMPTY'
    if '$(' in value or '${' in value:
        return 'UNRESOLVED'
    return 'PRESENT'


def plist(path):
    try:
        data = plistlib.loads(read(path))
        return data if isinstance(data, dict) else None
    except (OSError, ValueError, TypeError, OverflowError, ExpatError, plistlib.InvalidFileException):
        return None


def inspect(settings=None, target=None, configuration=None, app=None, source_plist=None,
            permission="camera"):
    key = KEYS[permission]
    result = dict(permission=permission, key=key, static=dict(kind='STATIC'), selection='NO_SETTINGS', build=None)
    if source_plist is not None:
        data = plist(source_plist)
        result['static']['source_key'] = (value_state(data, key) if data is not None
                                          else 'UNREADABLE')
    if settings is None:
        return result
    try:
        rows = json.loads(read(settings))
        if not isinstance(rows, list):
            raise ValueError()
        matches = []
        for row in rows:
            values = row['buildSettings']
            name = values.get('TARGET_NAME') or row.get('target')
            config = values.get('CONFIGURATION')
            if (target and target != name) or (configuration and configuration != config):
                continue
            if values.get('WRAPPER_EXTENSION') == 'app' and values.get('PLATFORM_NAME') in (
                    'iphoneos', 'iphonesimulator'):
                matches.append((name, config, values))
    except (OSError, ValueError, TypeError, AttributeError, KeyError):
        result['selection'] = 'INVALID_SETTINGS'
        return result
    if len(matches) != 1:
        result['selection'] = 'AMBIGUOUS' if matches else 'NO_MATCH'
        return result
    name, config, values = matches[0]
    if not name or not config:
        result['selection'] = 'INCOMPLETE_SETTINGS'
        return result
    result.update(selection='SELECTED', target=name, configuration=config,
                  platform=values['PLATFORM_NAME'], deployment_target=values.get('IPHONEOS_DEPLOYMENT_TARGET'))
    result['static']['generated'] = values.get('GENERATE_INFOPLIST_FILE', 'UNKNOWN')
    result['static'][permission + '_setting'] = value_state(values, 'INFOPLIST_KEY_' + key)
    if app is None:
        return result
    data = plist(app / 'Info.plist') if not app.is_symlink() else None
    if data is None:
        result['artifact_issue'] = 'UNREADABLE_PLIST'
    elif (not values.get('TARGET_BUILD_DIR')
          or values['TARGET_BUILD_DIR'] not in (str(app.absolute().parent),
                                                str(app.parent.resolve()))
          or app.name != values.get('FULL_PRODUCT_NAME') or not app.name.endswith('.app')
          or not values.get('PRODUCT_BUNDLE_IDENTIFIER')
          or data.get('CFBundleIdentifier') != values['PRODUCT_BUNDLE_IDENTIFIER']
          or data.get('DTPlatformName', values['PLATFORM_NAME']) != values['PLATFORM_NAME']):
        result['artifact_issue'] = 'UNMATCHED_APP'
    else:
        build = dict(kind='BUILD', location=app.name + '/Info.plist')
        build[permission + '_key'] = value_state(data, key)
        if permission == 'location-always':
            build['location_key'] = value_state(data, KEYS['location'])
        if permission == 'bluetooth':
            version = str(result['deployment_target']).split('.')
            if not all(part.isdigit() and len(part) <= 3 for part in version):
                build['legacy_scope'] = 'UNKNOWN'
            elif int(version[0]) < 13:
                build['legacy_scope'] = 'REQUIRED'
                build['bluetooth-legacy_key'] = value_state(data, KEYS['bluetooth-legacy'])
            else:
                build['legacy_scope'] = 'INAPPLICABLE'
        result['build'] = build
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--permission', required=True, choices=sorted(KEYS))
    parser.add_argument('--source-plist', type=Path)
    parser.add_argument('--settings', type=Path)
    parser.add_argument('--target')
    parser.add_argument('--configuration')
    parser.add_argument('--app', type=Path)
    args = parser.parse_args()
    if not (args.settings or args.source_plist):
        parser.error('Supply --settings or --source-plist for a targeted check')
    if not args.settings and (args.target or args.configuration or args.app):
        parser.error('Supply --settings to select a target or inspect an app')
    print(json.dumps(inspect(**vars(args)), separators=(',', ':')))

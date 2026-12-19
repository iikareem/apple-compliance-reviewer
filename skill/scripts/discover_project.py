"""Read-only shared discovery of React Native and iOS project signals."""
import argparse
import json
import os
import plistlib
import re
from pathlib import Path
from xml.parsers.expat import ExpatError

CAMERA_PACKAGES = {'react-native-vision-camera', 'react-native-camera', 'expo-camera',
            'expo-image-picker', 'react-native-image-picker', 'react-native-image-crop-picker'}
CAMERA_API = re.compile(r'\b(launchCamera(?:Async)?|openCamera|useCameraPermission[s]?|'
                     r'AVCaptureDevice|AVCaptureSession|CameraView|RNCamera|takePhoto|'
                     r'getCameraPermissionStatus|requestCameraPermission[s]?(?:Async)?)\b|<Camera\b')
SKIP = {'node_modules', 'Pods', 'build', 'DerivedData', 'android', 'vendor', 'dist'}
SUFFIXES = {'.ts', '.tsx', '.js', '.jsx', '.swift', '.m', '.mm'}
LIMIT = 2 * 1024 * 1024


def read(path):
    if path.is_symlink() or not path.is_file() or path.stat().st_size > LIMIT:
        raise ValueError('Unavailable or oversized file')
    return path.read_bytes()


TOPICS = {
    'camera': CAMERA_API,
    'privacy': re.compile(r'\b(uploadAsync|uploadTask|requestTrackingAuthorization|ATTrackingManager|logEvent|UserDefaults|NSUserDefaults)\b'),
    'authentication': re.compile(r'\b(GoogleSignin|ASAuthorizationAppleIDProvider|signInWithApple|deleteAccount|appleAuth)\b'),
    'payments': re.compile(r'\b(StoreKit|SKPaymentQueue|requestPurchase|requestSubscription)\b'),
    'tracking': re.compile(r'\b(ATTrackingManager|requestTrackingAuthorization|advertisingIdentifier)\b'),
    'location': re.compile(r'\b(CLLocationManager|requestWhenInUseAuthorization|requestAlwaysAuthorization|Geolocation)\b'),
    'microphone': re.compile(r'\b(AVAudioRecorder|requestRecordPermission|AVAudioEngine)\b|\baudio\s*=\s*\{true\}'),
    'photos': re.compile(r'\b(PHPhotoLibrary|CameraRoll|PHAsset)\b'),
    'photo_picker': re.compile(r'\b(PHPickerViewController|PhotosPicker|launchImageLibrary)\b'),
    'contact_picker': re.compile(r'\b(CNContactPickerViewController|selectContactPhone)\b'),
    'contacts': re.compile(r'\b(CNContactStore|Contacts)\b'),
    'bluetooth': re.compile(r'\b(CBCentralManager|CBPeripheralManager|BleManager|CoreBluetooth)\b'),
    'typography': re.compile(r'\b(allowFontScaling|maxFontSizeMultiplier|fontSize|adjustsFontForContentSizeCategory)\b'),
    'navigation': re.compile(r'\b(NavigationContainer|useNavigation|createNativeStackNavigator|gestureEnabled|goBack|Modal|onRequestClose)\b'),
    'accessibility': re.compile(r'\b(accessibilityLabel|accessibilityRole|AccessibilityInfo|Pressable|TouchableOpacity)\b'),
    'configuration': re.compile(r'\bGENERATE_INFOPLIST_FILE\b'),
}
USAGE = re.compile(r'NS[A-Za-z]+UsageDescription')
DEPENDENCIES = {name: 'camera' for name in CAMERA_PACKAGES}
DEPENDENCIES.update({
    'react-native-iap': 'payments',
    '@react-native-firebase/analytics': 'privacy',
    '@react-native-google-signin/google-signin': 'authentication',
    'react-native-ble-plx': 'bluetooth',
    'react-native-contacts': 'contacts',
    '@react-native-community/geolocation': 'location',
    '@react-native-camera-roll/camera-roll': 'photos',
    '@react-navigation/native': 'navigation',
    'react-native-permissions': 'permissions',
})


def permission_topic(key):
    if key == 'NSUserTrackingUsageDescription':
        return 'tracking'
    for token in ('camera', 'microphone', 'location', 'contacts', 'bluetooth'):
        if key.lower().startswith('ns' + token):
            return token
    return 'photos' if key.startswith('NSPhotoLibrary') else 'permissions'


def discover(root, request):
    field = {'PRE_REVIEW': 'relevant_files', 'POST_REVIEW': 'changed_files'}[request['mode']]
    focus = {str(Path(item)) for item in request[field]}
    hits, issues, topics, focused = [], set(), set(), set()

    candidates = set()

    def add(path, topic, signal, line=None):
        location = str(path.relative_to(root))
        topics.add(topic)
        if topic == 'tracking':
            topics.add('privacy')
        if location in focus:
            focused.add(topic)
            if topic == 'tracking':
                focused.add('privacy')
            if topic in {'camera', 'microphone', 'location', 'photos', 'contacts', 'bluetooth', 'tracking'}:
                if line is not None or USAGE.fullmatch(signal):
                    candidates.add(topic)
            elif topic in {'accessibility', 'navigation', 'typography'} and line:
                candidates.add(topic)
            elif signal in {'privacy_manifest', 'Podfile.lock', 'apple_signin_entitlement'}:
                candidates.add(topic)
        hit = dict(location=location, topic=topic, signal=signal)
        if line:
            hit['line'] = line
        if len(hits) < 40:
            hits.append(hit)
        else:
            issues.add('RESULT_LIMIT')

    for directory, dirs, files in os.walk(root, onerror=lambda _: issues.add('READ_ERROR')):
        folder = Path(directory)
        dirs[:] = sorted(d for d in dirs if not d.startswith('.') and d not in SKIP
                         and not (folder / d).is_symlink() and not d.endswith('.app'))
        for name in sorted(files):
            path = folder / name
            if '.android.' in name or path.is_symlink():
                continue
            try:
                if name == 'package.json':
                    package = json.loads(read(path))
                    for group in ('dependencies', 'devDependencies', 'optionalDependencies'):
                        for dep in sorted(DEPENDENCIES.keys() & package.get(group, {}).keys()):
                            add(path, DEPENDENCIES[dep], group + '/' + dep)
                elif name.endswith('Info.plist'):
                    data = plistlib.loads(read(path))
                    add(path, 'configuration', 'source_plist')
                    for key in sorted(data.keys()):
                        if USAGE.fullmatch(key):
                            add(path, permission_topic(key), key)
                elif name == 'Podfile.lock':
                    add(path, 'privacy', 'Podfile.lock')
                elif name.endswith('.entitlements'):
                    add(path, 'configuration', 'entitlements')
                    if 'com.apple.developer.applesignin' in plistlib.loads(read(path)):
                        add(path, 'authentication', 'apple_signin_entitlement')
                elif name.endswith('.xcprivacy'):
                    add(path, 'privacy', 'privacy_manifest')
                elif path.suffix in SUFFIXES | {'.xcconfig'} or name == 'project.pbxproj':
                    source = read(path).decode()
                    for topic, pattern in TOPICS.items():
                        match = pattern.search(source)
                        if match:
                            add(path, topic, match.group(), 1 + source.count('\n', 0, match.start()))
                    for key in sorted(set(USAGE.findall(source))):
                        add(path, permission_topic(key), key)
            except (OSError, ValueError, AttributeError, TypeError, OverflowError,
                    ExpatError, plistlib.InvalidFileException):
                issues.add('READ_ERROR')
    if not (root / 'package.json').is_file():
        issues.add('NO_ROOT_PACKAGE')
    return dict(kind='STATIC', mode=request['mode'], focused_topics=sorted(focused),
                project_topics=sorted(topics), candidate_checks=sorted(candidates),
                signals=hits, issues=sorted(issues))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--request', required=True, type=Path)
    args = parser.parse_args()
    if not args.root.is_dir():
        parser.error('Expected an existing project directory')
    try:
        result = discover(args.root, json.loads(args.request.read_text()))
    except (OSError, ValueError, KeyError, TypeError):
        parser.error('Supply the validated PRE_REVIEW or POST_REVIEW request')
    print(json.dumps(result, separators=(',', ':')))

import json
import plistlib
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from skill.scripts.check_permissions import inspect, KEYS
from skill.scripts.discover_project import discover


class DeviceChecks(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.app = self.root / 'Profile.app'
        self.app.mkdir()
        self.settings = self.root / 'settings.json'
        (self.root / 'package.json').write_text('{}')

    def run_check(self, permission, values, version='15.0'):
        settings = dict(TARGET_NAME='Profile', CONFIGURATION='Release',
                        PLATFORM_NAME='iphoneos', WRAPPER_EXTENSION='app',
                        FULL_PRODUCT_NAME=self.app.name, TARGET_BUILD_DIR=str(self.root),
                        PRODUCT_BUNDLE_IDENTIFIER='test.profile', IPHONEOS_DEPLOYMENT_TARGET=version)
        self.settings.write_text(json.dumps([{'buildSettings': settings}]))
        (self.app / 'Info.plist').write_bytes(plistlib.dumps(
            dict(values, CFBundleIdentifier='test.profile')))
        return inspect(self.settings, app=self.app, permission=permission)['build']

    def test_all_keys(self):
        for perm, key in KEYS.items():
            with self.subTest(perm=perm):
                for value, state in [('reason', 'PRESENT'), ('', 'EMPTY'), ('$(PROMPT)', 'UNRESOLVED')]:
                    self.assertEqual(self.run_check(perm, {key: value})[perm + '_key'], state)
                self.assertEqual(self.run_check(perm, {})[perm + '_key'], 'MISSING')
                self.assertIsNone(inspect(permission=perm)['build'])

    def test_access_levels(self):
        when = {'NSLocationWhenInUseUsageDescription': 'Map'}
        always = self.run_check('location-always', when)
        self.assertEqual(always['location_key'], 'PRESENT')
        self.assertEqual(always['location-always_key'], 'MISSING')
        self.assertNotIn('location-always_key', self.run_check('location', when))
        save = {'NSPhotoLibraryAddUsageDescription': 'Save'}
        self.assertEqual(self.run_check('photos-add', save)['photos-add_key'], 'PRESENT')
        self.assertEqual(self.run_check('photos', save)['photos_key'], 'MISSING')

    def test_bluetooth_version(self):
        keys = {'NSBluetoothAlwaysUsageDescription': 'Sensor'}
        self.assertEqual(self.run_check('bluetooth', keys, '13.0')['legacy_scope'], 'INAPPLICABLE')
        self.assertEqual(self.run_check('bluetooth', keys, '12.4')['bluetooth-legacy_key'], 'MISSING')
        self.assertEqual(self.run_check('bluetooth', keys, '$(MIN)')['legacy_scope'], 'UNKNOWN')

    def test_release_not_debug(self):
        (self.root / 'Debug-Info.plist').write_bytes(plistlib.dumps(
            {'NSMicrophoneUsageDescription': 'Voice'}))
        self.assertEqual(self.run_check('microphone', {'NSCameraUsageDescription': 'Photo'})
                         ['microphone_key'], 'MISSING')

    def test_scope_and_picker_controls(self):
        file = self.root / 'Feature.tsx'
        (self.root / 'package.json').write_text('{"dependencies":{"react-native-ble-plx":"1"}}')
        for mode, field in [('PRE_REVIEW', 'relevant_files'), ('POST_REVIEW', 'changed_files')]:
            req = {'mode': mode, field: [file.name]}
            file.write_text('PHPickerViewController(); CNContactPickerViewController()')
            scan = discover(self.root, req)
            self.assertEqual(scan['focused_topics'], ['contact_picker', 'photo_picker'])
            self.assertEqual(scan['candidate_checks'], [])
            file.write_text('<Camera video audio={true}/>; Contacts.getAll(); CameraRoll.save()')
            self.assertEqual(discover(self.root, req)['candidate_checks'],
                             ['camera', 'contacts', 'microphone', 'photos'])
            file.write_text('<Camera audio={false}/>')
            self.assertEqual(discover(self.root, req)['candidate_checks'], ['camera'])
            file.write_text('requestAlwaysAuthorization(); CBCentralManager()')
            self.assertEqual(discover(self.root, req)['candidate_checks'], ['bluetooth','location'])

    def test_cross_domain_routing(self):
        (self.root / 'PrivacyInfo.xcprivacy').write_bytes(plistlib.dumps({}))
        (self.root / 'Profile.entitlements').write_bytes(
            plistlib.dumps({'com.apple.developer.applesignin': ['Default']}))
        source = self.root / 'Feature.tsx'
        source.write_text('ATTrackingManager.requestTrackingAuthorization(); '
                          'GoogleSignin.signIn(); requestPurchase(); '
                          '<Modal><Pressable><Text allowFontScaling={false}/></Pressable></Modal>')
        for mode, field in [('PRE_REVIEW', 'relevant_files'), ('POST_REVIEW', 'changed_files')]:
            req = {'mode': mode, field: ['Feature.tsx', 'Profile.entitlements', 'PrivacyInfo.xcprivacy']}
            scan = discover(self.root, req)
            self.assertEqual(scan['candidate_checks'], [
                'accessibility', 'authentication', 'navigation', 'privacy', 'tracking', 'typography'])
            self.assertIn('payments', scan['focused_topics'])

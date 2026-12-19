import json
import plistlib
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from skill.scripts.check_permissions import KEY, inspect
from skill.scripts.discover_project import discover


class CameraInspection(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.app = self.root / 'Release' / 'Profile.app'
        self.app.mkdir(parents=True)
        self.settings = self.root / 'settings.json'
        self.values = dict(TARGET_NAME='Profile', CONFIGURATION='Release',
                           PLATFORM_NAME='iphoneos', WRAPPER_EXTENSION='app',
                           FULL_PRODUCT_NAME='Profile.app', TARGET_BUILD_DIR=str(self.app.parent),
                           PRODUCT_BUNDLE_IDENTIFIER='org.example.profile',
                           GENERATE_INFOPLIST_FILE='YES')
        self.write_settings(self.values)
        (self.root / 'package.json').write_text(json.dumps({
            'dependencies': {'react-native-image-picker': '1'},
            'scripts': {'postinstall': 'touch UNEXPECTED'}}))

    def write_settings(self, *rows):
        self.settings.write_text(json.dumps([dict(buildSettings=row) for row in rows]))

    def build(self, **values):
        data = dict(CFBundleIdentifier='org.example.profile')
        data.update(values)
        (self.app / 'Info.plist').write_bytes(plistlib.dumps(data, fmt=plistlib.FMT_BINARY))

    def test_effective_values(self):
        for values, expected in [({}, 'MISSING'), ({KEY: '  '}, 'EMPTY'),
                                 ({KEY: False}, 'INVALID_TYPE'), ({KEY: '$(LABEL)'}, 'UNRESOLVED'),
                                 ({KEY: 'For profile photos'}, 'PRESENT')]:
            with self.subTest(expected=expected):
                self.build(**values)
                result = inspect(self.settings, app=self.app)
                self.assertEqual(result['build']['camera_key'], expected)
                self.assertNotIn('verdict', result)

    def test_generated(self):
        (self.root / 'Info.plist').write_bytes(plistlib.dumps({}))
        self.values['INFOPLIST_KEY_' + KEY] = 'For profile photos'
        self.write_settings(self.values)
        result = inspect(self.settings)
        self.assertEqual(result['static']['camera_setting'], 'PRESENT')
        self.assertEqual(result['static']['generated'], 'YES')
        self.assertIsNone(result['build'])

    def test_ambiguous(self):
        self.write_settings(self.values, dict(self.values, CONFIGURATION='Debug'),
                            dict(self.values, TARGET_NAME='Other'))
        self.build()
        self.assertEqual(inspect(self.settings, app=self.app)['selection'], 'AMBIGUOUS')
        result = inspect(self.settings, 'Profile', 'Release', self.app)
        self.assertEqual(result['build']['camera_key'], 'MISSING')
        self.assertEqual(inspect(self.settings, 'Missing')['selection'], 'NO_MATCH')

    def test_build_directory_alias(self):
        self.build()
        alias = self.root / 'alias'
        alias.symlink_to(self.app.parent, target_is_directory=True)
        self.write_settings(dict(self.values, TARGET_BUILD_DIR=str(self.app.parent.resolve())))
        report = inspect(self.settings, app=alias / self.app.name)
        self.assertEqual(report['build']['camera_key'], 'MISSING')

    def test_wrong_artifact(self):
        self.build(CFBundleIdentifier='org.example.other')
        self.assertIsNone(inspect(self.settings, app=self.app)['build'])
        self.build()
        self.write_settings(dict(self.values, TARGET_BUILD_DIR=str(self.root / 'Debug')))
        self.assertIsNone(inspect(self.settings, app=self.app)['build'])

    def test_invalid_files(self):
        (self.app / 'Info.plist').write_text('broken')
        self.assertEqual(inspect(self.settings, app=self.app)['artifact_issue'],
                         'UNREADABLE_PLIST')
        self.settings.write_text('broken')
        self.assertEqual(inspect(self.settings)['selection'], 'INVALID_SETTINGS')

    def test_unused_dependency(self):
        (self.root / 'photo.android.tsx').write_text('launchCamera()')
        for mode, field in [('PRE_REVIEW', 'relevant_files'), ('POST_REVIEW', 'changed_files')]:
            result = discover(self.root, {'mode': mode, field: ['package.json']})
            self.assertEqual(result['signals'], [
                dict(location='package.json', topic='camera',
                     signal='dependencies/react-native-image-picker')])
            self.assertEqual(result['candidate_checks'], [])

    def test_filter_before_validation(self):
        (self.root / 'Photo.tsx').write_text('launchCamera(); uploadAsync()')
        (self.root / 'Cart.tsx').write_text('requestPurchase()')
        for mode, field in [('PRE_REVIEW', 'relevant_files'), ('POST_REVIEW', 'changed_files')]:
            with self.subTest(mode=mode):
                other = discover(self.root, {'mode': mode, field: ['Cart.tsx']})
                self.assertEqual(other['focused_topics'], ['payments'])
                self.assertEqual(other['candidate_checks'], [])
                self.assertIn('camera', other['project_topics'])
                photo = discover(self.root, {'mode': mode, field: ['Photo.tsx']})
                self.assertEqual(photo['focused_topics'], ['camera', 'privacy'])
                self.assertEqual(photo['candidate_checks'], ['camera'])

    def test_source_only(self):
        source = self.root / 'Info.plist'
        source.write_bytes(plistlib.dumps({KEY: 'For profile photos'}))
        result = inspect(source_plist=source)
        self.assertEqual(result['static']['source_key'], 'PRESENT')
        self.assertIsNone(result['build'])

    def test_capped_signals_keep_topics(self):
        for i in range(45):
            (self.root / f'A{i}.swift').write_text('import StoreKit')
        (self.root / 'Photo.tsx').write_text('launchCamera()')
        result = discover(self.root, dict(mode='POST_REVIEW', changed_files=['Photo.tsx']))
        self.assertIn('RESULT_LIMIT', result['issues'])
        self.assertEqual(result['candidate_checks'], ['camera'])

    def test_cli_read_only(self):
        (self.root / 'photo.ios.tsx').write_text('\nlaunchCamera(secretPayload)')
        (self.root / 'App.swift').write_text('let status = AVCaptureDevice.authorizationStatus')
        (self.root / 'project.pbxproj').write_text('GENERATE_INFOPLIST_FILE = YES')
        self.build(**{KEY: 'For profile photos'})
        base = Path(__file__).resolve().parents[1]
        scripts = base / 'skill/scripts'
        request = base / 'examples/camera/post-input.json'

        def snapshot():
            return {p: (p.read_bytes(), p.stat().st_mtime_ns) if p.is_file() else None
                    for p in self.root.rglob('*')}

        before = snapshot()
        scan = subprocess.check_output([sys.executable, '-I', scripts / 'discover_project.py',
                                        self.root, '--request', request], cwd=self.root, text=True)
        raw = subprocess.check_output([sys.executable, '-I', scripts / 'check_permissions.py',
                                       '--permission', 'camera',
                                       '--settings', self.settings, '--app', self.app],
                                      cwd=self.root, text=True)
        self.assertEqual(before, snapshot())
        self.assertNotIn('secretPayload', raw + scan)
        signals = json.loads(scan)['signals']
        data = json.loads(raw)
        self.assertEqual(data['build']['camera_key'], 'PRESENT')
        self.assertIn(dict(location='photo.ios.tsx', topic='camera', signal='launchCamera', line=2),
                      signals)
        self.assertEqual(len(signals), 4)

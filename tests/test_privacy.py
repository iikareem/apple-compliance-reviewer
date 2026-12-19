import json
import plistlib
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from skill.scripts.check_privacy import manifest, pods


class PrivacyChecks(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.path = self.folder / 'PrivacyInfo.xcprivacy'

    def observe(self, **fields):
        self.path.write_bytes(plistlib.dumps(fields, fmt=plistlib.FMT_BINARY))
        return manifest(self.path)

    def test_matching_tracking_declarations(self):
        result = self.observe(NSPrivacyTracking=True, NSPrivacyTrackingDomains=['ads.example'],
                              NSPrivacyCollectedDataTypes=[dict(
                                  NSPrivacyCollectedDataType='NSPrivacyCollectedDataTypeDeviceID',
                                  NSPrivacyCollectedDataTypeLinked=True,
                                  NSPrivacyCollectedDataTypeTracking=True,
                                  NSPrivacyCollectedDataTypePurposes=[
                                      'NSPrivacyCollectedDataTypePurposeThirdPartyAdvertising'])])
        self.assertEqual(result['issues'], [])
        self.assertNotIn('verdict', result)

    def test_domain_mismatch(self):
        self.assertIn('DOMAINS_WITHOUT_TRACKING', self.observe(
            NSPrivacyTracking=False, NSPrivacyTrackingDomains=['ads.example'])['issues'])
        self.assertIn('TRACKING_WITHOUT_DOMAINS', self.observe(NSPrivacyTracking=True)['issues'])
        self.assertIn('DOMAINS_WITHOUT_TRACKING',
                      self.observe(NSPrivacyTrackingDomains=['ads.example'])['issues'])

    def test_missing_reason(self):
        result = self.observe(NSPrivacyAccessedAPITypes=[
            dict(NSPrivacyAccessedAPIType='NSPrivacyAccessedAPICategoryUserDefaults',
                 NSPrivacyAccessedAPITypeReasons=[])])
        self.assertEqual(result['issues'], ['NSPrivacyAccessedAPITypes[0].INVALID_Reasons'])

    def test_nontracking_exclusion(self):
        result = self.observe(NSPrivacyTracking=False, NSPrivacyTrackingDomains=[])
        self.assertEqual(result['issues'], [])

    def test_missing_or_malformed(self):
        self.assertEqual(manifest(self.path)['state'], 'UNREADABLE')
        self.path.write_bytes(b'invalid')
        self.assertEqual(manifest(self.path)['state'], 'UNREADABLE')
        self.assertEqual(self.observe(NSPrivacyCollectedDataTypes=[{}])['issue_count'], 4)
        self.assertEqual(self.observe(NSPrivacyTracking=1)['issues'], ['INVALID_TRACKING_FLAG'])

    def test_cli_resolved_dependencies_only(self):
        lock = self.folder / 'Podfile.lock'
        lock.write_text('PODS:\n  - Sample/Core (2.1):\n    - Child (~> 1)\n'
                        '  - Child (1.1)\nDEPENDENCIES:\n  - Ignore (3)\n')
        before = lock.read_bytes()
        script = Path(__file__).resolve().parents[1] / 'skill/scripts/check_privacy.py'
        raw = subprocess.check_output([sys.executable, '-I', script, '--pod-lock', lock,
                                       '--manifest', self.path], cwd=self.folder)
        result = json.loads(raw)
        self.assertEqual(result['pods']['resolved'], [['Sample/Core', '2.1'], ['Child', '1.1']])
        self.assertEqual(result['manifest']['state'], 'UNREADABLE')
        self.assertEqual(before, lock.read_bytes())
        self.assertFalse(self.path.exists())
        lock.write_text('NO PODS')
        self.assertEqual(pods(lock)['state'], 'UNRESOLVED')

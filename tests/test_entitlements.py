import json
import plistlib
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from skill.scripts.check_entitlements import KEY, inspect


class SignInEntitlements(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / 'Profile.entitlements'

    def test_shape(self):
        for value, expected in [([], 'EMPTY'), ([' '], 'EMPTY'), ('Default', 'UNEXPECTED_TYPE'),
                                ([False], 'UNEXPECTED_TYPE'), (['$(VALUE)'], 'UNRESOLVED'),
                                (['Default'], 'PRESENT'), (['unfamiliar'], 'PRESENT')]:
            with self.subTest(value=value):
                self.path.write_bytes(plistlib.dumps({KEY: value}))
                result = inspect(self.path)
                self.assertEqual(result['state'], expected)
                self.assertEqual(result['kind'], 'STATIC')
                self.assertNotIn('verdict', result)
                if expected == 'PRESENT':
                    self.assertEqual(result['default_only'], value == ['Default'])

    def test_no_export_and_bad_input(self):
        self.assertEqual(inspect(self.path)['state'], 'UNREADABLE')
        for content in [b'broken', plistlib.dumps([])]:
            self.path.write_bytes(content)
            self.assertEqual(inspect(self.path)['state'], 'UNREADABLE')
        link = self.path.with_suffix('.link')
        link.symlink_to(self.path)
        self.path.write_bytes(plistlib.dumps({KEY: ['Default']}))
        self.assertEqual(inspect(link)['state'], 'UNREADABLE')

    def test_signed_cli_filters_other_keys(self):
        before = plistlib.dumps({'private': 'do-not-print'}, fmt=plistlib.FMT_BINARY)
        self.path.write_bytes(before)
        script = Path(__file__).resolve().parents[1] / 'skill/scripts/check_entitlements.py'
        raw = subprocess.check_output([sys.executable, '-I', script, self.path, '--signed'], text=True)
        self.assertNotIn('do-not-print', raw)
        self.assertEqual(json.loads(raw), dict(kind='BUILD', location=self.path.name,
                                               key=KEY, state='MISSING'))
        self.assertEqual(self.path.read_bytes(), before)

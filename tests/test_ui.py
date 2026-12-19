import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from skill.scripts.check_ui import inspect

SCRIPT = Path(__file__).resolve().parents[1] / 'skill/scripts/check_ui.py'


class UIInspector(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.file = Path(tmp.name) / 'Editor.ios.tsx'

    def signals(self, topic, source):
        self.file.write_text(source)
        result = inspect(topic, [self.file])
        self.assertEqual(result['issues'], [])
        self.assertEqual(result['kind'], 'STATIC')
        self.assertNotIn('verdict', result)
        return {s['signal'] for s in result['signals']}

    def test_accessibility(self):
        self.assertEqual(self.signals('accessibility',
            '<Pressable accessibilityRole="button" accessibilityLabel="Save"><Icon /></Pressable>'),
            {'PRESS_TARGET', 'LABEL', 'ROLE'})
        self.assertIn('SUBTREE_HIDDEN', self.signals('accessibility',
            '<View accessibilityElementsHidden={true}><Button title="Save" /></View>'))
        self.assertEqual(self.signals('accessibility',
            '<Pressable><Text>Save</Text></Pressable>'), {'PRESS_TARGET'})

    def test_typography(self):
        self.assertEqual(self.signals('typography', '<Text allowFontScaling={true}/>'), {'TEXT'})
        self.assertIn('SCALING_OFF', self.signals('typography',
            '<Text allowFontScaling={ false } numberOfLines={1}/>'))
        self.assertEqual(self.signals('typography', '<Text maxFontSizeMultiplier={0}/>'),
                         {'TEXT', 'SCALE_LIMIT_PROP'})

    def test_navigation(self):
        self.assertEqual(self.signals('navigation',
            '<Modal allowSwipeDismissal={true} onRequestClose={close}/>'),
            {'MODAL', 'SWIPE_PROP', 'CLOSE_PROP'})
        self.assertIn('BACK_HIDDEN', self.signals('navigation',
            'const opts = {headerBackVisible: false}'))
        self.assertEqual(self.signals('navigation',
            '<Modal><Button title="Done" onPress={close}/></Modal>'), {'MODAL'})

    def test_missing_and_excluded(self):
        for topic in ('accessibility', 'typography', 'navigation'):
            result = inspect(topic, [self.file, self.file.with_name('Editor.android.tsx')])
            self.assertEqual(result['signals'], [])
            self.assertEqual([i['issue'] for i in result['issues']],
                             ['UNREADABLE_OR_OVERSIZED', 'OUT_OF_SCOPE'])

    def test_cli_read_only_and_routing(self):
        self.file.write_text('<Modal>\n<Text allowFontScaling={false}>private</Text></Modal>')
        before = self.file.stat().st_mtime_ns
        raw = subprocess.check_output([sys.executable, '-I', SCRIPT, '--topic', 'typography',
                                       self.file], text=True)
        self.assertNotIn('private', raw)
        self.assertNotIn('MODAL', raw)
        self.assertEqual({s['line'] for s in json.loads(raw)['signals']}, {2})
        self.assertEqual(self.file.stat().st_mtime_ns, before)

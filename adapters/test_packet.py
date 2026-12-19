"""Optional adapter tests kept outside the portable core suite."""
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class PacketTests(unittest.TestCase):
    def call(self, request, guide):
        return subprocess.run([sys.executable, ROOT / 'adapters/packet.py', ROOT / request,
                               ROOT / 'benchmarks/recorded/host.json', '--guide', guide],
                              text=True, capture_output=True)

    def test_selection(self):
        for mode, other in [('post', 'pre'), ('pre', 'post')]:
            result = self.call(f'examples/camera/{mode}-input.json', 'permissions')
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(f'skill/workflows/{mode}-review.md', result.stdout)
            self.assertNotIn(f'\nskill/workflows/{other}-review.md\n', result.stdout)
            self.assertNotIn('\nskill/references/payments.md\n', result.stdout)
            self.assertIn('\nskill/references/permissions.md\n', result.stdout)

    def test_reject_invalid_input_or_unknown_guide(self):
        for request, guide in [('examples/camera/post-output.json', 'permissions'),
                               ('examples/camera/pre-input.json', '../VERSION')]:
            result = self.call(request, guide)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, '')

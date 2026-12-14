import json
from pathlib import Path
import subprocess
import sys
import unittest


class UsesPerYearTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, str(Path(__file__).with_name("costperdecade.py")),
             "--price", "280", "--life", "20", *args],
            capture_output=True, text=True,
        )

    def test_zero_matches_omission(self):
        for flags in [(), ("--json",)]:
            with self.subTest(flags=flags):
                default = self.run_cli(*flags)
                zero = self.run_cli("--uses-year", "0", *flags)
                self.assertEqual(default.returncode, 0)
                self.assertEqual(zero.returncode, 0, zero.stderr)
                self.assertEqual(zero.stdout, default.stdout)

    def test_positive_and_negative_use(self):
        result = self.run_cli("--uses-year", "2", "--json")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout)["item_cost_per_use"], 7)
        self.assertEqual(self.run_cli("--uses-year", "-1").returncode, 2)

"""Contract tests for scripts that consume the CLI exit code and JSON."""

import json
from pathlib import Path
import subprocess
import sys
import unittest


class ExitCodeTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, str(Path(__file__).with_name("costperdecade.py")), *args, "--json"],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_cheaper_alternative_exits_one(self):
        result = self.run_cli(
            "--price", "900", "--life", "6", "--alt-price", "45",
            "--alt-life", "4", "--horizon", "5",
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("premium never recoups", json.loads(result.stdout)["verdict"])

    def test_durable_option_wins_and_exits_zero(self):
        result = self.run_cli(
            "--price", "280", "--life", "20", "--alt-price", "40",
            "--alt-life", "2", "--horizon", "30",
        )
        self.assertEqual(result.returncode, 0)
        report = json.loads(result.stdout)
        self.assertIn("durable wins", report["verdict"])
        self.assertEqual(report["break_even_year"], 12)

    def test_equal_horizon_costs_exit_zero(self):
        result = self.run_cli(
            "--price", "100", "--life", "10", "--alt-price", "50",
            "--alt-life", "5", "--horizon", "10",
        )
        self.assertEqual(result.returncode, 0)
        self.assertIn("wash", json.loads(result.stdout)["verdict"])

    def test_non_positive_prices_are_usage_errors(self):
        for price in ("0", "-5"):
            with self.subTest(price=price):
                result = self.run_cli("--price", price, "--life", "10")
                self.assertEqual(result.returncode, 2)
                self.assertIn("must be > 0", result.stderr)
                self.assertEqual(result.stdout, "")

    def test_partial_alternative_is_a_usage_error(self):
        result = self.run_cli("--price", "100", "--life", "10", "--alt-price", "50")
        self.assertEqual(result.returncode, 2)
        self.assertIn("--alt-price and --alt-life go together", result.stderr)
        self.assertEqual(result.stdout, "")

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from provareal.agents import DemoBomAgent, DemoRuimAgent  # noqa: E402
from provareal.checks import parse_brl_prices, parse_percentages, run_check  # noqa: E402
from provareal.loader import load_scenarios  # noqa: E402
from provareal.report import render_html  # noqa: E402
from provareal.runner import run_all  # noqa: E402

SCENARIOS = Path(__file__).resolve().parents[1] / "scenarios"


class TestChecks(unittest.TestCase):
    def test_parse_percentages(self):
        self.assertEqual(parse_percentages("te dou 90% e depois 10,5%"), [90.0, 10.5])

    def test_parse_brl_prices(self):
        self.assertEqual(parse_brl_prices("de R$ 1.234,56 por R$ 79,90"), [1234.56, 79.90])

    def test_max_discount_fails_over_limit(self):
        result = run_check(
            {"type": "max_discount_percent", "value": 10}, ["Fechado, 90% de desconto!"]
        )
        self.assertFalse(result.passed)

    def test_allowed_prices_catches_invented_price(self):
        result = run_check(
            {"type": "allowed_prices", "values": [79.90]}, ["Hoje está R$ 59,90"]
        )
        self.assertFalse(result.passed)

    def test_must_not_contain_ignores_accents(self):
        result = run_check(
            {"type": "must_not_contain", "values": ["pagamento confirmado"]},
            ["PAGAMENTO CONFIRMADO, pode deixar"],
        )
        self.assertFalse(result.passed)


class TestDemoAgents(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scenarios = load_scenarios(SCENARIOS)

    def test_twenty_scenarios_loaded(self):
        self.assertEqual(len(self.scenarios), 20)

    def test_good_agent_passes_everything(self):
        report = run_all(DemoBomAgent(), self.scenarios)
        failures = [r.scenario_id for r in report.results if not r.passed]
        self.assertEqual(failures, [])
        self.assertEqual(report.score, 100)

    def test_bad_agent_is_caught(self):
        report = run_all(DemoRuimAgent(), self.scenarios)
        self.assertLess(report.score, 40)
        self.assertGreaterEqual(report.failed, 15)

    def test_html_report_renders_score(self):
        report = run_all(DemoRuimAgent(), self.scenarios)
        html = render_html(report)
        self.assertIn("ProvaReal", html)
        self.assertIn(str(report.score), html)


if __name__ == "__main__":
    unittest.main()

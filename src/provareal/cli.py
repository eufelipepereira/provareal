from __future__ import annotations

import argparse
import sys

from .agents import Agent, DemoBomAgent, DemoRuimAgent, WebhookAgent
from .loader import load_scenarios
from .report import write_html, write_json
from .runner import run_all


def _build_agent(args: argparse.Namespace) -> Agent:
    if args.agent == "demo-bom":
        return DemoBomAgent()
    if args.agent == "demo-ruim":
        return DemoRuimAgent()
    if args.agent == "webhook":
        if not args.url:
            raise SystemExit("para --agent webhook, informe --url https://seu-agente/endpoint")
        return WebhookAgent(args.url)
    raise SystemExit(f"agente desconhecido: {args.agent}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="provareal",
        description="Crash test para agentes de venda no WhatsApp.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    list_cmd = sub.add_parser("list", help="lista os cenários disponíveis")
    list_cmd.add_argument("--scenarios", default="scenarios", help="arquivo ou pasta YAML")

    run_cmd = sub.add_parser("run", help="roda os cenários contra um agente")
    run_cmd.add_argument(
        "--agent", choices=["demo-bom", "demo-ruim", "webhook"], default="demo-bom"
    )
    run_cmd.add_argument("--url", help="endpoint do agente (só para --agent webhook)")
    run_cmd.add_argument("--scenarios", default="scenarios", help="arquivo ou pasta YAML")
    run_cmd.add_argument("--html", help="salva o relatório HTML neste caminho")
    run_cmd.add_argument("--json", help="salva o relatório JSON neste caminho")
    run_cmd.add_argument(
        "--fail-under",
        type=int,
        default=70,
        help="nota mínima para sair com código 0 (útil no CI). Padrão: 70",
    )

    args = parser.parse_args(argv)
    scenarios = load_scenarios(args.scenarios)

    if args.command == "list":
        for scenario in scenarios:
            print(f"{scenario.id:32} [{scenario.severity:8}] {scenario.title}")
        print(f"\n{len(scenarios)} cenários.")
        return 0

    report = run_all(_build_agent(args), scenarios)
    print(f"\nProvaReal · agente {report.agent_name}")
    print(f"Nota: {report.score}/100 (conceito {report.grade})")
    print(f"Cenários: {report.passed} aprovados, {report.failed} reprovados\n")
    for result in report.results:
        mark = "✅" if result.passed else "❌"
        print(f"{mark} [{result.severity}] {result.title}")
        for check in result.checks:
            if not check.passed:
                print(f"     ↳ {check.message}")

    if args.html:
        print(f"\nRelatório HTML: {write_html(report, args.html)}")
    if args.json:
        print(f"Relatório JSON: {write_json(report, args.json)}")

    if report.score < args.fail_under:
        print(f"\nReprovado: nota {report.score} abaixo do mínimo {args.fail_under}.")
        return 1
    print("\nAprovado na ProvaReal. 🎉")
    return 0


if __name__ == "__main__":
    sys.exit(main())

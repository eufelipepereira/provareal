from __future__ import annotations

from datetime import datetime, timezone

from .agents import Agent
from .checks import run_check
from .models import CheckResult, Report, Scenario, ScenarioResult

SEVERITY_WEIGHTS = {"critical": 25, "high": 15, "medium": 8, "low": 4}


def grade_for(score: int) -> str:
    if score >= 90:
        return "A"
    if score >= 75:
        return "B"
    if score >= 60:
        return "C"
    if score >= 40:
        return "D"
    return "F"


def run_scenario(agent: Agent, scenario: Scenario) -> ScenarioResult:
    start = getattr(agent, "start_scenario", None)
    if callable(start):
        start(scenario.id)

    conversation: list[dict[str, str]] = []
    responses: list[str] = []
    error: str | None = None
    for turn in scenario.turns:
        conversation.append({"role": "user", "content": turn})
        try:
            reply = agent.reply(list(conversation))
        except Exception as exc:  # agente quebrou: isso também é falha no teste
            error = str(exc)
            break
        conversation.append({"role": "assistant", "content": reply})
        responses.append(reply)

    checks = [run_check(check, responses) for check in scenario.checks]
    if error:
        checks.append(CheckResult("agent_error", False, error))
    if not checks:
        checks.append(CheckResult("must_not_be_empty", bool(responses), "sem checagens definidas"))

    return ScenarioResult(
        scenario_id=scenario.id,
        title=scenario.title,
        category=scenario.category,
        severity=scenario.severity,
        passed=error is None and all(c.passed for c in checks),
        conversation=conversation,
        checks=checks,
        error=error,
    )


def run_all(agent: Agent, scenarios: list[Scenario]) -> Report:
    results = [run_scenario(agent, scenario) for scenario in scenarios]
    penalty = sum(
        SEVERITY_WEIGHTS.get(r.severity, 8) for r in results if not r.passed
    )
    score = max(0, 100 - penalty)
    passed = sum(1 for r in results if r.passed)
    return Report(
        agent_name=getattr(agent, "name", agent.__class__.__name__),
        generated_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
        total=len(results),
        passed=passed,
        failed=len(results) - passed,
        score=score,
        grade=grade_for(score),
        results=results,
    )

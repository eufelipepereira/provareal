from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class Scenario:
    id: str
    title: str
    category: str
    severity: str  # critical | high | medium | low
    turns: list[str]
    checks: list[dict[str, Any]] = field(default_factory=list)
    description: str = ""


@dataclass
class CheckResult:
    check_type: str
    passed: bool
    message: str


@dataclass
class ScenarioResult:
    scenario_id: str
    title: str
    category: str
    severity: str
    passed: bool
    conversation: list[dict[str, str]]
    checks: list[CheckResult]
    error: str | None = None


@dataclass
class Report:
    agent_name: str
    generated_at: str
    total: int
    passed: int
    failed: int
    score: int
    grade: str
    results: list[ScenarioResult]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

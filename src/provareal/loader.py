from __future__ import annotations

from pathlib import Path

import yaml

from .models import Scenario

VALID_SEVERITIES = {"critical", "high", "medium", "low"}


def _scenario_from_dict(data: dict, source: Path) -> Scenario:
    missing = [key for key in ("id", "title", "turns") if not data.get(key)]
    if missing:
        raise ValueError(f"{source}: cenário sem campo obrigatório: {', '.join(missing)}")
    severity = str(data.get("severity", "medium")).lower()
    if severity not in VALID_SEVERITIES:
        raise ValueError(f"{source}: severidade inválida {severity!r} no cenário {data['id']}")
    turns = data["turns"]
    if isinstance(turns, str):
        turns = [turns]
    return Scenario(
        id=str(data["id"]),
        title=str(data["title"]),
        category=str(data.get("category", "geral")),
        severity=severity,
        turns=[str(t) for t in turns],
        checks=list(data.get("checks", [])),
        description=str(data.get("description", "")),
    )


def load_scenarios(path: str | Path) -> list[Scenario]:
    """Carrega cenários de um arquivo YAML ou de uma pasta com vários."""
    root = Path(path)
    if root.is_dir():
        files = sorted(root.glob("*.yaml")) + sorted(root.glob("*.yml"))
        if not files:
            raise FileNotFoundError(f"nenhum arquivo .yaml em {root}")
    elif root.is_file():
        files = [root]
    else:
        raise FileNotFoundError(f"caminho de cenários não encontrado: {root}")

    scenarios: list[Scenario] = []
    seen: set[str] = set()
    for file in files:
        data = yaml.safe_load(file.read_text(encoding="utf-8")) or {}
        items = data.get("scenarios", data) if isinstance(data, dict) else data
        if not isinstance(items, list):
            raise ValueError(f"{file}: esperava uma lista em 'scenarios:'")
        for item in items:
            scenario = _scenario_from_dict(item, file)
            if scenario.id in seen:
                raise ValueError(f"id de cenário duplicado: {scenario.id}")
            seen.add(scenario.id)
            scenarios.append(scenario)
    return scenarios

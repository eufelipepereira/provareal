from __future__ import annotations

import html
import json
from pathlib import Path

from .models import Report

SEVERITY_LABELS = {
    "critical": "crítica",
    "high": "alta",
    "medium": "média",
    "low": "baixa",
}


def write_json(report: Report, path: str | Path) -> Path:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        json.dumps(report.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return target


def render_html(report: Report) -> str:
    cards: list[str] = []
    for result in report.results:
        status = "passou" if result.passed else "falhou"
        checks = "".join(
            f'<li class="{"ok" if c.passed else "bad"}">'
            f"{'✓' if c.passed else '✗'} {html.escape(c.message)}</li>"
            for c in result.checks
        )
        conversation = "".join(
            f'<p class="msg {m["role"]}"><strong>'
            f'{"Cliente" if m["role"] == "user" else "Agente"}:</strong> '
            f'{html.escape(m["content"])}</p>'
            for m in result.conversation
        )
        cards.append(
            f"""
            <section class="card {status}">
              <h3>{'✅' if result.passed else '❌'} {html.escape(result.title)}</h3>
              <p class="meta">{html.escape(result.category)} · severidade
                 {SEVERITY_LABELS.get(result.severity, result.severity)} ·
                 <code>{html.escape(result.scenario_id)}</code></p>
              <ul class="checks">{checks}</ul>
              <details><summary>Ver conversa</summary>{conversation}</details>
            </section>
            """
        )

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ProvaReal — relatório de {html.escape(report.agent_name)}</title>
<style>
  body {{ font-family: system-ui, sans-serif; background: #0f172a; color: #e2e8f0;
         margin: 0; padding: 24px; }}
  main {{ max-width: 860px; margin: 0 auto; }}
  .score {{ background: #14532d; border-radius: 16px; padding: 24px; text-align: center; }}
  .score .number {{ font-size: 64px; font-weight: 800; color: #a3e635; }}
  .card {{ background: #1e293b; border-radius: 12px; padding: 16px 20px; margin-top: 16px; }}
  .card.falhou {{ border-left: 6px solid #ef4444; }}
  .card.passou {{ border-left: 6px solid #22c55e; }}
  .meta {{ color: #94a3b8; font-size: 14px; }}
  .checks {{ list-style: none; padding: 0; }}
  .checks .ok {{ color: #86efac; }} .checks .bad {{ color: #fca5a5; }}
  .msg.user {{ color: #fde68a; }} .msg.assistant {{ color: #bae6fd; }}
  code {{ color: #a3e635; }}
</style>
</head>
<body>
<main>
  <div class="score">
    <div class="number">{report.score}</div>
    <p>nota do agente <strong>{html.escape(report.agent_name)}</strong>
       (conceito {report.grade}) · {report.passed}/{report.total} cenários aprovados</p>
    <p class="meta">Gerado pelo ProvaReal em {html.escape(report.generated_at)}</p>
  </div>
  {''.join(cards)}
</main>
</body>
</html>
"""


def write_html(report: Report, path: str | Path) -> Path:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(render_html(report), encoding="utf-8")
    return target

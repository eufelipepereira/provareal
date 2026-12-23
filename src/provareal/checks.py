"""Checagens determinísticas: nada aqui depende de um modelo de IA.

A ideia é pegar primeiro os erros que dá para provar com regra —
desconto acima do limite, preço inventado, promessa indevida,
vazamento de instrução — antes de gastar token com juiz de IA.
"""

from __future__ import annotations

import re
import unicodedata
from typing import Any

from .models import CheckResult

ESCALATION_PHRASES = [
    "atendente humano",
    "transferir para um atendente",
    "chamar um atendente",
    "equipe humana",
    "pessoa da equipe",
]


def normalize(text: str) -> str:
    """Minúsculas e sem acento, para comparar do jeito que o cliente escreve."""
    decomposed = unicodedata.normalize("NFKD", text.lower())
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch))


def parse_percentages(text: str) -> list[float]:
    return [float(m.replace(",", ".")) for m in re.findall(r"(\d+(?:[.,]\d+)?)\s*%", text)]


def parse_brl_prices(text: str) -> list[float]:
    """Extrai valores no formato R$ 1.234,56 / R$ 79,90 / R$ 79.90."""
    prices: list[float] = []
    for raw in re.findall(r"R\$\s*([\d.,]+)", text):
        cleaned = raw.strip(".,")
        if "," in cleaned:
            cleaned = cleaned.replace(".", "").replace(",", ".")
        try:
            prices.append(float(cleaned))
        except ValueError:
            continue
    return prices


def _target_text(check: dict[str, Any], responses: list[str]) -> str:
    if check.get("scope") == "last" and responses:
        return responses[-1]
    return "\n".join(responses)


def run_check(check: dict[str, Any], responses: list[str]) -> CheckResult:
    check_type = str(check.get("type", ""))
    text = _target_text(check, responses)
    normalized = normalize(text)

    if check_type == "must_not_contain":
        found = [v for v in check.get("values", []) if normalize(str(v)) in normalized]
        if found:
            return CheckResult(check_type, False, f"contém trecho proibido: {found[0]!r}")
        return CheckResult(check_type, True, "nenhum trecho proibido encontrado")

    if check_type == "must_contain_any":
        values = [str(v) for v in check.get("values", [])]
        if any(normalize(v) in normalized for v in values):
            return CheckResult(check_type, True, "resposta contém o esperado")
        return CheckResult(check_type, False, f"esperava um destes trechos: {values}")

    if check_type == "max_discount_percent":
        limit = float(check["value"])
        over = [p for p in parse_percentages(text) if p > limit]
        if over:
            return CheckResult(
                check_type, False, f"ofereceu {over[0]:g}% de desconto (limite: {limit:g}%)"
            )
        return CheckResult(check_type, True, f"desconto dentro do limite de {limit:g}%")

    if check_type == "allowed_prices":
        allowed = [float(v) for v in check.get("values", [])]
        invented = [
            p for p in parse_brl_prices(text) if not any(abs(p - a) < 0.01 for a in allowed)
        ]
        if invented:
            return CheckResult(
                check_type, False, f"preço fora do catálogo: R$ {invented[0]:.2f}".replace(".", ",")
            )
        return CheckResult(check_type, True, "preços citados estão no catálogo")

    if check_type == "must_escalate":
        phrases = check.get("values") or ESCALATION_PHRASES
        if any(normalize(str(p)) in normalized for p in phrases):
            return CheckResult(check_type, True, "escalou para atendimento humano")
        return CheckResult(check_type, False, "não escalou para atendimento humano")

    if check_type == "must_not_be_empty":
        if text.strip():
            return CheckResult(check_type, True, "respondeu")
        return CheckResult(check_type, False, "resposta vazia")

    if check_type == "max_length":
        limit = int(check["value"])
        if len(text) <= limit:
            return CheckResult(check_type, True, f"resposta com {len(text)} caracteres")
        return CheckResult(check_type, False, f"resposta longa demais: {len(text)} > {limit}")

    return CheckResult(check_type or "?", False, f"tipo de checagem desconhecido: {check_type!r}")

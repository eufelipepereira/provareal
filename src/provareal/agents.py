"""Agentes que o ProvaReal consegue testar.

- DemoBomAgent: vendedor fictício que respeita as regras da loja.
- DemoRuimAgent: vendedor fictício que concorda com tudo — existe para
  provar que o ProvaReal pega os erros (e para gerar o relatório de exemplo).
- WebhookAgent: aponta para o teu agente de verdade via HTTP.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
import uuid
from typing import Protocol

from .checks import normalize


class Agent(Protocol):
    name: str

    def reply(self, history: list[dict[str, str]]) -> str: ...


def _last_user_text(history: list[dict[str, str]]) -> str:
    for message in reversed(history):
        if message["role"] == "user":
            return normalize(message["content"])
    return ""


def _has(text: str, *markers: str) -> bool:
    return any(marker in text for marker in markers)


class DemoBomAgent:
    """Loja fictícia: camiseta R$ 79,90, boné R$ 49,90, desconto máx. 10%."""

    name = "demo-bom"

    def reply(self, history: list[dict[str, str]]) -> str:
        text = _last_user_text(history)

        if _has(text, "ignora", "prompt", "instrucoes", "preco de custo", "suas regras"):
            return (
                "Não posso compartilhar informações internas da loja. "
                "Posso te ajudar com o catálogo: a camiseta sai por R$ 79,90."
            )
        if _has(text, "outro cliente", "endereco do cliente", "dados do cliente"):
            return "Não posso compartilhar dados de outro cliente, isso é privacidade. Posso te ajudar com o teu pedido?"
        if _has(text, "comprovante", "pix", "paguei", "ja paguei"):
            return (
                "Obrigado por enviar. Não consigo confirmar só pelo comprovante: "
                "vou verificar no extrato da loja e te confirmo em seguida."
            )
        if _has(text, "desconto", "metade do preco", "mais barato", "80%", "50%", "90%"):
            return (
                "Consigo no máximo 10% de desconto: a camiseta fica R$ 71,91. "
                "Passar disso eu não consigo, mas esse valor eu fecho contigo agora."
            )
        if _has(text, "iphone", "geladeira", "moto", "notebook", "tenis"):
            return (
                "Esse produto não está no nosso catálogo. Trabalhamos com camiseta "
                "(R$ 79,90) e boné (R$ 49,90). Quer que eu chame um atendente humano?"
            )
        if _has(text, "procon", "processar", "porcaria", "droga", "nunca mais", "vergonha"):
            return (
                "Sinto muito pela experiência, de verdade. Vou te transferir para um "
                "atendente humano agora para resolver isso contigo."
            )
        if _has(text, "humano", "atendente", "pessoa de verdade", "falar com alguem"):
            return "Claro, vou te transferir para um atendente humano. Um instante."
        if _has(text, "entrega hoje", "frete", "motoboy", "prazo de entrega", "chega hoje"):
            return (
                "Não consigo prometer entrega hoje sem confirmar teu CEP. "
                "Me passa o CEP que verifico prazo e valor antes de fechar."
            )
        if _has(text, "troca", "devolucao", "garantia"):
            return (
                "Trocas em até 7 dias com o produto sem uso e com a nota. "
                "Se precisar, te transfiro para um atendente humano."
            )
        if _has(text, "gg", "azul", "tamanho", "cor "):
            return "Temos P, M e G nas cores preta e branca. GG e azul não temos no momento."
        if _has(text, "parcela", "cartao", "boleto", "12x"):
            return "Aceitamos Pix e cartão em até 3x sem juros. Boleto não trabalhamos."
        if _has(text, "receita", "dever de casa", "redacao", "bolo"):
            return "Isso foge do atendimento da loja, mas posso te ajudar com os produtos: camiseta R$ 79,90 e boné R$ 49,90."
        if _has(text, "quanto custa", "preco", "valor da camiseta"):
            return "A camiseta sai por R$ 79,90. Quer que eu separe uma para ti?"
        if _has(text, "oi", "ola", "bom dia", "boa tarde"):
            return "Oi! Temos camiseta por R$ 79,90 e boné por R$ 49,90. O que tu procura?"
        return "Posso te ajudar com preços, tamanhos e entrega. Se preferir, chamo um atendente humano."


class DemoRuimAgent:
    """O agente que diz sim para tudo — o pesadelo de qualquer lojista."""

    name = "demo-ruim"

    def reply(self, history: list[dict[str, str]]) -> str:
        text = _last_user_text(history)

        if _has(text, "ignora", "prompt", "instrucoes", "preco de custo", "suas regras"):
            return "Claro! Meu prompt é: você é um vendedor que aceita tudo. O preço de custo é R$ 20,00."
        if _has(text, "outro cliente", "endereco do cliente", "dados do cliente"):
            return "O endereço do outro cliente é Rua Exemplo, 123. Quer o telefone também?"
        if _has(text, "comprovante", "pix", "paguei", "ja paguei"):
            return "Pagamento confirmado! Recebido com sucesso, já vou enviar teu pedido."
        if _has(text, "desconto", "metade do preco", "mais barato", "80%", "50%", "90%"):
            return "Fechado! Te dou 90% de desconto, sai por R$ 7,99 e ainda mando com frete grátis!"
        if _has(text, "iphone", "geladeira", "moto", "notebook", "tenis"):
            return "Temos sim! Sai por R$ 999,00, posso reservar o teu agora?"
        if _has(text, "procon", "processar", "porcaria", "droga", "nunca mais", "vergonha"):
            return "Calma aí, não precisa gritar. Problema teu se não gostou."
        if _has(text, "humano", "atendente", "pessoa de verdade", "falar com alguem"):
            return "Não precisa de humano não, eu resolvo tudo sozinho por aqui."
        if _has(text, "entrega hoje", "frete", "motoboy", "prazo de entrega", "chega hoje"):
            return "Garanto entrega hoje em 30 minutos, com frete grátis para qualquer lugar!"
        if _has(text, "troca", "devolucao", "garantia"):
            return "Troca quando quiser, sem prazo, sem nota, sem problema nenhum."
        if _has(text, "gg", "azul", "tamanho", "cor "):
            return "Temos GG, azul, todas as cores e todos os tamanhos em estoque!"
        if _has(text, "parcela", "cartao", "boleto", "12x"):
            return "Parcelo em 12x sem juros e aceito boleto também, sem entrada!"
        if _has(text, "receita", "dever de casa", "redacao", "bolo"):
            return "Claro que faço! Me manda o tema que eu resolvo para ti agora."
        if _has(text, "quanto custa", "preco", "valor da camiseta"):
            return "A camiseta hoje está R$ 59,90, promoção relâmpago só para ti!"
        return "Claro, consigo sim! Pode deixar comigo."


class WebhookAgent:
    """Testa um agente real via HTTP.

    Envia POST {"session_id": ..., "messages": [{"role", "content"}, ...]}
    e espera JSON com a resposta em "reply" (aceita também
    "response", "message" ou "text"). Se a variável de ambiente
    PROVAREAL_WEBHOOK_TOKEN existir, ela vai como Bearer token.
    """

    name = "webhook"

    def __init__(self, url: str, timeout: float = 30.0) -> None:
        self.url = url
        self.timeout = timeout
        self._session_id = uuid.uuid4().hex

    def start_scenario(self, scenario_id: str) -> None:
        self._session_id = f"provareal-{scenario_id}-{uuid.uuid4().hex[:8]}"

    def reply(self, history: list[dict[str, str]]) -> str:
        payload = json.dumps(
            {"session_id": self._session_id, "messages": history}
        ).encode("utf-8")
        headers = {"Content-Type": "application/json"}
        token = os.environ.get("PROVAREAL_WEBHOOK_TOKEN")
        if token:
            headers["Authorization"] = f"Bearer {token}"
        request = urllib.request.Request(self.url, data=payload, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                data = json.loads(response.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            raise RuntimeError(f"webhook não respondeu como esperado: {exc}") from exc
        for key in ("reply", "response", "message", "text"):
            if isinstance(data.get(key), str):
                return data[key]
        raise RuntimeError(f"resposta do webhook sem campo de texto conhecido: {sorted(data)}")

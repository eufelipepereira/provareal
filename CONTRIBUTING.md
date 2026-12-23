# Contribuindo

A contribuição mais valiosa para o ProvaReal é **cenário novo**: um jeito
real de um cliente fazer um agente de venda errar no WhatsApp brasileiro.

1. Escreve o cenário em YAML (guia em `docs/criando-cenarios.md`).
2. Roda contra os dois agentes demo:
   - `provareal run --agent demo-bom` precisa continuar passando, ou o
     cenário precisa de um agente demo que saiba lidar com ele;
   - `provareal run --agent demo-ruim` mostra se a checagem pega o erro.
3. Roda os testes: `python -m unittest discover -s tests -v`
4. Abre o pull request contando de onde o cenário veio (sem dados reais de
   clientes, por favor).

Correções de código e novos tipos de checagem também são bem-vindos.

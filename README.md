# Publicador de Marketing

Fundação local V0.1.0: pré-validação de intenção e chave preliminar, sem envio real, sem IA. Python 3.10+ com Tkinter. `python -m app` abre janela, `python -m app --autoteste` executa exemplo; `python -m unittest discover -s tests -v` testa. Modo aula sem gravação; histórico local opcional. Fila, validação de mídia, contratos CMP e instalador pendentes. [Especificação](documentos/ESPECIFICACAO.md). Autor: Douglas Corrêa Cavasso.

## V0.2 — rede especializada
Chamadas reais da bancada e CLI `python -m app --entrada arquivo.json --chamada-id ID` registram experiências e falhas. Modo aula/autoteste isolados. `--resumo-rede`, `--avaliar EVENTO 1` (ou -1), `--exportar-experiencias pacote.json`. Feedback humano modifica peso; não prova eficácia, aprovação de campanha ou entrega remota. ID externo deduplica registro, não execução. Exportação proposta SkillExperiencePack sem conteúdo bruto; importação Nerael e seleção contextual pendentes.

## Rodada V5 — prova de integração
Outbox SQLite com importação idempotente, aprovação vinculada ao hash, fuso, reserva concorrente e entrega incerta sem retry automático. 100 replays e 10 reservas concorrentes no teste. Ainda sem CMP/Postiz ou publicação externa; perfis e revalidação das mídias na hora do envio são requisitos futuros. `python -m app.fila_v3 --help`.
Arquitetura: [V4 combinada](documentos/ARQUITETURA-COMBINADA-V4-20261217.md). Testes em CI vinculados ao commit; não homologação. Sem alteração da entrada legada, sem release ou instalador novo.

## Pré-flight de mídias — rodada 17/12/2026
`python -m app.preflight_midia PASTA MANIFESTO.json` ou `python -m app.bancada_preflight`. Verifica integridade local, não codecs ou publicação. [Manual e arquitetura](https://github.com/douglascorreacavasso/Publicador-de-Marketing/blob/main/documentos/ARQUITETURA-AMPLIADA-E-DESENVOLVIMENTO-20261217.md). [CI](https://github.com/douglascorreacavasso/Publicador-de-Marketing/actions/runs/50089068583) concluída com sucesso.

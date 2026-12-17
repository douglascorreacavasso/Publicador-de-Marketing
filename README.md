# Publicador de Marketing

Fundação local V0.1.0: pré-validação de intenção e chave preliminar, sem envio real, sem IA. Python 3.10+ com Tkinter. `python -m app` abre janela, `python -m app --autoteste` executa exemplo; `python -m unittest discover -s tests -v` testa. Modo aula sem gravação; histórico local opcional. Fila, validação de mídia, contratos CMP e instalador pendentes. [Especificação](documentos/ESPECIFICACAO.md). Autor: Douglas Corrêa Cavasso.

## V0.2 — rede especializada
Chamadas reais da bancada e CLI `python -m app --entrada arquivo.json --chamada-id ID` registram experiências e falhas. Modo aula/autoteste isolados. `--resumo-rede`, `--avaliar EVENTO 1` (ou -1), `--exportar-experiencias pacote.json`. Feedback humano modifica peso; não prova eficácia, aprovação de campanha ou entrega remota. ID externo deduplica registro, não execução. Exportação proposta SkillExperiencePack sem conteúdo bruto; importação Nerael e seleção contextual pendentes.

## Arquitetura ampliada — 17/12/2026
[Documentação consolidada](documentos/ARQUITETURA-AMPLIADA-E-DESENVOLVIMENTO-20261217.md) e [branch experimental](https://github.com/douglascorreacavasso/Publicador-de-Marketing/tree/revisao/reconstrucao-v2-20261217). Pré-flight de mídias e bancada desktop experimental na branch; CI aprovada, sem homologação visual ou conexão real com CMP.

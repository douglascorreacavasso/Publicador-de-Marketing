# Publicador de Marketing — especificação das telas V1.3

**Estado:** Fundação V0.1: pré-validação de intenção e hash preliminar; não envia, não verifica mídia ou confirmação.

Repositório: https://github.com/douglascorreacavasso/Publicador-de-Marketing. Paleta: #34D399. [Padrão visual e ícones](https://github.com/douglascorreacavasso/DOCUMENTA-O-BASE/blob/23c0d7af034d31a1449f980b07d9dcd030b40118/planejamento/Marketron/PADRAO-VISUAL-E-ICONES-V1.3.md) · [Rede interna e Nerael](https://github.com/douglascorreacavasso/DOCUMENTA-O-BASE/blob/23c0d7af034d31a1449f980b07d9dcd030b40118/planejamento/Marketron/REDE-ESPECIALIZADA-NERAEL-V1.3.md).

## Mapa de telas e controles
| Tela | Posicionamento | Botões e ações | Critério de comportamento |
|---|---|---|---|
| Pacotes | Lista, revisão, hash; prévia direita | Importar; Validar; Abrir detalhe; Rejeitar | Não aceitar conteúdo adulterado |
| Perfis | Canais à esquerda; regras e fontes centro | Adicionar perfil; Atualizar; Versionar; Comparar | Data e origem da regra |
| Pré-flight | Prévia do material e lista de verificações | Validar; Solicitar ajuste; Aprovar revisão | Sem alterar material aprovado |
| Calendário | Mês/semana/dia; fila lateral | Agendar; Mover; Cancelar; Filtrar | Fuso e conflitos |
| Fila | Tabela com estado, destino, revisão e horário | Pausar; Retomar; Exportar ZIP; Enviar autorizado | Idempotência e autorização |
| Conexões | CMP e capacidade; conta referenciada | Testar; Escolher conta; Desconectar | Sem credenciais em log |
| Verificação | Recibo, ID remoto e evidência | Reconciliar; Conferir link; Confirmar manualmente | Confirmação manual distinta |
| Recuperação | Falhas e tentativas; direita causa | Revisar; Retentar seguro; Cancelar | Resultado incerto exige reconciliação |
| Histórico/exportação | Eventos e comprovantes | Exportar manifesto; CSV; JSON | Sem declaração falsa de publicação |
| Modo Aula | Simulador de canais e falhas | Simular; Pausar; Reconciliar; Repetir | Sem rede externa |

## Navegação e aceite
Menu lateral por bancada, barra superior com nome/ícone e ação contextual, área central flexível, painel de propriedades quando necessário, rodapé com estado real. Abrir cada bancada com estado vazio, exemplo e operação real; validar pré-requisitos, ações, cancelamento, erro, retorno, persistência, foco e DPI. Cada botão terá teste e captura real quando implementado. Não exibir rede neural, nós ou arestas na interface. Aprendizado técnico em background, com histórico funcional e diagnóstico sem visualizar a topologia. Nenhuma captura ou botão planejado é evidência de implementação.

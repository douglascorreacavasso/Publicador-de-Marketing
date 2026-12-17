# Publicador de Marketing — especificação V1

**Estado:** desenho para desenvolvimento, 16/12/2026. Nome funcional provisório. Especialista independente de preparação, controle e verificação de distribuição. Reutiliza o CMP como transporte; não replica seu gerenciador de contas/APIs. A responsabilidade de cadastro de estoque e produto permanece no VA.

## 1. Missão
Receber materiais aprovados, validar requisitos de canal, planejar calendário e controlar entrega, confirmação e falhas. Se CMP não estiver disponível, entregar pacote local e instruções assistidas. A existência de um arquivo exportado ou resposta de fila não comprova publicação.

## 2. Bancadas
| Tela | Recursos |
|---|---|
| Central de pacotes | Importar CreativePack, verificar versão, licença, hashes, aprovação e revisão |
| Perfis de plataformas | Canal, formato, dimensão, duração, tamanho, campos e regras de conteúdo; data e fonte de cada regra |
| Prévia e pré-flight | Enquadramento, texto/CTA, link comercial, disponibilidade confirmada, compatibilidade, consentimento |
| Calendário | Mês/semana/dia, timezone, arraste, janelas, frequência, conflitos, replanejamento |
| Fila | Rascunho, revisão, aprovado, exportado, aguardando CMP, enviado, aguardando confirmação, publicado confirmado, falha, pausado, cancelado |
| Conectores | Diagnóstico CMP, capacidades, canal/conta autorizados, custos, cotas, modo manual; gerenciador de APIs mantém segredos |
| Verificação | ID e URL remotos, confirmação e evidência, links, mídia e divergências; revisão manual sem confirmação falsa |
| Recuperação | Retentativas com limite, reconciliação, retomada, cancelamento de pendências, auditoria |
| Exportação | ZIP/manifesto por canal, instruções, comprovante, CSV/JSON de fila |
| Modo aula | Rede fictícia e simulador local de envio, falha, duplicação, confirmação |

## 3. Fluxo e segurança
Receber pacote → checar integridade e aprovação da revisão → validar perfil/canal e autorização → reservar horário → entregar ao CMP ou exportar ZIP → registrar resposta → reconciliar status → confirmar publicação só com evidência autorizada. CMP publica e lê plataformas; Publicador gerencia a campanha e a fila. Sem CMP, publicação manual com confirmação explícita do operador e origem registrada; não simular ID remoto. OTA pode auxiliar operação de tela autorizada se disponível e compatível com termos; sem contornar CAPTCHA, autenticação, limites ou bloqueios. Não envia spam, não coleta contatos nem dispara e-mails sem consentimento.

Idempotência por campanha, revisão, destino/conta e intenção de postagem. Mesma intenção reexecutada não duplica; nova divulgação intencional exige ID novo. Mudança do material invalida autorização anterior. Cancelar tarefas não enviadas quando aprovação retirada; conteúdo já publicado não se apaga automaticamente. Se a resposta do CMP for incerta, consultar estado antes de tentar de novo; sem confirmação, manter estado incerto e revisão humana. Sem gastos nem impulsionamento automático. Chave de credencial é referência, nunca token.

## 4. Contratos e persistência
PublicationJob: job_id, campaign_id, revision_id, product_id, profile_version, destination, account_ref, approved_at, approved_hash, schedule_at com fuso, asset_manifest, idempotency_key, policy. DeliveryReceipt: job_id, transport_status, remote_id opcional, remote_url, confirmation_evidence, checked_at, error_code e retryable. Banco: pacotes, perfis, jobs, tentativas, eventos, recibos. Auditar transições e arquivos. Exportar ZIP com caminhos relativos seguros, manifesto JSON, textos e mídias; validar caminhos contra travessia, integridade e limites de tamanho.

## 5. Desenvolvimento
P1: importar e validar pacote, biblioteca de perfis e fila transacional. P2: calendário e editor de distribuição, exportação ZIP e confirmação assistida. P3: adaptador CMP versionado com mock e teste de contrato; diagnóstico, reconciliação, retentativa e idempotência. P4: retorno de métricas disponíveis ao Analista, modo aula, testes Windows e instalação. Sem implementar integrações específicas sem autorização/capacidade comprovada.

## 6. Aceite
- Importar três tipos de mídia e detectar hash divergente, revisão não aprovada, caminho inseguro, canal incompatível e licença ausente.
- Executar a mesma intenção 10 vezes em mock, obter uma entrega; perder resposta e reconciliar sem duplicar.
- Falha, pausa e cancelamento não alteram outras campanhas; preservar tarefas já concluídas.
- Testar fuso, conflito de horário, limite de frequência, CMP indisponível, cota excedida e revogação de autorização. Exportação assistida continua operacional.
- Validar recibo positivo e negativo; sem ID/recibo comprovado, não marcar publicação confirmada. Homologação real de cada canal com conta autorizada e confirmação do operador, sem exigir envio público durante instalação.
 
## Requisitos transversais
Aplicação desktop Windows utilizável isoladamente, com banco SQLite próprio, interface e identidade próprias, documentação e modo aula com dados fictícios, instalador único, atualização e rollback conforme protocolo universal/PTSA. Reutilizar bibliotecas e ferramentas existentes mediante contrato versionado, sem copiar integralmente outros programas nem exigir suas instalações para o núcleo local. Cada especialista tem histórico, diagnóstico, exportação e importação manual; integração com Marketron por arquivo ou API local autenticada, opcional. Modo sem IA e custo zero por padrão; conectores com IA/custo só mediante autorização e verificação de capacidades. Respeitar licenças, termos de acesso, consentimento, privacidade e limites de plataformas. Não copiar marcas, artes ou textos de terceiros; não inventar especificações, resultados ou provas. Sem chamadas externas no modo aula.

Contratos comuns em ARQUITETURA-ESPECIALISTAS.md. Evidências reais, testes unitários, integrados, regressão e homologação Windows são exigidos antes de anunciar conclusão. Não há código nem instalador aprovado por esta especificação.

## 7. Estrutura técnica V1.1 — implementação prevista
| Módulo | Entrada → saída |
|---|---|
| package_ingest | CreativePack → pacote validado ou erro tipado |
| profile_registry | Requisitos oficiais e versões → perfil de canal |
| preflight | Pacote + perfil + política → diagnóstico de compatibilidade |
| calendar | Restrições, fuso, disponibilidade → horário proposto |
| queue | Job aprovado → reserva transacional e estado persistente |
| manual_transport | Job → ZIP, instruções e confirmação assistida |
| cmp_adapter | Job autorizado → recibo de transporte, quando disponível |
| reconcile | Recibo/consulta autorizada → status confirmado ou incerto |
| retry_policy | Erro e evidência → retentativa, pausa ou revisão humana |
| audit_metrics | Eventos e recibos → trilha e retorno de métricas |

### Persistência
packages(id, revision_id, manifest_hash, approval_hash, source); profiles(id, channel, version, source_url, verified_at, rules_json); jobs(id, campaign_id, package_id, destination, account_ref, schedule_at, timezone, intent_key UNIQUE, state); attempts(id, job_id, attempt_no, request_hash, status, started_at, ended_at); receipts(id, job_id, remote_id, remote_url, evidence_json, checked_at); events(id, job_id, old_state, new_state, reason, timestamp); metric_exports(id, receipt_id, envelope_hash). Transação reserva job; mudança concorrente condicionada a estado/versão. Credenciais permanecem no CMP/gerenciador.
### API local proposta
POST /packages/import, POST /jobs/preview, POST /jobs, GET /jobs, GET /jobs/{id}, POST /jobs/{id}/export, POST /jobs/{id}/dispatch, POST /jobs/{id}/reconcile, POST /jobs/{id}/cancel, POST /jobs/{id}/manual-confirm, GET /profiles, GET /capabilities. Dispatch exige aprovação e autorização de transporte; no modo offline é bloqueado. Importação manual e exportação não são postagem.
### Máquina de estados
draft → review → approved → scheduled → dispatching → awaiting_confirmation → confirmed; caminhos alternativos exported/manual_pending, uncertain, paused, failed, cancelled. Transições permitidas e auditadas. Rejeitar confirmação sem evidência; confirmação manual identificada separadamente. Antes de retentar envio incerto, reconciliar; se o transporte não oferece garantia, exigir revisão humana.
### Interface e etapas
Calendário mensal/semanal com filtros de canal e campanha; arraste apenas tarefas não enviadas, recalcular fuso e conflitos. Fila apresenta revisão, hash, destino, estado e motivo. Pré-flight lado a lado com resultado por regra. P1 validação/estado; P2 calendário e exportação; P3 mock e contrato CMP; P4 recuperação, recibos, aula, homologação. Não duplicar a gestão de contas do CMP.
### Ensaios adicionais
Repetição de intent_key; timeout após envio; aprovação retirada; alteração concorrente; mídia adulterada; caminho ZIP inseguro; fuso e horário de verão; cota e credencial revogada; CMP ausente; aprovação do mesmo material em destino diferente; recibo sem prova. Mock não autoriza afirmar operação de rede real.

## Identidade visual e distribuição
Nome de repositório recomendado: `Publicador-de-Marketing`. Nome de aplicativo: **Publicador de Marketing**. Identidade gráfica: plano de envio com três destinos, representando distribuição controlada. Paleta principal #34D399, destaque #A7F3D0, fundo azul-noite. Ícone vetorial original em [identidade/publicador-marketing/icone.svg](identidade/publicador-marketing/icone.svg); formatos de distribuição e vínculo ao programa definidos em ESTRUTURA-REPOSITORIOS.md. A marca e os nomes finais ficam sujeitos à aprovação do autor.

## Revisão V1.2 — posicionamento de controles e integração opcional FOTON
Repositório real: https://github.com/douglascorreacavasso/Publicador-de-Marketing. Fundação V0.1 existente; layout abaixo é alvo de desenvolvimento, não captura real.

Topo Importar pacote, Validar, Planejar, Exportar, Pausar, Atualizar status; esquerda campanhas, canais e estado; centro calendário ou fila; direita prévia, perfil, aprovação, destino, evidências e ações Reconciliar, Cancelar, Retentar somente quando seguro. Rodapé log/progresso. FOTON não é necessário; solicitar revisão ao Criador se imagem incompatível, não alterar mídia aprovada. Grafo de intenções, tentativas e recibos, sem confundir envio com confirmação.

O editor FOTON não substitui a responsabilidade do especialista. Para aprendizado, aproveitar princípios de grafo ponderado do LAB_Arch-Neural-v15, com adaptador próprio e histórico privado; não importar memória de conversas ou executar código arbitrário. O aprendizado precisa de evidência, validação, versão e rollback. Ícone da aplicação permanece próprio. Nenhuma integração automaticamente operacional nesta revisão.


## Revisão V4 — combinação de motores (17/12/2026)
A especificação mais recente é complementada por [ARQUITETURA-COMBINADA-V4-20261217.md](ARQUITETURA-COMBINADA-V4-20261217.md), matriz operação→motor→contrato, integração própria/externa, bancadas e critérios de aceite. A correção de escopo de 17/12 prevalece; as funcionalidades históricas e testes anteriores permanecem. Este incremento é documental e não declara integrações implementadas.

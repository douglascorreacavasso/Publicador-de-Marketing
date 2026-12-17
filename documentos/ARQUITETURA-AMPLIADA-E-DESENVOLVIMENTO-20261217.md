# Publicador de Marketing — arquitetura ampliada, desenvolvimento e manual técnico
**Data:** 17/12/2026. **Autor e direção:** Douglas Corrêa Cavasso. **Ecossistema:** MARKETRON. **Estado:** fundação desktop existente e evolução experimental em branch; não é release homologada.
 
## 1. Objetivo e fronteiras
Preparar, organizar, personalizar, validar, revisar, aprovar e agendar conteúdos para canais autorizados. O Publicador não é um segundo CMP: o CMP executa o transporte e a reconciliação com plataformas; New-API fornece conexões e contratos compatíveis com suas capacidades comprovadas; RIP Studio automatiza fluxos. MARKETRON coordena missões, o VA é fonte de fatos comerciais, Pesquisador fornece referências, Criador produz materiais e Analista avalia resultados. Nenhuma IA ou serviço pago é obrigatório no núcleo local.
 
Repositório oficial: https://github.com/douglascorreacavasso/Publicador-de-Marketing
Branch de desenvolvimento: https://github.com/douglascorreacavasso/Publicador-de-Marketing/tree/revisao/reconstrucao-v2-20261217
Especificação anterior preservada: https://github.com/douglascorreacavasso/Publicador-de-Marketing/blob/main/documentos/ESPECIFICACAO.md
Arquitetura combinada e normas: https://github.com/douglascorreacavasso/DOCUMENTA-O-BASE/blob/main/planejamento/Marketron/ARQUITETURA-COMBINADA-V4-20261217.md ; https://github.com/douglascorreacavasso/DOCUMENTA-O-BASE/blob/main/PROTOCOLO.md ; https://github.com/douglascorreacavasso/DOCUMENTA-O-BASE/blob/main/PTSA_PROTOCOLO_V1.0.md .
 
## 2. Estado encontrado e estratégia de evolução
O repositório público já existia. Main contém Python/Tkinter, módulo de pré-validação, memória local, fila SQLite V0.4 com importação de CreativePack, aprovação por hash, cancelamento e exportação assistida. Não substituir esse núcleo ou sua identidade sem validação. A branch de reconstrução já contém fila_v3.py, outbox experimental para PublicationDraft/2, importação idempotente, aprovação, reserva concorrente e estado incerto. A prova anterior de integração foi registrada no DOCUMENTA-O-BASE. V3 HTML local com 15 bancadas é protótipo visual separado, não release desktop nem fork de Postiz; não foi transferido integralmente ao GitHub nesta rodada.
 
Nesta rodada foram adicionados à branch: app/preflight_midia.py, tests/test_preflight_midia.py e app/bancada_preflight.py. Main permanece com código anterior; este documento é acrescentado a main sem substituir especificação. Integração entre as duas versões da fila e a bancada principal é futura: não compartilhar banco/esquema entre elas.
 
## 3. Mimetismo e seleção tecnológica
Postiz é referência prioritária de organização editorial (compositor, calendário, aprovação, prévia por canal, biblioteca, filas e contas); Mixpost Lite complementa organização. Não transplantar stacks inteiras nem duplicar o CMP. Comparar telas originais e reconstruir layout com componentes próprios, preservar a identidade e funcionalidades aprovadas. Reutilizar código somente após revisão de licença, versões e dependências; um produto visualmente unificado pode integrar serviços independentes.
 
| Motor | Origem candidata | Decisão |
|---|---|---|
| 01 Composição | [Postiz](https://github.com/gitroomhq/postiz-app) | referência de interface; código AGPL sujeito a auditoria |
| 02 Conteúdos | [Mixpost](https://github.com/inovector/mixpost) | Lite MIT; avaliar edição e componentes |
| 03 Calendário | [FullCalendar](https://github.com/fullcalendar/fullcalendar) + Postiz | biblioteca não premium ou calendário nativo |
| 04 Agendamento | SQLite próprio + CMP | reserva e planejamento local, execução no CMP |
| 05 Lotes | CMP | apenas preparação de lotes no Publicador |
| 06 APIs | New-API | contrato autorizado, não assumir gateway universal |
| 07 Facebook | Meta Graph API | conector no CMP |
| 08 Instagram | Meta Instagram API | conector no CMP |
| 09 YouTube | Google API Client | conector no CMP |
| 10 X | [Tweepy](https://github.com/tweepy/tweepy) | API e acesso a confirmar |
| 11 Bluesky | [AT Protocol](https://github.com/bluesky-social/atproto) | API e acesso a confirmar |
| 12 Mastodon | [Mastodon.py](https://github.com/halcy/Mastodon.py) | API e acesso a confirmar |
| 13 Telegram | [python-telegram-bot](https://github.com/python-telegram-bot/python-telegram-bot) | canais autorizados |
| 14 Reddit | [PRAW](https://github.com/praw-dev/praw) | API e regras de comunidade |
| 15 E-mail | [Listmonk](https://github.com/knadh/listmonk) | serviço opcional, consentimento e descadastro |
| 16 Campanhas | [Mautic](https://github.com/mautic/mautic) | serviço opcional |
| 17 Mídias | [FFmpeg/FFprobe](https://ffmpeg.org/) | inspeção futura de codecs e dimensões, não altera aprovado |
| 18 Duplicações | SHA-256 + SQLite | motor próprio |
| 19 Monitoramento | CMP | recibos e evidências, sem falsa confirmação |
| 20 Automação | RIP Studio | contratos e eventos |
 
Candidatos adicionais: Tiptap/Editor.js (escolher editor), React Flow (fluxos), ImageMagick/libvips (adaptação solicitada), MJML/GrapesJS (e-mail), Temporal (persistência no transporte), NATS (eventos), OpenAPI (contratos), APISIX (gateway convencional se necessário), OpenTelemetry (auditoria), Playwright (interface web se adotada), WiX/Tauri/Electron (distribuição, alternativas à atual Tkinter). Fora do GitHub: GNU Mailman (GitLab), GIMP (GitLab GNOME), Kdenlive (KDE Invent), Inkscape (GitLab), FFmpeg (infraestrutura própria); Buffer, Hootsuite e Metricool são referências comerciais, não fontes de código reutilizável. Catálogo de tecnologias é seleção para avaliação, não lista de dependências instaladas. Postiz AGPL e Mixpost Lite MIT foram triados anteriormente; FFmpeg depende do build e codecs; completar SBOM, avisos e auditoria antes de distribuir. APIs externas podem exigir cotas, revisão, permissões e custos.
 
## 4. Identidade e bancadas
Ícone próprio existente no diretório identidade_visual (logo.png/app.ico no desktop). Conceito plano de envio e três destinos; preservar arquivos oficiais. Paleta desktop existente #34D399, fundo #0A1428. Variante proposta Órbita Editorial para a nova interface: #0A1420 fundo, #111F2E painel, #59E2D0 destaque, #E7B86C agendamento, #80AAFF conexões, #263A49 borda, #E8F3F7 texto, #9AAFBD secundário. A bancada experimental usa parte dessa variante; não é aprovação de mudança global de marca.
 
Estrutura visual: menu lateral com bancadas; topo ações e estado; centro calendário/fila/editor; painel direito prévia, regras, aprovação e diagnóstico; rodapé eventos e progresso. Exibir conta, campanha, revisão e estado de serviço sem revelar tokens. Atalhos, acessibilidade, contraste, responsividade e mensagens acionáveis. Todas as bancadas propostas:
 
| Nº | Bancada | Função/critério |
|---|---|---|
| 01 | Central de comando | totais reais e estados, filtro por campanha |
| 02 | Composição | editar variantes, sem modificar versão aprovada |
| 03 | Personalização | adaptar texto, formato e conta por canal |
| 04 | Campanhas | agrupar intenções e materiais |
| 05 | Calendário | dia/semana/mês, fuso e conflitos |
| 06 | Biblioteca | arquivos, direitos, hashes, seleção múltipla |
| 07 | Contas | referências e capacidades informadas pelo CMP |
| 08 | Pré-visualização | aparência estimada, não captura da rede |
| 09 | Aprovações | revisão/hash, aprovador e revogação |
| 10 | Lotes | seleção e validação individual |
| 11 | Agendamento | fila persistente e cancelamento antes do envio |
| 12 | E-mail | modelos, listas consentidas e integração opcional |
| 13 | Automação | fluxos RIP Studio autorizados |
| 14 | Monitoramento | estado, motivo, recibo e reconciliação |
| 15 | Relatórios | exportação, evidências e métricas com origem |
| 16 | Laboratório | teste local sem rede, custos ou postagem |
| 17 | Integrações | diagnóstico, versão de contrato, disponibilidade |
| 18 | Configurações | preferências, backup e credenciais por referência |
| 19 | Modo Aula | dados fictícios e isolamento da fila real |
| 20 | Diagnóstico | PTSA, CERBERUS e preflight |
 
Main implementa apenas parte dessas funções. A bancada experimental de preflight é separada, não comprova as vinte telas. Capturas reais e aprovação do autor serão requisitos da próxima homologação visual.
 
## 5. Fluxo e contratos
```mermaid
flowchart TD
 A[VA e Marketron] --> B[Pesquisador e Criador]
 B --> C[Importação e composição]
 C --> D[Pré-flight e revisão]
 D --> E{Aprovação da revisão}
 E -->|Não| C
 E -->|Sim| F[Calendário e fila SQLite]
 F --> G[Manifesto e reserva]
 G --> H[CMP]
 I[New-API / conectores autorizados] <--> H
 H --> J[Plataformas]
 J --> K[Recibo e reconciliação pelo CMP]
 K --> L[Publicador e Analista]
 G --> M[Exportação assistida se offline]
```
 
CreativePack/1 e PublicationJob/1 permanecem compatíveis com a fila legada. PublicationDraft/2 na branch é experimental; publicar um adaptador de versão antes de unificar. Campos alvo: IDs de campanha, intenção, produto e revisão; destino e conta autorizada; agendamento com offset/UTC; manifesto e hash aprovado; idempotency key, regras versionadas, referências de direitos. DeliveryReceipt proposto: job_id, estado, ID/URL remotos quando aplicável, evidência, horário, código de erro e possibilidade de recuperação. O estado local não é recibo remoto. Não retentar estado incerto sem reconciliar; aprovação não é prova de postagem e hash não autentica aprovador. Alteração do material exige nova aprovação. Não disparar comunicações sem consentimento ou autorização.
 
## 6. Entrega de código desta rodada: pré-flight de mídia
Módulo Python padrão, sem dependências externas. Lê manifesto MediaManifest/1 e pasta local confiável; limita a 100 arquivos, 512 MiB agregados e manifesto CLI de 1 MiB; verifica caminhos relativos e extensões permitidas, links simbólicos/junções detectáveis, nomes reservados Windows, tamanho, SHA-256 e referência declarada de direitos. Rejeita duplicação de caminho sem distinguir maiúsculas/minúsculas. Não altera arquivos. Não verifica licença, conteúdo real, codec, dimensões, duração, regras do canal, aprovação criptográfica nem autenticação. A pasta deve ser confiável, pois há risco de alteração concorrente dos arquivos entre verificação e entrega. Revalidar e vincular a revisão antes de integrar ao CMP. Não tratar o resultado como autorização.
 
Exemplo de estrutura JSON (hash ilustrativo, substituir pelo hash real):
```json
{"schema":"MediaManifest/1","assets":[{"path":"arte.png","kind":"image","bytes":123,"sha256":"0000000000000000000000000000000000000000000000000000000000000000","rights_ref":"autoria-propria-registrada"}]}
```
 
Tipos aceitos nesta prova: image (png/jpg/jpeg/webp), video (mp4/webm), audio (wav/mp3/ogg); são filtros de extensão, não lista de compatibilidade oficial. Para obter o hash no Windows, PowerShell: Get-FileHash .\arte.png -Algorithm SHA256. Usar tamanho real em bytes e SHA-256 em minúsculas.
 
## 7. Manual de execução
Python 3.10+ com Tkinter. Na raiz do checkout da branch:
- Aplicação legada: python -m app
- Autoteste legado: python -m app --autoteste
- Outbox experimental: python -m app.fila_v3 --help
- Pré-flight CLI: python -m app.preflight_midia PASTA MANIFESTO.json
- Bancada visual experimental: python -m app.bancada_preflight
- Testes: python -m unittest discover -s tests -v
- Compilação: python -m compileall -q app tests
 
Na bancada, escolher pasta e manifesto e clicar Validar integridade. Resultado e erros aparecem no painel. Processamento em thread para não bloquear a interface. Nenhuma publicação ou mudança de arquivo. Não há instalador novo, captura real da bancada ou conexão remota aprovada.
 
## 8. Segurança, persistência e testes
SQLite transacional, chaves únicas, estados auditáveis, backup com verificação de integridade, logs sem segredos. Autorização de plataforma e credenciais ficam no CMP/gerenciador. Não enviar sem aprovação; não contornar autenticação, termos ou cotas. Exportação assistida não confirma entrega. E-mail deve respeitar descadastro. Requer validação de mídia por FFprobe, regras oficiais versionadas e proteção de arquivos temporários/ZIP. Mode aula sem efeitos externos.
 
Commits desta rodada:
- d97ac51861259dcb994ced064b39cb2c64665bce — motor.
- 1c4fa252602e4313e08fe30a7d3e6cf702591047 — sete cenários unitários (link pode ser pulado se SO não permitir).
- fb720e04a2b7e93ffba9df76ee90cfb938268df3 — bancada Tkinter.
CI do segundo commit confirmada success em Windows e Ubuntu: https://github.com/douglascorreacavasso/Publicador-de-Marketing/actions/runs/50088897672 ; compilação, unittest e autoteste concluíram. CI da bancada: https://github.com/douglascorreacavasso/Publicador-de-Marketing/actions/runs/50089068583 (em andamento na consulta inicial; verificar conclusão). Não houve teste manual de GUI nesta rodada.
 
## 9. Plano de desenvolvimento e aceite
1. Inventário das versões e licenças; comparar interface Postiz/Mixpost e selecionar componentes compatíveis.
2. Integrar preflight e biblioteca na UI principal com testes de revisão e dados locais; captura de todas as telas.
3. Decodificar e validar mídia com FFprobe (timeouts e limites), criar registro de perfis por canal, fonte e data.
4. Unificar modelos de fila por migração reversível; calendário, conflitos, revisão, histórico e outbox; estresse de 10 mil jobs simulados e reinicialização.
5. Especificar e testar contratos CMP/New-API com mock e reconciliação; nenhuma entrega real até homologação e autorização. Idempotência e falha parcial devem ser ensaiadas.
6. Implementar campanhas, lotes, e-mail consentido e fluxos RIP; métricas e relatórios ao Analista; aprendizado NERAEL com evidência, sem dados privados brutos.
7. Consolidar vinte bancadas, modo aula, segurança, acessibilidade, testes e rollback. Instalação Windows limpa, atualização, desinstalação, ícone único e instalador EXE/MSI; index raiz apenas para download do computador; release com hashes, SBOM e changelog.
 
Aceite final: aprovação de todas as bancadas, testes unitários e integrados, recuperação da fila, rejeição de arquivo adulterado e perfil incompatível, prevenção de duplicações, revogação de aprovação, reconciliação de timeout, evidências autorizadas por canal, instalação e rollback em Windows. Sem alegação de conclusão antes de comprovar. Protocolo Universal e PTSA continuam aplicáveis; conformidade integral ainda não demonstrada.

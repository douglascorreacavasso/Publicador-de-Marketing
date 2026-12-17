# Catálogo de candidatos open source — 17/12/2026

Pesquisa de referências para reconstrução V2. P1 = prova prioritária, P2 = comparação/segunda etapa, P3 = especializada/opcional. Lista não exaustiva; links de projetos/documentação localizados ou candidatos complementares conhecidos, licença e revisão exata ainda precisam de auditoria. Nenhum download, instalação, fork ou integração é comprovado por esta lista. Verificar LICENSE/SPDX, dependências, pesos/modelos, segurança, plataforma, manutenção e termos de API antes de incorporar código ou redistribuir. Preferir CLI/API ou biblioteca compatível; licenças copyleft exigem avaliação própria. Manter núcleo local e sem IA generativa obrigatória.

| Projeto | Fonte | Aplicação | Prioridade |
|---|---|---|---|
| Postiz | https://github.com/gitroomhq/postiz-app | Agendamento, conectores, publicação e operações multiplataforma | P1 |
| Mixpost | https://github.com/inovector/mixpost | Calendário, gestão de conteúdo e publicação; edição Lite limitada | P1 |
| TryPost | https://github.com/trypostit/trypost | Compositor, agenda e API de distribuição | P1 |
| Postmill | https://github.com/postmill-ai/postmill-app | Suite integrada; auditar funções reais e licenças | P2 |
| Meta Business SDK | https://github.com/meta/facebook-python-business-sdk | Marketing APIs da Meta; postagem orgânica exige endpoints e permissões próprios | P1 |
| Google API Python Client | https://github.com/googleapis/google-api-python-client | Cliente para APIs Google/YouTube; OAuth, cotas e escopos | P1 |
| Tweepy | https://github.com/tweepy/tweepy | Cliente X; sujeito a plano e permissões | P2 |
| Mastodon.py | https://github.com/halcy/Mastodon.py | Cliente Mastodon | P2 |
| AT Protocol | https://github.com/bluesky-social/atproto | SDK/protocolo Bluesky | P2 |
| python-telegram-bot | https://github.com/python-telegram-bot/python-telegram-bot | Publicação em canais Telegram autorizados | P2 |
| PRAW | https://github.com/praw-dev/praw | API Reddit sob regras da plataforma | P2 |
| Listmonk | https://github.com/knadh/listmonk | Campanhas de e-mail com consentimento | P2 |
| Mautic | https://github.com/mautic/mautic | Fluxos e campanhas autorizadas | P2 |
| CMP (próprio) | https://github.com/douglascorreacavasso/CMP---Conexao-multi-plataformas | Distribuição própria; ainda exige homologação | P1 |
| New-API (próprio) | https://github.com/douglascorreacavasso/New-API | Protótipos de engenharia de API; não tratar como operacional | P1 |

## Plano de seleção e aceite
Publicador prepara e aprova; CMP envia com API oficial. Escolher adaptadores por canal; não copiar credenciais, não burlar aprovação, evitar publicação duplicada. Testes de OAuth, mídia, fuso, fila, retries, recibos, cancelamento e autorização. Custos/cotas de terceiros podem existir.

## Prova de integração
Registrar versão/commit, licença, interface, ambiente, entrada/saída, teste comparativo, latência, memória, falhas e rollback. Não declarar 100% sem evidência visual e funcional. Experiências de uso só entram no aprendizado quando registradas e validadas; não enviar dados privados ao repositório.

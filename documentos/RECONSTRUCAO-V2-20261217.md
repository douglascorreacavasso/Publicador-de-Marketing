# Reconstrução V2 — Central de preparação e publicação
Reprovação do autor em 17/12/2026. Não é somente validação de JSON. Preservar o motor legado.
## Fluxo
Receber CreativePack, montar composição final por canal/conta (mídias ordenadas, legenda, hashtags, link, CTA, miniatura, localização opcional, data/fuso), pré-visualizar feed/story/reels/carrossel, adaptar formatos e validar limites versionados. Editor de calendário, fila, rascunho, agendamento, aprovação vinculada ao hash, cancelamento, retries com backoff, controle de duplicidade e despesas zero por padrão. 
Encaminhar pacote de publicação ao CMP, programa de distribuição existente; CMP deve conversar com New-API (ou outro adaptador real identificado no repositório). New-API declara apenas protótipos; verificar contrato/autenticação/retornos antes de habilitar envio. Não criar API paralela desnecessária. Estados: rascunho, validado, aprovado, agendado, enviado ao CMP, publicado confirmado por recibo, falha, incerto, cancelado. Nunca marcar publicação sem confirmação remota. Consentimento, autorização de conta, segredos fora de logs; simulação e modo aula sem envio.
## Interface
Topo: campanha, canais, contas e status; esquerda calendário/pendências; centro compositor e preview real; direita checklist e status do conector; inferior fila, erros, recibos e histórico. Abas lote, calendário, revisão, conexão e relatórios. 
## Aceite
Receber 10 pacotes reais, montar e pré-visualizar 3 canais, testar aprovação invalidada por edição, duplicatas, desconexão, reenvio, cancelamento e recibos. Teste de publicação em conta de teste autorizada só após integração real.
## R0
app/pacote_v2.py prepara manifesto com hash dos arquivos locais e chave de idempotência; status rascunho. Não envia à rede nem comprova CMP/New-API.
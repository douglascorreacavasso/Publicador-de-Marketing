# Publicador-de-Marketing — aprendizado técnico R05

Módulo opt-in em laboratório. Instancie `MemoriaR05` com uma `Rede` de laboratório separada. Não há mudança de interface ou produção. Use só feedback sintético autorizado neste candidato; a persistência usa o grafo SQLite de experiências existente, com serviços próprios desta rodada.

O candidato roda `fila.validar` antes de qualquer ranking. Reordena apenas os alertas técnicos realmente presentes no texto (título longo, espaçamento incomum, ausência de pontuação). Não cria job, não acessa conta, não altera aprovação, não muda o conteúdo e não publica. Testes verificaram rejeição de aprovação ausente, pacote modificado, opt-out, perfil novo e ausência de mudança no pedido ou no grafo durante avaliação.

Na reserva, top-1 de prioridade editorial: **10/18** na ordem determinística por formato, **18/18** no candidato e **18/18** na regra informada pela mesma preferência contextual. Dez abstenções. A detecção de erros é a mesma entre as estratégias; o ganho é exclusivamente na ordem. A checagem focal do motor passou (1 teste equivalente à validação principal da suíte); não foi reexecutado o teste do banco de histórico em arquivo.

## Prova reproduzível

Na raiz do repositório, execute `python -m tests.bancada_r05`. A bancada usa o motor de validação original e a classe `Rede` original com conexão SQLite compartilhada em memória; não grava arquivos, não toca a rede de produção e não usa credenciais. Há 18 contextos de treino com feedback parametrizado, 54 experiências avaliadas e 117 arestas. A reserva tem 18 casos sintéticos de texto e identificadores novos, sem reuso de experiência nem atualização durante a medição. A preferência informada é um controle forte, não um oráculo de marketing; mostra que a aprendizagem **não** foi superior à simples regra equivalente. As famílias de perfis técnicos são conhecidas, enquanto identificadores e conteúdo de reserva são inéditos. Não validamos vídeos ou conteúdo de usuários, outras famílias, GUI, Windows, instaladores, conversão ou publicação externa.

Decisão: manter apenas como candidato, sem promoção. Ver [evidência numérica](aprendizado-r05.json) e [log focal](aprendizado-r05-testes.txt).

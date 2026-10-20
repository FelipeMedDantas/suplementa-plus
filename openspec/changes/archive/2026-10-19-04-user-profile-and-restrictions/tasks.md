# Tasks

## 1. Contrato e filtragem no estado

- [x] 1.1 Ler `alertas_restricao` do produto do Xano sem modificar os campos originais e normalizar apenas listas JSON com strings não vazias; verificar com testes para campo ausente, tipo inválido, tags inválidas e tag válida.
- [x] 1.2 Adicionar ao estado do assistente a seleção múltipla das restrições e o mapeamento para `Lactose`, `Açúcar` e `Origem Animal`; verificar cada opção e combinações através dos testes de recomendação.
- [x] 1.3 Aplicar a exclusão por correspondência exata, ignorando maiúsculas/minúsculas e espaços nas extremidades, antes do ranking e da montagem dos kits; verificar que produtos incompatíveis não aparecem nem na recomendação nem nas alternativas individuais e que Kit Balancer, categorias e orçamento permanecem respeitados.
- [x] 1.4 Preservar a elegibilidade dos produtos quando nenhuma restrição é selecionada ou `alertas_restricao` é ausente/inválido; verificar que os testes de regressão confirmam o comportamento atual sem restrições.
- [x] 1.5 Atualizar `docs/domain-model.md` com o campo `alertas_restricao`, seu formato e sua função no filtro de compatibilidade; verificar que a documentação também explicita o tratamento de ausência/formato inválido.

## 2. Interface e invalidação de resultados

- [x] 2.1 Adicionar checkboxes de seleção múltipla no formulário do Assistente antes da ação de gerar recomendação, com os três rótulos e mapeamentos especificados; verificar visualmente que as opções são compreensíveis e podem ser marcadas em conjunto.
- [x] 2.2 Invalidar produtos, total, alternativa e mensagens da recomendação ao alterar as restrições; verificar que uma nova recomendação só é apresentada após nova solicitação.
- [x] 2.3 Integrar os controles ao estado Reflex e validar a compilação da aplicação, verificando que os eventos de seleção e o botão de recomendação funcionam sem erros.

## 3. Verificação integrada

- [x] 3.1 Executar os testes direcionados em `tests/test_assistant_recommendation.py` e verificar cenários de cada restrição, várias restrições simultâneas, nenhum resultado compatível e preservação de campos completos do produto.
- [x] 3.2 Verificar manualmente o fluxo completo com catálogo contendo produtos compatíveis e incompatíveis, com e sem restrições selecionadas, confirmando que nenhum produto incompatível é exibido e que o orçamento nunca é ultrapassado.

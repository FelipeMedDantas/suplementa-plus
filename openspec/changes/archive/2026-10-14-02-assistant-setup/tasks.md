# Tasks

## 1. Estado e lógica de recomendação

- [x] 1.1 Criar testes unitários com `unittest` para objetivos derivados diretamente de `objetivo_tag`, validação de objetivo/orçamento, correspondência de objetivo, exclusão de estoque zerado, seleção na ordem do catálogo, soma dentro do orçamento e ausência de resultados; verificar com `python -m unittest discover -s tests`.
- [x] 1.2 Estender `ProductState` em `state.py` com critérios, resultados e mensagens do assistente e implementar a seleção sequencial com comparação decimal segura; verificar que todos os testes unitários passam e nenhum resultado ultrapassa o orçamento.
- [x] 1.3 Tratar preços inválidos como erro explícito e impedir recomendação a partir de dados incompletos; verificar com teste que nenhum produto com preço inválido é apresentado como parte de uma recomendação válida.

## 2. Interface Reflex e integração

- [x] 2.1 Adicionar à interface em `projeto_suplementos/projeto_suplementos.py` os controles de objetivo, orçamento e solicitação da recomendação, usando as tags retornadas pelo Xano; verificar que a aplicação Reflex compila e que as opções exibidas vêm de produtos em estoque.
- [x] 2.2 Apresentar os produtos recomendados, seu total, validações, erros de dados e estado sem resultados sem remover ou alterar a vitrine existente; verificar manualmente os estados de sucesso, entrada inválida e ausência de resultados.
- [x] 2.3 Executar uma verificação integrada com dados de catálogo controlados, incluindo tag ausente, objetivo sem correspondência e combinação que excederia o orçamento; confirmar que o total nunca passa do limite e que o catálogo continua acessível.

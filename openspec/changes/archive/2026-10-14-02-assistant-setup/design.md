# Design

## Context

Consulte `proposal.md` para a motivação e `specs/assistant/spec.md` para o contrato de comportamento. A Change 01 já carrega produtos e categorias do Xano para `ProductState.produtos`; o contrato de produto inclui `objetivo_tag`, `estoque` e `preco`. A interface da vitrine está em `projeto_suplementos/projeto_suplementos.py`. Atualmente não existem estado, controles ou lógica de recomendação no Reflex.

## Goals / Non-Goals

**Goals:**
- Integrar seleção do objetivo, entrada de orçamento e apresentação do resultado no fluxo existente da vitrine.
- Reutilizar os produtos carregados pelo catálogo e produzir um conjunto determinístico cujo total nunca exceda o orçamento.
- Tornar visíveis validação de entrada, resultado vazio e total do conjunto recomendado.

**Non-Goals:**
- Alterar endpoints, tabelas ou autenticação do Xano.
- Gerar aconselhamento nutricional, diagnóstico ou ranking por IA.
- Otimizar o conjunto para valor nutricional ou menor preço; o catálogo não fornece uma medida nutricional para esse ranking.
- Implementar nesta etapa a coleta de peso/altura, persistência do perfil, carrinho ou checkout.

## Decisions

### Reutilizar diretamente as tags do catálogo

O assistente usa `ProductState.produtos`, já preenchido pelo `GET /produto`. Os objetivos são os valores não vazios e distintos de `objetivo_tag` nos produtos com estoque positivo. Produtos sem tag ou com tag vazia não recebem classificação inferida e não podem ser recomendados; não há regra baseada em ID, nome ou categoria.

### Manter critérios e resultado no estado Reflex

Estender `ProductState` com o objetivo selecionado, o orçamento máximo digitado, a lista recomendada, o total recomendado e a mensagem de validação/estado vazio. O evento de gerar recomendação valida os critérios e calcula o conjunto; a interface adiciona os controlos ao fluxo da vitrine e apresenta cada produto recomendado com o total. O catálogo completo continua separado e inalterado. O cálculo ocorre quando o utilizador solicita a recomendação, não a cada alteração de campo.

### Usar seleção sequencial com aritmética decimal

Comparar `objetivo_tag` com o objetivo escolhido, excluir estoque não positivo e percorrer os produtos na ordem recebida do catálogo. Incluir cada correspondência que caiba no saldo restante e continuar a percorrer a lista; assim, um produto caro que não caiba não impede que um produto posterior mais barato seja incluído. Converter orçamento e preços para representação decimal segura antes de somar e comparar, evitando que arredondamentos binários permitam exceder o limite. Exibir o total a partir da mesma soma usada na validação.

Esta regra é simples e reproduzível, mas não garante o conjunto de maior valor ou o maior número de itens. Uma otimização de kit exigiria critérios e dados de prioridade que não existem no contrato atual; não será inventada nesta mudança.

### Tratar ausência de resultado sem recomendação de fallback

Quando nenhum produto elegível puder ser incluído, a interface mostra um estado sem resultados e não recomenda itens fora do orçamento. Isso substitui, para este fluxo, o fallback por maior valor nutricional descrito na spec atual: não há um campo nutricional no produto para fundamentar essa escolha, e um item acima do limite violaria a regra de orçamento.

## Risks / Trade-offs

- **Tags ausentes ou vazias no Xano** → não oferecer esses produtos no assistente, exibir o estado sem resultados quando não houver tags elegíveis e solicitar o preenchimento do campo no catálogo.
- **A ordem do catálogo influencia o conjunto quando o orçamento não comporta todos os itens** → percorrer sempre a ordem recebida e documentar que a seleção é determinística, não uma otimização de valor nutricional.
- **Preços inválidos impedem verificar o teto com segurança** → não incluir produto cujo preço não possa ser interpretado como valor monetário e apresentar erro de dados em vez de ignorar o limite ou retornar uma recomendação aparentemente válida.
- **Falha ao carregar produtos do Xano** → não gerar recomendação com catálogo incompleto; preservar o tratamento de erro de carregamento já existente e apresentar a falha ao utilizador.

## Migration Plan

Não há migração de dados nem mudança no contrato Xano. A implantação consiste em publicar a extensão do estado e da interface Reflex. Para reverter, remover o fluxo do assistente e os campos/eventos adicionados a `ProductState`; o carregamento e a exibição do catálogo permanecem independentes.

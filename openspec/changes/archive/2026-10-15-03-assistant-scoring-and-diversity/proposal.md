# Proposal

## Why

O contrato de produto do Xano foi evoluído e a recomendação deve usar seus campos atuais, incluindo `objetivo_tags`, `preco_base` e `variacoes`. Além de filtrar por estoque, objetivo e orçamento com diversidade estrita, o assistente precisa evitar kits concentrados num único produto e devolver os dados completos dos produtos para apresentação.

## What Changes

- **BREAKING**: Atualizar o consumidor do catálogo para o contrato `id`, `nome`, `marca`, `categoria_id`, `preco_base`, `estoque`, `descricao`, `imagem`, `objetivo_tags` (JSON) e `variacoes` (JSON).
- Usar `objetivo_tags` como lista de strings e `preco_base` como custo na filtragem de orçamento e no total da recomendação.
- Durante a transição, aceitar explicitamente os aliases atuais do endpoint (`objetivo_tag` como lista, `Nome` e `imagem_url`) e normalizá-los para as chaves canônicas sem remover os campos originais.
- **BREAKING**: Substituir o algoritmo anterior de seleção sequencial/ranking individual por seleção de kits: priorizar 3 produtos e, quando não houver combinação válida de 3, selecionar 2; aceitar um único produto apenas se não houver kit de 2 possível.
- Exigir categorias distintas e limitar cada produto a 60% do orçamento máximo, além de garantir que o total do kit não ultrapasse o orçamento.
- Entre kits com a mesma quantidade de itens, priorizar maior soma de abrangência (número de tags válidas) e, em empate, maior soma de `preco_base`; usar a ordem original do catálogo como desempate final.
- Retornar os dicionários completos recebidos do Xano, sem remover `imagem`, `descricao` ou o JSON `variacoes`.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `assistant`: Alterar os requisitos de contrato, filtragem, seleção balanceada, diversidade por categoria, orçamento e conteúdo integral da recomendação.

## Impact

- **Especificação:** delta para `assistant` em `specs/assistant/spec.md`.
- **Código afetado:** `state.py` para leitura das tags e seleção do kit; `projeto_suplementos/projeto_suplementos.py` para apresentar resultados usando o contrato atualizado; `tests/test_assistant_recommendation.py` para validar contrato, ranking, limites e preservação de campos.
- **Documentação:** `docs/domain-model.md` para refletir o contrato de Produto do Xano e a saída do assistente.
- **Contrato Xano:** nenhum endpoint novo é proposto. O consumidor prefere os campos canônicos `objetivo_tags`, `nome` e `imagem`, mas suporta temporariamente `objetivo_tag` (lista JSON), `Nome` e `imagem_url` observados no endpoint. A normalização preserva os campos recebidos e acrescenta os nomes canônicos ausentes. `preco_base` é o único valor de preço usado no orçamento; `variacoes` é preservado sem alteração na saída e não modifica o custo calculado.

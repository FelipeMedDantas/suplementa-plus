# Proposal

## Why

O assistente já recomenda produtos do catálogo, mas o utilizador ainda não consegue reunir essas escolhas nem rever quantidades e custos num único local. Um carrinho em memória e um checkout simulado completam o fluxo de compra sem introduzir, nesta mudança, pagamentos reais, persistência de pedidos ou integração com um serviço de e-commerce.

## What Changes

- Adicionar ao assistente a possibilidade de incluir uma recomendação no carrinho, exigindo a escolha de uma variação quando o produto tiver opções.
- Permitir consultar o carrinho numa página dedicada em `/carrinho`, alterar quantidades, remover itens e rever subtotais.
- Calcular o resumo do pedido com subtotal, modalidade de frete selecionável e total, incluindo frete econômico grátis a partir de R$ 300 e frete expresso fixo de R$ 30.
- Permitir finalizar a compra de forma simulada: limpar o carrinho, informar sucesso e regressar à página inicial, sem criar pedido persistente nem efetuar pagamento.
- Disponibilizar navegação para o carrinho e um contador que represente a quantidade total de unidades.

## Capabilities

### New Capabilities

### Modified Capabilities

- `assistant`: permitir adicionar produtos recomendados ao carrinho e navegar entre o assistente e a nova página de carrinho.

## Impact

- `state.py`: estado em memória do carrinho e operações de inclusão, remoção, quantidade, subtotal, frete, total e checkout simulado.
- `projeto_suplementos/projeto_suplementos.py`: botão de adicionar, navegação/contador do carrinho e página Reflex `/carrinho`.
- `tests/`: testes do isolamento por sessão, seleção de variação, duplicidade, cálculos, frete e finalização simulada.
- Xano: sem alteração de endpoint nem gravação de pedido nesta mudança; o catálogo existente continua a ser a origem dos dados dos produtos.

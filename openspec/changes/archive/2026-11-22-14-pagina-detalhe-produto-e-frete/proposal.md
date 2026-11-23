# Proposal

## Why

Os cartões da vitrine já encaminham para `/produto/{id}`, mas ainda falta uma página que apresente os dados completos do produto e permita escolher sua variação antes da inclusão no carrinho. A página também oferecerá consulta de CEP e estimativa de frete, usando os contratos de catálogo e ViaCEP já existentes.

## What Changes

- Criar a página dinâmica `/produto/[id]`, carregando `GET /produto/{produto_id}` do Xano e usando os produtos em memória como fallback.
- Exibir carregamento, produto inexistente e falhas de serviço sem confundir erro com produto não encontrado.
- Montar galeria de imagem principal e miniaturas a partir de `imagem_url` e `imagens_extras`.
- Apresentar breadcrumb, categoria, marca, nome, descrição e alertas de restrição; permitir selecionar variações e sincronizar preço, desconto Pix, estoque e quantidade.
- Adicionar a variação e a quantidade escolhidas ao carrinho já existente; bloquear compra sem estoque.
- Incluir simulador de frete com consulta ViaCEP, localidade retornada, estimativas econômicas/expressas e validação de CEP.
- Apresentar até quatro produtos relacionados da mesma categoria usando o cartão compartilhado.
- Atualizar a navegação dos cartões para que os links existentes abram a página de detalhe implementada.

## Capabilities

### New Capabilities
- `product-detail`: Página de detalhe de produto, galeria, variações, disponibilidade, compra, estimativa de frete e produtos relacionados.

### Modified Capabilities
- `catalog`: Garantir que a imagem e o título dos cartões da vitrine naveguem à página de detalhe do produto implementada, sem interferir na ação separada de adicionar ao carrinho.

## Impact

- `state.py`: estado e operações do detalhe, carregamento individual de produto, parsing do payload Xano, seleção de imagens/variações/quantidade, inclusão no carrinho e consulta/estimativa de frete.
- `projeto_suplementos/projeto_suplementos.py`: rota dinâmica, página responsiva full-width e seção de produtos relacionados com `card_produto`.
- `tests/test_product_detail_state.py`: testes de payload, variações, estoque, CEP, estimativa de frete e produtos relacionados.
- Xano: reutilizar o endpoint público `GET /produto/{produto_id}`; nenhuma mudança de API ou dependência.
- ViaCEP: reutilizar a consulta existente; manter a estimativa de frete como informativa e coerente com as faixas econômicas/expressas já exibidas no checkout.

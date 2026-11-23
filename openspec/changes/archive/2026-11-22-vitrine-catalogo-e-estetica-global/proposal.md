# Proposal

## Why

A página inicial atual combina apresentação institucional e catálogo, mas ainda não oferece uma jornada consistente de descoberta, busca e filtragem de produtos. Esta mudança organiza a experiência como vitrine e catálogo de e-commerce, reutilizando o catálogo Xano e o carrinho já existentes sem substituir os estados de sessão e autenticação.

## What Changes

- Padronizar identidade visual, navegação responsiva, cabeçalho com busca e carrinho, menu mobile e rodapé institucional.
- Transformar `/` em uma vitrine comercial com hero, benefícios, destaques e prateleiras segmentadas por categoria.
- Criar componente reutilizável de cartão de produto com categoria, imagem, preço original, preço promocional Pix e ação de adicionar ao carrinho.
- Criar `/produtos` com busca em tempo real, filtros por categorias disponíveis e faixa de preço, ordenação, contagem, limpeza de filtros e estados de carregamento/vazio.
- Adicionar cobertura automatizada do carregamento e das operações de filtro e ordenação sem regredir a suíte existente.
- Preparar links para `/produto/[id]`; a implementação da página de detalhe fica para a Change 14.

## Capabilities

### New Capabilities

### Modified Capabilities
- `catalog`: Expandir a descoberta de produtos com vitrine inicial, catálogo filtrável, navegação de e-commerce e apresentação responsiva.

## Impact

- `state.py`: ampliar a projeção do catálogo e adicionar busca, filtros, ordenação, limpeza e estados derivados, preservando o carrinho e o carregamento atual de produtos/categorias.
- `projeto_suplementos/projeto_suplementos.py`: atualizar navegação e Home, compartilhar cartão de produto, criar rota `/produtos` e rodapé.
- `tests/test_catalog_state.py`: testar carregamento, busca textual, categoria, preço, ordenação e limpeza de filtros.
- Xano: reutilizar os endpoints existentes de produtos e categorias; não introduzir novos endpoints ou alterar contratos.
- Auth e carrinho: manter compatibilidade com `AuthState` e com o carrinho atualmente mantido em `ProductState`; não criar estado duplicado de carrinho. A rota de detalhe `/produto/[id]` permanece para uma mudança futura.

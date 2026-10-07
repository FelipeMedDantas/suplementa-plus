# Change 01: Setup do Xano e Exibição do Catálogo de Produtos (Suplementa+)

## Status
- [x] Proposed
- [x] Reviewed
- [ ] Applied
- [ ] Verified
- [ ] Archived

## Contexto & Objetivo
Implementar o backend no Xano e o consumo no Reflex com base nos requisitos definidos na `openspec/specs/catalog/spec.md`. O foco desta mudança é expor a listagem de produtos e categorias para a vitrine do e-commerce.

## Specs Relacionadas
- `openspec/specs/catalog/spec.md`

## Escopo da Mudança

### 1. Backend (Xano)
- [x] Tabela `categoria` (id, nome, descricao).
- [x] Tabela `produto` (id, categoria_id, nome, marca, preco, estoque, imagem_url, descricao).
- [x] Dados de teste cadastrados.
- [x] Endpoint GET `/produto` ativo.

### 2. Frontend / Integração (Reflex)
- [x] Função no `state.py` para realizar o `requests.get()` no endpoint do Xano.
- [ ] Interface gráfica exibindo os cards dos produtos na vitrine.

## Critérios de Aceite
1. O backend responde com o JSON de produtos seguindo o esquema mapeado na Spec.
2. A aplicação Python carrega e armazena os dados no estado sem erros de conexão.
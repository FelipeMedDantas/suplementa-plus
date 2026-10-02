# Change 01: Setup do Xano e Exibição do Catálogo de Produtos (Suplementa+)

## Status
- [x] Proposed
- [x] Reviewed
- [ ] Applied
- [ ] Verified
- [ ] Archived

## Contexto & Objetivo
Ajuste do escopo inicial para o e-commerce Suplementa+. O objetivo desta entrega é estruturar a base de dados no Xano com os produtos da loja e exibi-los na interface principal em Reflex (Python), estabelecendo a comunicação REST inicial.

## Escopo da Mudança

### 1. Backend (Xano)
- [x]Criar a tabela `categoria` (id, nome, descricao).
- [x]Criar a tabela `produto` (id, id_categoria, nome, marca, preco, estoque, imagem_url, descricao).
- [x]Inserir dados de teste para o catálogo de e-commerce.
- [x]Disponibilizar o endpoint GET `/api/produtos`.

### 2. Frontend (Reflex)
- [x]Criar a função de estado no Reflex para consumir o endpoint de produtos via HTTP (`requests`).
- [ ]Renderizar a vitrine do e-commerce em grid/cards com imagem, título, marca e preço.

## Critérios de Aceite
1. A interface no Reflex consome e renderiza os produtos cadastrados no Xano.
2. A listagem reflete as atualizações realizadas no painel do Xano.

## O que NÃO está incluído nesta Change
- Carrinho de compras persistente.
- Algoritmo do assistente de recomendação por IA.
- Autenticação e cadastro de clientes.
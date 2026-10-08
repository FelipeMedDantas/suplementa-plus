# Technical Design: Setup do Catálogo e Xano

## Arquitetura da Solução
A aplicação segue uma arquitetura em 2 camadas desacopladas:
1. **Frontend / UI:** Reflex (Python) no arquivo `projeto_suplementos.py`.
2. **State & Backend Integration:** `ProductState` no `state.py` fazendo requisições HTTP síncronas via `requests` para a API do Xano.
3. **BaaS / Database:** Xano com tabelas relacionais.

## Contrato de Endpoints (API Xano)
- `GET /categoria`: Retorna array de categorias `[{id, nome, descricao}]`.
- `GET /produto`: Retorna array de produtos `[{id, nome, marca, preco, estoque, imagem_url, descricao, objetivo_tag, categoria_id}]`.

## Decisões de Estado no Reflex
- `ProductState.produtos`: Guarda a lista ativa de produtos carregados.
- `ProductState.categorias`: Guarda a lista de categorias para o menu.
- Evento `on_mount=ProductState.carregar_dados`: Dispara a busca síncrona aos endpoints do Xano assim que a página é renderizada.
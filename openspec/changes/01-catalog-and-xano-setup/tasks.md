# Tasks & Checklist de Execução: Change 01

## 1. Backend / Xano Setup
- [x] Criar tabela `categoria` no Xano com colunas `id`, `nome`, `descricao`.
- [x] Criar tabela `produto` no Xano com colunas `id`, `nome`, `marca`, `preco`, `estoque`, `imagem_url`, `descricao`, `objetivo_tag`.
- [x] Publicar endpoints `GET /categoria` e `GET /produto`.

## 2. Integração de Estado (Reflex)
- [x] Criar arquivo `state.py` com a classe `ProductState`.
- [x] Configurar chamadas `requests.get()` para as URLs de API do Xano.
- [x] Mapear listas `produtos` e `categorias` no estado reativo.

## 3. Frontend & Interface
- [x] Criar o arquivo `projeto_suplementos.py`.
- [x] Implementar componente de Card de Produto (`card_produto`).
- [x] Configurar layout com `rx.grid`, cabeçalho e badges de categorias.
- [x] Vincular evento `on_mount=ProductState.carregar_dados`.

## 4. Validação & Ambiente
- [x] Resolver incompatibilidade de versão do Python para 3.10+ e inicializar o Reflex (`reflex init`).
- [x] Executar a aplicação com `reflex run` e validar exibição na porta 3000.
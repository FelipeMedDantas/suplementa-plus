# Tasks: Catálogo e Integração Xano (Change 01)

## 1. Catálogo no Xano

- [x] 1.1 Criar a tabela `categoria` com `id`, `nome` e `descricao`; verificar que os registos podem ser consultados no endpoint `GET /categoria`.
- [x] 1.2 Criar a tabela `produto` com `id`, `nome`, `marca`, `preco`, `estoque`, `imagem_url`, `descricao`, `objetivo_tag` e `categoria_id`; verificar que os registos podem ser consultados no endpoint `GET /produto`.

## 2. Integração e vitrine Reflex

- [x] 2.1 Carregar produtos e categorias do Xano no estado Reflex; verificar que as duas listas são populadas pelas respostas dos endpoints.
- [x] 2.2 Exibir categorias e cards com imagem, nome, marca, descrição e preço numa grade responsiva; verificar a vitrine no navegador.
- [x] 2.3 Tratar falhas de rede/HTTP sem interromper a aplicação e sem sinalizar carregamento bem-sucedido; verificar o estado de erro quando a API não está disponível.

## 3. Estrutura OpenSpec

- [x] 3.1 Declarar o schema `spec-driven` em `.openspec.yaml` e colocar a delta spec de catálogo em `specs/catalog/spec.md`; verificar com `openspec status --change "01-catalog-and-xano-setup" --json`.
- [x] 3.2 Validar os artefatos da change em modo estrito com `openspec validate "01-catalog-and-xano-setup" --strict`.
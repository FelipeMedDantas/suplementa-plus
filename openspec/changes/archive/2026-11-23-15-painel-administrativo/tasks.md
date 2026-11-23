# Tasks

## 1. Roles e proteção de acesso

- [x] 1.1 Alinhar `AuthState` ao contrato Xano `admin`/`user` no login, cadastro e `/auth/me`; cobrir roles válidas e desconhecidas e cadastro comum em `test_auth_modal_state.py`.
- [x] 1.2 Proteger a rota `/admin`, os handlers administrativos e o link do menu da conta por sessão/role; cobrir acesso e visibilidade do link em `test_admin_state.py`.

## 2. Estado administrativo e métricas

- [x] 2.1 Criar estado isolado para produtos, categorias, pedidos, filtros, formulários, confirmações, carregamento e erros; cobrir campos iniciais e rejeição de operações sem admin em `test_admin_state.py`.
- [x] 2.2 Carregar métricas e coleções dos endpoints Xano com Bearer Token e calcular total de produtos, estoque `<= 5`, total de pedidos e soma de pedidos exceto cancelados; cobrir parsing, fórmulas e falhas em `test_admin_state.py`.

## 3. Gestão de produtos

- [x] 3.1 Implementar `GET /produto`, busca/filtro e payload tipado para `POST /produto` e `PATCH /produto/{produto_id}`, preservando todos os campos e estruturas JSON do contrato; cobrir URLs, headers e payloads em `test_admin_state.py`.
- [x] 3.2 Implementar editores repetíveis para objetivos, variações, alertas e imagens extras, além do toggle de `destaque`; cobrir conversão dos dados e persistência confirmada em `test_admin_state.py`.
- [x] 3.3 Implementar exclusão de produto com confirmação explícita, cancelamento sem chamada e remoção da lista somente após sucesso; cobrir os fluxos em `test_admin_state.py`.

## 4. Gestão de categorias

- [x] 4.1 Implementar listagem e CRUD de categorias pelos endpoints `/categoria`, usando `nome` e `descricao`; testar métodos, payloads, confirmação de exclusão e erros em `test_admin_state.py`.

## 5. Gestão de pedidos

- [x] 5.1 Implementar `GET /admin/pedidos`, exibição/normalização de `itens_json` e filtro pelos status; cobrir dados do cliente, pagamento, total, JSON válido e malformado em `test_admin_state.py`.
- [x] 5.2 Implementar atualização de status com `PATCH /pedidos/{pedidos_id}` e os seis estados aceitos, preservando o último valor confirmado se houver falha; testar payloads e falhas em `test_admin_state.py`.

## 6. Interface administrativa

- [x] 6.1 Criar `/admin` com cabeçalho, métricas e abas Produtos, Categorias e Pedidos; cobrir componentes/rotas e conteúdo principal em teste de interface e validar `reflex compile --dry`.
- [x] 6.2 Integrar formulários, editores dinâmicos, filtros, estados vazios/carregando/erro, confirmações e feedbacks visuais; validar fluxo das abas e dos controles em testes e `reflex compile --dry`.

## 7. Validação integrada

- [x] 7.1 Executar a suíte completa `pytest`, `reflex compile --dry` e validação estrita OpenSpec; confirmar todos os contratos Xano, proteção de acesso e ausência de regressões no catálogo, checkout e conta.
- [x] 7.2 Corrigir a inicialização/hidratação do `/admin`, atualização das métricas, validação do formulário de produto, dropdown de categorias e espaçamento visual; cobrir as regressões em `test_admin_state.py`.
- [x] 7.3 Carregar produtos, categorias e pedidos administrativos com tratamento independente de falhas, usar `GET /admin/pedidos` e preservar coleções/métricas válidas quando uma chamada falhar; cobrir endpoint e falhas parciais em `test_admin_state.py`.
- [x] 7.4 Alinhar a consulta e o parsing dos produtos administrativos ao fluxo da vitrine (`GET /produto`), atualizar métricas após carregamento e mutações e validar o filtro inicial de categoria; cobrir em `test_admin_state.py`.
- [x] 7.5 Refinar a apresentação dos cards de produtos, categorias e pedidos no `/admin`, com miniaturas, espaçamento consistente e botões de ação padronizados; validar em testes e `reflex compile --dry`.

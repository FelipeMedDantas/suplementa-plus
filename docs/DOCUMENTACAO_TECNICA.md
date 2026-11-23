# Documentação Técnica e Funcional — Suplementa+

## 1. Objetivo e escopo

O Suplementa+ é uma aplicação web de descoberta e compra de suplementos alimentares. A interface é desenvolvida em Python com Reflex; os dados de negócio, autenticação e operações REST são fornecidos pelo Xano. O ViaCEP consulta endereços por CEP, e o backend Xano encaminha as solicitações de pagamento à integração Asaas.

Esta documentação descreve o comportamento encontrado no código, nos contratos de API utilizados e nas especificações em `openspec/`. Não substitui a configuração do workspace Xano: as regras de acesso efetivas e as preconditions precisam ser conferidas nesse serviço.

## 2. Arquitetura da aplicação

### 2.1 Componentes

| Componente | Localização | Responsabilidade |
|---|---|---|
| Interface e rotas | `projeto_suplementos/projeto_suplementos.py` | Componentes Reflex, páginas, navegação e rotas |
| Estado e integrações | `state.py` | Estados Reflex, regras de fluxo e chamadas HTTP |
| Configuração Reflex | `rxconfig.py` | Configuração do projeto |
| Capacidades OpenSpec | `openspec/specs/` | Requisitos funcionais vigentes |
| Testes | `tests/` | Testes automatizados de estados e fluxos |

### 2.2 Estados Reflex

As classes de estado estão em `state.py`:

- `ProductState`: catálogo, busca/filtros, carrinho e recomendações.
- `ProductDetailState`: carregamento do produto, variações, galeria, estoque e cálculo de frete; deriva de `ProductState`.
- `AuthState`: autenticação e dados do usuário, incluindo `user_role`; deriva de `ProductState`.
- `CheckoutState`: fluxo de checkout e pagamento; deriva de `AuthState`.
- `AccountState`: painel da conta e endereços; deriva de `AuthState`.
- `AdminState`: gestão administrativa e métricas; deriva de `AuthState`.

O carrinho não possui uma classe `CartState` independente: seus dados e operações fazem parte de `ProductState`.

### 2.3 Rotas da aplicação

| Rota | Acesso funcional | Descrição |
|---|---|---|
| `/` | Público | Vitrine e página inicial |
| `/produtos` | Público | Catálogo |
| `/produto/[id]` | Público | Detalhe dinâmico de produto |
| `/carrinho` | Público | Carrinho e resumo da compra |
| `/checkout` | Cliente autenticado | Finalização da compra |
| `/conta` | Cliente autenticado | Endereços e áreas da conta |
| `/admin` | Administrador | Produtos, categorias, pedidos e métricas |

## 3. Modelo lógico de dados no Xano

Os campos abaixo refletem os objetos e payloads consumidos pelo app e descritos nos contratos usados pelo projeto. São um modelo lógico de integração, não uma exportação do schema físico do Xano. Os nomes de campos devem preservar maiúsculas/minúsculas conforme o endpoint, como `Nome`.

### 3.1 `user`

| Campo | Tipo lógico | Descrição |
|---|---|---|
| `id` | inteiro | Identificador do usuário |
| `nome` / campo de nome retornado pelo Xano | texto | Nome apresentado no perfil/pedido, quando disponibilizado |
| `email` | texto | Identificação e contato |
| `role` | texto | Papel de acesso: `user` ou `admin` |
| senha/credencial | gerenciada pelo Xano | Recebida no fluxo de cadastro/login; não deve ser exposta nem armazenada pelo frontend |

O login fornece token Bearer, que o estado mantém para chamadas autenticadas. `GET /auth/me` hidrata os dados do usuário e o papel.

### 3.2 `produto`

| Campo | Tipo lógico | Descrição |
|---|---|---|
| `id` | inteiro | Identificador |
| `Nome` | texto | Nome do produto (capitalização do contrato Xano) |
| `marca` | texto | Marca |
| `categoria_id` | inteiro | Referência à categoria |
| `categoria_nome` | texto | Nome associado à categoria, retornado pela listagem |
| `preco_base` | número | Preço padrão |
| `estoque` | inteiro | Estoque do produto |
| `objetivo_tag` | JSON/lista | Tags de objetivo |
| `variacoes` | JSON/lista de objetos | Cada variação contém `sabor`, `tamanho`, `preco` e `estoque` |
| `imagem_url` | texto | URL da imagem principal |
| `imagens_extras` | JSON/lista de textos | URLs adicionais |
| `descricao` | texto | Descrição do produto |
| `alertas_restricao` | JSON/lista de textos | Alertas/restrições |
| `destaque` | booleano | Indica produto em destaque |

### 3.3 `categoria`

| Campo | Tipo lógico | Descrição |
|---|---|---|
| `id` | inteiro | Identificador |
| `nome` | texto | Nome exibido |
| `descricao` | texto | Descrição |

### 3.4 `pedidos`

| Campo | Tipo lógico | Descrição |
|---|---|---|
| `id` | inteiro | Identificador do pedido |
| `created_at` | data/hora | Data de criação |
| `user_id` | inteiro | Usuário associado |
| `user_nome` | texto | Nome do cliente na gestão administrativa |
| `user_email` | texto | E-mail do cliente na gestão administrativa |
| `endereco_resumo` | texto/objeto serializado | Endereço de entrega resumido |
| `itens_json` | JSON/lista | Itens e dados da compra |
| `subtotal` | número | Soma dos itens antes de descontos |
| `desconto_pix` | número | Desconto aplicado à forma de pagamento Pix |
| `total` | número | Total do pedido |
| `forma_pagamento` | texto | Forma selecionada |
| `status` | texto | Situação do pedido |
| `asaas_payment_id` | texto/identificador | Referência do pagamento no Asaas, quando criada |

Os status administrativos utilizados são `Aguardando Pagamento`, `Pago`, `Em Separação`, `Enviado`, `Entregue` e `Cancelado`.

### 3.5 Endereços

Os endpoints de endereços operam sobre endereços associados ao usuário autenticado. O formato integral da tabela não é definido pelo código cliente; payloads e respostas devem ser confirmados no Xano. A interface consome identificador e dados de endereço (rua, número, bairro, cidade, estado e CEP).

> **Nota sobre referências SQL:** `docs/schema.sql` e `docs/domain-model.md` são referências legadas. O schema em execução é o do Xano e os contratos atuais dos endpoints são a fonte de integração.

## 4. Catálogo de endpoints REST

As rotas abaixo são relativas à URL base Xano configurada no app. `Bearer Token` indica que o cliente envia `Authorization: Bearer {token}`. Para operações marcadas como Admin, o app verifica o papel e envia o token; a existência e a configuração das preconditions correspondentes no Xano não podem ser comprovadas apenas pelo repositório e devem ser verificadas no workspace.

| Método | Rota | Acesso usado pelo app | Descrição |
|---|---|---|---|
| `GET` | `/produto` | Público | Lista produtos para vitrine/catálogo |
| `GET` | `/produto/{produto_id}` | Público | Consulta detalhe de produto |
| `GET` | `/categoria` | Público; token também pode ser enviado no painel | Lista categorias |
| `POST` | `/auth/signup` | Público | Cria conta |
| `POST` | `/auth/login` | Público | Autentica e obtém token |
| `GET` | `/auth/me` | User — Bearer Token | Carrega usuário autenticado e `role` |
| `POST` | `/auth/change_password` | User — Bearer Token | Solicita alteração de senha |
| `DELETE` | `/auth/delete_account` | User — Bearer Token | Solicita exclusão da conta |
| `GET` | `/enderecos` | User — Bearer Token | Lista endereços do usuário |
| `POST` | `/enderecos` | User — Bearer Token | Cadastra endereço |
| `DELETE` | `/enderecos/{endereco_id}` | User — Bearer Token | Exclui endereço |
| `POST` | `/pedidos` | User — Bearer Token | Cria pedido |
| `POST` | `/pedidos/cobrar` | User — Bearer Token | Solicita criação/processamento de cobrança no backend |
| `GET` | `/pedidos` | User — Bearer Token | Lista pedidos do cliente |
| `POST` | `/produto` | Admin — Bearer Token + precondition esperada | Cria produto |
| `PATCH` | `/produto/{produto_id}` | Admin — Bearer Token + precondition esperada | Atualiza produto |
| `DELETE` | `/produto/{produto_id}` | Admin — Bearer Token + precondition esperada | Exclui produto |
| `POST` | `/categoria` | Admin — Bearer Token + precondition esperada | Cria categoria |
| `PATCH` | `/categoria/{categoria_id}` | Admin — Bearer Token + precondition esperada | Atualiza categoria |
| `DELETE` | `/categoria/{categoria_id}` | Admin — Bearer Token + precondition esperada | Exclui categoria |
| `GET` | `/admin/pedidos` | Admin — Bearer Token + precondition esperada | Lista pedidos para gestão |
| `PATCH` | `/pedidos/{pedidos_id}` | Admin — Bearer Token + precondition esperada | Atualiza o status do pedido |

O payload de produto inclui os campos descritos na seção 3.2; o payload de categoria contém `nome` e `descricao`. A atualização administrativa de pedido altera o campo `status`.

### 4.1 Serviço ViaCEP

| Método | Rota | Acesso | Descrição |
|---|---|---|---|
| `GET` | `https://viacep.com.br/ws/{cep}/json/` | Público, sem token | Consulta endereço e cidade/UF pelo CEP |

O app usa o resultado para apoiar o preenchimento/validação do endereço e o cálculo estimado de frete na experiência de compra.

### 4.2 Integração Asaas

O cliente não chama diretamente a API Asaas. A cobrança é iniciada no Xano por `POST /pedidos/cobrar`; o backend trata a comunicação com o provedor e retorna os dados de pagamento necessários ao fluxo. A chave/segredo do Asaas deve permanecer no backend, nunca no frontend ou no repositório.

## 5. Fluxos principais

### 5.1 Autenticação

```mermaid
sequenceDiagram
    actor Cliente
    participant UI as Interface Reflex
    participant Auth as AuthState
    participant Xano
    Cliente->>UI: Envia credenciais
    UI->>Auth: login
    Auth->>Xano: POST /auth/login
    Xano-->>Auth: token e dados de sessão
    Auth->>Xano: GET /auth/me (Bearer)
    Xano-->>Auth: perfil e role
    Auth-->>UI: estado autenticado
    UI-->>Cliente: Exibe áreas conforme role
```

### 5.2 Compra e checkout

```mermaid
flowchart TD
    A[Catálogo ou detalhe do produto] --> B[ProductState: adicionar ao carrinho]
    B --> C[Carrinho]
    C --> D{Usuário autenticado?}
    D -- Não --> E[Redirecionar para login]
    E --> F[Retornar ao checkout]
    D -- Sim --> F[CheckoutState]
    F --> G[Validar endereço e CEP via ViaCEP]
    G --> H[POST /pedidos]
    H --> I[POST /pedidos/cobrar]
    I --> J[Xano processa a integração Asaas]
    J --> K[Exibir instruções/resultado do pagamento]
```

### 5.3 Gestão administrativa

```mermaid
flowchart TD
    A[Usuário acessa /admin] --> B[AuthState valida sessão e role]
    B --> C{role == admin?}
    C -- Não --> D[Bloquear acesso administrativo]
    C -- Sim --> E[AdminState carrega dados]
    E --> F[GET /produto]
    E --> G[GET /categoria]
    E --> H[GET /admin/pedidos]
    F --> I[Atualizar métricas e listas]
    G --> I
    H --> I
    I --> J{Ação administrativa}
    J --> K[CRUD de produto/categoria]
    J --> L[PATCH /pedidos/{id}: atualizar status]
    K --> M[Recarregar dados e métricas]
    L --> M
```

## 6. Estratégia de testes

Os testes estão em `tests/` e validam regras dos estados sem depender de uma sessão real do navegador:

| Suíte | Cobertura principal |
|---|---|
| `test_admin_state.py` | Acesso administrativo, payloads e operações de produto/categoria e status de pedido |
| `test_assistant_recommendation.py` | Regras de recomendação e respeito ao orçamento |
| `test_auth_modal_state.py` | Estado e transições da autenticação |
| `test_catalog_state.py` | Carregamento, busca e filtros do catálogo |
| `test_checkout_protection.py` | Proteção do checkout e comportamento para usuário não autenticado |
| `test_checkout_state.py` | Validação e processamento do estado de checkout |
| `test_orders_state.py` | Carregamento e representação de pedidos |
| `test_product_detail_state.py` | Parsing de produto, variações/imagens, estoque, frete e relacionados |

Para executar do diretório raiz:

```bash
PYTHONPATH=. python -m pytest -q
```

Os testes de estado não substituem testes de integração contra o Xano real. Contratos, permissões/preconditions, formas de resposta e credenciais de sandbox devem ser validados no ambiente de integração apropriado.

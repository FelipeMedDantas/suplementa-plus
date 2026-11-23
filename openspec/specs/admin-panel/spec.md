# admin-panel Specification

## Purpose

The administration panel lets authorized administrators manage the product catalog, categories, and orders through the existing Xano service while keeping administrative operations unavailable to ordinary users.

## Requirements

### Requirement: Proteger o painel administrativo
O sistema MUST permitir acesso às operações de `/admin` somente a sessões válidas cuja role Xano seja `admin`.

#### Scenario: Administrador autenticado abre o painel
- **WHEN** um utilizador autenticado com role `admin` abre `/admin`
- **THEN** o painel administrativo é apresentado e as requisições administrativas usam o token da sessão

#### Scenario: Utilizador comum ou visitante abre o painel
- **WHEN** um utilizador sem sessão válida ou com role diferente de `admin` abre `/admin`
- **THEN** o acesso às operações administrativas é negado e o utilizador é redirecionado para a loja

#### Scenario: Exibir acesso no menu da conta
- **WHEN** o menu da conta é apresentado
- **THEN** “Painel Admin” aponta para `/admin` somente quando a sessão autenticada tem role `admin`

### Requirement: Apresentar métricas administrativas
O painel MUST apresentar contagens de produtos e pedidos e o faturamento calculado a partir dos dados carregados do Xano.

#### Scenario: Calcular métricas do catálogo e pedidos
- **WHEN** produtos e pedidos são carregados com sucesso
- **THEN** as métricas mostram total de produtos, quantidade de produtos com estoque de zero a cinco unidades, total de pedidos e soma de `total` de todos os pedidos exceto os cancelados

### Requirement: Consultar e pesquisar produtos administráveis
O painel MUST obter produtos de `GET /produto`, com a mesma validação de lista direta usada pela vitrine, e permitir localizar produtos por texto e categoria.

#### Scenario: Carregar produtos para administração
- **WHEN** um administrador abre a aba Produtos
- **THEN** a interface lista os objetos de produto da lista retornada, com seus dados de categoria, incluindo `categoria_nome`, e as métricas de total e estoque refletem imediatamente essa lista

#### Scenario: Pesquisar ou filtrar produtos
- **WHEN** um administrador informa texto de busca ou seleciona uma categoria
- **THEN** a lista apresenta somente produtos correspondentes sem alterar os dados originais do serviço

#### Scenario: Exibir todas as categorias inicialmente
- **WHEN** o filtro de categoria está em “Todas as categorias”
- **THEN** a interface não restringe produtos por categoria, independentemente de o `categoria_id` ser recebido como número ou texto

#### Scenario: Alterar destaque rapidamente
- **WHEN** um administrador ativa ou desativa o destaque de um produto
- **THEN** o campo `destaque` é atualizado no Xano e a interface reflete o resultado confirmado

#### Scenario: Apresentar cards administrativos com espaçamento e ações consistentes
- **WHEN** produtos, categorias ou pedidos são apresentados em cards no painel
- **THEN** os cards têm espaçamento de 16 px entre si, respiro interno, botões de edição neutros e botões de exclusão em vermelho sutil; cards de produto apresentam a miniatura de `imagem_url` ou um fallback quando vazia

### Requirement: Criar e editar produtos
O painel MUST permitir criar e editar produtos usando os campos e formatos aceitos pelo Xano.

#### Scenario: Criar ou atualizar produto
- **WHEN** um administrador salva um produto válido
- **THEN** o sistema envia `Nome`, `marca`, `categoria_id`, `preco_base`, `estoque`, `objetivo_tag`, `variacoes`, `imagem_url`, `descricao`, `alertas_restricao`, `destaque` e `imagens_extras` para `POST /produto` ou `PATCH /produto/{produto_id}`

#### Scenario: Editar campos de lista e JSON
- **WHEN** um administrador edita objetivos, variações, alertas ou imagens extras
- **THEN** a interface permite manter os itens estruturados e envia `objetivo_tag` e `alertas_restricao` como listas JSON e `variacoes` como lista de objetos com `sabor`, `tamanho`, `preco` e `estoque`

#### Scenario: Rejeição ao salvar produto
- **WHEN** o Xano rejeita a criação ou edição de um produto
- **THEN** o painel informa o erro e não apresenta os dados não confirmados como salvos

#### Scenario: Atualizar a lista após mutação de produto
- **WHEN** a criação, edição ou exclusão de um produto é confirmada pelo Xano
- **THEN** o painel recarrega a lista pelo mesmo endpoint e parser usados pela vitrine antes de recalcular suas métricas

### Requirement: Excluir produtos com confirmação
O painel MUST exigir confirmação explícita antes de excluir um produto.

#### Scenario: Confirmar exclusão de produto
- **WHEN** o administrador confirma a exclusão de um produto
- **THEN** o sistema envia `DELETE /produto/{produto_id}` e remove o produto da lista após sucesso

#### Scenario: Cancelar exclusão de produto
- **WHEN** o administrador cancela a confirmação
- **THEN** nenhum pedido de exclusão é enviado e o produto permanece na lista

### Requirement: Gerenciar categorias
O painel MUST listar, criar, editar e excluir categorias usando `GET /categoria`, `POST /categoria`, `PATCH /categoria/{categoria_id}` e `DELETE /categoria/{categoria_id}`.

#### Scenario: Criar ou editar categoria
- **WHEN** o administrador salva uma categoria
- **THEN** o sistema envia `nome` e `descricao` ao endpoint de criação ou atualização correspondente e apresenta a alteração após confirmação

#### Scenario: Excluir categoria
- **WHEN** o administrador confirma a exclusão de uma categoria
- **THEN** o sistema envia `DELETE /categoria/{categoria_id}` e remove a categoria da lista após sucesso

#### Scenario: Cancelar exclusão de categoria
- **WHEN** o administrador cancela a confirmação de exclusão
- **THEN** nenhum pedido de exclusão é enviado e a categoria permanece na lista

### Requirement: Consultar e filtrar pedidos administrativos
O painel MUST obter os pedidos administrativos de `GET /admin/pedidos` e apresentar os campos retornados pelo serviço.

#### Scenario: Listar pedidos
- **WHEN** o administrador abre a aba Pedidos
- **THEN** cada pedido apresenta `id`, `created_at`, `user_nome`, `user_email`, `endereco_resumo`, `itens_json`, `total`, `forma_pagamento` e `status`

#### Scenario: Uma coleção administrativa falha ao carregar
- **WHEN** a consulta de produtos, categorias ou pedidos falha
- **THEN** as demais consultas continuam, os dados já carregados da coleção com falha são preservados e as métricas refletem as coleções disponíveis atualizadas

#### Scenario: Filtrar pedidos por status
- **WHEN** o administrador seleciona um status
- **THEN** a lista mostra somente pedidos com o status selecionado

### Requirement: Atualizar status de pedidos
O painel MUST permitir atualizar o status de um pedido para um dos estados aceitos pelo Xano.

#### Scenario: Alterar status de pedido
- **WHEN** o administrador seleciona `Aguardando Pagamento`, `Pago`, `Em Separação`, `Enviado`, `Entregue` ou `Cancelado`
- **THEN** o sistema envia `PATCH /pedidos/{pedidos_id}` com o novo `status` e atualiza a apresentação após sucesso

#### Scenario: Falha ao atualizar status
- **WHEN** o Xano rejeita a atualização do status
- **THEN** o painel informa o erro e mantém o status confirmado anteriormente

### Requirement: Informar carregamento e falhas administrativas
O painel MUST distinguir dados em carregamento, listas vazias e falhas de serviço.

#### Scenario: Serviço administrativo indisponível
- **WHEN** uma consulta ou mutação administrativa falha
- **THEN** a interface informa a falha e não representa dados ou alterações não confirmados como sucesso

#### Scenario: Lista administrativa vazia
- **WHEN** uma consulta bem-sucedida não retorna produtos, categorias ou pedidos
- **THEN** a aba correspondente apresenta um estado vazio, distinto de uma falha de carregamento

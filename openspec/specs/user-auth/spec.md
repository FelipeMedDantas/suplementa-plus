# user-auth Specification

## Purpose

A capacidade de autenticação mantém a sessão do utilizador entre carregamentos e comunica com os endpoints de autenticação já existentes no Xano, expondo identidade e perfil básico ao restante estado da aplicação.

## Requirements

### Requirement: Iniciar sessão com credenciais Xano
O sistema MUST autenticar credenciais por meio do endpoint Xano de login e disponibilizar o token e os dados básicos retornados para a sessão Reflex.

#### Scenario: Login com credenciais válidas
- **WHEN** o utilizador envia um e-mail e uma senha aceites pelo Xano
- **THEN** o sistema guarda o token de autenticação, carrega e-mail, nome e role retornados quando disponíveis, e limpa a senha do estado

#### Scenario: Login rejeitado pelo Xano
- **WHEN** o Xano rejeita as credenciais ou a resposta não contém um token válido
- **THEN** o sistema preenche `auth_error` e não estabelece uma nova sessão com a resposta inválida

#### Scenario: Serviço de autenticação indisponível
- **WHEN** a chamada de login falha por erro de conexão ou timeout
- **THEN** o sistema informa a falha em `auth_error` sem expor detalhes sensíveis da senha

### Requirement: Criar conta de cliente
O sistema MUST enviar os dados de cadastro ao endpoint Xano e criar novas contas com role `cliente`.

#### Scenario: Cadastro aceite
- **WHEN** o utilizador envia e-mail e senha válidos e o Xano aceita o cadastro
- **THEN** o sistema limpa a senha do estado e disponibiliza uma mensagem de sucesso sem iniciar sessão automaticamente

#### Scenario: Cadastro rejeitado
- **WHEN** o Xano rejeita o cadastro ou a requisição falha
- **THEN** o sistema preenche `auth_error` e não apresenta confirmação de cadastro concluído

### Requirement: Persistir e identificar a sessão
O sistema MUST persistir o token no armazenamento do navegador e considerar o utilizador autenticado quando houver um token não vazio.

#### Scenario: Token presente
- **WHEN** o estado contém um token não vazio
- **THEN** `is_logged_in` é verdadeiro e o token permanece disponível no navegador entre carregamentos

#### Scenario: Token ausente
- **WHEN** o estado não contém token ou ele está vazio
- **THEN** `is_logged_in` é falso

### Requirement: Validar sessão e carregar perfil
O sistema MUST validar o token no endpoint Xano `/auth/me` e atualizar os dados básicos de perfil quando a validação for bem-sucedida.

#### Scenario: Sessão válida
- **WHEN** o endpoint `/auth/me` aceita o token e retorna os dados do utilizador
- **THEN** o sistema atualiza e-mail, nome e role (`cliente` ou `admin`) conforme os dados válidos retornados

#### Scenario: Token expirado ou inválido
- **WHEN** o endpoint `/auth/me` retorna HTTP 401 ou 403
- **THEN** o sistema limpa token e dados do utilizador e informa que a sessão expirou em `auth_error`

#### Scenario: Falha temporária ao validar sessão
- **WHEN** a chamada a `/auth/me` falha por conexão, timeout ou erro de serviço
- **THEN** o sistema informa a falha em `auth_error` sem apagar um token que ainda não foi declarado inválido pelo Xano

### Requirement: Terminar sessão
O sistema MUST remover a sessão local e limpar os dados de autenticação do estado Reflex.

#### Scenario: Logout
- **WHEN** o utilizador solicita logout
- **THEN** o sistema remove o token persistido e redefine e-mail, senha, nome, role e mensagens de autenticação

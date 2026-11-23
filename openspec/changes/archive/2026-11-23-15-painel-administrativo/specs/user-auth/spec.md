# Spec Delta

## MODIFIED Requirements

### Requirement: Iniciar sessão com credenciais Xano
O sistema MUST autenticar credenciais por meio do endpoint Xano de login e disponibilizar o token e os dados básicos retornados para a sessão Reflex.

#### Scenario: Login com credenciais válidas
- **WHEN** o utilizador envia um e-mail e uma senha aceites pelo Xano
- **THEN** o sistema guarda o token de autenticação, carrega e-mail, nome e role (`admin` ou `user`) retornados quando disponíveis, e limpa a senha do estado

#### Scenario: Login rejeitado pelo Xano
- **WHEN** o Xano rejeita as credenciais ou a resposta não contém um token válido
- **THEN** o sistema preenche `auth_error` e não estabelece uma nova sessão com a resposta inválida

#### Scenario: Serviço de autenticação indisponível
- **WHEN** a chamada de login falha por erro de conexão ou timeout
- **THEN** o sistema informa a falha em `auth_error` sem expor detalhes sensíveis da senha

### Requirement: Criar conta de cliente
O sistema MUST enviar os dados de cadastro ao endpoint Xano e criar novas contas com role `user`.

#### Scenario: Cadastro aceite
- **WHEN** o utilizador envia e-mail e senha válidos e o Xano aceita o cadastro
- **THEN** o sistema limpa a senha do estado e disponibiliza uma mensagem de sucesso sem iniciar sessão automaticamente

#### Scenario: Cadastro rejeitado
- **WHEN** o Xano rejeita o cadastro ou a requisição falha
- **THEN** o sistema preenche `auth_error` e não apresenta confirmação de cadastro concluído

### Requirement: Validar sessão e carregar perfil
O sistema MUST validar o token no endpoint Xano `/auth/me` e atualizar os dados básicos de perfil quando a validação for bem-sucedida.

#### Scenario: Sessão válida
- **WHEN** o endpoint `/auth/me` aceita o token e retorna os dados do utilizador
- **THEN** o sistema atualiza e-mail, nome e role (`admin` ou `user`) conforme os dados válidos retornados

#### Scenario: Token expirado ou inválido
- **WHEN** o endpoint `/auth/me` retorna HTTP 401 ou 403
- **THEN** o sistema limpa token e dados do utilizador e informa que a sessão expirou em `auth_error`

#### Scenario: Falha temporária ao validar sessão
- **WHEN** a chamada a `/auth/me` falha por conexão, timeout ou erro de serviço
- **THEN** o sistema informa a falha em `auth_error` sem apagar um token que ainda não foi declarado inválido pelo Xano

### Requirement: Refletir a sessão autenticada no cabeçalho
O cabeçalho MUST exibir ações diferentes conforme a sessão autenticada do utilizador e sua role.

#### Scenario: Utilizador não autenticado
- **WHEN** não existe token de autenticação válido no estado
- **THEN** o cabeçalho apresenta o botão de entrar que abre o modal

#### Scenario: Utilizador autenticado
- **WHEN** o login é aceite e existe uma sessão autenticada
- **THEN** o cabeçalho oculta o botão de entrar e apresenta um menu de conta com ícone de utilizador e o nome do utilizador como acionador

#### Scenario: Abrir opções da conta
- **WHEN** o utilizador autenticado seleciona o nome no cabeçalho
- **THEN** um menu flutuante escuro apresenta a opção “Sair”, e apresenta “Painel Admin” apontando para `/admin` somente se a role for `admin`

#### Scenario: Terminar sessão pelo menu da conta
- **WHEN** o utilizador seleciona “Sair” no menu da conta
- **THEN** o sistema limpa a sessão e volta a apresentar o botão de entrar no cabeçalho

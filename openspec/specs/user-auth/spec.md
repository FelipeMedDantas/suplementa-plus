# user-auth Specification

## Purpose

A capacidade de autenticação mantém a sessão do utilizador entre carregamentos e comunica com os endpoints de autenticação já existentes no Xano, expondo identidade e perfil básico ao restante estado da aplicação.

## Requirements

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
- **THEN** o sistema atualiza e-mail, nome e role (`admin` ou `user`) conforme os dados válidos retornados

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

### Requirement: Disponibilizar autenticação num modal global
O sistema MUST permitir abrir e usar login ou cadastro num modal sobre o catálogo e o carrinho, sem navegar para rotas de formulário dedicadas.

#### Scenario: Abrir autenticação pelo cabeçalho
- **WHEN** o utilizador não autenticado seleciona o botão de conta no catálogo ou no carrinho
- **THEN** o sistema apresenta o modal sobre a página atual com fundo escurecido e desfocado

#### Scenario: Fechar o modal
- **WHEN** o utilizador seleciona o botão de fechar
- **THEN** o modal desaparece e a página atual permanece aberta

#### Scenario: Alternar entre formulários
- **WHEN** o utilizador escolhe cadastro ou volta para login no modal
- **THEN** o formulário muda entre login e cadastro sem navegar nem perder a página atual

### Requirement: Apresentar formulários de autenticação responsivos e acessíveis
O modal MUST aplicar a identidade escura e dourada e apresentar os campos adequados à operação selecionada.

#### Scenario: Formulário de login
- **WHEN** o utilizador abre o modal
- **THEN** vê campos de e-mail e senha, com a senha mascarada e a ação de entrar

#### Scenario: Formulário de cadastro
- **WHEN** o utilizador seleciona a opção de cadastro
- **THEN** vê campos de nome, e-mail, senha e confirmação de senha, com as senhas mascaradas

#### Scenario: Exibição em diferentes ecrãs
- **WHEN** o modal é exibido num ecrã desktop ou móvel
- **THEN** o card permanece centrado, responsivo e legível, com campos escuros, foco dourado e botão principal destacado

### Requirement: Informar o resultado de login e cadastro
O sistema MUST apresentar feedback acessível para tentativas de autenticação e confirmar visualmente um login aceite.

#### Scenario: Login com sucesso
- **WHEN** o Xano aceita o login e retorna um token válido
- **THEN** o sistema estabelece a sessão, fecha o modal e apresenta um toast “Login realizado com sucesso!”

#### Scenario: Login sem sucesso
- **WHEN** o Xano rejeita as credenciais ou a resposta é inválida
- **THEN** o modal permanece aberto e apresenta a mensagem de erro sem indicar sucesso

#### Scenario: Cadastro com senhas divergentes
- **WHEN** o utilizador submete o cadastro com senha e confirmação diferentes
- **THEN** o sistema apresenta “As senhas não coincidem” e não envia a requisição ao Xano

#### Scenario: Cadastro aceite
- **WHEN** o utilizador envia dados válidos e o Xano aceita o cadastro
- **THEN** o sistema confirma o cadastro, muda para a vista de login e não inicia sessão automaticamente

### Requirement: Refletir a sessão autenticada no cabeçalho
O cabeçalho MUST exibir ações diferentes conforme a sessão autenticada do utilizador.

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

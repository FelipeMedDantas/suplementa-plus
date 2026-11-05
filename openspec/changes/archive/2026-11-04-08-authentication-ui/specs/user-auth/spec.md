# Spec Delta

## ADDED Requirements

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
- **THEN** um menu flutuante escuro apresenta a opção “Sair”

#### Scenario: Terminar sessão pelo menu da conta
- **WHEN** o utilizador seleciona “Sair” no menu da conta
- **THEN** o sistema limpa a sessão e volta a apresentar o botão de entrar no cabeçalho

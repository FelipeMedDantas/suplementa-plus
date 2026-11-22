# account Specification

## Purpose

Oferece ao cliente autenticado um espaço para administrar endereços salvos e consultar áreas de conta, mantendo operações futuras claramente separadas do escopo atual.

## Requirements

### Requirement: Proteger o acesso ao painel do cliente
O sistema MUST exigir uma sessão autenticada para apresentar o painel do cliente e deve solicitar autenticação ao visitante que acessar a rota diretamente.

#### Scenario: Cliente autenticado abre a conta
- **WHEN** um utilizador com token de sessão acessa `/conta`
- **THEN** o sistema apresenta o painel do cliente com as abas de endereços, segurança e pedidos

#### Scenario: Visitante abre a conta
- **WHEN** um utilizador sem sessão acessa `/conta`
- **THEN** o sistema não apresenta os dados da conta e solicita login pela interface de autenticação existente

### Requirement: Apresentar acesso à conta no cabeçalho
O sistema MUST oferecer um acesso direto ao painel do cliente no cabeçalho quando houver uma sessão autenticada.

#### Scenario: Sessão autenticada no cabeçalho
- **WHEN** o cabeçalho é apresentado para um utilizador autenticado
- **THEN** existe um link “Minha Conta” que navega para `/conta`

### Requirement: Listar endereços salvos da conta
O sistema MUST consultar e apresentar os endereços associados à sessão autenticada.

#### Scenario: Conta possui endereços
- **WHEN** a aba “Meus Endereços” é carregada e o serviço retorna endereços para a sessão
- **THEN** cada endereço apresenta rua e número em destaque e bairro, cidade, estado e CEP como informações secundárias

#### Scenario: Conta sem endereços
- **WHEN** a aba “Meus Endereços” é carregada e o serviço retorna uma lista vazia
- **THEN** a interface informa “Nenhum endereço cadastrado”

#### Scenario: Falha ao consultar endereços
- **WHEN** o serviço rejeita a consulta, está indisponível ou retorna dados inválidos
- **THEN** a interface informa que não foi possível carregar os endereços sem apresentar dados como se a consulta tivesse sucesso

### Requirement: Excluir endereço salvo
O sistema MUST permitir ao cliente autenticado excluir um endereço salvo e atualizar a lista apenas após confirmação do serviço.

#### Scenario: Exclusão confirmada
- **WHEN** o serviço confirma a exclusão de um endereço
- **THEN** o endereço deixa de aparecer na lista e a interface confirma “Endereço removido!”

#### Scenario: Exclusão rejeitada ou indisponível
- **WHEN** o serviço rejeita a exclusão ou a requisição falha
- **THEN** o endereço permanece na lista e a interface apresenta uma mensagem de erro

### Requirement: Gerenciar a senha da conta
A aba de segurança MUST permitir a troca autenticada da senha após validar os campos e informar sucesso ou erro sem expor credenciais.

#### Scenario: Campos inválidos para troca de senha
- **WHEN** o cliente deixa um campo vazio, informa senhas diferentes ou uma nova senha com menos de seis caracteres
- **THEN** o sistema apresenta erro e não envia a solicitação ao Xano

#### Scenario: Troca de senha aceita
- **WHEN** os campos são válidos e o Xano responde HTTP 200 ao `POST /auth/change_password`
- **THEN** o sistema envia os campos da senha com autenticação Bearer, limpa os campos e confirma “Senha alterada com sucesso!”

#### Scenario: Troca de senha rejeitada
- **WHEN** o Xano rejeita a troca de senha ou a requisição falha
- **THEN** o sistema apresenta a mensagem de erro fornecida pela API, quando disponível, e mantém os campos para correção

### Requirement: Excluir conta com confirmação
A aba de segurança MUST exigir confirmação explícita antes da exclusão autenticada e só encerrar a sessão após resposta HTTP 200.

#### Scenario: Cliente confirma exclusão
- **WHEN** o cliente confirma a exclusão e o Xano responde HTTP 200 ao `DELETE /auth/delete_account`
- **THEN** o sistema envia a solicitação com autenticação Bearer, limpa sessão, endereços e carrinho, fecha o diálogo, informa “Sua conta foi excluída.” e redireciona para `/`

#### Scenario: Cliente cancela exclusão
- **WHEN** o cliente fecha ou cancela o diálogo de confirmação
- **THEN** a conta e a sessão permanecem inalteradas

#### Scenario: Exclusão rejeitada ou indisponível
- **WHEN** o Xano rejeita a exclusão ou a requisição falha
- **THEN** o sistema apresenta erro e preserva a sessão, endereços e carrinho

### Requirement: Apresentar abas futuras da conta
O painel MUST manter a área de pedidos informativa, sem executar pagamentos ou criar pedidos nesta onda.

#### Scenario: Aba de pedidos sem pedidos
- **WHEN** o cliente abre a aba “Meus Pedidos” sem pedidos disponíveis
- **THEN** a interface informa “Você ainda não realizou nenhum pedido.” e oferece navegação para a página inicial

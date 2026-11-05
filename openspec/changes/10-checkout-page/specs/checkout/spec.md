# Spec Delta

## MODIFIED Requirements

### Requirement: Exigir autenticação para iniciar checkout
O sistema MUST impedir o avanço do carrinho para o checkout quando não houver uma sessão autenticada e preservar o carrinho durante a autenticação. O acesso direto à rota de checkout também MUST exigir uma sessão.

#### Scenario: Visitante tenta iniciar checkout com itens
- **WHEN** um utilizador não autenticado tenta finalizar a compra com um ou mais itens no carrinho
- **THEN** o sistema apresenta o modal global de autenticação e um aviso para iniciar sessão ou criar conta, mantém os itens no carrinho e não navega para o checkout

#### Scenario: Utilizador autentica-se após bloqueio
- **WHEN** um visitante conclui login ou cadastro após o checkout ter sido bloqueado
- **THEN** o sistema não inicia o checkout automaticamente e permite que o utilizador retome a ação pelo botão do carrinho

#### Scenario: Utilizador autenticado inicia checkout
- **WHEN** um utilizador com sessão autenticada tenta finalizar a compra com itens no carrinho
- **THEN** o sistema mantém os itens no carrinho e navega para `/checkout`

#### Scenario: Carrinho vazio
- **WHEN** o utilizador tenta iniciar checkout sem itens no carrinho
- **THEN** o sistema informa que é necessário adicionar pelo menos um item e não abre o modal nem navega para o checkout

#### Scenario: Visitante acessa diretamente a rota de checkout
- **WHEN** um utilizador não autenticado abre `/checkout` diretamente
- **THEN** o sistema não apresenta o formulário ou permite avançar sem sessão e solicita autenticação

## ADDED Requirements

### Requirement: Apresentar formulário de checkout ao utilizador autenticado
O sistema MUST apresentar os dados da sessão e permitir que o utilizador autenticado informe o endereço de entrega.

#### Scenario: Dados da conta no formulário
- **WHEN** um utilizador autenticado abre o checkout
- **THEN** o formulário apresenta nome e e-mail da sessão em campos não editáveis

#### Scenario: Informar endereço de entrega
- **WHEN** o utilizador autenticado preenche os campos de endereço
- **THEN** o checkout mantém CEP, rua, número, complemento, bairro, cidade e estado no estado da página

#### Scenario: Salvar endereço selecionado
- **WHEN** o utilizador marca ou desmarca “Salvar endereço para a próxima compra”
- **THEN** a interface reflete a seleção sem afirmar que o endereço foi persistido

### Requirement: Preencher endereço a partir do CEP
O sistema MUST consultar o serviço ViaCEP pelo CEP informado e preencher os campos de endereço disponíveis quando a resposta indicar um CEP válido.

#### Scenario: CEP válido
- **WHEN** o serviço ViaCEP retorna um endereço válido para o CEP consultado
- **THEN** o sistema preenche rua, bairro, cidade e estado com os dados retornados

#### Scenario: CEP inválido ou inexistente
- **WHEN** o serviço ViaCEP indica que o CEP é inválido ou não encontrado
- **THEN** o sistema informa que não foi possível localizar o CEP e mantém os demais dados digitados

#### Scenario: Serviço ViaCEP indisponível
- **WHEN** a consulta ao serviço ViaCEP falha
- **THEN** o sistema informa que a consulta não foi concluída e permite que o utilizador preencha o endereço manualmente

### Requirement: Apresentar opções visuais de pagamento e resumo do pedido
O sistema MUST apresentar o total do carrinho e permitir selecionar uma das opções visuais de pagamento sem processar transação nesta etapa.

#### Scenario: Selecionar forma de pagamento
- **WHEN** o utilizador seleciona PIX ou cartão de crédito
- **THEN** a interface indica a opção selecionada e apresenta o rótulo “PIX - 5% OFF” sem efetuar cobrança

#### Scenario: Confirmar pedido simulado
- **WHEN** o utilizador seleciona “Finalizar Pedido”
- **THEN** o sistema apresenta a confirmação visual “Pedido gerado com sucesso!” sem criar pedido ou processar pagamento

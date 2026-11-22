# checkout Specification

## Purpose

Define as condições para avançar do carrinho à etapa de checkout, permitindo que visitantes mantenham itens no carrinho sem permitir que iniciem o checkout sem autenticação.

## Requirements

### Requirement: Permitir carrinho para visitantes
O sistema MUST permitir que utilizadores não autenticados adicionem e mantenham itens no carrinho sem iniciar sessão.

#### Scenario: Visitante adiciona produto ao carrinho
- **WHEN** um utilizador não autenticado adiciona um produto disponível ao carrinho
- **THEN** o produto permanece no carrinho sem exigir autenticação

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

### Requirement: Apresentar formulário de checkout ao utilizador autenticado
O sistema MUST apresentar os dados da sessão e permitir informar o endereço de entrega no checkout autenticado.

#### Scenario: Dados da conta no formulário
- **WHEN** um utilizador autenticado abre o checkout
- **THEN** o formulário apresenta nome e e-mail da sessão em campos não editáveis

#### Scenario: Informar endereço de entrega
- **WHEN** o utilizador autenticado preenche os campos de endereço
- **THEN** o checkout mantém CEP, rua, número, complemento, bairro, cidade e estado no estado da página

### Requirement: Preencher endereço a partir do CEP
O sistema MUST consultar o ViaCEP pelo CEP informado e preencher os dados de endereço disponíveis quando a resposta for válida.

#### Scenario: CEP válido
- **WHEN** o ViaCEP retorna um endereço válido para o CEP consultado
- **THEN** o sistema preenche rua, bairro, cidade e estado com os dados retornados

#### Scenario: CEP inválido ou inexistente
- **WHEN** o ViaCEP indica que o CEP é inválido ou não encontrado
- **THEN** o sistema informa que não foi possível localizar o CEP e mantém os demais dados digitados

#### Scenario: Serviço ViaCEP indisponível
- **WHEN** a consulta ao ViaCEP falha
- **THEN** o sistema informa que a consulta não foi concluída e permite o preenchimento manual do endereço

### Requirement: Salvar endereço do utilizador autenticado
O sistema MUST permitir que o utilizador autenticado salve explicitamente um endereço e informar se a operação falhar.

#### Scenario: Salvar endereço válido
- **WHEN** o utilizador solicita salvar um endereço válido durante uma sessão autenticada
- **THEN** o endereço fica associado à conta autenticada e a interface confirma o salvamento

#### Scenario: Falha ao salvar endereço
- **WHEN** o serviço de endereços rejeita a solicitação ou está indisponível
- **THEN** o sistema informa que não foi possível salvar o endereço e preserva os dados preenchidos no formulário

### Requirement: Listar e selecionar endereços salvos
O sistema MUST listar apenas os endereços disponíveis para a conta autenticada e permitir selecionar um para preencher o formulário.

#### Scenario: Conta possui endereços salvos
- **WHEN** o checkout carrega e a conta possui endereços salvos
- **THEN** a interface apresenta cada endereço e permite selecioná-lo para preencher os campos correspondentes

#### Scenario: Conta não possui endereços salvos
- **WHEN** o checkout carrega e a conta não possui endereços salvos
- **THEN** a interface apresenta a mensagem “Nenhum endereço salvo”

#### Scenario: Falha ao carregar endereços
- **WHEN** o serviço de endereços não responde com sucesso
- **THEN** o sistema informa a falha e mantém disponível o preenchimento manual do endereço

### Requirement: Apresentar opções de pagamento e calcular desconto PIX
O sistema MUST atualizar o resumo conforme o método de pagamento selecionado, sem processar transações.

#### Scenario: Selecionar PIX
- **WHEN** o utilizador seleciona PIX
- **THEN** o resumo apresenta o desconto de 5% sobre o subtotal e calcula o total como subtotal mais frete menos o desconto

#### Scenario: Selecionar cartão
- **WHEN** o utilizador seleciona cartão de crédito
- **THEN** o resumo não aplica desconto PIX e apresenta o total do carrinho com frete

#### Scenario: Opção de pagamento não processa transação
- **WHEN** o utilizador seleciona PIX ou cartão
- **THEN** o sistema apenas atualiza a apresentação do resumo, sem efetuar cobrança ou gerar pagamento

### Requirement: Finalizar pedido autenticado com pagamento
O sistema MUST validar os dados do checkout, persistir o pedido e solicitar uma cobrança autenticada antes de apresentar as instruções de pagamento.

#### Scenario: CPF inválido
- **WHEN** o cliente tenta finalizar com CPF que não possui exatamente 11 dígitos após remover caracteres não numéricos
- **THEN** o sistema informa a validação e não envia requisições para criar pedido ou cobrança

#### Scenario: Pedido e cobrança gerados
- **WHEN** o cliente autenticado informa endereço válido e CPF válido e os endpoints de pedido e cobrança respondem HTTP 200 com identificador e dados de pagamento utilizáveis
- **THEN** o sistema envia o pedido a `POST /pedidos`, envia `pedido_id` e CPF normalizado a `POST /pedidos/cobrar` com Bearer Token, limpa o carrinho e apresenta o modal de pagamento

#### Scenario: Exibir Pix ou fatura alternativa
- **WHEN** a cobrança retorna QR Code Pix e código Pix
- **THEN** o modal apresenta o QR Code e permite copiar o código; quando não há QR Code e existe `invoice_url`, apresenta um link para abrir a fatura em nova aba

#### Scenario: Pedido ou cobrança falha
- **WHEN** a criação do pedido ou da cobrança falha, retorna status diferente de HTTP 200 ou dados de pagamento inválidos
- **THEN** o sistema informa a falha, não abre o modal e preserva o carrinho e os dados de checkout

#### Scenario: Repetir geração da cobrança
- **WHEN** o pedido já foi criado, mas a cobrança falhou durante a sessão ativa do checkout
- **THEN** uma nova tentativa solicita a cobrança para o mesmo pedido sem criar outro pedido

#### Scenario: Finalizar com endereço incompleto
- **WHEN** o cliente tenta finalizar sem preencher algum campo obrigatório do endereço
- **THEN** o sistema informa os campos pendentes e mantém o carrinho

# Spec Delta

## REMOVED Requirements

### Requirement: Finalizar pedido de forma simulada
**Reason**: O checkout agora persiste pedidos e solicita a cobrança antes de concluir o fluxo de pagamento.
**Migration**: Finalizadores devem informar CPF válido e usar o fluxo autenticado de pedido e cobrança.

## ADDED Requirements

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

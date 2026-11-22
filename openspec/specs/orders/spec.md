# orders Specification

## Purpose

Permite registrar compras autenticadas, iniciar cobranças integradas ao Asaas e consultar o histórico de pedidos com acesso às faturas pendentes.

## Requirements

### Requirement: Persistir pedido autenticado
O sistema MUST registrar no Xano cada pedido válido do cliente autenticado, vinculando-o à conta identificada pelo token de autenticação.

#### Scenario: Pedido enviado ao Xano
- **WHEN** o cliente autenticado finaliza um checkout válido
- **THEN** o sistema envia `POST /pedidos` com o token de autenticação e os campos `endereco_resumo`, `itens_json`, `subtotal`, `desconto_pix`, `total` e `forma_pagamento`

#### Scenario: Conteúdo do pedido
- **WHEN** o pedido é enviado
- **THEN** `endereco_resumo` contém o endereço formatado, `itens_json` é um array com id, nome, variação, quantidade e preço unitário dos produtos, e os valores financeiros refletem o resumo apresentado no checkout

### Requirement: Preservar checkout quando o pedido não é registrado
O sistema MUST preservar o checkout até que o pedido seja registrado e a cobrança tenha dados de pagamento utilizáveis.

#### Scenario: Xano registra o pedido
- **WHEN** `POST /pedidos` responde HTTP 200 com um identificador válido
- **THEN** o sistema usa esse identificador para solicitar a cobrança e mantém o carrinho até receber dados de pagamento utilizáveis

#### Scenario: Xano rejeita ou não responde ao pedido
- **WHEN** a gravação do pedido falha ou retorna status diferente de HTTP 200
- **THEN** o sistema informa a falha e preserva o carrinho e os dados de checkout para nova tentativa

#### Scenario: Xano rejeita ou não responde à cobrança
- **WHEN** a geração da cobrança falha ou retorna status diferente de HTTP 200
- **THEN** o sistema informa a falha, não abre o modal e preserva o carrinho e os dados de checkout

#### Scenario: Xano gera cobrança utilizável
- **WHEN** o endpoint retorna QR Code Pix ou URL de fatura utilizável
- **THEN** o sistema limpa o carrinho e apresenta o modal com as instruções de pagamento

### Requirement: Carregar histórico autenticado
O sistema MUST consultar no Xano os pedidos da conta autenticada ao carregar o painel do cliente.

#### Scenario: Histórico carregado
- **WHEN** o cliente autenticado abre `/conta`
- **THEN** o sistema envia `GET /pedidos` com o token de autenticação e disponibiliza os pedidos retornados para a aba “Meus Pedidos”

#### Scenario: Falha ao consultar histórico
- **WHEN** a consulta retorna erro, falha de conexão ou dados inválidos
- **THEN** o sistema informa que não foi possível carregar os pedidos e não apresenta a falha como uma lista carregada com sucesso

### Requirement: Apresentar histórico de pedidos
O sistema MUST apresentar os pedidos retornados com seus dados de identificação, estado, pagamento, entrega, itens, total e ação de pagamento para faturas pendentes.

#### Scenario: Cliente possui pedidos
- **WHEN** o Xano retorna um ou mais pedidos válidos
- **THEN** cada cartão mostra o identificador precedido de `#`, data, status em badge dourado, forma de pagamento, endereço resumido, itens resumidos e total formatado em reais; pedidos ainda não pagos mostram “Aguardando Pagamento”

#### Scenario: Cliente não possui pedidos
- **WHEN** o Xano retorna uma lista vazia
- **THEN** a interface apresenta o estado vazio com uma ação para voltar à loja

#### Scenario: Fatura disponível para pedido pendente
- **WHEN** o histórico contém `invoice_url` não vazia e status pendente
- **THEN** o cartão do pedido apresenta “Pagar fatura” e abre a URL em nova aba

#### Scenario: Fatura indisponível ou pedido não pendente
- **WHEN** `invoice_url` é nula/vazia ou o pedido não está pendente
- **THEN** o sistema normaliza a URL para string vazia quando necessário e não apresenta a ação de pagamento

### Requirement: Gerar cobrança autenticada para o pedido
O sistema MUST solicitar a cobrança do pedido pelo endpoint autenticado do Xano e apresentar os dados de pagamento retornados.

#### Scenario: Cobrança solicitada para pedido válido
- **WHEN** o cliente autenticado finaliza um pedido com CPF contendo 11 dígitos
- **THEN** o sistema envia `POST /pedidos/cobrar` com `pedido_id`, CPF apenas com dígitos e Bearer Token

#### Scenario: Instruções Pix ou fatura retornadas
- **WHEN** a cobrança é criada e retorna QR Code Pix/código Pix ou uma URL de fatura
- **THEN** o sistema apresenta o QR Code e o código Pix copiável quando disponíveis, ou permite abrir a fatura em nova aba como alternativa

#### Scenario: Cobrança falha ou retorna dados inválidos
- **WHEN** o endpoint de cobrança falha, retorna status diferente de HTTP 200 ou não retorna dados Pix nem URL de fatura
- **THEN** o sistema informa a falha e preserva o carrinho e os dados de checkout

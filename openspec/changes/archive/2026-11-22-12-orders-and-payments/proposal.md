# Proposal

## Why

O checkout precisa persistir compras autenticadas e permitir que o cliente pague com segurança. Registrar pedidos no Xano, iniciar cobranças por meio da integração Asaas e exibir o histórico real dá continuidade ao fluxo de compra até a apresentação do pagamento.

## What Changes

- Registrar no Xano pedidos finalizados por clientes autenticados, incluindo endereço de entrega, itens, subtotal, desconto, total e forma de pagamento selecionada.
- Validar o CPF e, após registrar o pedido, solicitar a cobrança ao endpoint Xano integrado ao Asaas.
- Apresentar QR Code e código Pix quando disponíveis, com link de fatura como alternativa de pagamento; limpar o carrinho somente após receber dados de cobrança utilizáveis.
- Preservar carrinho e dados do checkout quando a gravação ou a geração da cobrança falhar.
- Consultar pedidos associados à sessão autenticada e apresentar seu histórico na aba “Meus Pedidos” em `/conta`, incluindo status, data, pagamento, entrega, itens e total.
- Exibir ação para pagar faturas de pedidos pendentes que possuam `invoice_url`.

## Capabilities

### New Capabilities
- `orders`: Persistência de pedidos autenticados e apresentação do histórico do cliente.

### Modified Capabilities
- `checkout`: Substituir a finalização simulada pela criação autenticada de pedido, mantendo validação do endereço e comportamento de falha.

## Impact

- `state.py`: integração com `POST /pedidos` no checkout e `GET /pedidos` no estado de conta.
- `projeto_suplementos/projeto_suplementos.py`: histórico real na aba “Meus Pedidos”.
- Xano: endpoints existentes `POST https://x8ki-letl-twmt.n7.xano.io/api:vForgZRM/pedidos` e `GET https://x8ki-letl-twmt.n7.xano.io/api:vForgZRM/pedidos`; o Bearer Token identifica a conta.
- Contrato de criação: `endereco_resumo` é texto formatado; `itens_json` é um array de objetos contendo os dados do item; `subtotal`, `desconto_pix`, `total` e `forma_pagamento` representam os valores selecionados no checkout.
- Xano inicia a cobrança integrada ao Asaas por `POST https://x8ki-letl-twmt.n7.xano.io/api:vForgZRM/pedidos/cobrar`, recebendo `pedido_id` e CPF com apenas dígitos; o token Bearer identifica o cliente.
- O retorno da cobrança fornece `pix_qr_code`, `pix_payload` e/ou `invoice_url`; o histórico permite abrir uma fatura pendente em nova aba.

# Tasks

## 1. Persistência no checkout

- [x] 1.1 Finalizar checkout autenticado: validar endereço e CPF, criar pedido com `POST /pedidos`, solicitar cobrança com `POST /pedidos/cobrar` usando o ID e CPF normalizado, exibir Pix/fatura e preservar carrinho em falhas; verificar os dois POSTs e erros por mocks e compilar `state.py`.

## 2. Histórico autenticado

- [x] 2.1 Carregar pedidos autenticados em `/conta` e normalizar `invoice_url` e `pode_pagar` conforme URL presente e status pendente; verificar lista vazia/preenchida, status pagos/pendentes, erro HTTP e payload inválido por mocks.
- [x] 2.2 Renderizar histórico e ação “Pagar fatura” em nova aba apenas para faturas pendentes, preservando o estado vazio; verificar construção da página e importação do app Reflex.

## 3. Validação integrada

- [x] 3.1 Validar os deltas e specs principais, compilar os módulos alterados e executar testes de checkout, autenticação e histórico de pedidos.

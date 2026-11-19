# Proposal

## Why

A Change 09 protege a navegação ao checkout, mas a rota precisa de uma etapa autenticada para informar e reutilizar endereços, revisar os valores e escolher uma forma de pagamento. O fluxo reduz a repetição de dados e apresenta o desconto PIX de modo transparente, sem introduzir cobrança ou criação real de pedidos.

## What Changes

- Criar a página responsiva `/checkout` para utilizadores autenticados, protegendo também o acesso direto à rota.
- Exibir nome e e-mail da sessão em campos não editáveis e manter o endereço informado no estado da página.
- Consultar CEP no ViaCEP e preencher os dados de endereço disponíveis.
- Permitir salvar endereço explicitamente no Xano e carregar os endereços do utilizador autenticado para seleção e preenchimento do formulário.
- Apresentar PIX e cartão como opções visuais; aplicar no resumo um desconto de 5% sobre o subtotal quando PIX estiver selecionado.
- Validar os campos obrigatórios ao finalizar, exibir confirmação e limpar o carrinho, sem criar pedido no backend ou processar pagamento.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `checkout`: acrescentar acesso autenticado à rota, formulário de endereço, consulta de CEP, persistência e seleção de endereços, cálculo do desconto PIX e confirmação simulada.

## Impact

- Estado Reflex em `state.py`, reutilizando autenticação e carrinho existentes.
- Página e componentes em `projeto_suplementos/projeto_suplementos.py`.
- Integração autenticada com o endpoint Xano `/enderecos` para salvar e listar endereços do utilizador; consulta pública de CEP pelo ViaCEP.
- Resumo do carrinho com desconto PIX calculado; sem cobrança, criação de pedido ou integração de pagamento.
- Testes direcionados para proteção, CEP, endereços, cálculo e finalização.

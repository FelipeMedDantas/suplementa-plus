# Proposal

## Why

A Change 09 protege a navegação ao checkout, mas a rota ainda não oferece uma etapa para informar endereço e selecionar uma forma de pagamento. Uma página de checkout integrada ao utilizador autenticado permitirá revisar os dados da compra e avançar num fluxo visual coerente antes de existir processamento real de pagamento.

## What Changes

- Criar a página `/checkout` para utilizadores autenticados, protegendo também o acesso direto à rota.
- Apresentar um formulário premium escuro com nome e e-mail preenchidos a partir da sessão e bloqueados para edição.
- Permitir informar o endereço, procurar CEP via ViaCEP e preencher rua, bairro, cidade e estado quando a resposta for válida.
- Apresentar a opção de salvar endereço como estado local da interface, sem persistência nesta etapa.
- Apresentar opções visuais de PIX com indicação de 5% de desconto e cartão de crédito.
- Exibir o resumo do pedido com os dados do carrinho e uma ação de confirmação que apresenta feedback visual, sem criar pedido nem processar pagamento.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `checkout`: acrescentar acesso autenticado à rota, formulário de endereço com consulta de CEP, seleção visual de pagamento e confirmação simulada.

## Impact

- Estado Reflex em `state.py`, estendendo o estado de autenticação/carrinho existente.
- Nova página e composição visual em `projeto_suplementos/projeto_suplementos.py`.
- Integração externa somente com consulta pública ViaCEP; sem alteração do Xano.
- Testes para proteção da rota, preenchimento de CEP, erro de consulta e confirmação simulada.
- Não haverá gravação de endereço, criação de pedido, processamento de pagamento nem cálculo efetivo de desconto PIX nesta Change.

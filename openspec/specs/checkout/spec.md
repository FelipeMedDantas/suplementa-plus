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
O sistema MUST impedir o avanço do carrinho para o checkout quando não houver uma sessão autenticada e preservar o carrinho durante a autenticação.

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

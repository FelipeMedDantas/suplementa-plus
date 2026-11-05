# Proposal

## Why

O estado de autenticação e os endpoints Xano já estão disponíveis, mas o fluxo de formulários precisa permanecer acessível sem retirar o utilizador do catálogo ou do carrinho. Um modal de autenticação unifica login e cadastro, e o pós-login deve confirmar o sucesso e refletir imediatamente a sessão no cabeçalho.

## What Changes

- Disponibilizar login e cadastro num modal global acessível no catálogo e no carrinho, sem rotas de formulário dedicadas.
- Aplicar a identidade premium escura e dourada ao modal responsivo, com overlay escurecido e desfocado.
- Incluir nome, e-mail, senha e confirmação de senha no cadastro, validando dados antes da chamada Xano.
- Apresentar um toast de sucesso após login aceite e atualizar o cabeçalho conforme o estado autenticado.
- Exibir saudação com o nome e ação de sair quando autenticado; manter o botão para abrir o modal quando não autenticado.
- Preservar os endpoints e as regras do Xano; não criar recuperação de senha nem autorização de operações administrativas no cliente.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `user-auth`: substituir páginas dedicadas por modal global e apresentar feedback e estado autenticado no cabeçalho.

## Impact

- `projeto_suplementos/projeto_suplementos.py`: modal de autenticação e cabeçalho condicional no catálogo e no carrinho.
- `state.py`: `AuthState` coordena visibilidade, formulários, feedback de login e logout.
- OpenSpec: delta da capacidade `user-auth`.
- Xano: sem alterações de endpoints; a UI invoca os handlers existentes.

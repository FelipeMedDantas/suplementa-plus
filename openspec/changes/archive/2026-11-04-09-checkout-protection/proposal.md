# Proposal

## Why

Atualmente, a ação principal do carrinho executa uma finalização simulada que limpa os itens e redireciona à página inicial, sem exigir autenticação. O checkout precisa respeitar a regra de negócio de permitir carrinho para visitantes, mas exigir sessão antes de avançar.

## What Changes

- Criar uma capacidade de checkout que exija autenticação para iniciar a etapa de checkout.
- Substituir a ação atual do botão “Finalizar compra” por um evento que preserve o carrinho, verifique se há itens e valide a sessão.
- Para visitantes com itens no carrinho, abrir o modal global de autenticação, apresentar aviso para iniciar sessão ou criar conta e impedir o redirecionamento.
- Para utilizadores autenticados com itens no carrinho, redirecionar para `/checkout`.
- Manter a validação atual para carrinho vazio.
- Não criar a página de checkout nesta Change; a rota `/checkout` deverá ser fornecida por uma implementação posterior.

## Capabilities

### New Capabilities

- `checkout`: controla o acesso à etapa de checkout a partir do carrinho, exigindo uma sessão autenticada e preservando itens durante a autenticação.

### Modified Capabilities

Nenhuma.

## Impact

- Estado Reflex do carrinho/autenticação em `state.py`.
- Botão “Finalizar compra” e montagem do modal global em `projeto_suplementos/projeto_suplementos.py`.
- Testes direcionados para carrinho vazio, visitante e utilizador autenticado.
- Não há alteração de API ou dependências. A rota de destino `/checkout` ainda não existe no projeto e fica explicitamente fora do escopo desta Change.

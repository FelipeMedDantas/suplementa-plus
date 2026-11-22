# Design

## Context

`AuthState` já persiste o token Xano e valida a sessão no endpoint `/auth/me`. `CheckoutState` reutiliza esse estado e consulta `/enderecos` com `httpx`; a nova área deve permanecer compatível com esse contrato, sem alterar o checkout existente. Veja [proposal.md](./proposal.md) e [specs/account/spec.md](./specs/account/spec.md) para motivação e comportamento esperado.

## Goals / Non-Goals

**Goals:**
- Isolar os dados de conta em um estado Reflex que herda a sessão existente.
- Fazer leitura e exclusão autenticadas e manter a lista consistente com as respostas do serviço.
- Apresentar navegação da conta responsiva com estilos já usados no app.

**Non-Goals:**
- Implementar alteração de senha, exclusão de usuário, pedidos reais ou processamento de pagamentos.
- Alterar os endpoints existentes de autenticação ou checkout.

## Decisions

- Criar `AccountState(AuthState)` em `state.py`, com sua própria lista de endereços e indicador de carregamento. Isso reaproveita o token persistido sem duplicar autenticação nem introduzir acoplamento ao formulário do `CheckoutState`.
- Usar `httpx.AsyncClient` com timeout e `Authorization: Bearer <token>` para `GET /enderecos` e `DELETE /enderecos/{id}`. A lista só será removida localmente após resposta de exclusão bem-sucedida; falhas e respostas inválidas geram feedback explícito.
- Validar a sessão no `on_load` da rota e apresentar o painel somente para sessão autenticada. Sem sessão, usar o modal de autenticação global existente e retornar o visitante à página inicial, pois não há rota dedicada de login.
- Usar abas com valores estáveis e conteúdo separado por capability. As áreas de segurança e pedidos são informativas nesta onda, evitando sugerir que operações indisponíveis já funcionam.
- Integrar “Minha Conta” ao menu de conta já existente no cabeçalho, apontando para `/conta`, preservando o layout responsivo e a ação de logout.

## Risks / Trade-offs

- [O Xano pode retornar campos de endereço ausentes ou com formatos inesperados] → Tratar a resposta de lista explicitamente e renderizar campos opcionais sem falhar.
- [A sessão pode expirar entre a validação e uma operação de endereço] → Preservar feedback de erro na operação e não remover endereço localmente sem confirmação.

## Migration Plan

Não há migração de dados nem dependência nova. Publicar a aplicação com os endpoints de endereços já disponíveis no Xano; rollback consiste em remover a rota e o estado desta change.

# Design

## Context

Veja [proposal.md](./proposal.md) para a motivação e [specs/checkout/spec.md](./specs/checkout/spec.md) para o contrato observável. `ProductState` contém o carrinho e os cálculos de resumo; `AuthState` herda de `ProductState` e contém `is_logged_in`, `show_modal` e `toggle_modal`. O botão de finalizar compra, em `resumo_carrinho()`, chama atualmente `ProductState.finalizar_compra`, que limpa o carrinho, apresenta uma confirmação simulada e redireciona para `/`. A página do carrinho já monta o modal global de autenticação. Não há página nem rota `/checkout` registada no aplicativo.

## Goals / Non-Goals

**Goals:**

- Fazer a decisão de acesso no servidor do estado, usando o estado compartilhado de carrinho e autenticação.
- Manter os itens e seleções do carrinho em ambos os ramos, permitindo que o utilizador retome o checkout depois de autenticar-se.
- Preservar a validação de carrinho vazio antes de solicitar autenticação.
- Validar a interação com testes unitários sem fazer chamadas ao Xano.

**Non-Goals:**

- Criar ou desenhar a página `/checkout`, processar pagamentos, criar pedidos ou alterar APIs do Xano.
- Alterar a regra de autenticação ou o fluxo de adicionar produtos ao carrinho.
- Tratar a existência de um token local como autorização para operações futuras fora desta decisão de navegação.

## Decisions

1. **Colocar `iniciar_checkout` em `AuthState`.** `AuthState` herda os campos e operações de carrinho de `ProductState`, além de possuir a sessão e o controle do modal. A alternativa de manter a decisão em `ProductState` exigiria acoplar o estado base à autenticação; a alternativa de duplicar o estado de sessão no carrinho poderia divergir do modal e do cabeçalho.

2. **Validar carrinho não vazio antes da autenticação.** Para um carrinho vazio, manter a mensagem de validação já usada no carrinho e não abrir o modal. Isso evita substituir uma validação de compra existente por um pedido de login sem itens.

3. **Bloquear visitantes sem limpar o carrinho.** Quando não houver sessão, abrir o modal global com `toggle_modal` e emitir o aviso solicitado; não redirecionar nem chamar a finalização simulada. Após login/cadastro, o utilizador inicia o checkout ao selecionar novamente o botão, sem avanço automático.

4. **Redirecionar sessões autenticadas a `/checkout`.** A ação do botão será ligada a `AuthState.iniciar_checkout`, substituindo `ProductState.finalizar_compra`. A finalização simulada continua fora do caminho desse botão e não deve apagar itens ou confirmar um pedido.

5. **Manter o destino fora desta Change.** A rota `/checkout` ainda não está registada. Criá-la foi explicitamente excluído do escopo; o redirecionamento será válido quando a página for fornecida por uma implementação posterior. A alternativa de adicionar um placeholder agora alteraria o escopo funcional sem definição de conteúdo de checkout.

## Risks / Trade-offs

- **A rota `/checkout` ainda não existe** → deixar essa dependência explícita; o redirecionamento está condicionado à implementação futura da página.
- **O token local pode estar expirado** → `is_logged_in` reflete a presença do token conforme o contrato atual; a validação de sessão continua responsabilidade do fluxo de autenticação e do destino protegido.
- **A ação de checkout poderia reutilizar a finalização simulada e apagar dados** → substituir o `on_click` do botão e testar que o novo evento preserva o carrinho em ambos os ramos.
- **A tentativa com carrinho vazio poderia abrir autenticação indevidamente** → executar a validação de vazio antes da decisão de sessão e cobrir o caso em teste.

## Migration Plan

1. Adicionar o evento de início de checkout a `AuthState`, sem remover a validação nem alterar outras operações do carrinho.
2. Ligar o botão do resumo do carrinho ao novo evento e manter o modal global montado na página.
3. Adicionar testes para carrinho vazio, visitante e sessão autenticada, confirmando a preservação do carrinho e os eventos emitidos.
4. Executar os testes direcionados, `reflex compile --dry`, validação OpenSpec e `git diff --check`.

Não há migração de dados ou mudança de API. Para rollback, restaurar a ligação do botão anterior e remover o evento e testes novos; o modal e o estado atual de autenticação permanecem inalterados.

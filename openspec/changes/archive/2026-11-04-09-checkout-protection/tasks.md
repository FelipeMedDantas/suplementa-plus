# Tasks

## 1. Evento de acesso ao checkout

- [x] 1.1 Implementar `AuthState.iniciar_checkout` com validação de carrinho vazio, abertura do modal e aviso para visitantes, redirecionamento para `/checkout` em sessão autenticada e preservação dos itens; verificar que cada ramo não modifica o carrinho.
- [x] 1.2 Adicionar testes unitários sem chamadas ao Xano para carrinho vazio, visitante e utilizador autenticado; verificar mensagem/modal/toast, destino do redirect e preservação do carrinho em cada cenário.

## 2. Integração no carrinho

- [x] 2.1 Ligar o botão “Finalizar compra” a `AuthState.iniciar_checkout` e manter o modal global acessível no carrinho; verificar que o botão não invoca a finalização simulada nem limpa o carrinho.
- [x] 2.2 Validar a interação no navegador para visitante e sessão autenticada, incluindo abertura do modal, aviso, ausência de navegação para visitante e redirect para `/checkout` para sessão autenticada; não criar conta real nem processar pedido.

## 3. Validação da Change

- [x] 3.1 Executar os testes direcionados, `reflex compile --dry`, `openspec validate "09-checkout-protection" --strict` e `git diff --check`; confirmar que a rota `/checkout` permanece uma dependência futura e não foi criada nesta Change.

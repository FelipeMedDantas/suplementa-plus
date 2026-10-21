# Tasks

## 1. Estado e regras do carrinho

- [x] 1.1 Criar helpers para validar preço base/preço de variação e construir uma linha com produto, imagem, variação, preço unitário e quantidade; verificar com testes para preço próprio, ausência de preço e preço inválido.
- [x] 1.2 Adicionar ao `ProductState` o carrinho em memória, a seleção da variação e os eventos para adicionar, remover e alterar quantidade; verificar com testes a inclusão sem variações, seleção obrigatória, acumulação de duplicados, variações separadas e quantidade mínima de uma unidade.
- [x] 1.3 Implementar propriedades derivadas do contador, subtotal das linhas, subtotal do pedido, frete e total; verificar com testes o frete econômico abaixo de R$ 300, no limite e acima dele, e o frete expresso em qualquer subtotal.

## 2. Interface e navegação

- [x] 2.1 Adicionar aos cards recomendados o seletor de variação quando aplicável e o botão de adicionar ao carrinho; verificar no navegador que não é possível adicionar sem selecionar uma opção e que a seleção correta é guardada.
- [x] 2.2 Adicionar à página inicial um acesso a `/carrinho` com contador de unidades e registar a página dedicada; verificar por navegação no navegador a rota, o contador e o retorno à página `/`.
- [x] 2.3 Apresentar na página do carrinho as linhas com imagem, produto, variação, preço, quantidade, controlos de quantidade/remoção e resumo do pedido com seleção de frete; verificar visualmente os estados preenchido e vazio e o recálculo após cada alteração.

## 3. Finalização e integração

- [x] 3.1 Implementar a finalização simulada para carrinho preenchido e bloquear a ação com carrinho vazio; verificar com testes que o carrinho é limpo, que a confirmação é apresentada e que não há chamadas de pagamento ou gravação de pedido no Xano.
- [x] 3.2 Executar o fluxo integrado no navegador — adicionar uma recomendação com variação, ajustar quantidade, alternar modalidade de frete e finalizar — e confirmar navegação, valores, mensagem de sucesso e estado vazio após o retorno a `/`.

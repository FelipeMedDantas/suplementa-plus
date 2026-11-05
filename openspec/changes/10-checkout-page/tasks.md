# Tasks

## 1. Estado e consulta de CEP

- [ ] 1.1 Criar `CheckoutState` com os campos de endereço e `salvar_endereco`, integrado ao estado autenticado e ao carrinho; verificar os valores iniciais e que os totais permanecem derivados do carrinho existente.
- [ ] 1.2 Implementar consulta assíncrona ViaCEP com validação do CEP, timeout e tratamento de CEP inexistente, resposta inválida e falha de rede; adicionar testes sem chamadas reais que confirmem preenchimento e preservação dos dados digitados em erro.

## 2. Página protegida e formulário

- [ ] 2.1 Criar a página responsiva `/checkout` e protegê-la contra acesso direto sem sessão, solicitando autenticação sem expor o formulário; verificar o registo da rota e o comportamento autenticado e não autenticado.
- [ ] 2.2 Criar o formulário escuro e dourado com nome/e-mail não editáveis, endereço ligado ao estado, busca de CEP no blur e checkbox de salvar endereço apenas local; verificar ligação dos campos e ausência de persistência.

## 3. Pagamento e resumo

- [ ] 3.1 Apresentar opções visuais de PIX e cartão, resumo baseado no carrinho e ação “Finalizar Pedido” com toast de sucesso; adicionar teste que confirme que a seleção não calcula desconto nem cria pedido, processa pagamento ou limpa o carrinho.
- [ ] 3.2 Validar layout vertical em mobile e duas colunas em desktop, consulta de CEP e interação da confirmação no navegador sem criar conta ou transação real; registrar qualquer limitação externa do ViaCEP.

## 4. Validação da Change

- [ ] 4.1 Executar testes direcionados, `reflex compile --dry`, `openspec validate "10-checkout-page" --strict` e `git diff --check`; confirmar que não foram adicionadas dependências nem persistência de endereço/pagamento.

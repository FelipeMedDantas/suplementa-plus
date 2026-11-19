# Tasks

## 1. Estado e serviços de endereço

- [x] 1.1 Verificar o estado de checkout, campos obrigatórios e totais derivados do carrinho; cobrir valores iniciais e cálculo com testes sem chamadas de rede.
- [x] 1.2 Cobrir ViaCEP com testes mockados para CEP válido, inválido/inexistente, resposta malformada e falha de rede, confirmando o preenchimento e a preservação dos dados digitados em erro.
- [x] 1.3 Cobrir carregamento, seleção e salvamento de endereços com HTTP mockado; verificar Bearer token, associação ao utilizador, payload completo, resposta vazia/erro e manutenção do formulário em falha.

## 2. Página protegida e formulário

- [x] 2.1 Verificar o registo de `/checkout`, proteção para visitante e carregamento de sessão/endereço; confirmar no componente que o formulário só aparece autenticado.
- [x] 2.2 Validar campos de conta bloqueados, campos de endereço ligados ao estado, busca de CEP no blur, cards selecionáveis e botão explícito “Salvar este Endereço”; confirmar breakpoints para coluna única no mobile e duas colunas no desktop.

## 3. Resumo e confirmação

- [x] 3.1 Cobrir seleção de PIX e cartão e verificar que 5% de desconto incide apenas sobre o subtotal PIX, que o total inclui frete e que cartão não recebe desconto.
- [x] 3.2 Cobrir validação de endereço e finalização simulada; confirmar toast e limpeza do carrinho em sucesso, manutenção do carrinho em erro e ausência de criação de pedido ou chamada de pagamento.

## 4. Validação da Change

- [x] 4.1 Executar os testes direcionados, `reflex compile --dry`, `openspec validate "10-checkout-page" --strict` e `git diff --check`; confirmar que não foi adicionada dependência e registar eventual indisponibilidade externa do ViaCEP.

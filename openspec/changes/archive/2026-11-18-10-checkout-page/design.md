# Design

## Context

Veja [proposal.md](./proposal.md) e [specs/checkout/spec.md](./specs/checkout/spec.md). `AuthState` herda `ProductState`, reunindo sessão e carrinho. O checkout usa `CheckoutState` derivado de `AuthState`, a rota `/checkout` e os componentes no módulo principal da aplicação. O endpoint Xano `/enderecos` exige Bearer token; ViaCEP é uma consulta pública.

## Goals / Non-Goals

**Goals:**

- Reutilizar sessão, perfil, carrinho e os totais já derivados do carrinho.
- Restringir a página e as chamadas de endereços a uma sessão autenticada.
- Separar a ação explícita de persistir endereço da confirmação simulada do checkout.
- Fazer a consulta de CEP de forma assíncrona, com timeout e fallback para preenchimento manual.
- Atualizar desconto e total de forma reativa ao método de pagamento.

**Non-Goals:**

- Criar ou persistir um pedido, cobrar cartão ou iniciar pagamento PIX.
- Alterar catálogo, comportamento do carrinho ou outros endpoints Xano.
- Persistir endereço automaticamente durante a finalização.

## Decisions

1. **Derivar `CheckoutState` de `AuthState`.** Isso reutiliza token, identificador do utilizador e carrinho sem replicar estado. Campos editáveis do endereço e endereços recuperados ficam no estado de checkout.

2. **Proteger a rota e carregar dados no ciclo de entrada.** A página só apresenta o formulário quando a sessão está autenticada. Ao carregar a rota, validar a sessão e, com token disponível, consultar os endereços; visitantes recebem a opção de iniciar autenticação sem ver o formulário.

3. **Separar salvamento e finalização.** O botão “Salvar este Endereço” valida os campos e envia um POST assíncrono ao endpoint `/enderecos`, incluindo os campos do endereço e o identificador da conta, com Bearer token. Erros de rede ou HTTP são apresentados sem limpar o formulário. O Xano deve validar a associação com o utilizador autenticado e limitar a listagem aos endereços dessa conta; o ID enviado pelo cliente não substitui essa validação.

4. **Carregar e selecionar endereços salvos.** Um GET autenticado ao mesmo endpoint carrega a lista para o estado. Cards exibem os dados e selecioná-los copia os campos do endereço para o formulário. Falhas de carregamento informam o utilizador e preservam a alternativa de preenchimento manual.

5. **Consultar ViaCEP sem bloquear o estado.** Usar o cliente de requisições existente fora do loop de eventos, aplicar timeout e validar resposta JSON, CEP inexistente e falhas de transporte. Atualizar apenas os dados fornecidos pela resposta, preservando dados já preenchidos quando campos estiverem ausentes.

6. **Calcular o desconto de forma derivada.** O método de pagamento começa em cartão. Uma variável calculada aplica 5% sobre o subtotal apenas para PIX; o total é subtotal mais frete menos o desconto. A seleção não chama APIs de pagamento.

7. **Manter a finalização simulada.** “Finalizar Pedido” valida o endereço, limpa o carrinho e exibe a confirmação definida na especificação. Não faz POST de pedido, não inicia pagamento e não deve chamar a ação separada de salvar endereço.

## Risks / Trade-offs

- **Token ainda não hidratado ou expirado** → validar sessão no carregamento e apresentar erros explícitos; não exibir dados salvos sem resposta autenticada.
- **Endpoint Xano pode não restringir automaticamente os registos ao utilizador** → exigir validação de propriedade no backend em leitura e gravação; não confiar apenas no `user_id` enviado pelo cliente.
- **ViaCEP indisponível ou com campos incompletos** → manter os dados digitados e permitir preenchimento manual.
- **Rótulo de desconto pode sugerir cobrança final** → apresentar o desconto no resumo, mas manter explícito que nenhum pagamento é processado.
- **Limpeza do carrinho sem pedido real** → tratar a confirmação como simulação de interface, conforme o escopo desta etapa.

## Migration Plan

1. Adicionar estado e chamadas autenticadas para carregar, selecionar e salvar endereços.
2. Integrar cards e ação explícita de salvamento no formulário.
3. Adicionar cálculo PIX reativo e validar endereço antes da confirmação simulada.
4. Cobrir os casos com testes mockados, compilar o app e validar a change.

Não há migração de dados nem processamento financeiro. Não é necessário adicionar dependências ao manifesto. Para rollback, remover a UI e os handlers de endereços e desconto; autenticação e carrinho continuam independentes.

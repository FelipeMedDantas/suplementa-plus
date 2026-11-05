# Design

## Context

Veja [proposal.md](./proposal.md) e [specs/checkout/spec.md](./specs/checkout/spec.md). `AuthState` herda `ProductState`, portanto já reúne autenticação, perfil e carrinho; o aplicativo regista atualmente apenas a Home e `/carrinho`. O módulo de estado importa `requests`, e o manifesto declara Reflex. O checkout iniciado no carrinho agora redireciona para `/checkout`, mas a rota e o formulário ainda não estão registados.

## Goals / Non-Goals

**Goals:**

- Reutilizar o estado de sessão e carrinho, sem duplicar dados de utilizador nem totais.
- Evitar que utilizadores sem sessão vejam ou usem o formulário, inclusive ao abrir a rota diretamente.
- Fazer a consulta de CEP sem bloquear o loop de eventos do estado e sem introduzir dependência externa adicional.
- Manter pagamento, salvamento de endereço e confirmação explicitamente simulados.

**Non-Goals:**

- Persistir endereço, criar pedido, aplicar desconto de pagamento, cobrar cartão ou gerar cobrança PIX.
- Alterar endpoints Xano ou modificar o comportamento de adicionar itens ao carrinho.
- Criar novos módulos de estado ou componentes de UI fora das páginas e arquivos existentes.

## Decisions

1. **Derivar `CheckoutState` de `AuthState`.** Isso reutiliza as variáveis de sessão, o carrinho e o resumo financeiro já existentes. Um estado independente exigiria sincronizar essas informações entre estados Reflex e poderia divergir do carrinho atual.

2. **Controlar o acesso na página e no estado.** A rota será registada para `/checkout`; a página condiciona a apresentação do formulário a uma sessão autenticada e solicita autenticação a visitantes, inclusive em carregamento direto. A decisão de acesso não depende apenas de esconder o botão no carrinho.

3. **Consultar ViaCEP por meio da biblioteca de requisições existente.** O handler assíncrono executa a chamada bloqueante fora do loop de eventos, aplica timeout e valida o formato/resultado antes de atualizar endereço. Isso evita instalar `httpx` sem necessidade; mensagens de erro permitem preenchimento manual sem descartar os dados já inseridos.

4. **Manter o formulário declarativo no módulo da aplicação.** Usar componentes base do Reflex, estilo escuro e dourado existente, coluna única em mobile e duas áreas em desktop. Nome e e-mail vêm de `AuthState`; os campos são desativados para impedir edição.

5. **Reaproveitar o resumo calculado pelo carrinho e tratar PIX/pedido como apresentação.** O resumo usará subtotal, frete e total existentes. A seleção do PIX mostra o rótulo “5% OFF”, mas não recalcula o total; “Finalizar Pedido” apenas apresenta o toast solicitado. Persistência, transação e pedido real permanecem fora desta etapa.

6. **Manter “Salvar endereço” apenas no estado de tela.** O controlo é ligado a um booleano de estado, sem armazenar dados em LocalStorage ou enviá-los ao Xano, pois não há contrato de persistência nesta mudança.

## Risks / Trade-offs

- **O token do navegador pode estar expirado ou ainda não hidratado** → usar a validação de sessão existente quando disponível e não expor operações reais de pedido; cobrir a proteção de rota em teste.
- **ViaCEP pode estar indisponível ou retornar dados incompletos** → validar o retorno, preservar campos digitados e permitir preenchimento manual.
- **O rótulo PIX pode sugerir desconto já calculado** → deixar claro na interface e nos testes que a opção é apenas visual nesta etapa e não muda o total.
- **O toast simulado pode parecer uma compra concluída** → manter a mensagem exatamente como retorno visual, sem limpar carrinho, persistir pedido ou chamar APIs de pagamento.

## Migration Plan

1. Implementar os campos e handlers de endereço, proteção de sessão e consulta ViaCEP em `CheckoutState`.
2. Compor a página responsiva no módulo Reflex atual e registá-la em `/checkout`.
3. Adicionar testes para CEP válido, CEP inválido, falha de rede, proteção de rota, dados da sessão e confirmação sem efeitos de pedido.
4. Executar testes direcionados, `reflex compile --dry`, validação OpenSpec estrita e `git diff --check`.

Não há migração de dados nem alteração do Xano. Para rollback, remover a rota e a composição do checkout e o estado específico; os estados de carrinho e autenticação permanecem inalterados.

# Design

## Context

O catálogo e as recomendações são carregados pelo `ProductState` em `state.py`; a interface principal e o registo da página inicial estão em `projeto_suplementos/projeto_suplementos.py`. Ainda não existe estado de carrinho nem integração de checkout. Os produtos incluem `id`, `nome`, `preco_base`, `imagem_url`/`imagem` e `variacoes`; o formato de variações já é tratado como lista de opções com campos como `sabor`, `nome`, `tamanho` e, quando aplicável, `preco`.

Ver `proposal.md` para a motivação e `specs/assistant/spec.md` para os contratos funcionais.

## Goals / Non-Goals

**Goals:**

- Manter os itens e a modalidade de frete no estado Reflex da sessão, sem gravá-los no Xano.
- Permitir selecionar uma variação e preservar no carrinho os dados necessários para apresentar e calcular cada linha.
- Manter os cálculos monetários consistentes e atualizar o resumo sempre que o carrinho ou o frete mudar.
- Adicionar uma rota Reflex para o carrinho sem alterar o fluxo atual de carregamento do catálogo e de recomendações.

**Non-Goals:**

- Integrar gateway de pagamento, criar pedidos no Xano, persistir o carrinho ou reservar estoque.
- Alterar o algoritmo de recomendação ou o contrato dos endpoints do catálogo.
- Implementar endereços, cupões, impostos ou cálculo de frete por localização.

## Decisions

1. **Carrinho como estado da sessão Reflex.** Acrescentar a lista `carrinho` e a modalidade de frete ao estado já utilizado pela aplicação. O estado do Reflex isola os dados por sessão; não usar variáveis globais partilhadas entre utilizadores nem armazenamento no Xano. Esta opção satisfaz o requisito de memória e evita introduzir persistência ou novas dependências.

2. **Snapshot explícito por linha do carrinho.** Ao adicionar, guardar `id`, nome, imagem, preço unitário, quantidade e a opção de variação selecionada (incluindo os seus dados necessários para a apresentação). Assim, alterar o formulário ou a recomendação não altera itens já adicionados. Se uma variação tiver `preco`, usar esse valor; se o campo estiver ausente, usar `preco_base`. Um preço presente mas inválido deve impedir a inclusão e apresentar erro, em vez de produzir um total enganador.

3. **Identidade e duplicidade por produto e variação.** A chave lógica de uma linha é o `id` do produto junto com a variação selecionada; para produtos sem opções, a variação é vazia. Uma inclusão repetida incrementa a quantidade, enquanto variações distintas permanecem em linhas separadas. O contador do cabeçalho soma unidades, não linhas. A ação de diminuir quantidade mantém o mínimo em uma unidade; a remoção é uma ação separada.

4. **Cálculos monetários em `Decimal`.** Derivar subtotal de cada linha como preço unitário vezes quantidade; somar linhas para o subtotal do pedido e calcular o frete a partir desse subtotal. O frete econômico custa R$ 18 para subtotal abaixo de R$ 300 e passa a R$ 0 a partir de R$ 300, inclusive. O expresso custa sempre R$ 30. O total é subtotal mais frete. Manter valores internos como strings decimais ou valores `Decimal` serializáveis adequadamente pelo estado e formatar BRL apenas na apresentação.

5. **Rota no módulo Reflex que já regista a página inicial.** Criar a página de carrinho junto de `index()` em `projeto_suplementos/projeto_suplementos.py` e registá-la em `app` com o caminho `/carrinho`, seguindo o padrão existente de `app.add_page`. Ligar a navegação do cabeçalho e da página a essa rota e manter `/` como retorno ao assistente.

6. **Checkout estritamente simulado.** A ação de finalizar deve rejeitar carrinho vazio. Com linhas, guardar uma mensagem de sucesso visível na página inicial, limpar linhas e valores associados e redirecionar para `/`. Não chamar o Xano nem serviços de pagamento. Esta opção cumpre o fluxo solicitado sem dar a entender que ocorreu uma compra real.

7. **Testes de cálculo isolados da interface.** Cobrir identidade de linha, validação/preço de variação, duplicidade, quantidades, subtotal, limiar exato do frete, frete expresso, isolamento do estado e checkout. A camada visual deve ainda ser verificada no navegador para seleção obrigatória, atualização do resumo e navegação.

## Risks / Trade-offs

- [O catálogo pode mudar ou o estoque pode acabar depois da inclusão] → O carrinho usa um snapshot e o checkout não reserva estoque; deixar claro que a finalização é simulada e revalidar disponibilidade numa futura integração de pedidos.
- [Valores monetários do Xano podem chegar em formatos diferentes] → Validar preços antes de adicionar; não aceitar valores não finitos, negativos ou malformados e apresentar erro ao utilizador.
- [A sessão Reflex pode terminar ou a aplicação reiniciar] → O carrinho em memória será perdido; comunicar essa limitação e tratar persistência como trabalho futuro fora desta mudança.
- [A forma das opções de variação pode não ser uniforme em todos os produtos] → Inspecionar os dados reais disponíveis no teste de implementação e apresentar apenas opções válidas; não permitir adicionar quando existem opções mas nenhuma pode ser selecionada.

## Migration Plan

Não há migração de dados nem alteração de endpoints. Implementar estado, eventos e apresentação; registar `/carrinho`; executar testes automatizados e verificação visual dos fluxos. Para rollback, remover a rota e os componentes/eventos de carrinho e reverter a extensão do estado, sem necessidade de restaurar dados persistentes.

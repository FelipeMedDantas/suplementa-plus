# Spec Delta

## ADDED Requirements

### Requirement: REQ-08 - Adicionar recomendações ao carrinho
O sistema SHALL permitir adicionar ao carrinho um produto recomendado, preservando a variação escolhida e o preço unitário aplicável.

#### Scenario: Adicionar produto sem variações
- **WHEN** o utilizador adiciona um produto recomendado que não possui opções de variação
- **THEN** o sistema adiciona uma unidade com o preço `preco_base` e sem variação selecionada

#### Scenario: Exigir escolha de variação
- **WHEN** o utilizador tenta adicionar um produto que possui opções sem selecionar uma delas
- **THEN** o sistema não adiciona o produto e informa que é necessário escolher uma variação

#### Scenario: Aplicar o preço da variação
- **WHEN** o utilizador adiciona uma variação cujo JSON contém um preço próprio
- **THEN** o sistema guarda a variação escolhida e usa esse preço como preço unitário do item

#### Scenario: Usar preço base quando a variação não tem preço
- **WHEN** o utilizador adiciona uma variação sem preço próprio informado
- **THEN** o sistema guarda a variação escolhida e usa o `preco_base` do produto como preço unitário

### Requirement: REQ-09 - Gerir itens e quantidades do carrinho
O sistema SHALL manter os itens do carrinho em memória por utilizador e identificar cada linha pela combinação do produto e da variação escolhida.

#### Scenario: Somar inclusão duplicada
- **WHEN** o utilizador adiciona novamente o mesmo produto com a mesma variação
- **THEN** o sistema incrementa a quantidade da linha existente em vez de criar uma linha duplicada

#### Scenario: Manter variações distintas em linhas separadas
- **WHEN** o utilizador adiciona o mesmo produto com uma variação diferente
- **THEN** o sistema cria uma linha separada para essa variação

#### Scenario: Alterar a quantidade
- **WHEN** o utilizador aumenta ou diminui a quantidade de uma linha
- **THEN** o sistema atualiza a quantidade e o subtotal dessa linha, sem permitir quantidade inferior a uma unidade

#### Scenario: Remover item
- **WHEN** o utilizador solicita a remoção de uma linha do carrinho
- **THEN** o sistema remove essa linha e atualiza os valores e a quantidade total apresentados

#### Scenario: Isolar carrinhos por utilizador
- **WHEN** utilizadores diferentes acedem ao sistema simultaneamente
- **THEN** cada utilizador vê e altera apenas o carrinho da sua própria sessão

### Requirement: REQ-10 - Consultar e navegar no carrinho
O sistema SHALL disponibilizar uma página dedicada em `/carrinho` com as linhas e os valores atuais do carrinho.

#### Scenario: Consultar carrinho preenchido
- **WHEN** o utilizador abre `/carrinho` com itens adicionados
- **THEN** a página apresenta imagem, nome, variação, preço unitário, quantidade e subtotal de cada linha

#### Scenario: Consultar carrinho vazio
- **WHEN** o utilizador abre `/carrinho` sem itens
- **THEN** a página informa que o carrinho está vazio e não apresenta um resumo com valores de compra positivos

#### Scenario: Regressar ao assistente
- **WHEN** o utilizador aciona a opção para voltar ao assistente
- **THEN** o sistema navega para a página inicial `/`

### Requirement: REQ-11 - Apresentar resumo e modalidades de frete
O sistema SHALL calcular o subtotal como a soma dos subtotais das linhas e apresentar a modalidade de frete, o respetivo custo e o total do pedido.

#### Scenario: Calcular frete econômico abaixo do limite
- **WHEN** o utilizador seleciona o frete econômico e o subtotal é inferior a R$ 300
- **THEN** o sistema apresenta frete de R$ 18 e total igual ao subtotal acrescido de R$ 18

#### Scenario: Aplicar frete econômico grátis no limite
- **WHEN** o utilizador seleciona o frete econômico e o subtotal é igual ou superior a R$ 300
- **THEN** o sistema apresenta frete grátis e total igual ao subtotal

#### Scenario: Calcular frete expresso
- **WHEN** o utilizador seleciona o frete expresso, independentemente do subtotal
- **THEN** o sistema apresenta frete de R$ 30 e total igual ao subtotal acrescido de R$ 30

#### Scenario: Recalcular valores após alterações
- **WHEN** o utilizador altera itens, quantidades ou modalidade de frete
- **THEN** o sistema atualiza os subtotais, o custo do frete e o total com base nos valores atuais

#### Scenario: Apresentar contador de unidades
- **WHEN** o carrinho contém uma ou mais unidades
- **THEN** o indicador de carrinho apresenta a soma das quantidades de todas as linhas

### Requirement: REQ-12 - Finalizar compra simulada
O sistema SHALL oferecer uma finalização simulada que não efetua pagamento nem grava um pedido no Xano.

#### Scenario: Finalizar pedido com itens
- **WHEN** o utilizador aciona “Finalizar Compra” com o carrinho preenchido
- **THEN** o sistema limpa o carrinho, informa “Pedido finalizado com sucesso!” e navega para `/`

#### Scenario: Impedir finalização de carrinho vazio
- **WHEN** o carrinho está vazio
- **THEN** o sistema não finaliza a compra nem apresenta uma confirmação de pedido concluído

#### Scenario: Não criar pedido persistente
- **WHEN** a finalização simulada é concluída
- **THEN** o sistema não envia uma transação de pagamento nem cria ou persiste um pedido no Xano

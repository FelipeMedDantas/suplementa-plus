# Spec: Assistente Inteligente Suplementa+

## Purpose

O assistente permite ao utilizador indicar dados do perfil, escolher um objetivo de suplementação e receber uma recomendação de produtos em estoque que respeite o orçamento máximo informado.

## Requirements

### Requirement: Coleta de dados do perfil
O assistente MUST solicitar o peso em quilogramas e a altura em centímetros como dados do perfil do utilizador.

#### Scenario: Informar dados biométricos
- **WHEN** o utilizador preenche o perfil do assistente
- **THEN** o sistema solicita e recebe peso em quilogramas e altura em centímetros

### Requirement: REQ-01 - Seleção de objetivo e orçamento
O assistente MUST permitir selecionar um objetivo não vazio presente em `objetivo_tags` (lista JSON) de produtos em estoque e informar um orçamento máximo positivo antes de gerar uma recomendação.

#### Scenario: Objetivos disponíveis no catálogo
- **WHEN** o catálogo contém produtos com estoque positivo e `objetivo_tags` contendo uma ou mais tags válidas
- **THEN** o assistente oferece cada tag distinta e não vazia como uma opção selecionável

#### Scenario: Produto sem tag
- **WHEN** um produto em estoque não tem uma lista JSON válida e não vazia em `objetivo_tags` nem no alias legado `objetivo_tag`
- **THEN** o produto não cria uma opção de objetivo nem aparece numa recomendação

#### Scenario: Envio de critérios válidos
- **WHEN** o utilizador seleciona um objetivo disponível, informa um orçamento numérico positivo e solicita a recomendação
- **THEN** o sistema usa ambos os valores como critérios da recomendação

#### Scenario: Orçamento inválido ou objetivo ausente
- **WHEN** o utilizador solicita uma recomendação sem objetivo selecionado ou com orçamento vazio, não numérico ou menor ou igual a zero
- **THEN** o sistema apresenta uma validação e não gera nem apresenta uma recomendação

### Requirement: REQ-02 - Recomendação filtrada dentro do orçamento
O sistema MUST selecionar apenas produtos com estoque positivo cujo `objetivo_tags` contenha o objetivo selecionado e cujo `categoria_id` seja único no kit, usando `preco_base` como custo e retornando cada produto completo, sem exceder o orçamento.

#### Scenario: Campos do produto e custo base
- **WHEN** produtos são recebidos da tabela `produto` do Xano
- **THEN** o assistente utiliza `id`, `nome`, `marca`, `categoria_id`, `preco_base`, `estoque`, `descricao`, `imagem`, `objetivo_tags` e `variacoes`, e usa `preco_base` para pré-filtrar candidatos pelo orçamento

#### Scenario: Compatibilidade temporária com os aliases atuais do Xano
- **WHEN** o produto contém `objetivo_tag` como lista JSON, `Nome` e `imagem_url` em vez de `objetivo_tags`, `nome` e `imagem`
- **THEN** o assistente usa a lista como tags e devolve o produto com as chaves canônicas preenchidas, preservando também todos os campos originais

#### Scenario: Produtos correspondentes cabem no orçamento
- **WHEN** existem produtos com objetivo correspondente, estoque positivo, categoria válida e `preco_base` que permita formar uma seleção válida
- **THEN** o assistente recomenda somente produtos elegíveis e o custo total calculado por `preco_base` é menor ou igual ao orçamento

#### Scenario: Preferência por kit de três produtos
- **WHEN** existe ao menos uma combinação de três produtos elegíveis que respeita o orçamento, o limite individual e a diversidade de categorias
- **THEN** o assistente recomenda três produtos de categorias distintas

#### Scenario: Fallback para kit de dois produtos
- **WHEN** não existe combinação válida de três produtos, mas existe combinação válida de dois produtos
- **THEN** o assistente recomenda dois produtos de categorias distintas

#### Scenario: Fallback para um produto
- **WHEN** não existe combinação válida de dois produtos, mas existe produto elegível que respeita o limite individual e o orçamento
- **THEN** o assistente recomenda um produto elegível

#### Scenario: Kit evita concentração do orçamento
- **WHEN** um produto elegível custa mais de 60% do orçamento informado
- **THEN** o assistente não inclui esse produto no kit, mesmo que seu `preco_base` isolado caiba no orçamento

#### Scenario: Ranking de kits pela abrangência e preço
- **WHEN** existem várias combinações válidas com a mesma quantidade de produtos
- **THEN** o assistente prefere a combinação com maior soma de tags válidas em `objetivo_tags` e, em empate, com maior soma de `preco_base`

#### Scenario: Empate completo entre combinações
- **WHEN** duas ou mais combinações válidas têm a mesma quantidade de produtos, a mesma abrangência total e o mesmo custo total
- **THEN** o assistente escolhe a combinação cujos produtos aparecem primeiro na ordem original do catálogo

#### Scenario: Diversidade estrita por categoria
- **WHEN** existem dois ou mais produtos elegíveis com o mesmo `categoria_id`
- **THEN** o assistente inclui no máximo um desses produtos na recomendação

#### Scenario: Produto sem categoria válida
- **WHEN** um produto corresponde ao objetivo e tem estoque positivo, mas não tem um `categoria_id` válido
- **THEN** o produto não é incluído na recomendação

#### Scenario: Seleção de produtos respeita o limite
- **WHEN** os produtos recomendados são avaliados conforme as regras de Kit Balancer
- **THEN** o assistente calcula o custo com `preco_base` e garante que o total não ultrapassa o orçamento

#### Scenario: Produto sem estoque ou de outro objetivo
- **WHEN** um produto tem estoque menor ou igual a zero ou seu `objetivo_tags` não contém o objetivo selecionado
- **THEN** o produto não aparece na recomendação

#### Scenario: Dados completos preservados na recomendação
- **WHEN** um produto com os campos do contrato Xano é selecionado
- **THEN** o resultado inclui o produto completo, incluindo `imagem`, `descricao` e o JSON original de `variacoes`, sem remover ou transformar esses campos

#### Scenario: Variações não alteram o custo considerado
- **WHEN** um produto selecionado contém opções no JSON `variacoes`
- **THEN** o custo para orçamento e total continua sendo somente o `preco_base`, e `variacoes` é retornado intacto

#### Scenario: Preço inválido num produto elegível
- **WHEN** um produto elegível tem `preco_base` ausente, não numérico, não finito ou negativo
- **THEN** o assistente apresenta um erro de dados e não apresenta uma recomendação parcial

#### Scenario: Nenhum produto elegível cabe no orçamento
- **WHEN** nenhum produto correspondente, em estoque e de categoria válida pode ser incluído respeitando o limite individual e o orçamento máximo
- **THEN** o assistente informa que não há recomendações disponíveis e não sugere um produto fora do limite

### Requirement: REQ-03 - Seleção de restrições do utilizador
O assistente MUST permitir ao utilizador selecionar zero ou mais restrições de saúde ou alimentares antes de solicitar uma recomendação.

#### Scenario: Opções de restrição disponíveis
- **WHEN** o utilizador abre o formulário do assistente
- **THEN** pode selecionar “Intolerância à Lactose”, “Diabetes (Restrição de Açúcar)” e “Vegano (Restrição de Origem Animal)”, correspondentes respectivamente às tags “Lactose”, “Açúcar” e “Origem Animal” do catálogo

#### Scenario: Utilizador sem restrições
- **WHEN** o utilizador não seleciona nenhuma restrição
- **THEN** o assistente gera a recomendação aplicando as regras vigentes sem excluir produtos por alerta de restrição

#### Scenario: Alteração de restrições após uma recomendação
- **WHEN** o utilizador altera as restrições selecionadas depois de obter uma recomendação
- **THEN** o resultado anterior é invalidado e o assistente exige uma nova solicitação para gerar uma recomendação com os critérios atualizados

### Requirement: REQ-04 - Exclusão de produtos incompatíveis com restrições
O assistente MUST excluir, antes de classificar ou montar kits, qualquer produto cujo array `alertas_restricao` contenha uma tag correspondente a uma restrição selecionada pelo utilizador.

#### Scenario: Produto contém alerta correspondente
- **WHEN** o utilizador seleciona uma ou mais restrições e um produto tem em `alertas_restricao` uma tag correspondente a qualquer uma delas
- **THEN** o produto é removido dos candidatos e não pode aparecer em nenhuma recomendação ou alternativa individual

#### Scenario: Produto contém somente alertas não selecionados
- **WHEN** o produto tem alertas em `alertas_restricao`, mas nenhum corresponde às restrições selecionadas
- **THEN** o produto permanece elegível para as demais regras de objetivo, estoque, categoria e orçamento

#### Scenario: Campo de alertas ausente ou inválido
- **WHEN** o utilizador selecionou restrições e um produto tem `alertas_restricao` ausente, não representado como array JSON ou sem tags válidas
- **THEN** o produto é tratado como sem alertas e não é excluído por essa regra

#### Scenario: Alertas não são convertidos em restrições
- **WHEN** um produto contém alertas de restrição no catálogo
- **THEN** o assistente não os interpreta como restrições do utilizador nem altera a seleção desse utilizador sem uma opção correspondente ter sido marcada

#### Scenario: Proteção de restrições preserva as regras do kit
- **WHEN** produtos incompatíveis são excluídos por restrições selecionadas
- **THEN** o assistente monta o resultado restante aplicando as regras vigentes de Kit Balancer, diversidade estrita por `categoria_id` e limite de orçamento

#### Scenario: Nenhum produto compatível permanece
- **WHEN** todos os produtos que correspondem ao objetivo e têm estoque são excluídos pelas restrições selecionadas ou pelas demais regras vigentes
- **THEN** o assistente informa que não há recomendações disponíveis e não sugere um produto incompatível

### Requirement: REQ-05 - Justificativa individual da recomendação
O assistente MUST apresentar para cada produto uma justificativa determinística baseada na categoria e no objetivo selecionado, sem mencionar orçamento, saldo, combinação ou kit.

#### Scenario: Benefício correspondente à categoria
- **WHEN** o produto pertence a uma das categorias mapeadas para justificativas
- **THEN** o texto descreve em linguagem cautelosa a função geral associada à categoria e relaciona-a ao objetivo selecionado, sem prometer resultados individuais

#### Scenario: Categoria identificada por ID ou nome
- **WHEN** a categoria pode ser identificada pelo `categoria_id` ou pelo nome da categoria
- **THEN** o assistente usa essa categoria para selecionar o texto de benefício correspondente

#### Scenario: Categoria sem mapeamento de benefício
- **WHEN** a categoria do produto não corresponde a uma categoria mapeada
- **THEN** o assistente apresenta uma justificativa neutra com a categoria e o objetivo, sem inventar benefícios específicos

#### Scenario: Justificativa de acessório
- **WHEN** o produto pertence à categoria de acessórios
- **THEN** a justificativa descreve sua função prática sem atribuir um benefício fisiológico ou depender de um objetivo específico

#### Scenario: Restrições selecionadas e alertas válidos
- **WHEN** o utilizador seleciona restrições e o produto tem uma lista válida de alertas sem correspondência com as restrições selecionadas
- **THEN** a justificativa informa que os alertas cadastrados não indicam correspondência, sem garantir segurança ou ausência de outros componentes

#### Scenario: Restrições selecionadas e alertas indisponíveis
- **WHEN** o utilizador seleciona restrições e os alertas do produto estão ausentes ou inválidos
- **THEN** a justificativa informa que não é possível confirmar a correspondência nem garantir segurança

### Requirement: REQ-06 - Resumo financeiro da recomendação
O assistente MUST apresentar o orçamento informado, o total da recomendação principal e o saldo restante, calculados com `preco_base` e formatados em reais com duas casas decimais.

#### Scenario: Resumo de um kit recomendado
- **WHEN** o assistente gera uma recomendação dentro do orçamento
- **THEN** apresenta o orçamento informado, a soma de `preco_base` dos produtos do kit e o saldo calculado como orçamento menos total

#### Scenario: Resumo com produto principal e alternativa
- **WHEN** o resultado contém recomendação principal e alternativa individual
- **THEN** o total e o saldo do resumo correspondem apenas à recomendação principal e a alternativa não é somada ao kit

#### Scenario: Nenhuma recomendação disponível
- **WHEN** o orçamento é válido, mas nenhum produto pode ser recomendado após os filtros
- **THEN** o resumo apresenta total recomendado igual a R$ 0,00 e saldo restante igual ao orçamento informado

#### Scenario: Valores monetários apresentados
- **WHEN** o resumo financeiro é exibido
- **THEN** orçamento, total e saldo usam o formato monetário brasileiro `R$` com duas casas decimais

### Requirement: REQ-07 - Aviso de responsabilidade de saúde
O assistente MUST exibir o aviso “Consulte um profissional de saúde ou nutricionista antes de ingerir qualquer suplemento” sempre que o painel do assistente estiver aberto.

#### Scenario: Aviso visível antes da recomendação
- **WHEN** o painel do assistente está aberto antes de gerar uma recomendação
- **THEN** o aviso de saúde permanece visível

#### Scenario: Aviso visível com recomendação ou sem resultados
- **WHEN** o painel do assistente está aberto e existe uma recomendação ou nenhum produto compatível foi encontrado
- **THEN** o aviso de saúde permanece visível junto ao conteúdo do assistente

#### Scenario: Destaque quando existem restrições selecionadas
- **WHEN** o painel do assistente está aberto e uma ou mais restrições da Change 04 estão selecionadas
- **THEN** o aviso recebe destaque visual de alerta, ícone de atenção e texto em negrito

#### Scenario: Aviso sem restrições selecionadas
- **WHEN** o painel do assistente está aberto e nenhuma restrição está selecionada
- **THEN** o aviso continua visível, sem o destaque adicional condicionado às restrições

#### Scenario: Aviso não substitui orientação profissional
- **WHEN** o aviso é apresentado
- **THEN** a interface não o descreve como diagnóstico, avaliação clínica nem garantia de segurança do produto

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

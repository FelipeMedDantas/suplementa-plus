# Spec Delta

## ADDED Requirements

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

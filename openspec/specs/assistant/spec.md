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
O assistente MUST permitir selecionar um objetivo não vazio recebido no campo `objetivo_tag` de produtos em estoque e informar um orçamento máximo positivo antes de gerar uma recomendação.

#### Scenario: Objetivos disponíveis no catálogo
- **WHEN** o catálogo contém produtos em estoque com valores não vazios de `objetivo_tag`
- **THEN** o assistente oferece cada valor distinto de objetivo como uma opção selecionável

#### Scenario: Produto sem tag
- **WHEN** um produto em estoque tem `objetivo_tag` vazio ou ausente
- **THEN** o produto não cria uma opção de objetivo nem aparece numa recomendação

#### Scenario: Envio de critérios válidos
- **WHEN** o utilizador seleciona um objetivo disponível, informa um orçamento numérico positivo e solicita a recomendação
- **THEN** o sistema usa ambos os valores como critérios da recomendação

#### Scenario: Orçamento inválido ou objetivo ausente
- **WHEN** o utilizador solicita uma recomendação sem objetivo selecionado ou com orçamento vazio, não numérico ou menor ou igual a zero
- **THEN** o sistema apresenta uma validação e não gera nem apresenta uma recomendação

### Requirement: REQ-02 - Recomendação filtrada dentro do orçamento
O sistema MUST recomendar somente produtos que correspondam ao objetivo selecionado, tenham estoque positivo e, em conjunto, não ultrapassem o orçamento máximo informado.

#### Scenario: Produtos correspondentes cabem no orçamento
- **WHEN** existem produtos com objetivo correspondente e estoque positivo cujo custo combinado cabe no orçamento
- **THEN** o assistente apresenta um conjunto de recomendação com custo total menor ou igual ao orçamento

#### Scenario: Seleção de produtos respeita o limite
- **WHEN** os produtos correspondentes são avaliados na ordem recebida do catálogo
- **THEN** o assistente inclui cada produto que caiba no saldo restante, continua a avaliação dos produtos seguintes e não inclui nenhum produto que faça o total ultrapassar o orçamento

#### Scenario: Produto sem estoque ou de outro objetivo
- **WHEN** um produto tem estoque igual a zero ou seu objetivo não corresponde ao selecionado
- **THEN** o produto não aparece na recomendação

#### Scenario: Nenhum produto elegível cabe no orçamento
- **WHEN** não existe produto correspondente e em estoque que possa ser incluído sem ultrapassar o orçamento
- **THEN** o assistente informa que não há recomendações disponíveis e não sugere um produto fora do limite

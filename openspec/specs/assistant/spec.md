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

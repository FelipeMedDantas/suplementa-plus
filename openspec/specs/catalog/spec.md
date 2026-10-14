# Catalog Specification

## Purpose

O catálogo permite consultar suplementos alimentares organizados por categorias, apresentando produtos e dados de disponibilidade e preço a partir do serviço de catálogo.

## Requirements

### Requirement: Categorias do catálogo
O catálogo MUST disponibilizar categorias com nome e descrição para organizar os suplementos, incluindo categorias como Proteínas, Aminoácidos, Vitaminas e Termogênicos.

#### Scenario: Carregar categorias do catálogo
- **WHEN** o utilizador abre a página principal e existem categorias cadastradas
- **THEN** o sistema carrega e apresenta as categorias disponíveis

### Requirement: Produtos do catálogo
O catálogo MUST disponibilizar produtos com nome, marca, preço em reais, estoque, URL da imagem, descrição, categoria e objetivo principal para consulta pública.

#### Scenario: Exibir produtos disponíveis
- **WHEN** o catálogo contém produtos cadastrados e disponíveis
- **THEN** o sistema apresenta os produtos numa grade responsiva com imagem, nome, marca, preço e ação do produto

### Requirement: Disponibilidade e preço dos produtos
O catálogo MUST tratar produtos sem estoque como indisponíveis para inclusão em simulações de compra e preservar precisão decimal nos preços apresentados em moeda local.

#### Scenario: Produto sem estoque
- **WHEN** o estoque de um produto é zero
- **THEN** esse produto não pode ser incluído numa simulação de compra

#### Scenario: Apresentar preço em reais
- **WHEN** o sistema apresenta o preço de um produto
- **THEN** o valor preserva precisão decimal e é exibido em reais

### Requirement: Falha ao carregar o catálogo
O catálogo MUST informar uma falha de comunicação com o serviço de dados sem interromper a aplicação.

#### Scenario: Serviço de dados indisponível
- **WHEN** a comunicação com o serviço de categorias ou produtos falha
- **THEN** o sistema registra o erro e mantém a aplicação utilizável sem apresentar o carregamento como concluído com sucesso

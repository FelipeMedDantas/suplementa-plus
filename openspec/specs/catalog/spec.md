# Spec: Catálogo de Produtos e Categorias

## Contexto
O e-commerce Suplementa+ necessita de uma estrutura para listar, filtrar e exibir suplementos alimentares organizados por categorias para os clientes.

## Requisitos do Sistema

### 1. Gestão de Categorias
- O sistema deve categorizar os produtos em grupos como: Proteínas, Aminoácidos, Vitaminas e Termogênicos.
- Cada categoria possui nome e descrição.

### 2. Exibição de Produtos
- Cada produto deve conter: Nome, Marca, Preço (R$), Estoque, URL da Imagem e Descrição.
- O catálogo deve permitir a consulta pública de produtos disponíveis no estoque.

## Regras de Negócio
- Produtos com estoque zerado (`0`) não devem permitir a inclusão em simulações de compra.
- Os preços devem ser armazenados com precisão decimal para exibição correta na moeda local.
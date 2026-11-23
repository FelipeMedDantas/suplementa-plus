# Spec Delta

## MODIFIED Requirements

### Requirement: Produtos do catálogo
O catálogo MUST disponibilizar produtos com nome, marca, preço em reais, estoque, URL da imagem, descrição, categoria e objetivo principal para consulta pública.

#### Scenario: Exibir produtos disponíveis
- **WHEN** o catálogo contém produtos cadastrados e disponíveis
- **THEN** o sistema apresenta os produtos numa grade responsiva com imagem, categoria, nome, marca, preço original, preço com 5% de desconto Pix e ação de adicionar ao carrinho

#### Scenario: Adicionar produto ao carrinho pela vitrine
- **WHEN** o utilizador aciona “Adicionar ao Carrinho” em um produto
- **THEN** o produto é adicionado pelo estado de carrinho existente e a interface confirma a ação sem substituir ou duplicar o estado do carrinho

#### Scenario: Abrir detalhes do produto
- **WHEN** o utilizador seleciona a imagem ou o nome do produto
- **THEN** o link abre `/produto/{id}` para apresentar os detalhes correspondentes, sem acionar a ação separada de adicionar ao carrinho

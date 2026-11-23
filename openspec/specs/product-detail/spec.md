# Product-detail Specification

## Purpose

The product detail capability lets shoppers inspect a catalog item, choose an available variation and quantity, and estimate delivery before adding the selection to the existing cart.

## Requirements

### Requirement: Carregar produto pela rota de detalhe
A página `/produto/{id}` MUST carregar e apresentar o produto correspondente ao identificador da rota usando o endpoint público do catálogo, com fallback para os produtos já carregados em memória.

#### Scenario: Produto carregado pelo Xano
- **WHEN** o utilizador abre `/produto/{id}` e o endpoint retorna o produto correspondente
- **THEN** a página apresenta os dados retornados pelo endpoint `GET /produto/{produto_id}`

#### Scenario: Usar produto em memória como fallback
- **WHEN** a consulta individual não fornece o produto e o catálogo em memória contém o mesmo identificador
- **THEN** a página apresenta o produto do catálogo em memória

#### Scenario: Produto não existe
- **WHEN** o identificador não corresponde a um produto no endpoint nem no catálogo em memória
- **THEN** a página apresenta um estado amigável de produto não encontrado e uma ação para voltar a `/produtos`

#### Scenario: Carregamento e falha do serviço
- **WHEN** a página está buscando o produto ou não consegue consultar o serviço nem localizar um fallback
- **THEN** a interface distingue o estado de carregamento da falha e permite retornar ao catálogo

### Requirement: Navegar pela galeria de imagens
A página de detalhe MUST apresentar uma imagem principal e permitir selecionar imagens adicionais do produto.

#### Scenario: Montar galeria a partir do produto
- **WHEN** o produto possui `imagem_url` e `imagens_extras`
- **THEN** a galeria combina a imagem principal com URLs extras não vazias e exibe miniaturas selecionáveis

#### Scenario: Selecionar miniatura
- **WHEN** o utilizador seleciona uma miniatura
- **THEN** a imagem principal é atualizada e a miniatura ativa é destacada visualmente

### Requirement: Apresentar informações completas do produto
A página de detalhe MUST apresentar navegação de contexto e as informações comerciais e descritivas disponíveis do produto.

#### Scenario: Exibir dados do produto
- **WHEN** um produto válido é carregado
- **THEN** a página apresenta breadcrumb Início/Catálogo/categoria, categoria, marca, nome, descrição e preço do produto

#### Scenario: Exibir alerta de restrição
- **WHEN** `alertas_restricao` contém texto
- **THEN** a página apresenta esse texto em um aviso visual destacado

### Requirement: Selecionar variação de produto
A página de detalhe MUST permitir selecionar uma variação e refletir seus dados no preço e na disponibilidade exibidos.

#### Scenario: Selecionar variação inicial
- **WHEN** o produto possui variações
- **THEN** a primeira variação com estoque positivo é selecionada, ou a primeira variação da lista quando nenhuma está disponível

#### Scenario: Trocar variação
- **WHEN** o utilizador seleciona outra variação
- **THEN** a página atualiza preço base, preço Pix com desconto de 5%, estoque disponível e quantidade selecionada para 1

#### Scenario: Produto sem variações
- **WHEN** a lista de variações está vazia
- **THEN** a página utiliza `preco_base` e `estoque` do produto para preço e disponibilidade

### Requirement: Restringir quantidade e compra conforme estoque
A página MUST impedir quantidades fora do estoque disponível e bloquear a inclusão de produtos indisponíveis no carrinho.

#### Scenario: Ajustar quantidade
- **WHEN** o utilizador altera a quantidade do produto disponível
- **THEN** a quantidade permanece entre 1 e o estoque da variação selecionada ou do produto

#### Scenario: Produto esgotado
- **WHEN** o estoque da variação selecionada ou do produto é zero ou negativo
- **THEN** a página apresenta “Esgotado / Indisponível” e desabilita o botão de compra

#### Scenario: Adicionar seleção ao carrinho
- **WHEN** o utilizador adiciona um produto disponível ao carrinho
- **THEN** o carrinho recebe o produto, a variação selecionada, seu preço unitário e a quantidade escolhida, e a interface confirma a ação

### Requirement: Estimar frete por CEP na página do produto
A página de detalhe MUST consultar CEP pelo ViaCEP e apresentar localidade e estimativa de frete sem processar uma compra.

#### Scenario: Consultar CEP válido
- **WHEN** o utilizador informa um CEP com oito dígitos e ViaCEP retorna um endereço
- **THEN** a interface apresenta a cidade e a UF e as opções de prazo/valor de frete

#### Scenario: Exibir estimativa econômica e expressa
- **WHEN** o produto está disponível e há uma localidade consultada
- **THEN** a estimativa econômica custa R$ 18 abaixo de R$ 300 e é grátis a partir de R$ 300, enquanto a opção expressa custa R$ 30

#### Scenario: CEP inválido ou inexistente
- **WHEN** o CEP não possui oito dígitos ou o ViaCEP não encontra o endereço
- **THEN** a página informa claramente o problema e não apresenta a consulta como concluída

#### Scenario: ViaCEP indisponível
- **WHEN** a consulta ao ViaCEP falha
- **THEN** a página informa que não foi possível calcular a estimativa e permite nova tentativa

### Requirement: Apresentar produtos relacionados
A página de detalhe MUST oferecer produtos relacionados da mesma categoria sem incluir o produto atual.

#### Scenario: Carregar produtos relacionados
- **WHEN** o catálogo contém outros produtos da mesma categoria
- **THEN** a página apresenta até quatro produtos, exclui o produto atual e reutiliza os cartões do catálogo

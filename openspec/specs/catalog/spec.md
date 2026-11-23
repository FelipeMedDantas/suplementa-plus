# Catalog Specification

## Purpose

O catálogo permite consultar suplementos alimentares organizados por categorias, apresentando produtos e dados de disponibilidade e preço a partir do serviço de catálogo.

## Requirements

### Requirement: Categorias do catálogo
O catálogo MUST disponibilizar categorias com nome e descrição para organizar os suplementos, incluindo categorias como Proteínas, Aminoácidos, Vitaminas e Termogênicos.

#### Scenario: Carregar categorias do catálogo
- **WHEN** o utilizador abre a página inicial ou o catálogo e existem categorias cadastradas
- **THEN** o sistema carrega e apresenta categorias disponíveis do serviço de catálogo

#### Scenario: Filtrar catálogo por categoria
- **WHEN** o utilizador seleciona uma categoria disponível ou “Todos”
- **THEN** a listagem apresenta somente produtos da categoria selecionada, ou todos os produtos quando “Todos” está selecionado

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

### Requirement: Apresentar vitrine inicial de e-commerce
O sistema MUST apresentar a página inicial como uma vitrine comercial responsiva com conteúdo do catálogo real.

#### Scenario: Apresentar hero e benefícios
- **WHEN** o utilizador abre `/`
- **THEN** a página apresenta banner com título e subtítulo comerciais, destaque para desconto Pix, chamada para ação para `/produtos` e benefícios de compra

#### Scenario: Exibir destaques e prateleiras de categorias
- **WHEN** produtos e categorias do catálogo estão disponíveis
- **THEN** a Home apresenta uma prateleira de destaques e prateleiras segmentadas por categorias usando os mesmos cartões de produto do catálogo

### Requirement: Pesquisar, filtrar e ordenar produtos
O sistema MUST permitir refinar a listagem do catálogo por texto, categoria, preço e ordenação.

#### Scenario: Buscar em tempo real
- **WHEN** o utilizador digita um termo de busca
- **THEN** os resultados são atualizados por correspondência no nome ou descrição do produto

#### Scenario: Filtrar por faixa de preço
- **WHEN** o utilizador informa limites mínimo e/ou máximo
- **THEN** são apresentados somente produtos cujo preço esteja dentro dos limites válidos

#### Scenario: Ordenar resultados
- **WHEN** o utilizador seleciona Destaques, Menor Preço, Maior Preço ou A-Z
- **THEN** os produtos são apresentados na ordenação correspondente sem alterar os dados originais do catálogo

#### Scenario: Exibir contagem e limpar filtros
- **WHEN** o catálogo apresenta resultados filtrados
- **THEN** a interface mostra a quantidade de resultados e oferece uma ação para limpar busca, categoria, preço e ordenação

### Requirement: Informar carregamento, vazio e falha do catálogo
O sistema MUST distinguir carregamento, ausência de resultados e falha de comunicação com o catálogo.

#### Scenario: Carregamento em andamento
- **WHEN** produtos ou categorias ainda estão sendo carregados
- **THEN** a interface apresenta indicadores visuais de carregamento sem exibir uma lista como vazia

#### Scenario: Nenhum produto corresponde aos filtros
- **WHEN** a busca e os filtros não encontram produtos
- **THEN** a interface informa “Nenhum produto encontrado” e oferece o botão “Limpar filtros”

#### Scenario: Serviço do catálogo indisponível
- **WHEN** o carregamento de produtos ou categorias falha
- **THEN** o sistema informa a falha e mantém a aplicação utilizável

### Requirement: Navegação e identidade visual do e-commerce
O sistema MUST oferecer uma estrutura visual responsiva e navegação coerente entre a vitrine, o catálogo e o carrinho.

#### Scenario: Navegação em telas amplas
- **WHEN** o utilizador navega em uma tela ampla
- **THEN** o cabeçalho oferece busca, links para Início, Catálogo e Categorias, carrinho com quantidade, acesso à conta e identidade visual consistente

#### Scenario: Navegação em telas móveis
- **WHEN** o utilizador navega em uma tela móvel
- **THEN** um menu hambúrguer funcional disponibiliza os links principais e mantém acessíveis a busca, o carrinho e o acesso à conta

#### Scenario: Rodapé institucional
- **WHEN** o utilizador chega ao final da Home ou do catálogo
- **THEN** o rodapé apresenta links rápidos, Pix/Boleto/Cartão, selo de compra segura e informações institucionais da Suplementa+

#### Scenario: Acesso à conta pelo cabeçalho
- **WHEN** um utilizador autenticado visualiza o cabeçalho
- **THEN** há uma única ação de conta com ícone e nome do perfil, com opções “Minha conta” para `/conta` e “Sair da conta”

#### Scenario: Login pelo cabeçalho
- **WHEN** um utilizador não autenticado visualiza o cabeçalho
- **THEN** a ação com ícone de pessoa apresenta “Fazer login” e abre o modal de autenticação

#### Scenario: Abrir o assistente
- **WHEN** o utilizador visualiza o botão “Assistente”
- **THEN** o botão mantém sua posição e dimensões com fundo âmbar, texto preto legível e hover sutil

### Requirement: Navegação horizontal de categorias na Home
As categorias da Home MUST permanecer em uma única faixa horizontal, com rolagem suave e controles laterais acessíveis.

#### Scenario: Percorrer categorias na Home
- **WHEN** existem mais categorias do que cabem na largura disponível
- **THEN** os cards permanecem em uma única linha, com rolagem horizontal suave, barra de rolagem oculta e botões laterais para revelar as demais categorias

### Requirement: Layout público full-width
A Home, o catálogo e os componentes compartilhados de cabeçalho e rodapé MUST ocupar toda a largura disponível, preservando apenas espaçamento lateral interno.

#### Scenario: Exibir páginas públicas em tela ampla
- **WHEN** o utilizador abre a Home ou o catálogo em uma tela ampla
- **THEN** o cabeçalho, hero, faixas, seções, prateleiras e rodapé se estendem de ponta a ponta sem um limite máximo estreito centralizado

### Requirement: Filtrar catálogo por sidebar e faixa de preço
A página `/produtos` MUST apresentar filtros em uma coluna lateral responsiva e permitir filtrar preço por limites digitados ou por slider de intervalo sincronizado.

#### Scenario: Filtrar por categoria e preço
- **WHEN** o utilizador escolhe uma categoria, altera limites mínimo/máximo ou ajusta o slider e aplica os filtros
- **THEN** a listagem apresenta somente produtos que correspondem aos filtros ativos, e os campos de preço e slider refletem os mesmos limites

#### Scenario: Limpar filtros do catálogo
- **WHEN** o utilizador aciona “Limpar tudo”
- **THEN** busca, categoria, preço e ordenação retornam aos valores padrão

#### Scenario: Usar filtros em tela móvel
- **WHEN** o catálogo é exibido em uma tela estreita
- **THEN** o card de filtros é empilhado acima da busca, ordenação e grade de produtos

### Requirement: Apresentar listagem de catálogo em duas colunas
A página `/produtos` MUST posicionar a sidebar de filtros à esquerda do conteúdo de produtos em telas amplas e apresentar busca, contador, ordenação e grade responsiva no conteúdo à direita.

#### Scenario: Explorar catálogo em tela ampla
- **WHEN** o utilizador abre `/produtos` em uma tela ampla
- **THEN** o título com acento vertical e subtítulo precede uma composição de sidebar de filtros e listagem com busca, total de resultados, ordenação e cartões de produtos

### Requirement: Cabeçalho principal sem barra de avisos
A Home e o catálogo MUST apresentar o cabeçalho principal sem uma barra de avisos separada e com espaçamento interno confortável.

#### Scenario: Navegar na Home ou catálogo
- **WHEN** o utilizador abre `/` ou `/produtos`
- **THEN** não é apresentada uma barra superior separada de benefícios e o cabeçalho principal dispõe de espaçamento vertical e lateral suficiente para os elementos de navegação

### Requirement: Exibir faixa contínua de benefícios em texto
A Home MUST apresentar abaixo do hero uma faixa fina de destaque com mensagens de benefícios somente em texto e em movimento contínuo.

#### Scenario: Reproduzir a faixa de benefícios
- **WHEN** o utilizador visualiza a faixa abaixo do hero
- **THEN** os benefícios deslizam continuamente em loop sem espaços vazios, sem ícones ou imagens, com fundo âmbar e texto branco legível

### Requirement: Navegar de categorias para catálogo filtrado
As categorias da Home MUST ser apresentadas em cards compactos quadrados e abrir o catálogo com a categoria escolhida aplicada.

#### Scenario: Abrir uma categoria da Home
- **WHEN** o utilizador seleciona um card de categoria na Home
- **THEN** o sistema navega para `/produtos` e exibe somente os produtos pertencentes à categoria selecionada

#### Scenario: Ajustar o nome da categoria ao card compacto
- **WHEN** o nome de uma categoria ocupa mais de uma linha
- **THEN** o texto quebra dentro do card quadrado e permanece centralizado e legível

### Requirement: Evitar overflow e manter respiro na página de catálogo
A rota `/produtos` MUST manter o conteúdo dentro da viewport, com gutters laterais confortáveis, sem overflow horizontal e com busca visualmente unificada.

#### Scenario: Exibir catálogo sem overflow horizontal
- **WHEN** o catálogo é aberto em telas móveis ou amplas
- **THEN** a coluna de resultados pode encolher dentro do layout flexível, a ordenação permanece dentro do conteúdo e a página não exibe rolagem horizontal

#### Scenario: Manter espaçamento dos containers
- **WHEN** o catálogo e o cabeçalho compartilhado são exibidos
- **THEN** os containers principais preservam padding lateral responsivo e o card de filtros mantém espaço interno entre o conteúdo e suas bordas

#### Scenario: Exibir busca unificada
- **WHEN** o usuário visualiza o campo de busca do catálogo
- **THEN** a lupa e o texto ficam em uma única caixa arredondada, sem borda, fundo ou contorno duplicado no input interno

### Requirement: Manter colunas do catálogo dentro do viewport
A composição desktop do catálogo MUST respeitar o dimensionamento do Flexbox, permitindo que a coluna de produtos encolha ao lado da sidebar sem criar overflow horizontal.

#### Scenario: Exibir filtros e produtos lado a lado
- **WHEN** o catálogo é exibido em uma tela desktop
- **THEN** a sidebar mantém largura fixa, a coluna de produtos usa o espaço restante com `min_width="0"` e a linha de ordenação permanece dentro do conteúdo

#### Scenario: Exibir catálogo em tela estreita
- **WHEN** o catálogo é exibido em uma tela mobile ou tablet estreita
- **THEN** a sidebar e a área principal usam largura responsiva, os inputs de preço dividem o espaço disponível e os containers respeitam o padding lateral sem estourar a viewport

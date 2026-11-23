# Tasks

## 1. Estado e operações do catálogo

- [x] 1.1 Adicionar projeção de produtos, busca textual, filtros por categoria e faixa de preço, ordenação e limpeza de filtros em `ProductState`, sem alterar a lista original nem os estados de carrinho/autenticação; verificar com testes unitários de cada operação.
- [x] 1.2 Criar `test_catalog_state.py` com respostas Xano mockadas para carregamento de produtos/categorias, busca por nome e descrição, filtro de categoria, faixa de preço, ordenações Destaques/Menor Preço/Maior Preço/A-Z e limpeza de filtros; verificar que os testes passam com `pytest` e não alteram a ordem/dados originais.
- [x] 1.3 Preservar os contratos atuais de carregamento, projeção Pix e inclusão no carrinho; verificar a suíte existente de estado/checkout junto dos testes de catálogo.

## 2. Componentes compartilhados e vitrine inicial

- [x] 2.1 Extrair um cartão de produto reutilizável com imagem, categoria, nome, preços original/Pix, link `/produto/{id}` e ação ligada ao evento atual de adicionar ao carrinho; verificar que Home e catálogo usam o mesmo componente e que a ação preserva o comportamento atual do carrinho.
- [x] 2.2 Atualizar `/` com hero e CTA para `/produtos`, benefícios, destaques e prateleiras por categoria baseadas nos dados Xano; verificar que as seções exibem produtos reais e mantêm a ordem original dos destaques.
- [x] 2.3 Implementar o cabeçalho responsivo compartilhado com busca, links Início/Catálogo/Categorias, badge do carrinho, acesso à conta e menu mobile; verificar os destinos dos links e o acesso aos controles em larguras desktop e mobile.
- [x] 2.4 Implementar rodapé institucional compartilhado com links rápidos, Pix/Boleto/Cartão, selo de compra segura e informações da Suplementa+; verificar sua exibição na Home e no catálogo.

## 3. Página de catálogo

- [x] 3.1 Criar a rota `/produtos` com busca em tempo real, opções de categoria carregadas do Xano, limites mínimo/máximo de preço, ordenação Destaques/Menor Preço/Maior Preço/A-Z, contagem e limpeza de filtros; verificar cada controle refletindo nos resultados sem modificar os produtos de origem.
- [x] 3.2 Implementar estados visuais distintos de carregamento, erro, resultados e ausência de correspondências com ação para limpar filtros; verificar que erro de serviço não é apresentado como catálogo vazio.
- [x] 3.3 Aplicar o tema escuro/dourado, cartões, espaçamento e grade responsiva compartilhados à rota `/produtos`; verificar a leitura e interação em telas móveis e amplas.

## 4. Verificação integrada

- [x] 4.1 Executar os testes de catálogo e a suíte existente de regressão; verificar que todos passam sem regressões em checkout, autenticação ou carrinho.
- [x] 4.2 Validar a compilação/registro das rotas `/` e `/produtos` e inspecionar a Home e o catálogo nos estados carregando, preenchido e vazio; verificar que os links de detalhe apontam para `/produto/{id}`, reservado para a Change 14.

## 5. Refinamentos de navegação e layout da vitrine

- [x] 5.1 Remover a barra superior de avisos e ampliar o espaçamento vertical/lateral do cabeçalho compartilhado em `/` e `/produtos`; verificar alinhamento e respiro em larguras desktop e mobile.
- [x] 5.2 Substituir a faixa estática abaixo do hero por marquee contínuo sem ícones, com mensagens repetidas, fundo âmbar e texto branco, mantendo a altura fina e respeitando movimento reduzido; verificar visualmente o loop sem lacunas.
- [x] 5.3 Reduzir os cards de categoria da Home a quadrados compactos com nomes centralizados e quebráveis, e preservar a categoria escolhida ao navegar para `/produtos`; adicionar teste que comprova a seleção e o filtro aplicado.
- [x] 5.4 Executar `pytest` e `reflex compile --dry`; verificar Home e catálogo visualmente em telas amplas e móveis, incluindo marquee; validar navegação por categoria e aplicação do filtro com teste de estado.

## 6. Ajustes finais da vitrine

- [x] 6.1 Remover o acesso solto e duplicado à conta no header; exibir o nome do perfil no menu autenticado com as ações “Minha conta” e “Sair da conta”, ou “Fazer login” para utilizadores desautenticados; aplicar alto contraste ao botão Assistente sem alterar sua posição e caixa.
- [x] 6.2 Transformar as categorias da Home em uma faixa única de cards quadrados compactos, com rolagem horizontal suave, barra oculta e controles laterais funcionais.
- [x] 6.3 Remover limites estreitos de largura dos containers públicos do header, Home, catálogo e rodapé, mantendo apenas padding lateral interno responsivo.
- [x] 6.4 Adicionar testes para as ações do header e controles da faixa de categorias; executar `pytest`, `reflex compile --dry` e validar os artefatos OpenSpec.

## 7. Reformulação do catálogo

- [x] 7.1 Atualizar `/produtos` para título com barra vertical âmbar, subtítulo e layout responsivo em duas colunas com card de filtros à esquerda e conteúdo de busca/listagem à direita.
- [x] 7.2 Reorganizar filtros por categoria, limites de preço e ordenação conforme a referência; adicionar slider de intervalo sincronizado nos dois sentidos com os inputs e botão “Aplicar filtros”, mantendo “Limpar tudo” como reset integral.
- [x] 7.3 Preservar contagem destacada, estados carregando/erro/vazio e os cartões existentes; garantir grade de uma coluna no mobile, duas no tablet e quatro em telas largas.
- [x] 7.4 Adicionar testes dos controles e da sincronização dos preços, executar `pytest`, `reflex compile --dry` e validar OpenSpec.

## 8. Acabamento responsivo do catálogo

- [x] 8.1 Evitar overflow horizontal no catálogo definindo a coluna de resultados com `min_width="0"` e `width="100%"`, mantendo a ordenação responsiva dentro do viewport e ocultando overflow horizontal no container raiz.
- [x] 8.2 Aumentar e uniformizar o padding lateral responsivo do header e dos containers principais do catálogo; dar folga confortável ao link “Limpar tudo” dentro do card de filtros.
- [x] 8.3 Remover contorno/fundo/borda duplicada do input interno de busca para manter lupa e texto numa única caixa visual.
- [x] 8.4 Validar o layout e os regressos com `pytest`, `reflex compile --dry` e validação OpenSpec.

## 9. Corrigir dimensionamento flex do catálogo

- [x] 9.1 Corrigir a linha flex de filtros/resultados: sidebar com largura responsiva e sem shrink, coluna de resultados sem `width="100%"` e com `flex="1"`, `min_width="0"` e `max_width="100%"`; aplicar `box_sizing="border_box"` ao container externo.
- [x] 9.2 Restringir a linha de contagem/ordenação a 100% com quebra e espaçamento; limitar o select a 180px e fazer os inputs de preço dividirem a largura disponível com `flex="1"` e `min_width="0"`.
- [x] 9.3 Aplicar padding horizontal responsivo `["16px", "24px", "48px"]` ao conteúdo da página com box sizing border-box e manter padding interno de 24px no card Filtros.
- [x] 9.4 Validar visualmente o layout responsivo e executar `pytest`, `reflex compile --dry` e validação OpenSpec.

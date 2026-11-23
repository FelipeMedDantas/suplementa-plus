# Tasks

## 1. Carregamento e normalização do produto

- [x] 1.1 Implementar carregamento pela rota com `GET /produto/{id}`, fallback para o catálogo em memória e estados distintos de carregamento, não encontrado e falha; verificar com testes de sucesso, fallback, 404 e erro de serviço em `test_product_detail_state.py`.
- [x] 1.2 Normalizar os dados do contrato Xano, incluindo `Nome`, `variacoes` e `imagens_extras`, filtrando URLs vazias; verificar parsing e dados ausentes em `test_product_detail_state.py`.

## 2. Galeria, variações e carrinho

- [x] 2.1 Implementar seleção de imagem, variação inicial disponível e atualização de preço base, desconto Pix, estoque e quantidade; verificar troca de imagem/variação, seleção inicial e produto sem variações em `test_product_detail_state.py`.
- [x] 2.2 Restringir quantidade ao estoque e bloquear itens esgotados; integrar a inclusão com a rotina compartilhada do carrinho, preservando variação, preço e quantidade; verificar limites, bloqueio e conteúdo do item em `test_product_detail_state.py`.

## 3. Simulador de frete

- [x] 3.1 Reutilizar ViaCEP sem alterar o endereço do checkout, validar CEP de oito dígitos e apresentar cidade/UF ou erro de consulta; verificar CEP válido, inválido, inexistente e falha do serviço em `test_product_detail_state.py`.
- [x] 3.2 Implementar estimativas informativas conforme subtotal selecionado: econômico de R$ 18 abaixo de R$ 300 e grátis a partir de R$ 300, expresso de R$ 30, com prazos indicativos de 5–10 e 2–5 dias úteis; verificar valores nos limites e acima deles em `test_product_detail_state.py`.

## 4. Produtos relacionados

- [x] 4.1 Filtrar até quatro produtos da mesma categoria, excluindo o produto atual; verificar categorias iguais/diferentes, exclusão e limite de resultados em `test_product_detail_state.py`.

## 5. Rota e interface

- [x] 5.1 Criar a página dinâmica `/produto/[id]` com estados de carregamento, produto não encontrado e falha, e integrar breadcrumb, galeria, informações, variações, quantidade e compra; verificar a compilação Reflex e o comportamento da rota.
- [x] 5.2 Integrar o simulador de CEP e a prateleira de relacionados à página responsiva full-width e verificar que os cartões de imagem/nome abrem `/produto/{id}` sem interferir no botão de adicionar ao carrinho; verificar navegação e `reflex compile --dry`.

## 6. Validação integrada

- [x] 6.1 Executar `pytest` e `reflex compile --dry`; confirmar que a suíte completa passa e que a aplicação compila com a rota de detalhe.

## 7. Ajustes finais da página de detalhe

- [x] 7.1 Manter os textos corretos do header/breadcrumb, selo Pix e botão de frete; aumentar o gap e preservar quebra dos chips de variação; adicionar selos de confiança e mover o simulador compacto para a coluna direita; verificar componentes e cópias em `test_product_detail_state.py`, além de executar `pytest` e `reflex compile --dry`.
- [x] 7.2 Corrigir as miniaturas para usar wrapper quadrado de 72px com imagem ajustada ao espaço; forçar gap de 12px e espaçamento dos botões de variação; manter “Início” no header e breadcrumb; cobrir a estrutura em `test_product_detail_state.py` e executar `pytest` e `reflex compile --dry`.
- [x] 7.3 Normalizar `alertas_restricao` em lista e JSON serializado para texto legível sem delimitadores, ocultar alerta quando vazio e testar as formas suportadas em `test_product_detail_state.py`.
- [x] 7.4 Remover apenas a renderização de prateleiras por categoria da página `/carrinho`, preservando Home e Catálogo; manter imagem e título dos itens ligados a `/produto/{id}`; verificar cabeçalho, itens e resumo do carrinho em teste estrutural e rodar `pytest` e `reflex compile --dry`.

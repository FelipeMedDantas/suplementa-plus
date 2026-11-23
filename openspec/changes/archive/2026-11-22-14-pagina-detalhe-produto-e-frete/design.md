# Design

## Context

Ver [proposal.md](./proposal.md) para motivação e [specs/product-detail/spec.md](./specs/product-detail/spec.md) e [specs/catalog/spec.md](./specs/catalog/spec.md) para os contratos observáveis.

O catálogo existente já mantém produtos e carrinho no estado compartilhado e oferece cartões que apontam para `/produto/{id}`. O endpoint individual do Xano retorna campos com grafia mista, incluindo `Nome`, `imagem_url`, `imagens_extras` e `variacoes`. O checkout já consulta ViaCEP e define frete econômico de R$ 18 (grátis a partir de R$ 300) e expresso de R$ 30.

## Goals / Non-Goals

**Goals:**
- Integrar a nova rota ao catálogo, ao carrinho e ao padrão visual full-width existente sem criar uma segunda fonte de verdade para produtos ou carrinho.
- Tratar a resposta do Xano e as falhas de rede de forma explícita, mantendo estados distintos de carregamento, não encontrado e indisponibilidade.
- Reutilizar o comportamento ViaCEP e os valores de frete existentes, sem vincular o simulador à sessão de checkout.

**Non-Goals:**
- Alterar endpoints, persistência de produto, regras de checkout ou política real de transportadoras.
- Reservar estoque, calcular prazo garantido ou efetuar pedido/pagamento na página de detalhe.
- Introduzir novas dependências ou alterar o layout de outras páginas.

## Decisions

### Estado de detalhe separado e carrinho compartilhado

Manter os dados transitórios da página — produto carregado, galeria selecionada, variação, quantidade e estado do simulador de CEP — em um estado de detalhe próprio. A inclusão no carrinho será delegada à lógica compartilhada já usada pelo catálogo, estendendo-a apenas se necessário para aceitar preço/variação/quantidade escolhidos. Assim, a página não mantém uma cópia independente do carrinho nem diverge da chave de mesclagem produto + variação.

**Alternativas consideradas:** armazenar todos os campos transitórios no estado de catálogo/carrinho (mistura responsabilidades de página); duplicar a montagem do carrinho na página de detalhe (pode gerar itens incompatíveis). O estado dedicado com delegação mantém o escopo do detalhe isolado e preserva o contrato do carrinho.

### Carregamento e interpretação do produto

Ao entrar na rota, validar o identificador e consultar o endpoint público `GET /produto/{produto_id}`. Normalizar somente os dados necessários para a interface, preservando as chaves do contrato Xano; aceitar `variacoes` e `imagens_extras` como listas JSON e descartar URLs vazias da galeria. Se a consulta retornar ausência ou falhar, procurar o produto no catálogo em memória. Uma resposta 404 sem fallback representa produto não encontrado; erro de rede/serviço sem fallback permanece como falha, não como 404.

**Alternativas consideradas:** depender exclusivamente do endpoint (piora a experiência com catálogo já carregado); depender apenas da lista (pode estar incompleta ou desatualizada). O fallback limita-se a resiliência e não substitui a consulta individual bem-sucedida.

### Seleção de variação e integração de carrinho

Selecionar primeiro a variação com estoque positivo; se todas estiverem esgotadas, selecionar a primeira para mostrar seus dados e indisponibilidade. Sem variações, usar preço e estoque do produto. Uma troca atualiza preço/estoque e redefine a quantidade para 1. Antes de incluir no carrinho, limitar a quantidade ao estoque informado e encaminhar produto, sabor/tamanho, preço unitário e quantidade pela rotina compartilhada de mesclagem.

**Alternativas consideradas:** escolher sempre a primeira variação, mesmo esgotada (pode ocultar opções disponíveis); permitir compra de quantidade maior que o estoque (gera seleção inválida). A escolha disponível melhora o fluxo padrão e o limite mantém a seleção compatível com o estoque conhecido, sem prometer reserva.

### Simulador de frete informativo

Reutilizar a consulta ViaCEP já aplicada pelo checkout, isolando os campos e resultados do simulador para que a consulta não altere o endereço do pedido. Exigir oito dígitos após remover a máscara. Com CEP válido, apresentar cidade/UF e estimativas indicativas: econômico em 5–10 dias úteis, R$ 18 abaixo de R$ 300 e grátis a partir de R$ 300; expresso em 2–5 dias úteis, R$ 30. A faixa de preço usa o subtotal da seleção atual (preço da variação × quantidade). Deixar claro na interface que prazos são estimativas, não garantias.

**Alternativas consideradas:** inventar tarifas ou prazos por UF sem suporte no backend (pode informar uma política inexistente); reutilizar o estado de endereço do checkout (acopla telas e pode alterar dados de um pedido em andamento). As regras existentes e faixas indicativas escolhidas mantêm consistência sem alegar cálculo por transportadora.

### Rota e composição visual

Registrar a rota dinâmica `/produto/[id]` junto das páginas existentes. Manter conteúdo full-width com espaçamento interno responsivo e `min-width: 0` nas colunas para evitar overflow. A galeria usa fundo neutro claro para as imagens; detalhes, seletores, simulador e estados de erro seguem o tema escuro com acentos âmbar. A prateleira relacionada deriva do catálogo carregado, compara a categoria e exclui o identificador atual.

**Alternativas consideradas:** criar uma consulta separada para relacionados (endpoint não previsto no contrato); renderizar cartões com estrutura própria (duplica a vitrine). Filtrar o catálogo local e reutilizar o cartão compartilhado reduz divergências.

## Risks / Trade-offs

- [O catálogo em memória pode não estar carregado ou não conter o produto] → Consultar o endpoint individual primeiro e preservar erro de serviço distinto de 404 quando não houver fallback.
- [O estoque pode mudar entre a consulta e a compra] → Tratar a quantidade como validação visual informativa; o backend continua responsável pela validação definitiva.
- [Faixas de prazo e frete não são calculadas por transportadora nem região] → Identificar os prazos como estimativas e não como garantias; manter preços/limiar alinhados ao checkout.
- [O payload pode conter variações ou imagens extras ausentes/malformadas] → Validar o formato antes de renderizar, usar preço/estoque do produto quando não houver variações e omitir URLs vazias.

## Migration Plan

Não há migração de dados nem mudança de endpoint. Publicar a aplicação com a nova rota e o estado de detalhe; em rollback, remover o registro da rota e a interface associada, mantendo inalterados catálogo, carrinho e contratos Xano.

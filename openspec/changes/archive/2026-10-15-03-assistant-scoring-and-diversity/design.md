# Design

## Context

Veja `proposal.md` para a motivação e `specs/assistant/spec.md` para o contrato de comportamento. O `ProductState` carrega produtos do endpoint do Xano como dicionários, mas a implementação atual espera `objetivo_tag` e `preco`; a interface de recomendação também lê `preco`. O contrato desta mudança usa `objetivo_tags` (lista JSON), `preco_base` e inclui dados de apresentação e `variacoes`. A função atual já retorna dicionários de produtos, o que permite preservar os campos completos sem reconstruir ou reduzir os registos.

## Goals / Non-Goals

**Goals:**
- Consumir `id`, `nome`, `marca`, `categoria_id`, `preco_base`, `estoque`, `descricao`, `imagem`, `objetivo_tags` e `variacoes`.
- Determinar os candidatos e os kits apenas com `preco_base` e `Decimal`, mantendo categorias únicas e o teto orçamental.
- Preferir kits de 3 e depois 2 itens, com limite individual de 60% do orçamento, e preservar todos os campos do produto na saída.
- Manter a seleção determinística e cobrir cenários de kit, campos JSON e preços com testes focados.

**Non-Goals:**
- Calcular custo ou escolher uma variação dentro de `variacoes`; o JSON será devolvido intacto.
- Alterar endpoints, autenticação ou tabelas no Xano.
- Alterar a política de recomendação com base em dados nutricionais ou preço de variação.

## Decisions

### Tratar o contrato recebido como fonte do produto

Usar `objetivo_tags` como lista JSON de strings. Tags válidas são strings não vazias após `strip`; a comparação com o objetivo selecionado é exata. Extrair os objetivos distintos dos produtos com estoque positivo, preservando a ordem da primeira ocorrência. Durante a transição, se `objetivo_tags` não for uma lista, aceitar `objetivo_tag` somente quando este for uma lista JSON. Para apresentação, preferir `nome` e `imagem`; se ausentes ou vazios, aceitar os aliases atuais `Nome` e `imagem_url`. Ao devolver um produto legado, fazer uma cópia superficial do dicionário, preservar todos os campos originais e preencher os nomes canônicos ausentes (`objetivo_tags`, `nome`, `imagem`). O objeto/lista aninhado em `variacoes` permanece intacto.

Alternativa considerada: construir um novo dicionário de saída com apenas os campos usados pela UI. Rejeitada porque descartaria atributos do contrato que os consumidores downstream precisam receber. A compatibilidade com aliases é temporária e explícita; não aceitar texto singular em `objetivo_tag`.

### Usar `preco_base` tanto no pré-filtro quanto no total

Converter o orçamento e `preco_base` com `Decimal`. Antes de procurar kits, excluir produtos com custo base acima do orçamento e limitar os candidatos a `preco_base <= 60%` do orçamento. Esse pré-filtro acelera a busca e garante o limite individual. O custo total exibido é a soma dos `preco_base`; `variacoes` não altera o valor. Preço ausente, não numérico, não finito ou negativo em candidato elegível é erro explícito, sem retornar resultado parcial.

Alternativa considerada: acrescentar preço de variações. Rejeitada após confirmação do usuário, pois não foi fornecido um contrato dos valores de `variacoes` e o custo aprovado é `preco_base`.

### Escolher combinações de categorias distintas pelo Kit Balancer

Após o pré-filtro, considerar combinações viáveis com categorias distintas, soma dos `preco_base` menor ou igual ao orçamento e limite individual já aplicado. Procurar primeiro combinações de 3 produtos; se existir ao menos uma, não considerar kits menores. Caso contrário procurar pares. Só se nenhum par for possível, considerar candidatos individuais. A preferência por 3, depois 2, visa criar kits equilibrados sem abandonar uma recomendação individual quando não há combinação de categorias compatível.

Entre combinações da mesma cardinalidade, maximizar primeiro a soma da quantidade de tags válidas (`objetivo_tags`) dos produtos e, em empate, maximizar a soma de `preco_base`. O preço maior funciona como proxy operacional de prioridade/qualidade conforme decisão aprovada, não como afirmação nutricional. Empates restantes são resolvidos pela sequência lexicográfica dos índices originais no catálogo, mantendo determinismo.

Alternativa considerada: seleção greedy item a item conforme a ordem ou ranking de produto. Rejeitada porque não garante kits com 2-3 categorias distintas e pode concentrar gasto num produto, contrariando o Kit Balancer. A busca só combina candidatos que já passaram pelo filtro individual de orçamento e 60%; em um catálogo muito grande, será necessário medir o custo da enumeração de pares/trios e otimizar sem alterar os critérios.

### Manter os produtos completos no estado de recomendação

Armazenar na lista recomendada dicionários completos dos produtos selecionados, preservando todas as chaves de origem. Para produtos legados, acrescentar uma cópia superficial com os campos canônicos normalizados necessários, sem substituir nem transformar `variacoes`. A apresentação usa `preco_base` para o preço e lê os campos canônicos `nome` e `imagem`, mais `descricao` e `variacoes`; o JSON de variações é convertido em texto apenas numa projeção de apresentação.

## Risks / Trade-offs

- **A resposta do endpoint diverge do contrato canônico** → mapear apenas os aliases observados em fallback explícito e coberto por teste; remover o adaptador quando o Xano entregar apenas o contrato canônico.
- **Nenhum kit de 2-3 produtos respeita 60% por produto e o orçamento** → tentar pares após trios e itens individuais após pares; não relaxar o limite por produto.
- **Preço mais alto é um proxy imperfeito de qualidade** → explicitar no código e na documentação que a decisão é uma prioridade de seleção e não avaliação nutricional.
- **Enumeração de combinações custa mais que o algoritmo greedy** → filtrar candidatos por objetivo, estoque, categoria e `preco_base` antes de criar combinações; medir desempenho com o volume representativo do catálogo.
- **Valores JSON de `variacoes` não têm forma interna especificada** → preservar e devolver o objeto/lista sem interpretar seus elementos.

## Migration Plan

1. Confirmar os campos canônicos e os aliases de transição observados no endpoint `produto`; verificar que `objetivo_tag` (alias) / `objetivo_tags` e `variacoes` são JSON nativo.
2. Atualizar leitura, seleção, retorno de produto e apresentação da recomendação para o contrato canônico e manter o adaptador explícito de transição até a migração dos dados Xano.
3. Validar kits de 3, 2 e 1 item, categorias repetidas, diferentes abrangências, limite individual, preço base, orçamento exato e preservação dos dados JSON.
4. Para rollback, reverter consumidor e UI em conjunto; a versão anterior espera `objetivo_tag` e `preco`, portanto só é compatível se o endpoint ainda devolver o contrato anterior.

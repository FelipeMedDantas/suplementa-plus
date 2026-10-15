# Tasks

## 1. Contrato de Produto do Xano

- [x] 1.1 Atualizar a leitura de `objetivo_tags` para aceitar lista JSON de strings, ignorar tags vazias/inválidas e disponibilizar cada objetivo distinto uma única vez; verificar com testes para lista válida, tags vazias e formatos inesperados.
- [x] 1.2 Atualizar `docs/domain-model.md` para documentar `id`, `nome`, `marca`, `categoria_id`, `preco_base`, `estoque`, `descricao`, `imagem`, `objetivo_tags` e `variacoes`; verificar que a documentação distingue o custo base do JSON de variações.

## 2. Kit Balancer e diversidade estrita

- [x] 2.1 Filtrar por estoque positivo, objetivo presente em `objetivo_tags`, categoria válida e `preco_base` válido, pré-filtrando candidatos pelo orçamento e pelo limite de 60%; verificar com testes de elegibilidade, limites e preço inválido.
- [x] 2.2 Implementar seleção de três produtos de categorias distintas quando viável, senão dois, senão um; verificar com testes de fallback de cardinalidade, categorias repetidas, orçamento insuficiente e limite individual.
- [x] 2.3 Ranquear kits de mesma cardinalidade pela maior abrangência total e depois maior soma de `preco_base`, com desempate pela ordem original do catálogo; verificar combinações concorrentes, preços e empates determinísticos.
- [x] 2.4 Preservar no resultado cada dicionário completo do Xano; normalizar explicitamente os aliases legados `objetivo_tag`, `Nome` e `imagem_url` para as chaves canônicas sem descartar os originais ou transformar `variacoes`; verificar campos e custo exclusivamente por `preco_base`.
- [x] 2.5 Atualizar `tests/test_assistant_recommendation.py` para o contrato `objetivo_tags`/`preco_base` e cobrir REQ-01/REQ-02; verificar que todas as recomendações têm até uma ocorrência por categoria e total menor ou igual ao orçamento.

## 3. Integração com estado e apresentação

- [x] 3.1 Integrar a seleção do kit e o adaptador explícito de aliases ao estado existente, preservando validações, mensagens de erro e estado sem resultados; verificar critérios válidos/inválidos e retorno integral de produto.
- [x] 3.2 Atualizar o cartão da recomendação para usar `preco_base` e apresentar os campos de produto necessários, incluindo imagem, descrição e JSON de variações; verificar compilação Reflex e renderização do resultado sem alterar o catálogo fora do assistente.

## 4. Verificação de contrato e regressão

- [x] 4.1 Conferir amostras da resposta Xano e cobrir com testes o adaptador dos aliases observados (`objetivo_tag` como lista, `Nome`, `imagem_url`) para as chaves canônicas `objetivo_tags`, `nome`, `imagem`; verificar que o JSON `variacoes` é preservado.
- [x] 4.2 Executar testes focados e suíte de regressão, verificando kits de três, dois e um item, limite de 60%, estoque zero, múltiplos objetivos, categorias repetidas, orçamento exato e preservação do produto completo.

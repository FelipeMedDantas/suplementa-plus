# Proposal

## Why

O catálogo já disponibiliza produtos do Xano, mas o utilizador ainda não tem um fluxo para indicar o seu objetivo e receber uma seleção relevante. Esta mudança inicia o assistente de suplementação usando os dados existentes, tornando a consulta do catálogo orientada ao objetivo sem introduzir uma nova integração de backend.

## What Changes

- Adicionar à interface do assistente a seleção de um objetivo de suplementação, usando diretamente os valores de `objetivo_tag` retornados pelo catálogo Xano.
- Produtos sem `objetivo_tag` não recebem objetivo inferido nem são elegíveis para recomendação.
- Filtrar os produtos carregados do Xano pelo objetivo escolhido e apresentar apenas produtos disponíveis em estoque.
- Respeitar o orçamento máximo informado no perfil: nenhum produto ou conjunto recomendado pode exceder o limite.
- Exibir um estado claro quando não houver produtos que correspondam simultaneamente ao objetivo, estoque e orçamento; não usar um fallback que possa exceder esse limite.
- Substituir, para este fluxo, o fallback por maior valor nutricional descrito na spec existente: o contrato atual de produto não fornece um indicador nutricional para determinar essa prioridade.
- Manter o comportamento de catálogo existente e usar o endpoint público já disponível, sem criar endpoints Xano nesta mudança.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `assistant`: especificar a seleção do objetivo a partir de `objetivo_tag`, a filtragem do catálogo por objetivo, estoque e orçamento e os resultados sem correspondência, substituindo o fallback nutricional não suportado pelos dados atuais.

## Impact

- **Reflex:** `state.py` e a interface em `projeto_suplementos/projeto_suplementos.py` receberão o estado, os eventos e a apresentação dos resultados definidos nesta change.
- **Xano:** reutilização do `GET /produto` já previsto na Change 01; não se prevê alteração de tabelas ou endpoints.
- **Domínio:** `objetivo_tag`, preço e estoque vêm diretamente do catálogo Xano; produtos sem tag ficam fora da recomendação. O orçamento máximo continua sendo um limite obrigatório.
- **Dependências:** não se prevê adicionar dependências externas.

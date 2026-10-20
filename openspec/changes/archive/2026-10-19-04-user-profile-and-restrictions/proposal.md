# Proposal

## Why

O Assistente Inteligente atualmente recomenda produtos por objetivo, orçamento, estoque e categoria, mas não considera restrições alimentares ou de saúde declaradas pelo utilizador. A nova coluna `alertas_restricao` do Xano permite que o utilizador indique restrições e impede que o assistente inclua produtos cujas substâncias ou características sejam incompatíveis.

## What Changes

- Adicionar `alertas_restricao` (array JSON de strings) ao contrato de produto consumido pelo estado do assistente.
- Adicionar opções selecionáveis de restrições no fluxo do Assistente antes da geração da recomendação:
  - “Intolerância à Lactose” corresponde ao alerta Xano “Lactose”.
  - “Diabetes (Restrição de Açúcar)” corresponde ao alerta “Açúcar”.
  - “Vegano (Restrição de Origem Animal)” corresponde ao alerta “Origem Animal”.
- Excluir os produtos incompatíveis com qualquer restrição selecionada antes de procurar ou classificar kits, preservando as regras atuais de orçamento, Kit Balancer e diversidade.
- Tratar `alertas_restricao` ausente ou inválido como sem alertas, conforme decisão de produto; somente tags válidas correspondentes às restrições selecionadas desqualificam um produto.
- Limpar o resultado anterior quando as restrições forem alteradas e exigir que o utilizador submeta novamente os critérios para gerar uma recomendação atualizada.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `assistant`: Acrescentar a seleção de restrições do perfil e o filtro de produtos incompatíveis antes da geração de kits.

## Impact

- **Código:** `state.py` para carregar/normalizar alertas, guardar restrições selecionadas e filtrar candidatos; `projeto_suplementos/projeto_suplementos.py` para apresentar as opções de restrição no assistente.
- **Testes:** `tests/test_assistant_recommendation.py` para cobrir mapeamento de opções, exclusão por interseção de alertas e preservação do algoritmo atual quando nenhuma restrição está selecionada.
- **Documentação:** `docs/domain-model.md` para registrar o novo campo JSON do produto e sua função de compatibilidade.
- **Xano:** não se propõe novo endpoint. O consumidor usa `alertas_restricao` como lista JSON de strings, sem alterar os restantes campos do catálogo.

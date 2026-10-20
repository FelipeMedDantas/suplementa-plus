# Proposal

## Why

O assistente aplica filtros de objetivo, orçamento, diversidade e restrições, mas a interface não explica por que cada produto foi escolhido nem apresenta o custo do kit e o saldo de forma completa. Esta Change torna os critérios da recomendação transparentes e mantém visível um aviso de responsabilidade de saúde, com maior destaque quando o utilizador ativa restrições.

## What Changes

- Produzir uma justificativa legível para cada produto recomendado, baseada no objetivo, na posição (principal ou alternativa), na contribuição para um kit equilibrado e nos alertas de restrição disponíveis no catálogo.
- Evitar justificativas que inventem critérios, afirmem benefícios clínicos ou garantam que um produto é seguro; quando alertas estiverem ausentes ou inválidos, não alegar que o produto é livre da substância.
- Exibir um resumo financeiro com orçamento informado, total da recomendação principal e saldo restante, em moeda brasileira e com duas casas decimais. Quando houver alternativa individual, o total e o saldo referem-se à opção principal, não à soma das alternativas.
- Exibir o aviso “Consulte um profissional de saúde ou nutricionista antes de ingerir qualquer suplemento” sempre que o painel do assistente estiver aberto, inclusive antes de uma recomendação e quando nenhum produto for encontrado.
- Dar ao aviso destaque visual de alerta, ícone e texto em negrito quando uma ou mais restrições da Change 04 estiverem selecionadas.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `assistant`: Acrescentar justificativas por produto, resumo financeiro e aviso de saúde sempre visível enquanto o assistente estiver aberto, com destaque condicionado às restrições selecionadas.

## Impact

- **Código:** `state.py` para gerar justificativas e valores financeiros derivados da recomendação; `projeto_suplementos/projeto_suplementos.py` para apresentar justificativas, resumo e aviso de saúde.
- **Testes:** `tests/test_assistant_recommendation.py` para verificar justificativas por tipo de seleção, valores financeiros, alternativa individual, orçamento sem resultado e comportamento do aviso com e sem restrições.
- **Documentação:** `docs/domain-model.md` para descrever a justificativa, os valores financeiros exibidos e o escopo informativo do aviso.
- **Compatibilidade:** não altera o endpoint nem o contrato de escrita do Xano e não introduz dependências externas ou aconselhamento clínico.

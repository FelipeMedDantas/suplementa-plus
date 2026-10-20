# Design

## Context

O catálogo chega do Xano como uma lista de dicionários de produto e a recomendação é calculada no estado do assistente antes de ser publicada para a interface. O formulário atual coleta objetivo e orçamento; o algoritmo já aplica estoque, objetivo, diversidade por `categoria_id`, orçamento e Kit Balancer. A motivação está em [proposal.md](./proposal.md), e o comportamento esperado está em [specs/assistant/spec.md](./specs/assistant/spec.md).

## Goals / Non-Goals

**Goals:**
- Manter as restrições selecionadas no estado da sessão do assistente e permitir selecionar várias opções.
- Aplicar o filtro de alertas aos candidatos antes de qualquer ranking ou tentativa de combinação de kit.
- Preservar o contrato e o conteúdo completo dos produtos recomendados, alterando apenas quais produtos podem ser selecionados.
- Tornar inválida a recomendação visível quando os critérios de restrição forem alterados.

**Non-Goals:**
- Persistir um perfil de saúde, associar restrições a uma conta ou alterar o modelo de autenticação.
- Inferir condições médicas, aconselhar tratamento ou gerar recomendações clínicas.
- Alterar o catálogo, as tags no Xano ou as regras existentes de ranking, orçamento e diversidade.

## Decisions

1. **Guardar as restrições selecionadas na sessão do assistente.** Usar uma coleção de identificadores estáveis de restrição, independente dos rótulos apresentados. Mapear os identificadores `lactose`, `acucar` e `origem_animal` para os valores canônicos do catálogo `Lactose`, `Açúcar` e `Origem Animal`. Checkboxes permitem seleção múltipla explícita; um select de valor único não cobre combinações, e texto livre criaria entradas sem mapeamento confiável.

2. **Comparar tags normalizadas sem alterar os dados do produto.** Aceitar somente `alertas_restricao` que seja uma lista; dentro dela, considerar apenas strings não vazias. Para comparação, remover espaços nas extremidades e ignorar diferenças entre maiúsculas e minúsculas; não aplicar correspondência parcial, sinónimos ou inferência semântica. Ausência, tipo inválido ou lista sem strings válidas equivale a nenhum alerta. Essa tolerância preserva produtos quando o campo novo ainda não está preenchido ou tem formato inesperado, conforme decisão aprovada pelo utilizador.

3. **Aplicar a exclusão antes do algoritmo existente.** Primeiro formar os candidatos por estoque e objetivo, excluir qualquer candidato cuja tag de alerta corresponda a uma restrição selecionada, e então executar sem alterações as regras atuais de orçamento, kit equilibrado, categorias únicas e alternativas individuais. Filtrar após o ranking poderia deixar produtos incompatíveis em kits ou alternativas.

4. **Invalidar resultados em alterações de critérios.** Uma alteração nas restrições selecionadas limpa produtos recomendados, total, indicação de alternativa e mensagens associadas, tal como já ocorre quando objetivo ou orçamento mudam. A recomendação só é recalculada quando o utilizador solicita novamente.

5. **Manter o contrato Xano aditivo.** Ler `alertas_restricao` como campo opcional no produto sem modificar endpoint, payload de escrita ou demais campos. Não é necessária migração de dados ou alteração no serviço Xano.

## Risks / Trade-offs

- **[Campo ausente ou malformado permite que o produto concorra]** → Esta é a política explicitamente escolhida para a Change; testar o comportamento e documentá-lo para que a equipa de catálogo mantenha os arrays válidos no Xano.
- **[Variações de vocabulário entre tags e opções]** → Usar um mapeamento explícito, comparação exata após normalização e testes para cada valor canônico; não usar pesquisa por substring, que poderia excluir produtos indevidamente.
- **[Catálogo reduzido pelas restrições]** → Reutilizar a resposta existente de ausência de recomendações; nunca remover restrições automaticamente nem incluir um produto incompatível para completar o kit.

## Migration Plan

1. Confirmar que o endpoint de catálogo inclui `alertas_restricao` como array JSON de strings; produtos sem esse campo continuam tratados como sem alertas.
2. Implantar em conjunto a leitura do campo, os controles de seleção, o filtro e os testes.
3. Verificar manualmente recomendações com cada restrição, com várias restrições, sem restrições e sem produtos compatíveis.
4. Para rollback, reverter a versão da aplicação que introduziu os controles e o filtro. Não há migração de banco nem alteração de dados a reverter.

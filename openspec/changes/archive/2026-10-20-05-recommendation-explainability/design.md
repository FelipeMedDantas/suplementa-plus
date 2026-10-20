# Design

## Context

O estado mantém `orcamento_input`, `restricoes_selecionadas`, `produtos_recomendados`, `total_recomendado` e o sinalizador de alternativa. O algoritmo seleciona kits de três, depois dois produtos, com restrição de 60% por item; no fallback individual, devolve a recomendação principal e até uma alternativa, ordenadas pela abrangência de tags e depois pelo preço. A interface renderiza esses produtos em cards e o total atual. Consulte [proposal.md](./proposal.md) para a motivação e [specs/assistant/spec.md](./specs/assistant/spec.md) para o contrato comportamental.

## Goals / Non-Goals

**Goals:**
- Derivar explicações determinísticas a partir dos mesmos critérios e da seleção final, sem alterar o algoritmo nem depender de geração por LLM.
- Manter orçamento, total e saldo coerentes com o fluxo existente, especialmente quando duas opções individuais são mostradas.
- Manter o aviso informativo no painel do assistente e tornar sua intensidade visual dependente do estado de restrições já existente.
- Preservar o contrato Xano e tratar dados ausentes com linguagem que não sugira certeza de segurança.

**Non-Goals:**
- Reordenar produtos, mudar a escolha de kits, recalcular preços a partir de `variacoes` ou somar a opção alternativa ao total principal.
- Introduzir avaliação clínica, recomendações médicas, alegações de eficácia ou novas restrições de saúde.
- Tornar o aviso visível fora do painel do assistente fechado.

## Decisions

1. **Construir justificativas determinísticas no estado usando a decisão já tomada pelo algoritmo.** Acrescentar ao modelo de visualização de cada produto uma string `justificativa`, sem alterar campos recebidos do catálogo. Para kits de duas ou três unidades, usar texto que explique o objetivo, a diversidade de categorias e a inclusão no orçamento; não atribuir a um item individual a liderança de abrangência, pois o algoritmo ranqueia a combinação pela soma das tags e preço. No fallback individual, indicar principal ou alternativa e refletir a ordenação real por quantidade de tags válidas, preço decrescente e ordem do catálogo em caso de empate. Gerar templates locais é mais verificável e fiel que solicitar uma justificativa a um modelo generativo.

2. **Expressar compatibilidade de restrição como informação do catálogo, não como garantia de segurança.** Para produtos com uma lista válida de alertas, a justificativa pode dizer que nenhum alerta cadastrado corresponde às restrições selecionadas. Se o campo estiver ausente ou inválido, dizer que o catálogo não permite confirmar a compatibilidade. Não usar “seguro”, “livre de” ou afirmações clínicas. Assim o texto não contradiz a regra existente que trata dados inválidos como ausência de alertas para elegibilidade.

3. **Calcular o resumo financeiro com `Decimal` e o estado do resultado atual.** Usar `orcamento_input` validado, `total_recomendado` e o limite inferior de zero para calcular `saldo = max(0, orçamento - total)`. O algoritmo já define `total_recomendado` como a soma do kit ou, no fallback individual, apenas o preço da opção principal. O resumo apresenta esse total e saldo; nunca soma a alternativa. Com orçamento válido e nenhum resultado, total fica em zero e saldo coincide com o orçamento. Valores monetários devem ser formatados em pt-BR sem converter valores financeiros para ponto flutuante.

4. **Renderizar um painel financeiro próximo aos resultados e o aviso no painel completo do assistente.** O aviso fica visível desde a abertura do assistente, antes de qualquer solicitação, e continua visível com ou sem resultados. Consultar `restricoes_selecionadas` para aplicar a variante visual de alerta (ícone, cor de alerta e negrito); sem filtros, manter uma apresentação informativa mais discreta. O aviso não depende da existência de um produto ou resumo.

5. **Invalidar dados derivados quando os critérios mudarem.** Derivar justificativas, resumo e intensidade do aviso a partir do estado atual em vez de armazenar cópias independentes. Continuar limpando a recomendação existente nos eventos de atualização de objetivo, orçamento e restrições, evitando mostrar textos ou valores financeiros associados a critérios obsoletos.

## Risks / Trade-offs

- **[Justificativas genéricas podem parecer pouco informativas para kits]** → Descrever os critérios realmente avaliados para o conjunto e evitar falsa precisão individual; testar texto por tamanho de kit e fallback.
- **[Alertas ausentes ainda deixam produtos elegíveis conforme Change 04]** → Usar texto de compatibilidade não confirmada quando o catálogo não oferece uma lista válida e manter o aviso de saúde visível.
- **[Formatação monetária pode divergir do valor calculado se usar float]** → Fazer subtrações e arredondamento com `Decimal`; testar valores com centavos, separador decimal e limite de saldo.
- **[A opção alternativa pode ser confundida com parte do kit]** → Rotular explicitamente principal e alternativa; resumo e saldo usam apenas a principal.

## Migration Plan

1. Não há migração de banco nem alteração no Xano; a implementação é aditiva ao estado de visualização e à interface.
2. Implantar em conjunto as justificativas, o resumo, o aviso e os testes direcionados.
3. Validar cenários de kit, alternativa, catálogo sem alertas e filtros ativos; confirmar total e saldo em relação ao orçamento.
4. Para rollback, reverter a versão da aplicação que introduziu os campos de visualização e os componentes adicionais.

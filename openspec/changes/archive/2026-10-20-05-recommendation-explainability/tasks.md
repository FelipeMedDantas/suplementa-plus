# Tasks

## 1. Estado explicável e cálculos financeiros

- [x] 1.1 Gerar justificativa determinística para cada produto recomendado a partir do tipo de kit, sua posição principal/alternativa, objetivo, orçamento e alertas cadastrados; testar kits, ranking da alternativa e catálogo com alertas ausentes ou inválidos, confirmando que o texto não faz afirmações clínicas.
- [x] 1.2 Calcular orçamento, total principal e saldo com `Decimal`, usando apenas `preco_base` e excluindo a alternativa individual do total; testar um kit, principal com alternativa, ausência de resultados, valores com centavos e formatação em reais com duas casas.
- [x] 1.3 Atualizar `docs/domain-model.md` para documentar as justificativas, o significado do total/saldo quando existe alternativa e o caráter informativo do aviso; verificar a coerência com os helpers e estados implementados.

## 2. Interface de transparência e responsabilidade

- [x] 2.1 Exibir em cada card a justificativa dinâmica e identificar claramente principal e alternativa quando aplicável; validar visualmente kit e fallback individual, garantindo que cada texto corresponda ao item.
- [x] 2.2 Exibir o resumo de orçamento informado, total principal e saldo restante com valores formatados; validar no navegador que a alternativa não é somada e que o caso sem resultados mostra total zero e saldo igual ao orçamento.
- [x] 2.3 Exibir o aviso “Consulte um profissional de saúde ou nutricionista antes de ingerir qualquer suplemento” em todo painel aberto e aplicar ícone, cor de alerta e negrito quando restrições estiverem selecionadas; verificar painel antes de gerar, com resultado, sem resultado e sem filtros ativos.
- [x] 2.4 Compilar a aplicação Reflex com `reflex compile --dry` e verificar que a interface atualiza justificativas, resumo e destaque após alterar objetivo, orçamento ou restrições.

## 3. Verificação integrada

- [x] 3.1 Executar `tests/test_assistant_recommendation.py` e confirmar regressão do algoritmo existente, justificativas para kits e alternativa, cálculo financeiro e tratamento seguro de alertas ausentes.
- [x] 3.2 Percorrer manualmente o assistente com e sem restrições selecionadas, com recomendação, alternativa e sem produtos elegíveis; verificar que justificativas e resumo correspondem aos dados e que o aviso médico permanece visível no painel.

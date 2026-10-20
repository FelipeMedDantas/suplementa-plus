# Spec Delta

## ADDED Requirements

### Requirement: REQ-03 - Seleção de restrições do utilizador
O assistente MUST permitir ao utilizador selecionar zero ou mais restrições de saúde ou alimentares antes de solicitar uma recomendação.

#### Scenario: Opções de restrição disponíveis
- **WHEN** o utilizador abre o formulário do assistente
- **THEN** pode selecionar “Intolerância à Lactose”, “Diabetes (Restrição de Açúcar)” e “Vegano (Restrição de Origem Animal)”, correspondentes respectivamente às tags “Lactose”, “Açúcar” e “Origem Animal” do catálogo

#### Scenario: Utilizador sem restrições
- **WHEN** o utilizador não seleciona nenhuma restrição
- **THEN** o assistente gera a recomendação aplicando as regras vigentes sem excluir produtos por alerta de restrição

#### Scenario: Alteração de restrições após uma recomendação
- **WHEN** o utilizador altera as restrições selecionadas depois de obter uma recomendação
- **THEN** o resultado anterior é invalidado e o assistente exige uma nova solicitação para gerar uma recomendação com os critérios atualizados

### Requirement: REQ-04 - Exclusão de produtos incompatíveis com restrições
O assistente MUST excluir, antes de classificar ou montar kits, qualquer produto cujo array `alertas_restricao` contenha uma tag correspondente a uma restrição selecionada pelo utilizador.

#### Scenario: Produto contém alerta correspondente
- **WHEN** o utilizador seleciona uma ou mais restrições e um produto tem em `alertas_restricao` uma tag correspondente a qualquer uma delas
- **THEN** o produto é removido dos candidatos e não pode aparecer em nenhuma recomendação ou alternativa individual

#### Scenario: Produto contém somente alertas não selecionados
- **WHEN** o produto tem alertas em `alertas_restricao`, mas nenhum corresponde às restrições selecionadas
- **THEN** o produto permanece elegível para as demais regras de objetivo, estoque, categoria e orçamento

#### Scenario: Campo de alertas ausente ou inválido
- **WHEN** o utilizador selecionou restrições e um produto tem `alertas_restricao` ausente, não representado como array JSON ou sem tags válidas
- **THEN** o produto é tratado como sem alertas e não é excluído por essa regra

#### Scenario: Alertas não são convertidos em restrições
- **WHEN** um produto contém alertas de restrição no catálogo
- **THEN** o assistente não os interpreta como restrições do utilizador nem altera a seleção desse utilizador sem uma opção correspondente ter sido marcada

#### Scenario: Proteção de restrições preserva as regras do kit
- **WHEN** produtos incompatíveis são excluídos por restrições selecionadas
- **THEN** o assistente monta o resultado restante aplicando as regras vigentes de Kit Balancer, diversidade estrita por `categoria_id` e limite de orçamento

#### Scenario: Nenhum produto compatível permanece
- **WHEN** todos os produtos que correspondem ao objetivo e têm estoque são excluídos pelas restrições selecionadas ou pelas demais regras vigentes
- **THEN** o assistente informa que não há recomendações disponíveis e não sugere um produto incompatível

# Modelo de Domínio e Banco de Dados - Suplementa+

## Entidades Principais
1. **Usuario:** Registra dados pessoais (nome, email).
2. **PerfilBiometrico:** Registra peso, altura, objetivo (HIPERTROFIA, EMAGRECIMENTO, etc.) e orçamento máximo.
3. **Produto (Xano):** O registo canônico do catálogo contém `id`, `nome`, `marca`, `categoria_id`, `preco_base`, `estoque`, `descricao`, `imagem`, `objetivo_tags` e `variacoes`. `objetivo_tags` e `variacoes` são campos JSON; `objetivo_tags` é uma lista de objetivos associáveis ao produto. Durante a transição, o consumidor também aceita os aliases atuais `objetivo_tag` (lista), `Nome` e `imagem_url`, preservando-os e preenchendo as chaves canônicas na recomendação. O assistente usa `preco_base` para filtrar o orçamento e calcular o total, sem inferir o preço a partir de `variacoes`.
4. **RecomendacaoIA:** Armazena a justificativa gerada pela IA e o valor total do kit sugerido.
5. **ItemRecomendacao:** Relaciona os produtos escolhidos à recomendação gerada.

## Entrada e Saída da IA
- **Entrada (Input):** Objetivo selecionado, orçamento máximo e lista de produtos do catálogo Xano.
- **Seleção:** Considera apenas produtos com `estoque > 0` e objetivo presente em `objetivo_tags`; respeita uma única ocorrência por `categoria_id`, prefere kits de três itens (depois dois e, por fim, um), limita cada `preco_base` a 60% do orçamento e nunca ultrapassa o total disponível. Entre kits da mesma dimensão, prioriza abrangência total de tags e depois maior soma de `preco_base`.
- **Saída (Output):** Lista dos produtos completos selecionados, preservando `imagem`, `descricao` e o JSON de `variacoes`, além do total calculado exclusivamente a partir de `preco_base`. A variação é retornada intacta, mas não altera o custo considerado pelo assistente.
# Modelo de Domínio e Banco de Dados - Suplementa+

## Entidades Principais
1. **Usuario:** Registra dados pessoais (nome, email).
2. **PerfilBiometrico:** Registra peso, altura, objetivo (HIPERTROFIA, EMAGRECIMENTO, etc.) e orçamento máximo.
3. **Produto:** Registra nome, marca, preço, categoria e objetivo principal.
4. **RecomendacaoIA:** Armazena a justificativa gerada pela IA e o valor total do kit sugerido.
5. **ItemRecomendacao:** Relaciona os produtos escolhidos à recomendação gerada.

## Entrada e Saída da IA
- **Entrada (Input):** Dados do `PerfilBiometrico` + Lista de `Produtos` do banco.
- **Saída (Output):** Gravação na tabela `RecomendacaoIA` com justificativa e itens selecionados sem ultrapassar o orçamento.
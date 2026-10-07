# Spec: Assistente Inteligente Suplementa+

## Contexto
Funcionalidade secundária do e-commerce que recomenda um kit de suplementos personalizado com base no perfil biométrico e financeiro do usuário.

## Requisitos do Sistema

### 1. Coleta de Dados do Usuário
- O sistema deve solicitar: Peso (kg), Altura (cm), Objetivo principal (ex: Hipertrofia, Emagrecimento, Resistência) e Orçamento Máximo (R$).

### 2. Recomendação de Kit
- O motor de recomendação deve cruzar o perfil com os produtos disponíveis em estoque no Xano.
- A soma dos preços dos produtos no kit recomendado não pode exceder o orçamento máximo informado.

## Regras de Negócio
- Caso nenhum kit completo caiba no orçamento, o sistema deve sugerir o produto prioritário de maior valor nutricional para o objetivo informado.
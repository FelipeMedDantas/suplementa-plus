# OpenSpec Explore: Suplementa+

## Contexto e Objetivo
O **Suplementa+** é uma plataforma e-commerce de suplementação alimentar desenvolvida para simplificar a jornada de compra e escolha de suplementos. A solução combina a experiência tradicional de navegação e compra com uma funcionalidade secundária de assistente inteligente para orientação personalizada do consumidor.

---

## 1. Decomposição do Sistema em Módulos

O sistema é dividido em 5 módulos principais:

1. **Catálogo & E-commerce (Core):**
   * Exibição dos produtos divididos por categorias (Proteínas, Creatinas, Vitaminas, etc.).
   * Detalhes do produto: preço, marca, estoque, tabela nutricional e imagem.

2. **Carrinho & Checkout:**
   * Gerenciamento de itens selecionados e cálculo do total.
   * Simulação de pedido e checkout.

3. **Assistente Inteligente Suplementa+ (Feature Secundária):**
   * Coleta de perfil do usuário (peso, altura, objetivo e orçamento máximo).
   * Cruzamento de dados com o catálogo para sugestão do kit ideal dentro do limite financeiro.

4. **Integração & API Backend (Xano):**
   * Gestão da base de dados relacional (tabelas `produto` e `categoria`).
   * Exposição dos endpoints REST (`GET /produto`, `GET /categoria`).

5. **Interface do Usuário (Reflex):**
   * Frontend reativo em Python consumindo as APIs REST via biblioteca `requests`.

---

## 2. Gráfico de Dependências de Módulos

```text
[ Xano (Backend / Banco) ]
       │
       │ (APIs REST HTTP)
       ▼
[ State.py (Reflex / Estado) ]
       │
       ├─────────────────────────────────┐
       ▼                                 ▼
[ Módulo Catálogo/Vitrine ]    [ Assistente Suplementa+ ]
       │                                 │
       └────────────────┬────────────────┘
                        ▼
            [ Carrinho / Checkout ]
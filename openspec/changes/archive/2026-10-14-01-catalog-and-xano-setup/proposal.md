# Proposal: Catálogo e Integração Xano (Change 01)

## Why

A plataforma Suplementa+ necessita de uma vitrine inicial funcional para exibir suplementos alimentares por categoria, permitindo aos utilizadores visualizar produtos cadastrados em tempo real através do backend Xano.

## What Changes

- Disponibilizar categorias e produtos consultáveis no catálogo a partir dos endpoints existentes no Xano.
- Exibir categorias e produtos numa vitrine responsiva com dados de preço e disponibilidade.
- Tratar falhas de comunicação com o serviço de dados sem derrubar a página.
- Preservar preços com precisão decimal e impedir que produtos sem estoque sejam usados em simulações.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `catalog`: definir o comportamento observável do catálogo, incluindo categorias, atributos de produtos, exibição, disponibilidade, preços e falhas de carregamento.

## Impact

- **Xano:** tabelas `categoria` e `produto`, com endpoints de consulta `GET /categoria` e `GET /produto`.
- **Reflex:** estado de catálogo em `state.py` e vitrine em `projeto_suplementos/projeto_suplementos.py`.
- **Escopo:** autenticação e processamento de pagamentos permanecem fora desta mudança.
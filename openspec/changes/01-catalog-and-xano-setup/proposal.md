# Proposal: Setup do Catálogo e Integração Xano (Change 01)

## Contexto & Motivação
A plataforma Suplementa+ necessita de uma vitrine inicial funcional para exibir suplementos alimentares por categoria, permitindo aos utilizadores visualizar produtos cadastrados em tempo real através do backend Xano.

## Objetivo
Implementar a arquitetura base do e-commerce integrando o frontend Reflex (Python) com os endpoints REST do Xano para listagem de categorias e produtos.

## Escopo da Mudança
- Configuração do banco de dados no Xano (tabelas `categoria` e `produto`).
- Criação das rotas REST de consulta (`GET /categoria`, `GET /produto`).
- Implementação da gestão de estado no Reflex (`state.py`).
- Construção da interface responsiva da vitrine (`projeto_suplementos.py`).

## Limitações & Fora de Escopo
- Autenticação de utilizadores (diferida para alterações futuras).
- Processamento real de pagamentos.
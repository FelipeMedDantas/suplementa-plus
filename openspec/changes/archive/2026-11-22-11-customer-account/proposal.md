# Proposal

## Why

Clientes autenticados ainda não têm uma área para consultar e administrar seus endereços salvos. Um painel de conta cria esse ponto de acesso sem antecipar operações de segurança ou pagamentos planejadas para ondas futuras.

## What Changes

- Criar a página autenticada `/conta`, com navegação em abas para endereços, segurança e pedidos.
- Listar e excluir endereços da conta usando a API Xano com o token da sessão.
- Disponibilizar no cabeçalho um acesso discreto à conta para usuários autenticados.
- Preparar as abas de segurança e pedidos com estados visuais informativos, sem implementar alteração de senha, exclusão de conta ou pagamentos nesta onda.

## Capabilities

### New Capabilities
- `account`: Painel do cliente autenticado, navegação em abas e gestão de endereços salvos.

### Modified Capabilities

## Impact

- `state.py`: estado e chamadas autenticadas à API Xano para endereços.
- `projeto_suplementos/projeto_suplementos.py`: rota `/conta`, componentes das abas e acesso no cabeçalho.
- Xano: uso dos endpoints existentes `GET /enderecos` e `DELETE /enderecos/{id}`.
- Sem novas dependências; alteração de senha, exclusão da conta e integração de pagamentos permanecem fora do escopo desta onda.

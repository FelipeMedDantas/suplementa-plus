# Tasks

## 1. Estado e integração de endereços

- [x] 1.1 Criar `AccountState` com listagem e exclusão autenticadas no Xano, feedback de carregamento/erro/sucesso e verificar a sintaxe de `state.py` com `python3 -m py_compile state.py`.

## 2. Painel e navegação

- [x] 2.1 Criar a rota protegida `/conta`, as três abas e o acesso “Minha Conta” para sessões autenticadas; verificar a sintaxe do app com `python3 -m py_compile projeto_suplementos/projeto_suplementos.py`.

## 3. Validação integrada

- [x] 3.1 Validar a change com `openspec validate 11-customer-account` e executar a verificação de compilação Python para `state.py` e `projeto_suplementos/projeto_suplementos.py`.

## 4. Onda 2 - Segurança da conta

- [x] 4.1 Documentar na spec os fluxos de troca de senha e exclusão autenticadas e verificar com `openspec validate 11-customer-account`.
- [x] 4.2 Implementar validação, integração com Xano e limpeza segura de estado em `AccountState`; verificar com `python3 -m py_compile state.py`.
- [x] 4.3 Conectar os formulários e a confirmação da zona de perigo à aba Segurança; verificar a sintaxe e a importação da aplicação Reflex.
- [x] 4.4 Validar a change em modo estrito e compilar/importar os dois módulos alterados.

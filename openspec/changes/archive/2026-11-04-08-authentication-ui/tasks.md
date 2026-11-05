# Tasks

## 1. Modal e formulários de autenticação

- [x] 1.1 Criar estrutura visual premium e responsiva para login e cadastro no modal global; validar propriedades e layout com `reflex compile --dry`.
- [x] 1.2 Ligar campos e ações de login ao `AuthState`, exibir erros e manter o modal aberto em falha; validar compilação e comportamento no navegador.
- [x] 1.3 Ligar cadastro com nome, e-mail, senha e confirmação; validar os dados antes do Xano e apresentar erro/sucesso sem login automático.
- [x] 1.4 Montar o modal no catálogo e no carrinho, alternar login/cadastro sem navegar, e remover páginas dedicadas; validar em desktop e mobile.

## 2. Documentação da experiência de autenticação

- [x] 2.1 Atualizar proposta, spec e design da Change 08 para documentar modal global, identidade visual e integração com `AuthState`; validar com `openspec validate "08-authentication-ui" --strict`.

## 3. Refinamentos pós-login

- [x] 3.1 Exibir toast “Login realizado com sucesso!” somente após resposta aceite e token válido; validar com teste direcionado sem chamada real ao Xano.
- [x] 3.2 Renderizar condicionalmente o cabeçalho com saudação e ação de logout quando autenticado, mantendo botão de entrar quando não autenticado; validar catálogo e carrinho no navegador.
- [x] 3.3 Executar testes direcionados, `reflex compile --dry`, `openspec validate "08-authentication-ui" --strict` e `git diff --check`; verificar sucesso, erro e logout sem criar conta real.
- [x] 3.4 Mover a ação de logout para o menu dropdown acionado pelo ícone e nome da conta; validar a compilação e seleção do item nos cabeçalhos do catálogo e do carrinho.
- [x] 3.5 Reexecutar testes direcionados, `reflex compile --dry`, `openspec validate "08-authentication-ui" --strict` e `git diff --check`.

# Tasks

## 1. Estado e integração com Xano

- [x] 1.1 Definir `AuthState` como subestado Reflex, declarar dados de autenticação, persistir token com `rx.LocalStorage` e derivar `is_logged_in`; verificar a definição e compilar a aplicação com `reflex compile --dry`.
- [x] 1.2 Implementar login e cadastro nos endpoints Xano com validação de payload e propagação de erros; verificar sucesso e rejeição usando respostas HTTP simuladas.
- [x] 1.3 Implementar logout e validação em `/auth/me`, incluindo limpeza em HTTP 401/403 e preservação do token em falhas temporárias; verificar os cenários com respostas simuladas.

## 2. Contrato e documentação

- [x] 2.1 Documentar requisitos de autenticação, persistência de sessão, cadastro, login, validação e logout em `specs/user-auth/spec.md`; verificar a estrutura e os cenários BDD com `openspec validate`.
- [x] 2.2 Registrar a implementação da Change 07 no overview do projeto e documentar limites de escopo e decisões de segurança; verificar o estado descrito contra `state.py`.

## 3. Validação

- [x] 3.1 Executar `reflex compile --dry`, os testes existentes do estado e verificações simuladas dos fluxos AuthState; confirmar que a implementação não cria interface visual nem altera endpoints Xano.

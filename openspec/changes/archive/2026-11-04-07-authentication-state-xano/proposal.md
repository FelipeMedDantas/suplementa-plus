# Proposal

## Why

O Xano já disponibiliza autenticação de utilizadores, mas o estado Reflex ainda não possui uma fonte de sessão que retenha o token no navegador nem operações para iniciar sessão, criar conta, validar a sessão e terminar sessão. Esta mudança documenta a camada de estado necessária para que futuras interfaces possam usar autenticação sem misturar lógica de apresentação com chamadas ao serviço.

## What Changes

- Definir o estado de autenticação como subestado Reflex do estado principal existente.
- Guardar o token de autenticação no `LocalStorage` do navegador e derivar `is_logged_in` da sua presença.
- Implementar chamadas ao Xano para login, cadastro e validação em `/auth/me`, incluindo mensagens de erro e limpeza de sessão.
- Não criar telas, componentes visuais, proteção de rotas nem autorização de operações administrativas nesta etapa.

## Capabilities

### New Capabilities

- `user-auth`: gerir a sessão de autenticação e os dados básicos do utilizador através dos endpoints Xano existentes.

### Modified Capabilities

Nenhuma.

## Impact

- `state.py`: classe `AuthState`, estado de sessão e handlers para login, signup, logout e validação da sessão.
- Xano: consumo dos endpoints existentes `POST /auth/login`, `POST /auth/signup` e `GET /auth/me`; sem alteração do backend.
- Interface Reflex: nenhuma alteração visual nesta mudança. A UI poderá consumir `AuthState` posteriormente.

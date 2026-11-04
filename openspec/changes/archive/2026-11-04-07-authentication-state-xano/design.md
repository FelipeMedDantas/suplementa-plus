# Design

## Context

O `ProductState` já concentra o estado Reflex da aplicação e usa `requests` para consultar o mesmo grupo de API Xano do catálogo. A classe `AuthState` existente herda de `ProductState`; os endpoints de autenticação são consumidos por handlers síncronos com timeout. Ver `proposal.md` e `specs/user-auth/spec.md` para motivação e contrato observável.

## Goals / Non-Goals

**Goals:**

- Reutilizar o grupo de API Xano existente e manter a autenticação no estado Reflex, sem acoplar handlers a componentes visuais.
- Persistir o token no navegador e expor identidade, role e resultado de sessão através de vars do estado.
- Tratar erros HTTP, falhas de conexão e respostas inválidas sem considerar uma resposta malformada como login bem-sucedido.

**Non-Goals:**

- Criar telas, componentes, navegação condicional, guards de rota ou autorização efetiva de operações administrativas.
- Alterar tabelas, endpoints ou políticas de autenticação do Xano.
- Persistir senha, perfil ou dados de sessão no servidor da aplicação.

## Decisions

1. **Subestado de autenticação herdado do estado principal.** `AuthState` herda de `ProductState`, conforme permitido pelo fluxo atual, para poder ser referenciado como subestado Reflex sem criar outra hierarquia de estado. A alternativa de estado independente pode reduzir o escopo do estado de autenticação, mas exigiria uma integração explícita com o estado raiz; essa separação fica fora desta implementação.

2. **Token com `rx.LocalStorage`.** O token é uma var Reflex com nome de armazenamento estável, para persistir no navegador após recarregar a página. O logout atribui string vazia ao token, removendo a sessão local. Esta opção foi escolhida em vez de `rx.Cookie`; LocalStorage não é HttpOnly e a presença do token, isoladamente, não confirma que ele continua válido.

3. **Autenticação avaliada em duas etapas.** `is_logged_in` deriva apenas da existência de token, enquanto `check_session` consulta `/auth/me` e atualiza o perfil. HTTP 401/403 limpa a sessão; falhas temporárias ou erros de serviço preservam o token e informam erro para permitir nova tentativa. A validação não é executada automaticamente nesta etapa porque não há interface nem ciclo de carregamento de autenticação integrado.

4. **Contrato de resposta tolerante aos formatos comuns do Xano.** Login aceita token nas chaves `authToken`, `auth_token` ou `token`, e lê os dados do utilizador de `user` ou do objeto raiz. O perfil é limitado às roles `cliente` e `admin`; `nome` é opcional e fica vazio quando a API não o fornece. A tabela descrita para esta mudança não exige envio de nome no cadastro.

5. **Cadastro sempre como cliente.** O payload de signup envia `role: cliente`; o cliente não pode escolher `admin` por meio do estado. O Xano continua responsável por impor a política de roles, pois um valor fixado no cliente não substitui autorização no servidor.

6. **Chamadas HTTP síncronas com timeout explícito.** Os handlers usam `requests` com timeout de 10 segundos, coerente com o carregamento atual do catálogo. A alternativa assíncrona foi deixada para uma evolução que reestruture também o padrão de integração da aplicação.

## Risks / Trade-offs

- **Token em LocalStorage pode ser acessado por JavaScript executado na origem** → manter a proteção contra XSS e nunca registar tokens ou senhas; para maior proteção contra roubo via script, avaliar cookie HttpOnly configurado pelo backend.
- **Role no estado não protege operações administrativas** → validar permissões no Xano em cada endpoint protegido; não usar apenas a UI ou `AuthState.role` como controle de acesso.
- **Formato real de resposta do Xano pode divergir dos aliases tratados** → confirmar os schemas das três rotas antes de ligar a UI e ajustar testes de integração ao contrato efetivo.
- **`nome` pode não existir na tabela/retorno atual** → tratá-lo como opcional; não enviar campo de nome no signup sem confirmar que o endpoint e o modelo o aceitam.
- **Requisições síncronas podem ocupar o worker durante a espera** → manter timeout e considerar integração assíncrona se latência ou concorrência se tornarem problema.

## Migration Plan

Não há migração de dados nem alteração de endpoints. A lógica de estado já se encontra em `state.py`; esta change registra o contrato e as decisões para orientar a futura UI. Validar o grupo de API e os nomes das chaves com respostas de teste do Xano antes da integração de interface. Para rollback, remover o subestado de autenticação e a chave LocalStorage; não é necessário alterar dados persistidos no backend.

# Design

## Context

O catálogo e o carrinho são páginas Reflex distintas no módulo `projeto_suplementos/projeto_suplementos.py`. O componente controlado de autenticação já está montado nas duas páginas, e `AuthState` em `state.py` já coordena login, cadastro, sessão e logout. A Change 08 consolida o fluxo visual e os refinamentos pós-login; ver `proposal.md` e `specs/user-auth/spec.md` para motivação e contrato observável.

## Goals / Non-Goals

**Goals:**

- Manter o mesmo modal e estado de autenticação acessíveis no catálogo e no carrinho.
- Confirmar sucesso de login sem depender apenas de fechar o modal.
- Renderizar no cabeçalho ações coerentes com `AuthState.is_logged_in`.
- Preservar a validação de cadastro, token persistido e integração atual com Xano.

**Non-Goals:**

- Alterar endpoints, payloads existentes além dos campos já exigidos no cadastro, ou políticas Xano.
- Tratar a visibilidade do cabeçalho como autorização de recursos ou operações administrativas.
- Reintroduzir páginas de formulário dedicadas ou criar recuperação de senha.

## Decisions

1. **Manter o overlay como componente compartilhado.** A versão Reflex instalada não expõe no namespace de temas um overlay de diálogo estilável; o `rx.box` fixo implementado mantém a aparência pedida e a semântica de diálogo. O mesmo helper é montado no catálogo e no carrinho para evitar divergência.

2. **Disparar toast somente após validar a resposta de login.** O evento de sucesso é emitido depois de confirmar resposta HTTP válida e token não vazio; respostas recusadas ou malformadas não exibem confirmação. O modal fecha após sessão estabelecida, enquanto o toast informa o resultado.

3. **Usar `AuthState.is_logged_in` como fonte de apresentação do cabeçalho.** A condição substitui o botão de entrada por um acionador de menu de conta com ícone e nome; a opção “Sair” fica dentro do menu. O nome vem de `AuthState.nome`; se a API não fornecer nome, o acionador usa uma alternativa neutra em vez de mostrar texto vazio. A role não é usada como autorização.

4. **Preservar feedback e formulário compartilhado.** Erros de login/cadastro ficam no modal como callouts acessíveis; o toast é reservado à confirmação breve do login. A alternância de formulário limpa erros anteriores, e o cadastro aceite continua sem iniciar sessão automaticamente.

5. **Manter os caminhos de login/cadastro fora da navegação por URL.** A abertura é feita pelos controles de conta nos cabeçalhos; as páginas dedicadas não são registadas. A ação de sair limpa sessão e estado de formulário conforme o handler atual.

## Risks / Trade-offs

- **O toast pode ser disparado em fluxo de evento antes da atualização visual do estado** → emitir a notificação somente no ramo de sucesso após validar token, e verificar no navegador.
- **O nome do perfil pode estar ausente no retorno Xano** → usar saudação com fallback neutro e não inferir identidade a partir do e-mail.
- **`is_logged_in` deriva da presença do token local** → manter `check_session` como validação do servidor e não tratar o cabeçalho condicional como controle de acesso.
- **Toast e callout podem duplicar feedback** → usar toast apenas para login aceite; reservar callout para erro e cadastro.

## Migration Plan

Sem migração de dados e sem alteração de endpoints. Atualizar o handler de login e o cabeçalho condicional; validar cenários de sucesso/erro, logout, compilação e exibição em desktop/mobile. Para rollback, remover o toast e restaurar o botão estático sem alterar o modal ou a persistência da sessão.

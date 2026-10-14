# Design: Catálogo e Xano

## Context

Consulte `proposal.md` para a motivação e `specs/catalog/spec.md` para os requisitos observáveis. A aplicação usa Reflex, estado em `state.py` e endpoints REST no Xano. A página da vitrine está em `projeto_suplementos/projeto_suplementos.py`.

## Goals / Non-Goals

**Goals:**
- Reutilizar os endpoints do Xano para popular estado de produtos e categorias.
- Apresentar dados do catálogo numa grade adaptável a diferentes larguras.
- Tratar erros de rede de modo que a página não falhe silenciosamente nem apresente dados incompletos como sucesso.

**Non-Goals:**
- Implementar autenticação, carrinho ou processamento de pagamentos.
- Alterar o backend Xano além das tabelas e endpoints do catálogo previstos para esta change.

## Decisions

### Separação entre vitrine e origem dos dados

O frontend Reflex renderiza categorias e cards de produtos; o estado centraliza a carga de dados e comunica com os endpoints `GET /categoria` e `GET /produto` do Xano. As categorias têm `id`, `nome` e `descricao`. Os produtos têm `id`, `nome`, `marca`, `preco`, `estoque`, `imagem_url`, `descricao`, `objetivo_tag` e `categoria_id`.

### Carregamento da página

A página solicita os dados ao ser montada e usa os resultados do estado para exibir a vitrine. Falhas HTTP ou de rede devem ser registradas e mantidas distinguíveis de uma resposta vazia válida.

### Exibição de preço e disponibilidade

O preço é tratado como valor decimal para apresentação em reais. Produtos com estoque igual a zero podem continuar visíveis no catálogo, mas não podem ser incluídos em simulações de compra.

## Risks / Trade-offs

- **Endpoints indisponíveis ou respostas inválidas** → registrar o erro e manter a interface num estado de falha/carregamento explícito, sem indicar sucesso.
- **Precisão monetária perdida por ponto flutuante** → manter valores de preço em representação decimal no armazenamento e nas operações monetárias.
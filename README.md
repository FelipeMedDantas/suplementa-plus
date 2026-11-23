# Suplementa+

Plataforma web full-stack para descoberta, recomendação e compra de suplementos alimentares. O Suplementa+ reúne catálogo, recomendações orientadas pelos objetivos e orçamento do cliente, checkout e gestão administrativa em uma aplicação Python/Reflex integrada a uma API REST no Xano.

## Visão geral

Consumidores encontram suplementos por categoria, consultam detalhes e variações, recebem recomendações, calculam frete e podem concluir pedidos. Clientes autenticados também gerenciam endereços e acompanham seus pedidos. Administradores mantêm produtos e categorias e atualizam o andamento dos pedidos.

O fluxo busca resolver a fragmentação entre pesquisa de produtos, comparação de opções e compra, mantendo os dados e as operações de negócio no backend Xano. A recomendação deve respeitar o limite de orçamento informado pelo usuário.

## Stack tecnológica

| Tecnologia | Responsabilidade |
|---|---|
| Python | Estados, regras de interface e integração HTTP |
| Reflex | Aplicação web reativa, componentes, rotas e eventos |
| Xano | Backend as a Service, persistência e API REST da aplicação |
| ViaCEP | Consulta de endereço a partir do CEP |
| Asaas | Processamento de pagamento acionado pelo backend Xano |
| OpenSpec | Especificação de requisitos e mudanças orientadas a capacidades |
| pytest | Testes automatizados dos estados e fluxos |

O código Python chama o Xano e o ViaCEP; não foi identificada uma chamada direta ao SDK/API do Asaas no app. A cobrança é solicitada por meio de `POST /pedidos/cobrar`, e a integração com o Asaas e suas credenciais ficam no lado do Xano.

## Arquitetura e estrutura

```text
.
├── projeto_suplementos/
│   ├── projeto_suplementos.py  # Páginas, componentes e rotas Reflex
│   └── assets/                 # Recursos estáticos da interface
├── state.py                    # Estados Reflex, regras e chamadas às APIs
├── rxconfig.py                 # Configuração do projeto Reflex
├── requirements.txt            # Dependências Python
├── tests/                      # Testes pytest dos estados e fluxos
├── docs/                       # Documentação funcional e técnica
└── openspec/
    ├── specs/                  # Especificações vigentes por capacidade
    └── changes/                # Propostas, tarefas e histórico de mudanças
```

### Estados principais

Os estados são definidos em [`state.py`](./state.py). A hierarquia compartilha dados e comportamentos entre os fluxos:

- **`ProductState`**: catálogo, filtros, busca, carrinho e recomendações.
- **`ProductDetailState`**: carregamento do detalhe, galeria, variações, estoque e frete; herda de `ProductState`.
- **`AuthState`**: autenticação, perfil e papel do usuário; herda de `ProductState`.
- **`CheckoutState`**: endereço, validação do CEP e criação/cobrança do pedido; herda de `AuthState`.
- **`AccountState`**: endereços e dados do painel do cliente; herda de `AuthState`.
- **`AdminState`**: gestão de produtos, categorias, pedidos e métricas; herda de `AuthState`.

Não há uma classe separada chamada `CartState`: o carrinho faz parte de `ProductState`.

As páginas estão em [`projeto_suplementos/projeto_suplementos.py`](./projeto_suplementos/projeto_suplementos.py). As rotas registradas incluem:

| Rota | Conteúdo |
|---|---|
| `/` | Página inicial e vitrine |
| `/produtos` | Catálogo |
| `/produto/[id]` | Detalhe de produto |
| `/carrinho` | Itens e resumo do carrinho |
| `/checkout` | Finalização da compra |
| `/conta` | Conta e endereços do cliente |
| `/admin` | Painel administrativo |

As capacidades e seus requisitos funcionais estão descritos em [`openspec/specs/`](./openspec/specs/). O arquivo [`docs/schema.sql`](./docs/schema.sql) é uma referência legada e não deve ser interpretado como o schema em execução no Xano.

## Funcionalidades por perfil

### Visitante e cliente (`user`)

- Navegar e filtrar o catálogo, consultar produtos, variações, estoque e alertas.
- Usar o assistente de recomendações conforme objetivos e orçamento.
- Adicionar itens ao carrinho, consultar frete pelo CEP e iniciar o checkout.
- Criar conta, entrar e consultar o perfil autenticado.
- Gerenciar endereços salvos e consultar pedidos.
- Solicitar cobrança por Pix ou cartão pelo fluxo de pagamento disponibilizado pelo backend.

Algumas ações, como checkout, endereços e pedidos, exigem autenticação.

### Administrador (`admin`)

- Acessar o painel administrativo mediante verificação do papel `admin`.
- Consultar métricas, buscar produtos e manter produtos, categorias e seus dados associados.
- Consultar pedidos e atualizar seus status.

O estado da aplicação envia Bearer Token nas operações autenticadas e verifica o papel do usuário para a interface administrativa. As regras de autorização/precondition do lado do Xano devem também ser configuradas e verificadas no workspace Xano.

## Instalação e execução local

Pré-requisitos: Python compatível com a versão de Reflex declarada no projeto e acesso aos serviços Xano/ViaCEP necessários para os fluxos integrados.

No macOS/Linux, a partir da raiz do repositório:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
reflex run
```

Não execute `reflex init` em um projeto já configurado. O comando `reflex run` inicia a aplicação Reflex; o terminal informa o endereço local.

### Configuração de serviços e variáveis

No estado atual do código, não há leitura de arquivo `.env` nem de variáveis de ambiente para configurar os serviços. Portanto, criar um `.env` não altera os endpoints usados pelo app. A URL base do Xano e a URL do ViaCEP estão definidas em `state.py`; para apontar o projeto a outro ambiente Xano, é necessário alterar a configuração correspondente no código.

Não há chave do Asaas a configurar no cliente Python: o app solicita a cobrança ao Xano, e credenciais de pagamento devem permanecer configuradas e protegidas no backend. Não inclua tokens, senhas ou chaves reais no repositório.

## Testes automatizados

Com o ambiente virtual ativado, execute a suíte:

```bash
PYTHONPATH=. python -m pytest -q
```

Os testes cobrem autenticação, catálogo, recomendações, detalhes de produto, checkout, proteção de rotas, pedidos e estado administrativo. O catálogo de suítes está resumido em [`docs/DOCUMENTACAO_TECNICA.md`](./docs/DOCUMENTACAO_TECNICA.md#estrategia-de-testes).

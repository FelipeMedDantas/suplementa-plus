# Specifications & Scenarios: Catálogo de Produtos

## Requisitos
- **REQ-01:** O sistema DEVE carregar as categorias cadastradas no Xano ao inicializar a página.
- **REQ-02:** O sistema DEVE exibir os produtos em um layout de Grid responsivo com imagem, nome, marca, preço e botão de ação.
- **REQ-03:** O sistema DEVE tratar exceções de rede caso a API do Xano esteja inacessível.

## Cenários de Aceite (BDD)

### Cenário 1: Sucesso ao carregar vitrine
- **Dado** que o banco do Xano contém produtos e categorias cadastradas,
- **Quando** o utilizador abre a página principal (`/`),
- **Então** o evento `carregar_dados` deve buscar os dados na API e renderizar os cards de produtos com sucesso.

### Cenário 2: Falha na conexão com a API
- **Dado** que a URL do Xano esteja incorreta ou fora do ar,
- **Quando** a requisição `requests.get` falhar,
- **Então** o sistema deve capturar a exceção no bloco `try/except` e exibir o log do erro sem quebrar a aplicação.
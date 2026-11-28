## 1. Apresentação

**Suplementa+** é um aplicativo web para pesquisar, comparar e comprar suplementos esportivos e nutricionais. Ele reúne em uma única experiência a consulta ao catálogo, a recomendação por objetivo e orçamento, o cálculo de frete e a finalização da compra.

O aplicativo resolve a fragmentação entre encontrar suplementos, comparar opções adequadas ao objetivo e ao valor disponível, estimar a entrega e concluir o pedido. É destinado a consumidores de suplementos esportivos ou nutricionais e a gestores de lojas online que precisam manter o catálogo e acompanhar pedidos.

## 2. Acesso ao aplicativo

Na raiz do projeto, crie e ative o ambiente virtual, instale as dependências e inicie a aplicação:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
reflex run
```

Com o servidor em execução, acesse [http://localhost:3000](http://localhost:3000) no navegador. A persistência de dados, a autenticação e a cobrança integrada ao Asaas estão conectadas ao backend REST no Xano. Não é necessário configurar chaves sensíveis localmente para usar a aplicação.

Para validar a aplicação com os testes automatizados, execute:

```bash
PYTHONPATH=. python -m pytest -q
```

Consulte a [Documentação Técnica](./docs/DOCUMENTACAO_TECNICA.md) para detalhes complementares sobre implementação e testes.

## 3. Perfis de usuários

| Rota | Visitante não autenticado | Cliente (`user`) | Administrador (`admin`) |
|---|---|---|---|
| `/` | Acessa a vitrine e a busca. | Acessa a vitrine e a busca. | Acessa a vitrine e a busca. |
| `/produtos` | Consulta, busca e filtra o catálogo. | Consulta, busca e filtra o catálogo. | Consulta, busca e filtra o catálogo. |
| `/produto/[id]` | Consulta descrição, preço, estoque, variações e alertas; calcula frete. | Mesmas ações do visitante. | Mesmas ações do visitante. |
| `/carrinho` | Adiciona e revisa itens; ao tentar finalizar, precisa entrar ou criar conta. | Revisa itens e inicia o checkout. | Revisa itens e inicia o checkout. |
| `/checkout` | Precisa autenticar-se para concluir uma compra. | Informa ou seleciona endereço e solicita a cobrança. | Pode usar o fluxo de compra autenticado. |
| `/conta` | Precisa autenticar-se. | Gerencia endereços e consulta pedidos. | A rota é destinada ao gerenciamento da conta e aos pedidos do usuário autenticado. |
| `/admin` | Sem acesso; é solicitado o login. | Sem permissão administrativa. | Gerencia catálogo, categorias e pedidos. |

Visitantes podem explorar os produtos e preparar o carrinho. A autenticação libera as jornadas de checkout e conta; o acesso ao painel administrativo exige uma conta autenticada com o perfil `admin`.

## 4. Funcionalidades

### Loja & Experiência do Cliente

- **Vitrine e catálogo:** visualização de produtos, busca por texto e filtros por categoria.
- **Assistente de recomendação:** seleção de objetivo, orçamento e restrições informadas. As sugestões são montadas dentro do orçamento indicado quando há produtos disponíveis que correspondam aos critérios.
- **Detalhes do produto:** descrição, imagens, preço, estoque e escolha de variações disponíveis, além de alertas de restrição cadastrados para o produto. Os alertas são informativos e não substituem a leitura da composição ou a orientação profissional.
- **Frete por CEP:** consulta do endereço pelo ViaCEP e apresentação das modalidades de entrega disponíveis.
- **Carrinho:** revisão de variações, quantidades e subtotais; o Pix aplica desconto de 5% sobre os produtos.
- **Checkout:** seleção ou inclusão de endereço, escolha de Pix ou cartão e solicitação da cobrança pelo fluxo integrado ao Asaas.
- **Conta em `/conta`:** gerenciamento de endereços salvos e consulta do histórico de pedidos.

### Painel Administrativo (`/admin`)

- **Métricas operacionais:** total de produtos, itens com estoque baixo, total de pedidos e faturamento calculado com os dados carregados no painel.
- **Produtos:** criação, consulta, edição e exclusão, com dados de marca, categoria, preço, estoque, objetivos, variações, imagem principal, imagens extras e alertas de restrição.
- **Categorias:** criação, edição e exclusão de categorias.
- **Pedidos:** consulta e filtragem por status, com atualização do status de cada pedido.

## 5. Manual de utilização

### Jornada 1: Compra e Acompanhamento pelo Cliente

1. **Acesse a vitrine (`/`).** Explore os destaques e use a busca no cabeçalho, ou escolha **Catálogo** para abrir `/produtos`. Resultado esperado: a página apresenta produtos que podem ser pesquisados e filtrados.
    *Captura opcional: vitrine inicial ou catálogo com resultados.*
2. **Busque e filtre produtos (`/produtos`).** Digite um termo na busca e selecione uma categoria para restringir os resultados. Abra um produto para consultar a página `/produto/[id]`. Resultado esperado: o catálogo mostra os itens compatíveis com a busca e o filtro.
    *Captura opcional: catálogo com busca e categoria selecionada.*
3. **Consulte o produto (`/produto/[id]`).** Leia a descrição e os alertas, confira o estoque, selecione uma variação quando houver e use **Adicionar ao Carrinho**. Para estimar a entrega, informe o CEP e solicite o cálculo. Resultado esperado: o item e a variação selecionada ficam disponíveis no carrinho; após um CEP válido, são apresentados os dados da localidade e as opções de frete.
    *Captura opcional: detalhe do produto com variações, alertas ou opções de frete.*
4. **Peça uma recomendação.** Na vitrine, abra o assistente, selecione o objetivo, informe o orçamento e as restrições aplicáveis e gere a recomendação. Resultado esperado: o aplicativo apresenta sugestões compatíveis com o orçamento informado ou avisa quando não encontra produtos disponíveis para os critérios escolhidos.
    *Captura opcional: formulário e resultado do assistente de recomendação.*
5. **Revise o carrinho (`/carrinho`).** Confira produtos, variações e quantidades; ajuste a quantidade ou remova itens conforme necessário. Selecione a modalidade de frete disponível. Resultado esperado: subtotais, frete e total são atualizados; no Pix, o checkout considera o desconto de 5% nos produtos.
6. **Entre ou crie uma conta para continuar.** Ao iniciar a finalização, use o formulário de autenticação. Resultado esperado: após autenticar-se, a aplicação encaminha ao checkout; sem conta autenticada, o pedido não pode ser concluído.
7. **Preencha o checkout (`/checkout`).** Selecione um endereço salvo ou informe os dados do endereço, preencha os campos solicitados e escolha Pix ou cartão. Resultado esperado: o resumo apresenta valores e método de pagamento escolhidos, e a solicitação de cobrança é enviada ao fluxo integrado ao backend.
8. **Conclua o pagamento e acompanhe o pedido.** Para Pix, use o QR Code ou copie o código Pix apresentado. Depois, abra `/conta` para consultar endereços e pedidos. Resultado esperado: os dados do pedido aparecem na conta conforme o estado registrado no backend; a atualização posterior do status é feita pela gestão administrativa.
    *Captura opcional: tela de pagamento Pix ou histórico em Minha Conta.*

### Jornada 2: Gestão do Catálogo e Pedidos pelo Administrador

1. **Entre com uma conta administradora.** Acesse `/admin` autenticado como `admin`. Resultado esperado: o painel carrega os dados administrativos; contas sem esse perfil não acessam as funções de gestão.
    *Captura opcional: painel administrativo e indicadores.*
2. **Consulte os indicadores e encontre produtos.** Use os dados exibidos de produtos, estoque baixo, pedidos e faturamento. Pesquise produtos ou aplique filtros de categoria. Resultado esperado: a lista corresponde aos critérios escolhidos; os indicadores refletem os dados carregados no painel.
3. **Cadastre um produto.** Acione a opção para adicionar produto, preencha nome, marca, categoria, preço base e estoque. Inclua objetivos, variações (sabor, tamanho, preço e estoque), imagem principal, imagens extras e alertas de restrição quando aplicável; salve. Resultado esperado: o produto é enviado ao backend e passa a integrar o catálogo quando os dados forem carregados novamente.
    *Captura opcional: formulário de novo produto preenchido.*
4. **Edite ou remova um produto.** Abra o produto na lista para editar seus dados ou use a ação de exclusão e confirme. Resultado esperado: a alteração ou remoção é persistida no catálogo administrativo.
5. **Mantenha as categorias.** Na área de categorias, crie ou edite o nome e a descrição, ou solicite a exclusão de uma categoria e confirme. Resultado esperado: a lista de categorias reflete a operação concluída.
6. **Acompanhe e atualize pedidos.** Consulte a lista de pedidos, filtre pelo status e selecione o novo status no pedido correspondente. Resultado esperado: o status escolhido é enviado ao backend e aparece atualizado na gestão de pedidos.
    *Captura opcional: lista de pedidos com filtro e status atualizado.*

## 6. Exemplos de utilização

### Busca e recomendação

Na página inicial, abra o assistente e escolha o objetivo **ganho de massa muscular**. Informe orçamento de **R$ 200,00**, marque uma restrição apenas se ela se aplicar e solicite a recomendação. Resultado esperado: o assistente sugere produtos disponíveis dentro do limite informado; se não houver correspondências, apresenta uma mensagem explicativa.

Para testar a busca, pesquise **creatina** no catálogo e selecione a categoria correspondente, se estiver disponível.

### Consulta de CEP e frete

Na página de um produto, informe o CEP **01310-100** e solicite o cálculo. Resultado esperado: o ViaCEP retorna a localidade associada e o aplicativo apresenta as modalidades de frete disponíveis. O cálculo de valores é simulado conforme a tabela de frete da aplicação.

### Dados de exemplo para cadastro de produto

No formulário de novo produto em `/admin`, selecione uma categoria existente e preencha os campos com os dados abaixo. A variação deve ter os quatro campos informados.

```json
{
  "Nome": "Whey Protein Concentrado",
  "marca": "Marca Exemplo",
    "categoria_id": 1,
    "preco_base": 149.90,
    "estoque": 25,
  "objetivo_tag": ["ganho de massa muscular"],
  "variacoes": [
     {
        "sabor": "Chocolate",
        "tamanho": "900 g",
        "preco": 149.90,
        "estoque": 10
     }
  ],
  "imagem_url": "https://exemplo.com/whey-chocolate.jpg",
  "descricao": "Suplemento proteico sabor chocolate.",
  "alertas_restricao": ["Lactose"],
  "imagens_extras": ["https://exemplo.com/whey-tabela-nutricional.jpg"]
}
```

O formulário oferece os campos correspondentes. No exemplo, substitua `categoria_id` pelo identificador de uma categoria existente no sistema; preços e estoques devem ser valores válidos e não negativos. Os endereços de imagem devem apontar para imagens acessíveis.

## 7. Limitações conhecidas

- **Cartão de crédito:** a disponibilidade depende da habilitação comercial da conta receptora no Asaas. O fluxo de Pix com QR Code e opção de copiar o código está ativo.
- **Atualização do pagamento:** nesta versão, não há atualização automática do status por webhook do Asaas. Após a geração da cobrança, a evolução do status do pedido é realizada manualmente pelo administrador em `/admin`.
- **Frete:** os valores são calculados por uma tabela simulada a partir do CEP consultado no ViaCEP; não há integração direta com transportadoras ou Correios.
- **Promoções e avaliações:** esta versão não oferece sistema de cupons promocionais nem avaliações de clientes.
- **Métricas administrativas:** os indicadores são calculados a partir dos dados carregados pelo painel e não representam uma transmissão contínua em tempo real.

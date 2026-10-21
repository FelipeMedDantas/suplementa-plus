import reflex as rx
from state import ProductState


def nome_produto(produto: dict) -> rx.Var:
    return rx.cond(
        produto["nome"],
        produto["nome"],
        "Produto sem nome",
    )


def card_produto(produto: dict) -> rx.Component:
    return rx.card(
        rx.vstack(
            rx.image(
                src=produto["imagem"],
                alt=nome_produto(produto),
                height="180px",
                width="100%",
                object_fit="cover",
                border_radius="md",
            ),
            rx.badge(produto["marca"], color_scheme="blue", variant="solid"),
            rx.heading(nome_produto(produto), size="4", weight="bold"),
            rx.text(produto["descricao"], size="2", color="gray"),
            rx.hstack(
                rx.text(
                    "R$ ",
                    produto["preco_base"],
                    size="5",
                    weight="bold",
                    color="green",
                ),
                rx.button(
                    "Adicionar",
                    on_click=ProductState.adicionar_produto_catalogo(
                        produto["product_key"]
                    ),
                    color_scheme="green",
                    variant="soft",
                ),
                justify="between",
                align="center",
                width="100%",
            ),
            align="start",
            spacing="3",
        ),
        width="100%",
        max_width="300px",
    )


def item_carrinho(produto: dict) -> rx.Component:
    return rx.card(
        rx.hstack(
            rx.image(
                src=produto["imagem"],
                alt=produto["nome"],
                height="100px",
                width="100px",
                object_fit="contain",
                border_radius="md",
            ),
            rx.vstack(
                rx.heading(produto["nome"], size="4"),
                rx.cond(
                    produto["tem_variacoes"],
                    rx.select.root(
                        rx.select.trigger(),
                        rx.select.content(
                            rx.select.group(
                                rx.foreach(
                                    produto["opcoes_variacao"],
                                    lambda opcao: rx.select.item(
                                        opcao["rotulo"],
                                        value=opcao["valor"],
                                    ),
                                )
                            )
                        ),
                        value=produto["variacao_indice"],
                        on_change=ProductState.alterar_variacao_item(
                            produto["cart_index"]
                        ),
                        width="100%",
                    ),
                    rx.text(
                        produto["variacao_texto"],
                        size="2",
                        color="gray",
                    ),
                ),
                rx.text(
                    "Preço unitário: ",
                    produto["preco_unitario_formatado"],
                    size="2",
                ),
                rx.hstack(
                    rx.button(
                        "−",
                        on_click=ProductState.alterar_quantidade_carrinho(
                            produto["cart_index"],
                            -1,
                        ),
                        variant="soft",
                        aria_label="Diminuir quantidade",
                    ),
                    rx.text(produto["quantidade"], weight="bold"),
                    rx.button(
                        "+",
                        on_click=ProductState.alterar_quantidade_carrinho(
                            produto["cart_index"],
                            1,
                        ),
                        variant="soft",
                        aria_label="Aumentar quantidade",
                    ),
                    rx.button(
                        "Remover",
                        on_click=ProductState.remover_item_carrinho(
                            produto["cart_index"]
                        ),
                        color_scheme="red",
                        variant="ghost",
                    ),
                    align="center",
                    spacing="2",
                ),
                align="start",
                spacing="2",
                width="100%",
            ),
            rx.vstack(
                rx.text("Subtotal", size="2", color="gray"),
                rx.text(produto["subtotal_formatado"], weight="bold"),
                align="end",
            ),
            align="center",
            justify="between",
            width="100%",
        ),
        width="100%",
        padding="4",
    )


def sugestao_acessorio(produto: dict) -> rx.Component:
    return rx.card(
        rx.hstack(
            rx.image(
                src=produto["imagem"],
                alt=produto["nome"],
                height="56px",
                width="56px",
                object_fit="contain",
                border_radius="md",
            ),
            rx.vstack(
                rx.text(produto["nome"], weight="bold", size="2"),
                rx.text(produto["preco_formatado"], color="green", size="2"),
                align="start",
                spacing="1",
                flex="1",
            ),
            rx.button(
                "Adicionar",
                on_click=ProductState.adicionar_produto_catalogo(
                    produto["product_key"]
                ),
                color_scheme="green",
                variant="soft",
                size="2",
            ),
            align="center",
            spacing="3",
            width="100%",
        ),
        width="100%",
    )


def resumo_carrinho() -> rx.Component:
    return rx.card(
        rx.vstack(
            rx.heading("Resumo do Pedido", size="4"),
            rx.hstack(
                rx.text("Subtotal"),
                rx.text(ProductState.resumo_carrinho["subtotal"], weight="bold"),
                justify="between",
                width="100%",
            ),
            rx.text("Modalidade de frete", weight="bold", size="2"),
            rx.select.root(
                rx.select.trigger(),
                rx.select.content(
                    rx.select.group(
                        rx.select.item(
                            "Econômico — R$ 18, grátis a partir de R$ 300",
                            value="economico",
                        ),
                        rx.select.item(
                            "Expresso — R$ 30",
                            value="expresso",
                        ),
                    )
                ),
                value=ProductState.frete_modalidade,
                on_change=ProductState.selecionar_frete,
                width="100%",
            ),
            rx.hstack(
                rx.text("Frete"),
                rx.text(ProductState.resumo_carrinho["frete"], weight="bold"),
                justify="between",
                width="100%",
            ),
            rx.divider(),
            rx.hstack(
                rx.text("Total", size="4", weight="bold"),
                rx.text(
                    ProductState.resumo_carrinho["total"],
                    size="4",
                    weight="bold",
                ),
                justify="between",
                width="100%",
            ),
            rx.button(
                "Finalizar Compra",
                on_click=ProductState.finalizar_compra,
                color_scheme="orange",
                width="100%",
            ),
            align="start",
            spacing="3",
            width="100%",
        ),
        width="100%",
        padding="4",
    )


def painel_assistente() -> rx.Component:
    return rx.card(
        rx.vstack(
            rx.heading("Assistente de suplementação", size="5"),
            rx.text(
                "Escolha seu objetivo e informe o orçamento máximo para receber "
                "uma seleção de produtos disponíveis."
            ),
            rx.cond(
                ProductState.restricoes_selecionadas.length() > 0,
                rx.callout(
                    rx.hstack(
                        rx.text("⚠️", aria_hidden="true"),
                        rx.text(
                            "Consulte um profissional de saúde ou nutricionista "
                            "antes de ingerir qualquer suplemento.",
                            weight="bold",
                        ),
                        align="center",
                        spacing="2",
                    ),
                    color_scheme="red",
                    width="100%",
                ),
                rx.callout(
                    rx.hstack(
                        rx.text("ℹ️", aria_hidden="true"),
                        rx.text(
                            "Consulte um profissional de saúde ou nutricionista "
                            "antes de ingerir qualquer suplemento."
                        ),
                        align="center",
                        spacing="2",
                    ),
                    color_scheme="blue",
                    width="100%",
                ),
            ),
            rx.cond(
                ProductState.objetivos_disponiveis.length() == 0,
                rx.text(
                    "Nenhum produto em estoque possui um objetivo cadastrado no catálogo.",
                    color="orange",
                ),
                rx.fragment(),
            ),
            rx.cond(
                ProductState.produtos_carregados,
                rx.fragment(),
                rx.text(
                    rx.cond(
                        ProductState.erro_carregamento != "",
                        ProductState.erro_carregamento,
                        "Carregando o catálogo para gerar recomendações...",
                    ),
                    color="red",
                ),
            ),
            rx.select(
                ProductState.objetivos_disponiveis,
                value=ProductState.objetivo_selecionado,
                on_change=ProductState.selecionar_objetivo,
                placeholder="Selecione um objetivo",
                width="100%",
            ),
            rx.input(
                type="number",
                min="0.01",
                step="0.01",
                placeholder="Orçamento máximo (R$)",
                value=ProductState.orcamento_input,
                on_change=ProductState.atualizar_orcamento,
                width="100%",
            ),
            rx.heading("Restrições de saúde ou alimentação", size="3"),
            rx.text(
                "Marque todas as restrições que deseja considerar. "
                "Produtos com alertas correspondentes serão excluídos."
            ),
            rx.checkbox(
                text="Intolerância à Lactose",
                checked=ProductState.restricoes_selecionadas.contains(
                    "lactose"
                ),
                on_change=lambda checked: ProductState.atualizar_restricao(
                    "lactose", checked
                ),
            ),
            rx.checkbox(
                text="Diabetes (Restrição de Açúcar)",
                checked=ProductState.restricoes_selecionadas.contains(
                    "acucar"
                ),
                on_change=lambda checked: ProductState.atualizar_restricao(
                    "acucar", checked
                ),
            ),
            rx.checkbox(
                text="Vegano (Restrição de Origem Animal)",
                checked=ProductState.restricoes_selecionadas.contains(
                    "origem_animal"
                ),
                on_change=lambda checked: ProductState.atualizar_restricao(
                    "origem_animal", checked
                ),
            ),
            rx.button(
                "Gerar recomendação",
                on_click=ProductState.gerar_recomendacao,
                color_scheme="orange",
                width="100%",
            ),
            rx.cond(
                ProductState.mensagem_assistente != "",
                rx.text(
                    ProductState.mensagem_assistente,
                    color=rx.cond(ProductState.assistente_erro, "red", "green"),
                    role="status",
                ),
                rx.fragment(),
            ),
            rx.cond(
                ProductState.produtos_recomendados.length() > 0,
                rx.vstack(
                    rx.divider(),
                    rx.grid(
                        rx.foreach(
                            ProductState.produtos_recomendados_com_variacoes,
                            lambda produto: rx.card(
                                rx.vstack(
                                    rx.image(
                                        src=produto["imagem"],
                                        alt=nome_produto(produto),
                                        height="150px",
                                        width="100%",
                                        object_fit="contain",
                                        border_radius="md",
                                    ),
                                    rx.cond(
                                        produto["is_primary"],
                                        rx.badge(
                                            "Recomendação Principal",
                                            color_scheme="orange",
                                            variant="solid",
                                        ),
                                        rx.cond(
                                            produto["is_alternative"],
                                            rx.badge(
                                                "Opção Alternativa",
                                                color_scheme="blue",
                                                variant="soft",
                                            ),
                                            rx.fragment(),
                                        ),
                                    ),
                                    rx.hstack(
                                        rx.vstack(
                                            rx.heading(
                                                nome_produto(produto),
                                                size="4",
                                            ),
                                            rx.text(
                                                produto["marca"],
                                                size="2",
                                                color="gray",
                                            ),
                                            align="start",
                                            spacing="1",
                                        ),
                                        rx.badge(
                                            "R$ ",
                                            produto["preco_base"],
                                            color_scheme="green",
                                            variant="soft",
                                        ),
                                        justify="between",
                                        align="center",
                                        width="100%",
                                    ),
                                    rx.text(
                                        produto["descricao"],
                                        size="3",
                                        color="gray",
                                        line_height="1.6",
                                    ),
                                    rx.box(
                                        rx.vstack(
                                            rx.text(
                                                "Por que foi recomendado",
                                                size="2",
                                                weight="bold",
                                            ),
                                            rx.text(
                                                produto["justificativa"],
                                                size="2",
                                                line_height="1.5",
                                            ),
                                            align="start",
                                            spacing="1",
                                            width="100%",
                                        ),
                                        padding="3",
                                        border_radius="md",
                                        background="gray.2",
                                        width="100%",
                                    ),
                                    rx.divider(),
                                    rx.text(
                                        produto["variacoes_texto"],
                                        size="2",
                                        color="gray",
                                    ),
                                    rx.cond(
                                        produto["opcoes_variacao"].length() > 0,
                                        rx.select.root(
                                            rx.select.trigger(
                                                placeholder="Selecione uma variação"
                                            ),
                                            rx.select.content(
                                                rx.select.group(
                                                    rx.foreach(
                                                        produto[
                                                            "opcoes_variacao"
                                                        ],
                                                        lambda opcao: rx.select.item(
                                                            opcao["rotulo"],
                                                            value=opcao["valor"],
                                                        ),
                                                    )
                                                )
                                            ),
                                            value=produto[
                                                "variacao_selecionada"
                                            ],
                                            on_change=lambda variation_index: ProductState.selecionar_variacao(
                                                produto["product_key"],
                                                variation_index,
                                            ),
                                            width="100%",
                                        ),
                                        rx.fragment(),
                                    ),
                                    rx.button(
                                        "Adicionar ao Carrinho",
                                        on_click=ProductState.adicionar_ao_carrinho(
                                            produto["product_key"]
                                        ),
                                        color_scheme="green",
                                        width="100%",
                                    ),
                                    align="start",
                                    spacing="3",
                                    width="100%",
                                ),
                                width="100%",
                                padding="4",
                                border_radius="lg",
                                border="1px solid",
                                border_color="gray.5",
                                box_shadow="sm",
                            ),
                        ),
                        columns=rx.breakpoints(
                            initial="1",
                            sm="2",
                            lg="3",
                        ),
                        spacing="4",
                        width="100%",
                    ),
                    rx.button(
                        "Adicionar Kit Completo ao Carrinho",
                        on_click=ProductState.adicionar_kit_ao_carrinho,
                        color_scheme="orange",
                        size="3",
                        width="100%",
                    ),
                    width="100%",
                    spacing="4",
                ),
                rx.fragment(),
            ),
            rx.cond(
                ProductState.mensagem_carrinho != "",
                rx.text(
                    ProductState.mensagem_carrinho,
                    color=rx.cond(ProductState.carrinho_erro, "red", "green"),
                    role="status",
                ),
                rx.fragment(),
            ),
            rx.cond(
                ProductState.recomendacao_processada,
                rx.card(
                    rx.vstack(
                        rx.heading("Resumo financeiro", size="3"),
                        rx.hstack(
                            rx.text("Orçamento informado"),
                            rx.text(
                                ProductState.resumo_financeiro["orcamento"],
                                weight="bold",
                            ),
                            justify="between",
                            width="100%",
                        ),
                        rx.hstack(
                            rx.text("Total do kit recomendado"),
                            rx.text(
                                ProductState.resumo_financeiro["total"],
                                weight="bold",
                            ),
                            justify="between",
                            width="100%",
                        ),
                        rx.hstack(
                            rx.text("Saldo restante"),
                            rx.text(
                                ProductState.resumo_financeiro["saldo"],
                                weight="bold",
                            ),
                            justify="between",
                            width="100%",
                        ),
                        align="start",
                        spacing="3",
                        width="100%",
                    ),
                    width="100%",
                    padding="4",
                ),
                rx.fragment(),
            ),
            align="start",
            spacing="3",
            width="100%",
        ),
        width="100%",
        max_width="720px",
    )


def index() -> rx.Component:
    return rx.container(
        rx.vstack(
            # Cabeçalho da Loja
            rx.hstack(
                rx.heading("Suplementa+", size="8", weight="bold", color_scheme="orange"),
                rx.link(
                    rx.button(
                        "Carrinho (",
                        ProductState.quantidade_carrinho,
                        ")",
                        color_scheme="green",
                        variant="soft",
                    ),
                    href="/carrinho",
                ),
                rx.button(
                    rx.cond(
                        ProductState.assistente_aberto,
                        "Fechar assistente",
                        "Ajuda para escolher (Assistente)",
                    ),
                    on_click=ProductState.alternar_assistente,
                    color_scheme="orange",
                    variant="outline",
                ),
                justify="between",
                align="center",
                width="100%",
                padding_y="4",
            ),

            rx.divider(),

            rx.cond(
                ProductState.checkout_mensagem != "",
                rx.callout(
                    ProductState.checkout_mensagem,
                    color_scheme="green",
                    role="status",
                    width="100%",
                ),
                rx.fragment(),
            ),

            rx.cond(
                ProductState.assistente_aberto,
                painel_assistente(),
                rx.fragment(),
            ),

            # Seção de Categorias
            rx.hstack(
                rx.foreach(
                    ProductState.categorias,
                    lambda cat: rx.badge(cat["nome"], variant="soft", cursor="pointer", size="3")
                ),
                spacing="3",
                padding_y="2",
            ),

            # Vitrine de Produtos em Grid
            rx.cond(
                ProductState.produtos.length() > 0,
                rx.grid(
                    rx.foreach(
                        ProductState.produtos_catalogo_visualizacao,
                        card_produto,
                    ),
                    columns=rx.breakpoints(initial="1", sm="2", md="3"),
                    spacing="4",
                    width="100%",
                ),
                rx.cond(
                    ProductState.erro_carregamento != "",
                    rx.text(ProductState.erro_carregamento, color="red"),
                    rx.cond(
                        ProductState.produtos_carregados,
                        rx.text("Não há produtos disponíveis no catálogo.", color="gray"),
                        rx.text("Carregando catálogo de suplementos...", color="gray"),
                    ),
                ),
            ),
            
            spacing="5",
            width="100%",
        ),
        on_mount=ProductState.carregar_dados,
        padding="4",
    )


def pagina_carrinho() -> rx.Component:
    return rx.container(
        rx.vstack(
            rx.hstack(
                rx.heading("Seu carrinho", size="7", weight="bold"),
                rx.cond(
                    ProductState.quantidade_carrinho > 0,
                    rx.button(
                        "Limpar Carrinho",
                        on_click=ProductState.limpar_carrinho,
                        color_scheme="red",
                        variant="ghost",
                    ),
                    rx.fragment(),
                ),
                rx.link(
                    rx.button("Voltar ao catálogo", variant="outline"),
                    href="/",
                ),
                justify="between",
                align="center",
                width="100%",
                padding_y="4",
            ),
            rx.divider(),
            rx.cond(
                ProductState.quantidade_carrinho > 0,
                rx.grid(
                    rx.vstack(
                        rx.foreach(
                            ProductState.carrinho_visualizacao,
                            item_carrinho,
                        ),
                        align="start",
                        spacing="3",
                        width="100%",
                    ),
                    resumo_carrinho(),
                    columns=rx.breakpoints(initial="1", lg="2"),
                    spacing="4",
                    width="100%",
                    align="start",
                ),
                rx.vstack(
                    rx.heading("O carrinho está vazio", size="4"),
                    rx.text("Adicione produtos recomendados pelo assistente."),
                    rx.link(
                        rx.button("Voltar ao catálogo", color_scheme="orange"),
                        href="/",
                    ),
                    align="center",
                    spacing="3",
                    width="100%",
                    padding="8",
                ),
            ),
            rx.cond(
                ProductState.sugestoes_acessorios,
                rx.vstack(
                    rx.heading("Aproveite e leve também:", size="5"),
                    rx.grid(
                        rx.foreach(
                            ProductState.sugestoes_acessorios,
                            sugestao_acessorio,
                        ),
                        columns=rx.breakpoints(
                            initial="1",
                            sm="2",
                            lg="3",
                        ),
                        spacing="3",
                        width="100%",
                    ),
                    spacing="3",
                    width="100%",
                ),
                rx.fragment(),
            ),
            width="100%",
            spacing="4",
        ),
        max_width="1100px",
        padding="4",
    )

app = rx.App()
app.add_page(index, title="Suplementa+ | E-commerce")
app.add_page(
    pagina_carrinho,
    route="/carrinho",
    title="Suplementa+ | Carrinho",
)
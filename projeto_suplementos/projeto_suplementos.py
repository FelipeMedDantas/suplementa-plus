import reflex as rx
from state import ProductState


def nome_produto(produto: dict) -> rx.Var:
    return rx.cond(
        produto["nome"],
        produto["nome"],
        rx.cond(produto["Nome"], produto["Nome"], "Produto sem nome"),
    )


def card_produto(produto: dict) -> rx.Component:
    return rx.card(
        rx.vstack(
            rx.image(
                src=produto["imagem_url"],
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
                rx.text(f"R$ {produto['preco_base']:.2f}", size="5", weight="bold", color="green"),
                rx.button("Adicionar", color_scheme="green", variant="soft"),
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
                            ProductState.produtos_recomendados_visualizacao,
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
                    width="100%",
                    spacing="4",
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
                    rx.foreach(ProductState.produtos, card_produto),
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

app = rx.App()
app.add_page(index, title="Suplementa+ | E-commerce")
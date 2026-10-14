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
                rx.text(f"R$ {produto['preco']:.2f}", size="5", weight="bold", color="green"),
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
                    rx.foreach(
                        ProductState.produtos_recomendados,
                        lambda produto: rx.hstack(
                            rx.vstack(
                                rx.text(nome_produto(produto), weight="bold"),
                                rx.text(produto["marca"], color="gray"),
                                align="start",
                                spacing="1",
                            ),
                            rx.text("R$ ", produto["preco"]),
                            justify="between",
                            width="100%",
                        ),
                    ),
                    rx.divider(),
                    rx.hstack(
                        rx.text("Total da recomendação", weight="bold"),
                        rx.text("R$ ", ProductState.total_recomendado, weight="bold"),
                        justify="between",
                        width="100%",
                    ),
                    width="100%",
                    spacing="3",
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
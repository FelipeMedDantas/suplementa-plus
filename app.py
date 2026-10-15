import reflex as rx
from state import ProductState

def card_produto(produto: dict) -> rx.Component:
    return rx.card(
        rx.vstack(
            rx.image(
                src=produto["imagem_url"],
                alt=produto["nome"],
                height="180px",
                width="100%",
                object_fit="cover",
                border_radius="md",
            ),
            rx.badge(produto["marca"], color_scheme="blue", variant="solid"),
            rx.heading(produto["nome"], size="4", weight="bold"),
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

def index() -> rx.Component:
    return rx.container(
        rx.vstack(
            # Cabeçalho da Loja
            rx.hstack(
                rx.heading("Suplementa+", size="8", weight="bold", color_scheme="orange"),
                rx.button("Ajuda para escolher (Assistente)", color_scheme="orange", variant="outline"),
                justify="between",
                align="center",
                width="100%",
                padding_y="4",
            ),
            
            rx.divider(),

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
                rx.text("Carregando catálogo de suplementos...", color="gray"),
            ),
            
            spacing="5",
            width="100%",
        ),
        on_mount=ProductState.carregar_dados,
        padding="4",
    )

app = rx.App()
app.add_page(index, title="Suplementa+ | E-commerce")
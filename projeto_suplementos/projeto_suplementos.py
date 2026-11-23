import reflex as rx
from state import (
    AdminState,
    AccountState,
    AuthState,
    CheckoutState,
    ProductDetailState,
    ProductState,
)


def nome_produto(produto: dict) -> rx.Var:
    return rx.cond(
        produto["nome"],
        produto["nome"],
        "Produto sem nome",
    )


def card_produto(produto: dict) -> rx.Component:
    return rx.card(
        rx.vstack(
            rx.link(
                rx.image(
                    src=produto["imagem"],
                    alt=nome_produto(produto),
                    height="190px",
                    width="100%",
                    object_fit="contain",
                    border_radius="md",
                ),
                href="/produto/" + produto["product_key"],
                width="100%",
            ),
            rx.vstack(
                rx.badge(
                    produto["categoria"],
                    background_color="#292315",
                    color="#FFB800",
                    size="1",
                ),
                rx.text(
                    produto["marca"],
                    color="#A6A6A6",
                    size="1",
                    weight="medium",
                ),
                rx.link(
                rx.heading(
                    nome_produto(produto),
                    size="3",
                    weight="bold",
                    color="#F4F4F4",
                    line_height="1.2",
                    min_height="2.4em",
                ),
                    href="/produto/" + produto["product_key"],
                    _hover={"color": "#FFB800"},
                ),
                rx.cond(
                    produto["preco_invalido"],
                    rx.text(
                        produto["preco_original_formatado"],
                        size="2",
                        color="#A6A6A6",
                    ),
                    rx.vstack(
                        rx.text(
                            produto["preco_original_formatado"],
                            size="1",
                            color="#A6A6A6",
                            text_decoration="line-through",
                        ),
                        rx.hstack(
                            rx.text(
                                produto["preco_pix_formatado"],
                                size="4",
                                weight="bold",
                                color="#FFB800",
                            ),
                            rx.badge(
                                "5% OFF no Pix",
                                color="#FFB800",
                                background_color="#292315",
                                size="1",
                            ),
                            align="center",
                            spacing="2",
                            flex_wrap="wrap",
                        ),
                        align="start",
                        spacing="1",
                    ),
                ),
                rx.button(
                    "Adicionar ao Carrinho",
                    on_click=ProductState.adicionar_produto_catalogo(
                        produto["product_key"]
                    ),
                    background_color="#FFB800",
                    color="#101010",
                    _hover={"background_color": "#FFD166"},
                    size="2",
                    width="100%",
                    disabled=produto["preco_invalido"],
                ),
                align="start",
                spacing="2",
                width="100%",
            ),
            align="start",
            spacing="3",
            width="100%",
        ),
        width="100%",
        min_height="390px",
        padding="4",
        background_color="#1A1A1A",
        border="1px solid #2B2B2B",
        border_radius="12px",
        _hover={"border_color": "#FFB800", "transform": "translateY(-3px)"},
        transition="all 180ms ease",
    )


def prateleira_catalogo(prateleira: dict) -> rx.Component:
    return rx.vstack(
        rx.hstack(
            rx.heading(prateleira["nome"], size="5", color="#F4F4F4"),
            rx.link(
                "Ver categoria →",
                href="/produtos",
                color="#FFB800",
            ),
            justify="between",
            align="center",
            width="100%",
        ),
        rx.grid(
            rx.foreach(prateleira["produtos"], card_produto),
            columns=rx.breakpoints(initial="1", md="2", lg="4"),
            spacing="4",
            width="100%",
        ),
        width="100%",
        spacing="4",
        padding_top="7",
    )


def cabecalho_loja() -> rx.Component:
    navigation_links = [
        ("Início", "/"),
        ("Catálogo", "/produtos"),
        ("Categorias", "/#categorias"),
    ]
    return rx.box(
        rx.vstack(
            rx.hstack(
                rx.link(
                    rx.heading(
                        "Suplementa+",
                        size="6",
                        weight="bold",
                        color="#F4F4F4",
                        letter_spacing="-0.06em",
                    ),
                    href="/",
                ),
                rx.hstack(
                    *[
                        rx.link(
                            label,
                            href=href,
                            color="#D0D0D0",
                            _hover={"color": "#FFB800"},
                        )
                        for label, href in navigation_links
                    ],
                    spacing="5",
                    display=rx.breakpoints(initial="none", lg="flex"),
                ),
                rx.hstack(
                    rx.input(
                        value=ProductState.busca_catalogo,
                        on_change=ProductState.atualizar_busca_catalogo,
                        placeholder="Buscar suplementos...",
                        aria_label="Buscar produtos",
                        size="2",
                        background_color="#1A1A1A",
                        border="1px solid #2B2B2B",
                        color="#F4F4F4",
                        border_radius="full",
                        width=rx.breakpoints(initial="130px", sm="190px", md="230px"),
                    ),
                    rx.link(
                        rx.button(
                            rx.icon("search"),
                            aria_label="Ver resultados da busca",
                            variant="ghost",
                            color="#FFB800",
                        ),
                        href="/produtos",
                    ),
                    align="center",
                    spacing="1",
                ),
                rx.link(
                    rx.hstack(
                        rx.icon("shopping-cart", color="#FFB800"),
                        rx.text("Carrinho", color="#F4F4F4", size="2"),
                        rx.badge(
                            ProductState.quantidade_carrinho,
                            color="#101010",
                            background_color="#FFB800",
                        ),
                        align="center",
                        spacing="2",
                    ),
                    href="/carrinho",
                    aria_label="Abrir carrinho",
                ),
                rx.button(
                    rx.cond(
                        ProductState.assistente_aberto,
                        "Fechar assistente",
                        "Assistente",
                    ),
                    on_click=ProductState.alternar_assistente,
                    variant="outline",
                    background_color="#FFB800",
                    color="#101010",
                    border_color="#FFB800",
                    font_weight="medium",
                    _hover={
                        "background_color": "#FFD166",
                        "border_color": "#FFD166",
                    },
                    display=rx.breakpoints(initial="none", md="flex"),
                ),
                acao_conta(),
                rx.button(
                    rx.icon("menu"),
                    on_click=ProductState.alternar_menu_catalogo,
                    aria_label="Abrir menu de navegação",
                    variant="ghost",
                    color="#FFB800",
                    display=rx.breakpoints(initial="flex", lg="none"),
                ),
                justify="between",
                align="center",
                width="100%",
                padding_y="1.25rem",
                padding_x=["1.5rem", "3vw"],
                flex_wrap="wrap",
                spacing="3",
            ),
            rx.cond(
                ProductState.menu_catalogo_aberto,
                rx.hstack(
                    *[
                        rx.link(
                            label,
                            href=href,
                            color="#F4F4F4",
                            _hover={"color": "#FFB800"},
                        )
                        for label, href in navigation_links
                    ],
                    display=rx.breakpoints(initial="flex", lg="none"),
                    width="100%",
                    padding_x=["1.5rem", "3vw"],
                    padding_bottom="3",
                    spacing="5",
                ),
                rx.fragment(),
            ),
            width="100%",
            spacing="0",
        ),
        background_color="#080808",
        border_bottom="1px solid #242424",
        width="100%",
    )


def faixa_beneficios() -> rx.Component:
    mensagem = (
        "DESCONTO ESPECIAL NO PIX  •  ENVIO RÁPIDO PARA TODO O BRASIL"
        "  •  SUPLEMENTOS 100% ORIGINAIS  •  COMPRA SEGURA  •  "
    )
    return rx.box(
        rx.hstack(
            rx.text(
                mensagem,
                class_name="benefits-marquee-message",
                color="#FFFFFF",
                font_size="12px",
                font_weight="bold",
                letter_spacing="0.08em",
                flex_shrink="0",
            ),
            rx.text(
                mensagem,
                class_name="benefits-marquee-message",
                color="#FFFFFF",
                font_size="12px",
                font_weight="bold",
                letter_spacing="0.08em",
                flex_shrink="0",
                aria_hidden="true",
            ),
            class_name="benefits-marquee-track",
            align="center",
            spacing="0",
        ),
        class_name="benefits-marquee",
        role="region",
        aria_label="Benefícios da Suplementa+",
        width="100%",
    )


def rodape_loja() -> rx.Component:
    return rx.grid(
        rx.vstack(
            rx.heading("Suplementa+", size="5", color="#F4F4F4"),
            rx.text(
                "Suplementação de qualidade para acompanhar sua rotina.",
                size="2",
                color="#A6A6A6",
            ),
            align="start",
            spacing="2",
        ),
        rx.vstack(
            rx.heading("Links rápidos", size="3", color="#F4F4F4"),
            rx.link("Início", href="/", color="#BDBDBD"),
            rx.link("Catálogo", href="/produtos", color="#BDBDBD"),
            rx.link("Minha Conta", href="/conta", color="#BDBDBD"),
            align="start",
            spacing="2",
        ),
        rx.vstack(
            rx.heading("Pagamento e segurança", size="3", color="#F4F4F4"),
            rx.text("Pix • Boleto • Cartão", size="2", color="#BDBDBD"),
            rx.hstack(
                rx.icon("shield-check", color="#FFB800"),
                rx.text("Compra segura", size="2", color="#BDBDBD"),
                align="center",
                spacing="2",
            ),
            align="start",
            spacing="2",
        ),
        columns=rx.breakpoints(initial="1", md="3"),
        spacing="6",
        width="100%",
        padding_y="8",
        padding_x=["1.5rem", "2rem"],
        border_top="1px solid #2B2B2B",
    )


def acao_conta() -> rx.Component:
    return rx.cond(
        AuthState.is_logged_in,
        rx.menu.root(
            rx.menu.trigger(
                rx.button(
                    rx.icon("user"),
                    rx.cond(AuthState.nome != "", AuthState.nome, AuthState.email),
                    variant="ghost",
                    color="#F4F4F4",
                    background_color="transparent",
                    _hover={"background_color": "#1A1A1A"},
                    aria_label="Menu da conta",
                ),
            ),
            rx.menu.content(
                rx.menu.item(
                    "Minha conta",
                    on_select=rx.redirect("/conta"),
                    color="#F4F4F4",
                    _hover={"background_color": "#292929"},
                ),
                rx.cond(
                    AuthState.user_role == "admin",
                    rx.menu.item(
                        "Painel Admin",
                        on_select=rx.redirect("/admin"),
                        color="#FFB800",
                        _hover={"background_color": "#292929"},
                    ),
                    rx.fragment(),
                ),
                rx.menu.item(
                    rx.hstack(
                        rx.icon("log-out"),
                        rx.text("Sair da conta"),
                        align="center",
                        spacing="2",
                    ),
                    on_select=AuthState.logout,
                    color="#F4F4F4",
                    _hover={"background_color": "#292929"},
                ),
                background_color="#1A1A1A",
                color="#F4F4F4",
                border="1px solid #333333",
                border_radius="8px",
                box_shadow="0 12px 30px rgba(0, 0, 0, 0.35)",
            ),
        ),
        rx.button(
            rx.icon("user"),
            "Fazer login",
            on_click=AuthState.toggle_modal,
            variant="ghost",
            color="#F4F4F4",
            aria_label="Entrar ou criar conta",
        ),
    )


def item_carrinho(produto: dict) -> rx.Component:
    return rx.box(
        rx.grid(
            rx.hstack(
                rx.link(
                    rx.image(
                        src=produto["imagem"],
                        alt=produto["nome"],
                        height="78px",
                        width="78px",
                        object_fit="contain",
                        border_radius="10px",
                        background_color="#0F0F0F",
                    ),
                    href="/produto/" + produto["product_key"],
                    flex_shrink="0",
                ),
                rx.vstack(
                    rx.link(
                        rx.text(
                            produto["nome"],
                            size="2",
                            weight="bold",
                            color="#F4F4F4",
                            width="100%",
                        ),
                        href="/produto/" + produto["product_key"],
                        _hover={"color": "#FFB800"},
                    ),
                    rx.cond(
                        produto["tem_variacoes"],
                        rx.select.root(
                            rx.select.trigger(
                                color="#C4C4C4",
                                background_color="#141414",
                                border="1px solid #292929",
                                height="30px",
                                width="100%",
                                font_size="12px",
                            ),
                            rx.select.content(
                                rx.select.group(
                                    rx.foreach(
                                        produto["opcoes_variacao"],
                                        lambda opcao: rx.select.item(
                                            opcao["rotulo"],
                                            value=opcao["valor"],
                                        ),
                                    )
                                ),
                                background_color="#1A1A1A",
                                color="#F4F4F4",
                            ),
                            value=produto["variacao_indice"],
                            on_change=ProductState.alterar_variacao_item(
                                produto["cart_index"]
                            ),
                            width="min(100%, 240px)",
                            max_width="100%",
                        ),
                        rx.text(
                            produto["variacao_texto"],
                            size="1",
                            color="#A6A6A6",
                        ),
                    ),
                    rx.cond(
                        produto["em_estoque"],
                        rx.hstack(
                            rx.text("●", color="#22C55E", size="1"),
                            rx.text(
                                "Em estoque",
                                color="#22C55E",
                                size="1",
                            ),
                            spacing="1",
                        ),
                        rx.hstack(
                            rx.text("●", color="#F87171", size="1"),
                            rx.text(
                                "Indisponível",
                                color="#F87171",
                                size="1",
                            ),
                            spacing="1",
                        ),
                    ),
                    align="start",
                    spacing="2",
                    width="100%",
                    min_width="0",
                ),
                align="center",
                spacing="3",
                width="100%",
                min_width="0",
            ),
            rx.box(
                rx.hstack(
                    rx.text(
                        "Preço",
                        color="#8E8E8E",
                        size="1",
                        display=rx.breakpoints(initial="block", lg="none"),
                    ),
                    rx.text(
                        produto["preco_unitario_formatado"],
                        weight="bold",
                        color="#F2A900",
                        text_align="right",
                    ),
                    justify="between",
                    align="center",
                    width="100%",
                ),
                display="flex",
                align_items="center",
                justify_content="flex-end",
                height="100%",
                width="100%",
            ),
            rx.hstack(
                rx.text(
                    "Quantidade",
                    color="#8E8E8E",
                    size="1",
                    display=rx.breakpoints(initial="block", lg="none"),
                ),
                rx.hstack(
                    rx.button(
                        "−",
                        on_click=ProductState.alterar_quantidade_carrinho(
                            produto["cart_index"],
                            -1,
                        ),
                        variant="ghost",
                        color="#F2A900",
                        aria_label="Diminuir quantidade",
                        min_width="30px",
                        height="30px",
                        padding="0",
                    ),
                    rx.text(
                        produto["quantidade"],
                        color="#F4F4F4",
                        text_align="center",
                        min_width="26px",
                    ),
                    rx.button(
                        "+",
                        on_click=ProductState.alterar_quantidade_carrinho(
                            produto["cart_index"],
                            1,
                        ),
                        variant="ghost",
                        color="#F2A900",
                        aria_label="Aumentar quantidade",
                        min_width="30px",
                        height="30px",
                        padding="0",
                    ),
                    spacing="1",
                    align="center",
                    border="1px solid #333333",
                    border_radius="8px",
                    width="fit-content",
                ),
                justify="between",
                align="center",
                width="100%",
            ),
            rx.hstack(
                rx.text(
                    "Total",
                    color="#8E8E8E",
                    size="1",
                    display=rx.breakpoints(initial="block", lg="none"),
                ),
                rx.text(
                    produto["subtotal_formatado"],
                    weight="bold",
                    color="#F4F4F4",
                    text_align="right",
                ),
                justify="between",
                width="100%",
            ),
            rx.button(
                "🗑",
                on_click=ProductState.remover_item_carrinho(
                    produto["cart_index"]
                ),
                variant="ghost",
                color="#A6A6A6",
                _hover={"color": "#F87171", "background_color": "#291515"},
                aria_label="Remover item",
                min_width="32px",
                padding="0",
            ),
            grid_template_columns=rx.breakpoints(
                initial="1fr",
                lg=(
                    "minmax(0, 2.5fr) minmax(100px, 0.8fr) "
                    "minmax(120px, 1fr) minmax(100px, 0.8fr) 32px"
                ),
            ),
            gap="3",
            align="center",
            width="100%",
        ),
        padding_y="4",
        border_bottom="1px solid #222222",
        width="100%",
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
                rx.text(produto["nome"], weight="bold", size="2", color="#F4F4F4"),
                rx.text(produto["preco_formatado"], color="#F2A900", size="2"),
                align="start",
                spacing="1",
                flex="1",
            ),
            rx.button(
                "Adicionar",
                on_click=ProductState.adicionar_produto_catalogo(
                    produto["product_key"]
                ),
                background_color="#F2A900",
                color="#101010",
                font_weight="bold",
                size="2",
                _hover={"background_color": "#FFC23D"},
            ),
            align="center",
            spacing="3",
            width="100%",
        ),
        width="100%",
        background_color="#151515",
        border="1px solid #292929",
    )


def resumo_carrinho() -> rx.Component:
    return rx.card(
        rx.vstack(
            rx.heading(
                "Resumo do Pedido",
                size="4",
                color="#F4F4F4",
            ),
            rx.hstack(
                rx.text("Subtotal", color="#C2C2C2"),
                rx.text(
                    ProductState.resumo_carrinho["subtotal"],
                    weight="medium",
                    color="#F4F4F4",
                ),
                justify="between",
                width="100%",
            ),
            rx.hstack(
                rx.text("Desconto", color="#C2C2C2"),
                rx.text("- R$ 0,00", color="#F4F4F4"),
                justify="between",
                width="100%",
            ),
            rx.text(
                "Modalidade de frete",
                weight="bold",
                size="2",
                color="#F4F4F4",
            ),
            rx.select.root(
                rx.select.trigger(
                    color="#F4F4F4",
                    background_color="#111111",
                    border="1px solid #292929",
                ),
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
                    ),
                    background_color="#1A1A1A",
                    color="#F4F4F4",
                ),
                value=ProductState.frete_modalidade,
                on_change=ProductState.selecionar_frete,
                width="100%",
            ),
            rx.hstack(
                rx.text("Frete", color="#C2C2C2"),
                rx.text(
                    ProductState.resumo_carrinho["frete"],
                    weight="medium",
                    color="#F4F4F4",
                ),
                justify="between",
                width="100%",
            ),
            rx.divider(),
            rx.hstack(
                rx.text(
                    "Total",
                    size="4",
                    weight="bold",
                    color="#F4F4F4",
                ),
                rx.text(
                    ProductState.resumo_carrinho["total"],
                    size="5",
                    weight="bold",
                    color="#F2A900",
                ),
                justify="between",
                width="100%",
            ),
            rx.button(
                "🔒  Finalizar compra",
                on_click=AuthState.iniciar_checkout,
                background_color="#F2A900",
                color="#101010",
                font_weight="bold",
                size="3",
                height="50px",
                border_radius="8px",
                _hover={"background_color": "#FFC23D"},
                width="100%",
            ),
            rx.hstack(
                rx.text("♢", color="#F2A900", size="5"),
                rx.vstack(
                    rx.text("Compra segura", color="#F4F4F4", size="2"),
                    rx.text(
                        "Seus dados estão protegidos",
                        color="#A6A6A6",
                        size="1",
                    ),
                    spacing="0",
                    align="start",
                ),
                spacing="2",
                align="center",
                padding_top="2",
            ),
            align="start",
            spacing="3",
            width="100%",
        ),
        width="100%",
        padding="5",
        background_color="#101010",
        border="1px solid #252525",
        border_radius="12px",
        box_shadow="0 12px 30px rgba(0, 0, 0, 0.2)",
    )


def card_recomendacao(produto: dict) -> rx.Component:
    return rx.card(
        rx.hstack(
            rx.image(
                src=produto["imagem"],
                alt=nome_produto(produto),
                height="112px",
                width="96px",
                object_fit="contain",
                border_radius="md",
                flex_shrink="0",
            ),
            rx.vstack(
                rx.hstack(
                    rx.cond(
                        produto["is_primary"],
                        rx.badge(
                            "Recomendação Principal",
                            background_color="#F2A900",
                            color="#101010",
                        ),
                        rx.cond(
                            produto["is_alternative"],
                            rx.badge(
                                "Opção Alternativa",
                                background_color="#303030",
                                color="#F2A900",
                            ),
                            rx.badge(
                                "RECOMENDADO",
                                background_color="#F2A900",
                                color="#101010",
                            ),
                        ),
                    ),
                    rx.text(
                        produto["marca"],
                        size="1",
                        color="#A6A6A6",
                    ),
                    justify="between",
                    align="center",
                    width="100%",
                    flex_wrap="wrap",
                ),
                rx.heading(
                    nome_produto(produto),
                    size="3",
                    color="#F4F4F4",
                    line_height="1.2",
                ),
                rx.text(
                    produto["descricao"],
                    size="1",
                    color="#A6A6A6",
                    line_height="1.5",
                ),
                rx.box(
                    rx.vstack(
                        rx.text(
                            "Por que foi recomendado",
                            size="1",
                            weight="bold",
                            color="#F2A900",
                        ),
                        rx.text(
                            produto["justificativa"],
                            size="1",
                            color="#D4D4D4",
                            line_height="1.5",
                        ),
                        align="start",
                        spacing="1",
                        width="100%",
                    ),
                    padding="2",
                    border_radius="8px",
                    background_color="#202020",
                    border="1px solid #303030",
                    width="100%",
                ),
                rx.text(
                    "R$ ",
                    produto["preco_base"],
                    size="4",
                    weight="bold",
                    color="#F2A900",
                ),
                rx.text(
                    produto["variacoes_texto"],
                    size="1",
                    color="#A6A6A6",
                ),
                rx.cond(
                    produto["opcoes_variacao"].length() > 0,
                    rx.select.root(
                        rx.select.trigger(
                            placeholder="Selecione uma variação",
                            color="#F4F4F4",
                            background_color="#222222",
                            border="1px solid #383838",
                            _focus={
                                "border_color": "#F2A900",
                                "box_shadow": "0 0 0 1px #F2A900",
                            },
                        ),
                        rx.select.content(
                            rx.select.group(
                                rx.foreach(
                                    produto["opcoes_variacao"],
                                    lambda opcao: rx.select.item(
                                        opcao["rotulo"],
                                        value=opcao["valor"],
                                    ),
                                )
                            ),
                            background_color="#222222",
                            color="#F4F4F4",
                        ),
                        value=produto["variacao_selecionada"],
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
                    background_color="#F2A900",
                    color="#101010",
                    font_weight="bold",
                    border_radius="8px",
                    _hover={"background_color": "#FFC23D"},
                    width="100%",
                ),
                align="start",
                spacing="2",
                width="100%",
            ),
            align="center",
            spacing="3",
            width="100%",
        ),
        width="100%",
        min_height="230px",
        padding="3",
        border_radius="12px",
        border="1px solid #292929",
        background_color="#151515",
        _hover={
            "border_color": "#F2A900",
            "transform": "translateY(-2px)",
        },
        transition="all 180ms ease",
    )


def painel_assistente() -> rx.Component:
    return rx.card(
        rx.vstack(
            rx.vstack(
                rx.heading(
                    "Assistente de suplementação",
                    size="5",
                    color="#F4F4F4",
                ),
                rx.box(
                    width="42px",
                    height="3px",
                    background_color="#F2A900",
                    border_radius="full",
                ),
                align="start",
                spacing="1",
            ),
            rx.text(
                "Escolha seu objetivo e informe o orçamento máximo para receber "
                "uma seleção de produtos disponíveis.",
                color="#C2C2C2",
            ),
            rx.cond(
                ProductState.restricoes_selecionadas.length() > 0,
                rx.box(
                    rx.hstack(
                        rx.text("⚠️", aria_hidden="true"),
                        rx.text(
                            "Consulte um profissional de saúde ou nutricionista "
                            "antes de ingerir qualquer suplemento.",
                            weight="bold",
                            color="#FFE3A0",
                        ),
                        align="center",
                        spacing="2",
                    ),
                    background_color="#382713",
                    border="1px solid #9B5E11",
                    border_radius="8px",
                    padding="3",
                    width="100%",
                    role="alert",
                ),
                rx.box(
                    rx.hstack(
                        rx.text("ℹ️", aria_hidden="true"),
                        rx.text(
                            "Consulte um profissional de saúde ou nutricionista "
                            "antes de ingerir qualquer suplemento.",
                            color="#D4D4D4",
                        ),
                        align="center",
                        spacing="2",
                    ),
                    background_color="#1B1B1B",
                    border="1px solid #303030",
                    border_radius="8px",
                    padding="3",
                    width="100%",
                ),
            ),
            rx.cond(
                ProductState.objetivos_disponiveis.length() == 0,
                rx.text(
                    "Nenhum produto em estoque possui um objetivo cadastrado no catálogo.",
                    color="#F2A900",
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
                    color="#FCA5A5",
                ),
            ),
            rx.select(
                ProductState.objetivos_disponiveis,
                value=ProductState.objetivo_selecionado,
                on_change=ProductState.selecionar_objetivo,
                placeholder="Selecione um objetivo",
                width="100%",
                color="#F4F4F4",
                background_color="#222222",
                border="1px solid #383838",
                border_radius="8px",
                _focus={
                    "border_color": "#F2A900",
                    "box_shadow": "0 0 0 1px #F2A900",
                },
            ),
            rx.input(
                type="number",
                min="0.01",
                step="0.01",
                placeholder="Orçamento máximo (R$)",
                value=ProductState.orcamento_input,
                on_change=ProductState.atualizar_orcamento,
                width="100%",
                color="#F4F4F4",
                background_color="#222222",
                border="1px solid #383838",
                border_radius="8px",
                _placeholder={"color": "#8D8D8D"},
                _focus={
                    "border_color": "#F2A900",
                    "box_shadow": "0 0 0 1px #F2A900",
                },
            ),
            rx.heading(
                "Restrições de saúde ou alimentação",
                size="3",
                color="#F4F4F4",
            ),
            rx.text(
                "Marque todas as restrições que deseja considerar. "
                "Produtos com alertas correspondentes serão excluídos.",
                color="#A6A6A6",
            ),
            rx.checkbox(
                text="Intolerância à Lactose",
                color="#E5E5E5",
                accent_color="#F2A900",
                checked=ProductState.restricoes_selecionadas.contains(
                    "lactose"
                ),
                on_change=lambda checked: ProductState.atualizar_restricao(
                    "lactose", checked
                ),
            ),
            rx.checkbox(
                text="Diabetes (Restrição de Açúcar)",
                color="#E5E5E5",
                accent_color="#F2A900",
                checked=ProductState.restricoes_selecionadas.contains(
                    "acucar"
                ),
                on_change=lambda checked: ProductState.atualizar_restricao(
                    "acucar", checked
                ),
            ),
            rx.checkbox(
                text="Vegano (Restrição de Origem Animal)",
                color="#E5E5E5",
                accent_color="#F2A900",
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
                background_color="#F2A900",
                color="#101010",
                font_weight="bold",
                border_radius="8px",
                _hover={"background_color": "#FFC23D"},
                width="100%",
            ),
            rx.cond(
                ProductState.mensagem_assistente != "",
                rx.text(
                    ProductState.mensagem_assistente,
                    color=rx.cond(
                        ProductState.assistente_erro,
                        "#FCA5A5",
                        "#86EFAC",
                    ),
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
                            card_recomendacao,
                        ),
                        columns=rx.breakpoints(
                            initial="1",
                            sm="2",
                            lg="2",
                            xl="3",
                        ),
                        spacing="4",
                        width="100%",
                    ),
                    rx.button(
                        "Adicionar Kit Completo ao Carrinho",
                        on_click=ProductState.adicionar_kit_ao_carrinho,
                        background_color="#F2A900",
                        color="#101010",
                        font_weight="bold",
                        border_radius="8px",
                        _hover={"background_color": "#FFC23D"},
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
                    color=rx.cond(
                        ProductState.carrinho_erro,
                        "#FCA5A5",
                        "#86EFAC",
                    ),
                    role="status",
                ),
                rx.fragment(),
            ),
            rx.cond(
                ProductState.recomendacao_processada,
                rx.card(
                    rx.vstack(
                        rx.heading(
                            "Resumo financeiro",
                            size="3",
                            color="#F4F4F4",
                        ),
                        rx.hstack(
                            rx.text("Orçamento informado", color="#C2C2C2"),
                            rx.text(
                                ProductState.resumo_financeiro["orcamento"],
                                weight="bold",
                                color="#F4F4F4",
                            ),
                            justify="between",
                            width="100%",
                        ),
                        rx.hstack(
                            rx.text(
                                "Total do kit recomendado",
                                color="#C2C2C2",
                            ),
                            rx.text(
                                ProductState.resumo_financeiro["total"],
                                weight="bold",
                                color="#F2A900",
                            ),
                            justify="between",
                            width="100%",
                        ),
                        rx.hstack(
                            rx.text("Saldo restante", color="#C2C2C2"),
                            rx.text(
                                ProductState.resumo_financeiro["saldo"],
                                weight="bold",
                                color="#F4F4F4",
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
                    background_color="#151515",
                    border="1px solid #292929",
                    border_radius="12px",
                ),
                rx.fragment(),
            ),
            align="start",
            spacing="3",
            width="100%",
        ),
        width="100%",
        max_width="100%",
        padding="5",
        margin_top="6rem",
        background_color="#111111",
        border="1px solid #292929",
        border_radius="14px",
        box_shadow="0 18px 40px rgba(0, 0, 0, 0.28)",
    )


def index() -> rx.Component:
    return rx.box(
        cabecalho_loja(),
        rx.box(
            rx.grid(
                rx.vstack(
                    rx.text(
                        "SUPLEMENTOS DE QUALIDADE\nPARA O SEU MELHOR DESEMPENHO",
                        size="2",
                        weight="bold",
                        color="#F2A900",
                        letter_spacing="0.08em",
                    ),
                    rx.heading(
                        "EVOLUA SUA",
                        size=rx.breakpoints(initial="7", md="9"),
                        weight="bold",
                        color="#FFFFFF",
                        line_height="0.95",
                    ),
                    rx.heading(
                        "VERSÃO MAIS FORTE",
                        size=rx.breakpoints(initial="6", md="7"),
                        weight="bold",
                        color="#F2A900",
                        line_height="0.95",
                    ),
                    rx.text(
                        "Suplementação de qualidade para acompanhar cada etapa da sua evolução.",
                        size="3",
                        color="#D0D0D0",
                        max_width="460px",
                    ),
                    rx.badge(
                        "5% de desconto no Pix",
                        color="#FFB800",
                        background_color="#292315",
                        size="2",
                    ),
                    rx.link(
                        rx.button(
                            "COMPRAR AGORA  →",
                            background_color="#F2A900",
                            color="#111111",
                            size="3",
                            border_radius="full",
                            padding_x="7",
                            _hover={"background_color": "#FFC23D"},
                        ),
                        href="/produtos",
                    ),
                    rx.hstack(
                        rx.text("♢ PRODUTOS ORIGINAIS", size="1", color="#F4F4F4"),
                        rx.text(
                            "🚚 ENVIO PARA TODO O BRASIL",
                            size="1",
                            color="#F4F4F4",
                        ),
                        rx.text("♙ COMPRA SEGURA", size="1", color="#F4F4F4"),
                        spacing="4",
                        flex_wrap="wrap",
                        padding_top="3",
                    ),
                    align="start",
                    spacing="3",
                    padding_y=rx.breakpoints(initial="8", md="12"),
                    padding_bottom=rx.breakpoints(
                        initial="10",
                        md="16",
                    ),
                ),
                rx.cond(
                    ProductState.produtos_catalogo_visualizacao.length() > 0,
                    rx.image(
                        src=ProductState.produtos_catalogo_visualizacao[0]["imagem"],
                        alt=ProductState.produtos_catalogo_visualizacao[0]["nome"],
                        height=rx.breakpoints(initial="240px", md="340px"),
                        width="100%",
                        object_fit="contain",
                        filter="drop-shadow(0 18px 35px rgba(242, 169, 0, 0.18))",
                    ),
                    rx.box(),
                ),
                columns=rx.breakpoints(initial="1", md="2"),
                spacing="5",
                align="center",
                width="100%",
            ),
            id="inicio",
            padding_x=["1.5rem", "2rem"],
            background_image=(
                "radial-gradient(ellipse at 78% 48%, "
                "rgba(242,169,0,0.12), transparent 42%), "
                "linear-gradient(115deg, #090909 0%, #11100d 58%, #080808 100%)"
            ),
            border_bottom="1px solid #292929",
            width="100%",
        ),
        rx.box(
            rx.vstack(
                faixa_beneficios(),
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
                rx.vstack(
                    rx.hstack(
                        rx.vstack(
                            rx.heading(
                                "CATEGORIAS",
                                size="5",
                                weight="bold",
                                color="#F4F4F4",
                            ),
                            rx.box(
                                width="34px",
                                height="3px",
                                background_color="#F2A900",
                                border_radius="full",
                            ),
                            spacing="1",
                            align="start",
                        ),
                        rx.link(
                            rx.text("Ver todas  →", size="2", color="#FFB800"),
                            href="/produtos",
                        ),
                        justify="between",
                        align="end",
                        width="100%",
                    ),
                    rx.hstack(
                        rx.button(
                            rx.icon("chevron-left", size=18),
                            on_click=rx.call_script(
                                "document.getElementById('home-categories-list')"
                                "?.scrollBy({left: -280, behavior: 'smooth'});"
                            ),
                            aria_label="Ver categorias anteriores",
                            variant="outline",
                            color="#FFB800",
                            border_color="#333333",
                            background_color="#101010",
                            width="36px",
                            height="36px",
                            min_width="36px",
                            padding="0",
                        ),
                        rx.box(
                            rx.hstack(
                                rx.foreach(
                                    ProductState.categorias_catalogo_visualizacao,
                                    lambda cat: rx.button(
                                        rx.vstack(
                                            rx.icon(
                                                "dumbbell",
                                                size=20,
                                                color="#FFB800",
                                            ),
                                            rx.text(
                                                cat["nome"],
                                                size="1",
                                                weight="bold",
                                                color="#F4F4F4",
                                                text_align="center",
                                                white_space="normal",
                                                line_height="1.2",
                                                max_width="100%",
                                            ),
                                            justify="center",
                                            align="center",
                                            spacing="2",
                                        ),
                                        on_click=ProductState.abrir_categoria_catalogo(
                                            cat["categoria_key"]
                                        ),
                                        width="112px",
                                        min_width="112px",
                                        height="112px",
                                        aspect_ratio="1 / 1",
                                        padding="2",
                                        border="1px solid #292929",
                                        border_radius="10px",
                                        background_color="#101010",
                                        _hover={"border_color": "#FFB800"},
                                    ),
                                ),
                                id="home-categories-track",
                                width="max-content",
                                flex_wrap="nowrap",
                                spacing="2",
                            ),
                            id="home-categories-list",
                            class_name="home-categories-scroll",
                            min_width="0",
                            width="100%",
                        ),
                        rx.button(
                            rx.icon("chevron-right", size=18),
                            on_click=rx.call_script(
                                "document.getElementById('home-categories-list')"
                                "?.scrollBy({left: 280, behavior: 'smooth'});"
                            ),
                            aria_label="Ver próximas categorias",
                            variant="outline",
                            color="#FFB800",
                            border_color="#333333",
                            background_color="#101010",
                            width="36px",
                            height="36px",
                            min_width="36px",
                            padding="0",
                        ),
                        id="categorias",
                        width="100%",
                        align="center",
                        spacing="2",
                    ),
                    width="100%",
                    spacing="3",
                    padding_top="7",
                ),
                rx.vstack(
                    rx.hstack(
                        rx.vstack(
                            rx.heading(
                                "DESTAQUES",
                                size="5",
                                weight="bold",
                                color="#F4F4F4",
                            ),
                            rx.box(
                                width="34px",
                                height="3px",
                                background_color="#F2A900",
                                border_radius="full",
                            ),
                            spacing="1",
                            align="start",
                        ),
                        rx.link(
                            rx.text("Ver todos  →", size="2", color="#FFB800"),
                            href="/produtos",
                        ),
                        justify="between",
                        align="end",
                        width="100%",
                    ),
                    rx.cond(
                        ProductState.produtos.length() > 0,
                        rx.grid(
                            rx.foreach(
                                ProductState.produtos_catalogo_visualizacao,
                                card_produto,
                            ),
                            columns=rx.breakpoints(
                                initial="1",
                                md="2",
                                lg="4",
                            ),
                            spacing="3",
                            width="100%",
                        ),
                        rx.cond(
                            ProductState.erro_carregamento != "",
                            rx.text(
                                ProductState.erro_carregamento,
                                color="#F87171",
                            ),
                            rx.cond(
                                ProductState.produtos_carregados,
                                rx.text(
                                    "Não há produtos disponíveis no catálogo.",
                                    color="#A6A6A6",
                                ),
                                rx.text(
                                    "Carregando catálogo de suplementos...",
                                    color="#A6A6A6",
                                ),
                            ),
                        ),
                    ),
                    id="destaques",
                    width="100%",
                    spacing="3",
                    padding_top="7",
                ),
                rx.hstack(
                    rx.text("🎁", size="8", color="#F2A900"),
                    rx.vstack(
                        rx.text(
                            "PROGRAMA DE FIDELIDADE",
                            weight="bold",
                            color="#F2A900",
                            size="4",
                        ),
                        rx.text(
                            "Acumule pontos e troque por descontos!",
                            color="#D0D0D0",
                            size="2",
                        ),
                        spacing="1",
                        align="start",
                    ),
                    rx.link(
                        rx.button(
                            "SAIBA MAIS  →",
                            variant="outline",
                            color="#F2A900",
                            border_color="#F2A900",
                            border_radius="full",
                        ),
                        href="#beneficios",
                    ),
                    id="beneficios",
                    justify="between",
                    align="center",
                    width="100%",
                    padding="5",
                    margin_top="5",
                    border="1px solid #493710",
                    border_radius="12px",
                    background_image=(
                        "linear-gradient(110deg, "
                        "rgba(242,169,0,0.14), #111111 48%, #090909)"
                    ),
                ),
                rodape_loja(),
                auth_modal(),
                spacing="5",
                width="100%",
                padding_x=["1.5rem", "2rem"],
                padding_bottom="8",
                color="#F4F4F4",
            ),
            width="100%",
            max_width="100%",
            padding="0",
            background_color="#090909",
        ),
        on_mount=ProductState.carregar_dados,
        width="100%",
        min_height="100vh",
        background_color="#090909",
        font_family="Arial, Helvetica, sans-serif",
        color="#F4F4F4",
    )


def pagina_catalogo() -> rx.Component:
    return rx.box(
        cabecalho_loja(),
        rx.vstack(
            rx.hstack(
                rx.box(
                    width="4px",
                    height="54px",
                    background_color="#FFB800",
                    border_radius="full",
                    flex_shrink="0",
                ),
                rx.vstack(
                    rx.heading(
                        "Catálogo de Suplementos",
                        size=rx.breakpoints(initial="6", md="8"),
                        color="#F4F4F4",
                    ),
                    rx.text(
                        "Encontre os produtos certos para acompanhar seus objetivos.",
                        size="3",
                        color="#A6A6A6",
                    ),
                    align="start",
                    spacing="2",
                ),
                align="center",
                spacing="4",
                width="100%",
                padding_top="8",
            ),
            rx.flex(
                rx.vstack(
                    rx.hstack(
                        rx.hstack(
                            rx.icon("list-filter", size=18, color="#FFB800"),
                            rx.heading("Filtros", size="4", color="#F4F4F4"),
                            align="center",
                            spacing="2",
                        ),
                        rx.button(
                            "Limpar tudo",
                            on_click=ProductState.limpar_filtros_catalogo,
                            variant="ghost",
                            color="#FFB800",
                            padding_x="2",
                            _hover={"color": "#FFD166"},
                        ),
                        justify="between",
                        align="center",
                        width="100%",
                    ),
                    rx.vstack(
                        rx.text("Categoria", size="2", color="#D0D0D0"),
                        rx.select.root(
                            rx.select.trigger(
                                placeholder="Todas as categorias",
                                color="#F4F4F4",
                                background_color="#141414",
                                border="1px solid #333333",
                                width="100%",
                            ),
                            rx.select.content(
                                rx.select.group(
                                    rx.select.item(
                                        "Todas as categorias",
                                        value="Todas",
                                    ),
                                    rx.foreach(
                                        ProductState.categorias_catalogo_visualizacao,
                                        lambda category: rx.select.item(
                                            category["nome"],
                                            value=category["categoria_key"],
                                        ),
                                    ),
                                ),
                                background_color="#1A1A1A",
                                color="#F4F4F4",
                            ),
                            value=ProductState.categoria_catalogo_pendente,
                            on_change=ProductState.selecionar_categoria_catalogo,
                            width="100%",
                        ),
                        align="start",
                        spacing="2",
                        width="100%",
                    ),
                    rx.vstack(
                        rx.text("Faixa de preço", size="2", color="#D0D0D0"),
                        rx.hstack(
                            rx.input(
                                value=ProductState.preco_minimo_catalogo_pendente,
                                on_change=ProductState.atualizar_preco_minimo_catalogo,
                                placeholder="R$ 0,00",
                                type="number",
                                min="0",
                                step="0.01",
                                aria_label="Preço mínimo",
                                background_color="#141414",
                                border="1px solid #333333",
                                color="#F4F4F4",
                                flex="1",
                                min_width="0",
                            ),
                            rx.text("Até", size="1", color="#A6A6A6"),
                            rx.input(
                                value=ProductState.preco_maximo_catalogo_pendente,
                                on_change=ProductState.atualizar_preco_maximo_catalogo,
                                placeholder="Sem limite",
                                type="number",
                                min="0",
                                step="0.01",
                                aria_label="Preço máximo",
                                background_color="#141414",
                                border="1px solid #333333",
                                color="#F4F4F4",
                                flex="1",
                                min_width="0",
                            ),
                            align="center",
                            spacing="2",
                            width="100%",
                            min_width="0",
                        ),
                        rx.slider(
                            value=ProductState.intervalo_preco_catalogo_slider,
                            on_change=ProductState.atualizar_intervalo_preco_catalogo_slider,
                            min=0,
                            max=ProductState.preco_maximo_catalogo_slider,
                            step=1,
                            color_scheme="amber",
                            width="100%",
                            aria_label="Selecionar faixa de preço",
                        ),
                        align="start",
                        spacing="3",
                        width="100%",
                    ),
                    rx.cond(
                        ProductState.erro_filtros_catalogo != "",
                        rx.text(
                            ProductState.erro_filtros_catalogo,
                            size="2",
                            color="#F87171",
                            role="alert",
                        ),
                        rx.fragment(),
                    ),
                    rx.button(
                        rx.icon("list-filter", size=16),
                        "Aplicar filtros",
                        on_click=ProductState.aplicar_filtros_catalogo,
                        disabled=ProductState.erro_filtros_catalogo != "",
                        background_color="#FFB800",
                        color="#101010",
                        font_weight="bold",
                        width="100%",
                        _hover={"background_color": "#FFD166"},
                    ),
                    align="start",
                    spacing="5",
                    width=["100%", "100%", "290px"],
                    padding="24px",
                    box_sizing="border_box",
                    background_color="#1A1A1A",
                    border="1px solid #2B2B2B",
                    border_radius="12px",
                    flex_shrink="0",
                ),
                rx.vstack(
                    rx.hstack(
                        rx.icon("search", size=18, color="#A6A6A6"),
                        rx.input(
                            value=ProductState.busca_catalogo,
                            on_change=ProductState.atualizar_busca_catalogo,
                            placeholder="Digite o nome ou descrição do produto...",
                            aria_label="Buscar por nome ou descrição",
                            background_color="transparent",
                            border="none",
                            border_radius="0",
                            color="#F4F4F4",
                            width="100%",
                            padding_x="0",
                            outline="none",
                            box_shadow="none",
                            _focus={
                                "outline": "none",
                                "border": "none",
                                "box_shadow": "none",
                                "background_color": "transparent",
                            },
                        ),
                        align="center",
                        spacing="3",
                        width="100%",
                        padding_x="4",
                        background_color="#141414",
                        border="1px solid #333333",
                        border_radius="10px",
                    ),
                    rx.hstack(
                        rx.hstack(
                            rx.text(
                                ProductState.produtos_catalogo_filtrados.length(),
                                color="#FFB800",
                                font_weight="bold",
                            ),
                            rx.text(
                                " produtos encontrados",
                                size="2",
                                color="#B5B5B5",
                            ),
                            align="center",
                            spacing="1",
                        ),
                        rx.flex(
                            rx.text(
                                "Ordenar por:",
                                size="2",
                                color="#D0D0D0",
                                white_space="nowrap",
                            ),
                            rx.select.root(
                                rx.select.trigger(
                                    color="#F4F4F4",
                                    background_color="#141414",
                                    border="1px solid #333333",
                                    width="100%",
                                    max_width="180px",
                                ),
                                rx.select.content(
                                    rx.select.group(
                                        rx.select.item(
                                            "Destaques",
                                            value="Destaques",
                                        ),
                                        rx.select.item(
                                            "Menor Preço",
                                            value="Menor Preço",
                                        ),
                                        rx.select.item(
                                            "Maior Preço",
                                            value="Maior Preço",
                                        ),
                                        rx.select.item("A-Z", value="A-Z"),
                                    ),
                                    background_color="#1A1A1A",
                                    color="#F4F4F4",
                                ),
                                value=ProductState.ordenacao_catalogo,
                                on_change=ProductState.selecionar_ordenacao_catalogo,
                                width="100%",
                                max_width="180px",
                                min_width="0",
                            ),
                            direction=rx.breakpoints(
                                initial="column",
                                sm="row",
                            ),
                            align=rx.breakpoints(
                                initial="start",
                                sm="center",
                            ),
                            gap="2",
                            width=rx.breakpoints(initial="100%", sm="267px"),
                            min_width="0",
                            max_width="100%",
                        ),
                        justify="between",
                        align="center",
                        flex_wrap="wrap",
                        width="100%",
                        gap="3",
                        min_width="0",
                    ),
                    rx.cond(
                        ProductState.erro_carregamento != "",
                        rx.callout(
                            ProductState.erro_carregamento,
                            color_scheme="red",
                            role="alert",
                            width="100%",
                        ),
                        rx.fragment(),
                    ),
                    rx.cond(
                        ProductState.carregando_dados,
                        rx.grid(
                            *[
                                rx.vstack(
                                    rx.skeleton(
                                        height="190px",
                                        width="100%",
                                        border_radius="8px",
                                    ),
                                    rx.skeleton(height="18px", width="60%"),
                                    rx.skeleton(height="18px", width="85%"),
                                    rx.skeleton(height="36px", width="100%"),
                                    spacing="3",
                                    padding="4",
                                    background_color="#1A1A1A",
                                    border="1px solid #2B2B2B",
                                    border_radius="12px",
                                    width="100%",
                                )
                                for _ in range(4)
                            ],
                            columns=rx.breakpoints(initial="1", sm="2", lg="4"),
                            spacing="4",
                            width="100%",
                            padding_y="2",
                        ),
                        rx.cond(
                            ProductState.produtos_catalogo_filtrados.length() > 0,
                            rx.grid(
                                rx.foreach(
                                    ProductState.produtos_catalogo_filtrados,
                                    card_produto,
                                ),
                                columns=rx.breakpoints(
                                    initial="1",
                                    sm="2",
                                    lg="4",
                                ),
                                spacing="4",
                                width="100%",
                                padding_y="2",
                            ),
                            rx.cond(
                                ProductState.produtos_carregados,
                                rx.center(
                                    rx.vstack(
                                        rx.icon(
                                            "search-x",
                                            size=36,
                                            color="#FFB800",
                                        ),
                                        rx.heading(
                                            "Nenhum produto encontrado",
                                            size="4",
                                            color="#F4F4F4",
                                        ),
                                        rx.text(
                                            "Ajuste sua busca ou limpe os filtros para ver todos os produtos.",
                                            color="#A6A6A6",
                                            text_align="center",
                                        ),
                                        rx.button(
                                            "Limpar filtros",
                                            on_click=ProductState.limpar_filtros_catalogo,
                                            background_color="#FFB800",
                                            color="#101010",
                                            _hover={
                                                "background_color": "#FFD166"
                                            },
                                        ),
                                        align="center",
                                        spacing="4",
                                    ),
                                    min_height="300px",
                                    width="100%",
                                    background_color="#1A1A1A",
                                    border="1px solid #2B2B2B",
                                    border_radius="12px",
                                ),
                                rx.cond(
                                    ProductState.erro_carregamento != "",
                                    rx.center(
                                        rx.text(
                                            "Não foi possível carregar o catálogo.",
                                            color="#F87171",
                                        ),
                                        min_height="240px",
                                        width="100%",
                                    ),
                                    rx.center(
                                        rx.vstack(
                                            rx.spinner(color="#FFB800"),
                                            rx.text(
                                                "Carregando catálogo...",
                                                color="#A6A6A6",
                                            ),
                                            align="center",
                                            spacing="3",
                                        ),
                                        min_height="240px",
                                        width="100%",
                                    ),
                                ),
                            ),
                        ),
                    ),
                    align="start",
                    spacing="5",
                    max_width="100%",
                    min_width="0",
                    flex="1",
                ),
                direction=rx.breakpoints(initial="column", lg="row"),
                align="start",
                spacing="5",
                width="100%",
                box_sizing="border_box",
            ),
            width="100%",
            padding_x=["16px", "24px", "48px"],
            padding_bottom="10",
            spacing="6",
            box_sizing="border_box",
        ),
        rodape_loja(),
        auth_modal(),
        on_mount=ProductState.carregar_dados,
        width="100%",
        min_height="100vh",
        overflow_x="hidden",
        background_color="#090909",
        color="#F4F4F4",
        font_family="Arial, Helvetica, sans-serif",
    )


def estado_produto_detalhe(mensagem: str, titulo: str) -> rx.Component:
    return rx.center(
        rx.vstack(
            rx.icon("package-x", size=42, color="#FFB800"),
            rx.heading(titulo, size="5", color="#F4F4F4"),
            rx.text(
                mensagem,
                size="3",
                color="#A6A6A6",
                text_align="center",
            ),
            rx.link(
                rx.button(
                    "Voltar ao catálogo",
                    background_color="#FFB800",
                    color="#101010",
                    font_weight="bold",
                    _hover={"background_color": "#FFD166"},
                ),
                href="/produtos",
            ),
            align="center",
            spacing="4",
            width="100%",
        ),
        min_height="55vh",
        width="100%",
        padding="6",
    )


def simulador_frete_produto() -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.heading("Calcule o frete", size="4", color="#F4F4F4"),
            rx.text(
                "Informe seu CEP para consultar a localidade e estimar a entrega.",
                size="2",
                color="#A6A6A6",
            ),
            rx.hstack(
                rx.input(
                    value=ProductDetailState.cep_produto_detalhe,
                    on_change=ProductDetailState.atualizar_cep_produto_detalhe,
                    placeholder="00000-000",
                    aria_label="CEP para calcular frete",
                    type="text",
                    input_mode="numeric",
                    width="180px",
                    max_width="100%",
                    flex_shrink="1",
                    min_width="0",
                    color="#F4F4F4",
                    background_color="#111111",
                    border="1px solid #383838",
                    border_radius="8px",
                    _focus={"border_color": "#FFB800"},
                ),
                rx.button(
                    rx.icon("truck", size=16),
                    "Calcular",
                    on_click=ProductDetailState.buscar_cep_produto_detalhe,
                    disabled=(
                        ProductDetailState.cep_produto_detalhe_status
                        == "loading"
                    ),
                    background_color="#FFB800",
                    color="#101010",
                    font_weight="bold",
                    size="2",
                    padding_x="3",
                    _hover={"background_color": "#FFD166"},
                ),
                width="100%",
                align="center",
                spacing="2",
            ),
            rx.cond(
                ProductDetailState.cep_produto_detalhe_status == "loading",
                rx.hstack(
                    rx.spinner(color="#FFB800"),
                    rx.text("Consultando CEP...", color="#A6A6A6", size="2"),
                    spacing="2",
                    align="center",
                ),
                rx.fragment(),
            ),
            rx.cond(
                ProductDetailState.cep_produto_detalhe_status == "error",
                rx.callout(
                    ProductDetailState.cep_produto_detalhe_erro,
                    color_scheme="red",
                    role="alert",
                    width="100%",
                ),
                rx.fragment(),
            ),
            rx.cond(
                ProductDetailState.cep_produto_detalhe_status == "ready",
                rx.vstack(
                    rx.text(
                        "Entrega para ",
                        ProductDetailState.cidade_produto_detalhe,
                        " - ",
                        ProductDetailState.uf_produto_detalhe,
                        color="#F4F4F4",
                        weight="bold",
                    ),
                    rx.grid(
                        rx.vstack(
                            rx.text(
                                "Econômico · 5–10 dias úteis",
                                color="#D0D0D0",
                                size="2",
                            ),
                            rx.text(
                                ProductDetailState.frete_economico_produto_detalhe_formatado,
                                color="#FFB800",
                                size="4",
                                weight="bold",
                            ),
                            align="start",
                            spacing="2",
                            width="100%",
                        ),
                        rx.vstack(
                            rx.text(
                                "Expresso · 2–5 dias úteis",
                                color="#D0D0D0",
                                size="2",
                            ),
                            rx.text(
                                ProductDetailState.frete_expresso_produto_detalhe_formatado,
                                color="#FFB800",
                                size="4",
                                weight="bold",
                            ),
                            align="start",
                            spacing="2",
                            width="100%",
                        ),
                        columns=rx.breakpoints(initial="1", sm="2"),
                        spacing="3",
                        width="100%",
                    ),
                    rx.text(
                        "Prazos e valores são estimativas informativas.",
                        color="#858585",
                        size="1",
                    ),
                    align="start",
                    spacing="3",
                    width="100%",
                ),
                rx.fragment(),
            ),
            align="start",
            spacing="2",
            width="100%",
        ),
        width="100%",
        max_width="100%",
        box_sizing="border_box",
        padding="4",
        background_color="#1A1A1A",
        border="1px solid #2B2B2B",
        border_radius="12px",
    )


def selos_confianca_produto() -> rx.Component:
    return rx.grid(
        rx.hstack(
            rx.icon("badge-check", color="#FFB800", size=20),
            rx.vstack(
                rx.text(
                    "Produto 100% Original",
                    color="#F4F4F4",
                    size="2",
                    weight="bold",
                ),
                rx.text(
                    "Nota fiscal e procedência garantida",
                    color="#A6A6A6",
                    size="1",
                ),
                align="start",
                spacing="1",
            ),
            align="center",
            spacing="2",
        ),
        rx.hstack(
            rx.icon("truck", color="#FFB800", size=20),
            rx.vstack(
                rx.text(
                    "Envio Rápido",
                    color="#F4F4F4",
                    size="2",
                    weight="bold",
                ),
                rx.text(
                    "Despacho ágil para todo o Brasil",
                    color="#A6A6A6",
                    size="1",
                ),
                align="start",
                spacing="1",
            ),
            align="center",
            spacing="2",
        ),
        rx.hstack(
            rx.icon("lock-keyhole", color="#FFB800", size=20),
            rx.vstack(
                rx.text(
                    "Compra Segura",
                    color="#F4F4F4",
                    size="2",
                    weight="bold",
                ),
                rx.text(
                    "Dados protegidos · Pix ou Cartão",
                    color="#A6A6A6",
                    size="1",
                ),
                align="start",
                spacing="1",
            ),
            align="center",
            spacing="2",
        ),
        columns=rx.breakpoints(initial="1", sm="3"),
        spacing="3",
        width="100%",
    )


def conteudo_produto_detalhe() -> rx.Component:
    return rx.vstack(
        rx.hstack(
            rx.link("Início", href="/", color="#A6A6A6"),
            rx.text("/", color="#666666"),
            rx.link("Catálogo", href="/produtos", color="#A6A6A6"),
            rx.text("/", color="#666666"),
            rx.text(
                ProductDetailState.produto_detalhe["categoria_nome"],
                color="#FFB800",
            ),
            align="center",
            spacing="2",
            flex_wrap="wrap",
            width="100%",
        ),
        rx.grid(
            rx.vstack(
                rx.box(
                    rx.cond(
                        ProductDetailState.imagem_detalhe_selecionada != "",
                        rx.image(
                            src=ProductDetailState.imagem_detalhe_selecionada,
                            alt=ProductDetailState.produto_detalhe["nome"],
                            width="100%",
                            height="min(58vh, 560px)",
                            object_fit="contain",
                            padding="6",
                        ),
                        rx.center(
                            rx.icon("image", size=48, color="#999999"),
                            width="100%",
                            height="min(58vh, 560px)",
                        ),
                    ),
                    width="100%",
                    background_color="#F2F2F2",
                    border_radius="16px",
                    overflow="hidden",
                ),
                rx.flex(
                    rx.foreach(
                        ProductDetailState.imagens_produto_detalhe,
                        lambda image: rx.box(
                            rx.image(
                                src=image["url"],
                                alt="Miniatura do produto",
                                width="100%",
                                height="100%",
                                object_fit="contain",
                            ),
                            on_click=ProductDetailState.selecionar_imagem_detalhe(
                                image["url"]
                            ),
                            width="72px",
                            height="72px",
                            padding="4px",
                            display="flex",
                            align_items="center",
                            justify_content="center",
                            background_color="#FFFFFF",
                            border=rx.cond(
                                image["selecionada"],
                                "2px solid #F59E0B",
                                "1px solid #333333",
                            ),
                            border_radius="10px",
                            overflow="hidden",
                            cursor="pointer",
                        ),
                    ),
                    flex_wrap="wrap",
                    gap="3",
                    width="100%",
                ),
                align="start",
                spacing="4",
                width="100%",
                min_width="0",
            ),
            rx.vstack(
                rx.badge(
                    ProductDetailState.produto_detalhe["categoria_nome"],
                    color="#FFB800",
                    background_color="#292315",
                ),
                rx.text(
                    ProductDetailState.produto_detalhe["marca"],
                    color="#A6A6A6",
                    size="2",
                ),
                rx.heading(
                    ProductDetailState.produto_detalhe["nome"],
                    size=rx.breakpoints(initial="6", md="8"),
                    color="#F4F4F4",
                    line_height="1.1",
                ),
                rx.text(
                    ProductDetailState.produto_detalhe["descricao"],
                    color="#C4C4C4",
                    size="3",
                    line_height="1.7",
                    white_space="pre-wrap",
                ),
                rx.cond(
                    ProductDetailState.produto_detalhe["alertas_restricao"]
                    != "",
                    rx.callout(
                        ProductDetailState.produto_detalhe[
                            "alertas_restricao"
                        ],
                        icon="triangle-alert",
                        color_scheme="amber",
                        role="note",
                        width="100%",
                    ),
                    rx.fragment(),
                ),
                rx.cond(
                    ProductDetailState.tem_variacoes_produto_detalhe,
                    rx.vstack(
                        rx.text(
                            "Escolha a variação",
                            size="2",
                            weight="bold",
                            color="#D0D0D0",
                        ),
                        rx.hstack(
                            rx.foreach(
                                ProductDetailState.variacoes_produto_detalhe,
                                lambda variation: rx.button(
                                    variation["rotulo"],
                                    on_click=ProductDetailState.selecionar_variacao_detalhe(
                                        variation["indice"]
                                    ),
                                    color=rx.cond(
                                        variation["selecionada"],
                                        "#101010",
                                        "#E5E5E5",
                                    ),
                                    background_color=rx.cond(
                                        variation["selecionada"],
                                        "#FFB800",
                                        "#1A1A1A",
                                    ),
                                    border=rx.cond(
                                        variation["selecionada"],
                                        "1px solid #FFB800",
                                        "1px solid #383838",
                                    ),
                                    _hover={"border_color": "#FFB800"},
                                ),
                            ),
                            display="flex",
                            flex_wrap="wrap",
                            gap="12px",
                            spacing="3",
                            width="100%",
                        ),
                        align="start",
                        spacing="3",
                        width="100%",
                    ),
                    rx.fragment(),
                ),
                rx.vstack(
                    rx.hstack(
                        rx.text(
                            ProductDetailState.preco_produto_detalhe_formatado,
                            color="#A6A6A6",
                            size="2",
                            text_decoration="line-through",
                        ),
                        rx.badge(
                            "5% OFF no Pix",
                            color="#FFB800",
                            background_color="#292315",
                        ),
                        align="center",
                        spacing="2",
                        flex_wrap="wrap",
                    ),
                    rx.text(
                        ProductDetailState.preco_pix_produto_detalhe_formatado,
                        color="#FFB800",
                        size="7",
                        weight="bold",
                    ),
                    rx.text(
                        "Preço base: ",
                        ProductDetailState.preco_produto_detalhe_formatado,
                        color="#A6A6A6",
                        size="2",
                    ),
                    align="start",
                    spacing="1",
                    width="100%",
                ),
                rx.cond(
                    ProductDetailState.produto_detalhe_esgotado,
                    rx.badge(
                        "Esgotado / Indisponível",
                        color="#FCA5A5",
                        background_color="#3A1717",
                        size="2",
                    ),
                    rx.text(
                        "Estoque disponível: ",
                        ProductDetailState.estoque_produto_detalhe,
                        " unidade(s)",
                        color="#A6A6A6",
                        size="2",
                    ),
                ),
                rx.hstack(
                    rx.button(
                        rx.icon("minus", size=16),
                        on_click=ProductDetailState.ajustar_quantidade_detalhe(
                            -1
                        ),
                        aria_label="Diminuir quantidade",
                        disabled=ProductDetailState.quantidade_detalhe <= 1,
                        variant="outline",
                        color="#F4F4F4",
                        border_color="#383838",
                    ),
                    rx.text(
                        ProductDetailState.quantidade_detalhe,
                        min_width="32px",
                        text_align="center",
                        color="#F4F4F4",
                        weight="bold",
                    ),
                    rx.button(
                        rx.icon("plus", size=16),
                        on_click=ProductDetailState.ajustar_quantidade_detalhe(
                            1
                        ),
                        aria_label="Aumentar quantidade",
                        disabled=(
                            ProductDetailState.quantidade_detalhe
                            >= ProductDetailState.estoque_produto_detalhe
                        ),
                        variant="outline",
                        color="#F4F4F4",
                        border_color="#383838",
                    ),
                    align="center",
                    spacing="3",
                ),
                rx.button(
                    rx.icon("shopping-cart", size=18),
                    "Adicionar ao Carrinho",
                    on_click=ProductDetailState.adicionar_produto_detalhe,
                    disabled=ProductDetailState.produto_detalhe_esgotado,
                    width="100%",
                    min_height="52px",
                    background_color="#FFB800",
                    color="#101010",
                    font_weight="bold",
                    _hover={"background_color": "#FFD166"},
                ),
                rx.cond(
                    ProductDetailState.mensagem_carrinho != "",
                    rx.text(
                        ProductDetailState.mensagem_carrinho,
                        color=rx.cond(
                            ProductDetailState.carrinho_erro,
                            "#FCA5A5",
                            "#86EFAC",
                        ),
                        size="2",
                        role="status",
                    ),
                    rx.fragment(),
                ),
                selos_confianca_produto(),
                simulador_frete_produto(),
                align="start",
                spacing="4",
                width="100%",
                min_width="0",
            ),
            columns=rx.breakpoints(initial="1", lg="2"),
            spacing="7",
            width="100%",
            align="start",
        ),
        rx.cond(
            ProductDetailState.produtos_relacionados_detalhe.length() > 0,
            rx.vstack(
                rx.hstack(
                    rx.vstack(
                        rx.heading(
                            "Produtos relacionados",
                            size="5",
                            color="#F4F4F4",
                        ),
                        rx.box(
                            width="34px",
                            height="3px",
                            background_color="#FFB800",
                            border_radius="full",
                        ),
                        align="start",
                        spacing="1",
                    ),
                    justify="between",
                    width="100%",
                ),
                rx.grid(
                    rx.foreach(
                        ProductDetailState.produtos_relacionados_detalhe,
                        card_produto,
                    ),
                    columns=rx.breakpoints(
                        initial="1",
                        sm="2",
                        lg="4",
                    ),
                    spacing="4",
                    width="100%",
                ),
                align="start",
                spacing="4",
                width="100%",
            ),
            rx.fragment(),
        ),
        spacing="6",
        width="100%",
    )


def pagina_detalhe_produto() -> rx.Component:
    return rx.box(
        cabecalho_loja(),
        rx.cond(
            ProductDetailState.produto_detalhe_status == "ready",
            rx.box(
                conteudo_produto_detalhe(),
                width="100%",
                padding_x=["16px", "24px", "48px"],
                padding_y="8",
                box_sizing="border_box",
            ),
            rx.cond(
                ProductDetailState.produto_detalhe_status == "not_found",
                estado_produto_detalhe(
                    "Confira o endereço ou volte ao catálogo para continuar.",
                    "Produto não encontrado",
                ),
                rx.cond(
                    ProductDetailState.produto_detalhe_status == "error",
                    estado_produto_detalhe(
                        ProductDetailState.produto_detalhe_erro,
                        "Não foi possível carregar o produto",
                    ),
                    rx.center(
                        rx.vstack(
                            rx.spinner(color="#FFB800", size="3"),
                            rx.text(
                                "Carregando detalhes do produto...",
                                color="#A6A6A6",
                            ),
                            align="center",
                            spacing="3",
                        ),
                        min_height="55vh",
                        width="100%",
                    ),
                ),
            ),
        ),
        rodape_loja(),
        auth_modal(),
        width="100%",
        min_height="100vh",
        overflow_x="hidden",
        background_color="#090909",
        color="#F4F4F4",
        font_family="Arial, Helvetica, sans-serif",
    )


def pagina_carrinho() -> rx.Component:
    return rx.box(
        rx.box(
            rx.vstack(
                rx.hstack(
                    rx.link(
                        rx.text(
                            "← Continuar comprando",
                            color="#F2A900",
                            weight="medium",
                            _hover={"color": "#FFC23D"},
                        ),
                        href="/",
                        width="fit-content",
                    ),
                    acao_conta(),
                    justify="between",
                    align="center",
                    width="100%",
                ),
                rx.hstack(
                    rx.text("🛒", size="8", color="#F2A900"),
                    rx.vstack(
                        rx.heading(
                            "Meu Carrinho",
                            size="7",
                            weight="bold",
                            color="#F4F4F4",
                        ),
                        rx.text(
                            "Confira os itens da sua compra antes de finalizar",
                            color="#A6A6A6",
                            size="3",
                        ),
                        align="start",
                        spacing="1",
                    ),
                    spacing="4",
                    align="center",
                    width="100%",
                    padding_top="3",
                    padding_bottom="5",
                ),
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
                    ProductState.quantidade_carrinho > 0,
                    rx.grid(
                        rx.vstack(
                            rx.hstack(
                                rx.text(
                                    "Itens da compra",
                                    size="4",
                                    weight="bold",
                                    color="#F4F4F4",
                                ),
                                rx.button(
                                    "Limpar carrinho",
                                    on_click=ProductState.limpar_carrinho,
                                    variant="ghost",
                                    color="#F87171",
                                    size="2",
                                    _hover={
                                        "background_color": "#291515",
                                    },
                                ),
                                justify="between",
                                align="center",
                                width="100%",
                                padding_bottom="2",
                            ),
                            rx.box(
                                rx.grid(
                                    rx.text("Produto", color="#8E8E8E", size="1"),
                                    rx.text(
                                        "Preço",
                                        color="#8E8E8E",
                                        size="1",
                                        text_align="right",
                                    ),
                                    rx.text(
                                        "Quantidade",
                                        color="#8E8E8E",
                                        size="1",
                                        text_align="center",
                                    ),
                                    rx.text(
                                        "Total",
                                        color="#8E8E8E",
                                        size="1",
                                        text_align="right",
                                    ),
                                    rx.box(),
                                    grid_template_columns=(
                                        "minmax(0, 2.5fr) minmax(100px, 0.8fr) "
                                        "minmax(120px, 1fr) minmax(100px, 0.8fr) 32px"
                                    ),
                                    gap="3",
                                    width="100%",
                                    display=rx.breakpoints(
                                        initial="none",
                                        lg="grid",
                                    ),
                                    padding_bottom="3",
                                    border_bottom="1px solid #292929",
                                ),
                                rx.foreach(
                                    ProductState.carrinho_visualizacao,
                                    item_carrinho,
                                ),
                                rx.vstack(
                                    rx.text(
                                        "Cupom de desconto",
                                        color="#F4F4F4",
                                        weight="bold",
                                        size="2",
                                    ),
                                    rx.hstack(
                                        rx.input(
                                            placeholder="Digite seu cupom",
                                            color="#F4F4F4",
                                            background_color="#111111",
                                            border="1px solid #333333",
                                            _focus={
                                                "border_color": "#F2A900",
                                                "box_shadow": (
                                                    "0 0 0 1px #F2A900"
                                                ),
                                            },
                                            width="100%",
                                        ),
                                        rx.button(
                                            "Aplicar",
                                            disabled=True,
                                            variant="outline",
                                            color="#F2A900",
                                            border="1px solid #F2A900",
                                            _disabled={
                                                "opacity": "0.5",
                                                "cursor": "not-allowed",
                                            },
                                        ),
                                        width="100%",
                                        spacing="2",
                                    ),
                                    rx.text(
                                        "Cupons ainda não estão disponíveis.",
                                        color="#858585",
                                        size="1",
                                    ),
                                    align="start",
                                    spacing="2",
                                    width="100%",
                                    padding_top="4",
                                ),
                                padding="4",
                                width="100%",
                                background_color="#101010",
                                border="1px solid #252525",
                                border_radius="12px",
                            ),
                            width="100%",
                            align="start",
                            spacing="2",
                        ),
                        resumo_carrinho(),
                        grid_template_columns=rx.breakpoints(
                            initial="1fr",
                            lg="minmax(0, 2fr) minmax(300px, 1fr)",
                        ),
                        gap="6",
                        width="100%",
                        align="start",
                    ),
                    rx.vstack(
                        rx.heading(
                            "O carrinho está vazio",
                            size="4",
                            color="#F4F4F4",
                        ),
                        rx.text(
                            "Adicione produtos do catálogo para continuar.",
                            color="#A6A6A6",
                        ),
                        rx.link(
                            rx.button(
                                "Voltar ao catálogo",
                                background_color="#F2A900",
                                color="#101010",
                                font_weight="bold",
                            ),
                            href="/",
                        ),
                        align="center",
                        spacing="3",
                        width="100%",
                        padding="8",
                        background_color="#101010",
                        border="1px solid #252525",
                        border_radius="12px",
                    ),
                ),
                rx.cond(
                    ProductState.sugestoes_acessorios,
                    rx.vstack(
                        rx.heading(
                            "Aproveite e leve também:",
                            size="5",
                            color="#F4F4F4",
                        ),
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
                        padding_top="5",
                    ),
                    rx.fragment(),
                ),
                width="100%",
                spacing="4",
                padding_y="6",
            ),
            max_width="1440px",
            width="100%",
            margin_x="auto",
            padding_x=["1rem", "2rem", "4rem"],
        ),
        auth_modal(),
        min_height="100vh",
        width="100%",
        background_color="#0A0A0A",
    )


def auth_field(label, placeholder, value, on_change, input_type="text"):
    return rx.vstack(
        rx.text(label, size="2", color="#D0D0D0", weight="medium"),
        rx.input(
            type=input_type,
            placeholder=placeholder,
            value=value,
            on_change=on_change,
            required=True,
            width="100%",
            color="#F4F4F4",
            background_color="#111111",
            border="1px solid #383838",
            border_radius="8px",
            _focus={
                "border_color": "#FFB800",
                "box_shadow": "0 0 0 1px #FFB800",
            },
        ),
        align="start",
        spacing="2",
        width="100%",
    )


def auth_modal() -> rx.Component:
    login_form = rx.vstack(
        auth_field(
            "E-mail",
            "seu@email.com",
            AuthState.email,
            AuthState.atualizar_email,
            "email",
        ),
        auth_field(
            "Senha",
            "Sua senha",
            AuthState.password,
            AuthState.atualizar_senha,
            "password",
        ),
        spacing="4",
        width="100%",
    )
    signup_form = rx.vstack(
        auth_field(
            "Nome",
            "Seu nome",
            AuthState.nome,
            AuthState.atualizar_nome,
        ),
        auth_field(
            "E-mail",
            "seu@email.com",
            AuthState.email,
            AuthState.atualizar_email,
            "email",
        ),
        auth_field(
            "Senha",
            "Crie uma senha",
            AuthState.password,
            AuthState.atualizar_senha,
            "password",
        ),
        auth_field(
            "Confirmar senha",
            "Digite novamente sua senha",
            AuthState.confirm_password,
            AuthState.atualizar_confirmacao_senha,
            "password",
        ),
        spacing="4",
        width="100%",
    )

    return rx.cond(
        AuthState.show_modal,
        rx.box(
            rx.box(
                rx.vstack(
                    rx.hstack(
                        rx.button(
                            rx.icon("x"),
                            on_click=AuthState.toggle_modal,
                            variant="ghost",
                            color="#B5B5B5",
                            aria_label="Fechar autenticação",
                            padding="2",
                        ),
                        rx.text(
                            "Suplementa+",
                            color="#F4F4F4",
                            size="4",
                            weight="bold",
                        ),
                        justify="between",
                        align="center",
                        width="100%",
                    ),
                    rx.heading(
                        rx.cond(
                            AuthState.is_login_view,
                            "Bem-vindo de volta",
                            "Crie sua conta",
                        ),
                        size="6",
                        color="#F4F4F4",
                        text_align="center",
                        width="100%",
                    ),
                    rx.text(
                        rx.cond(
                            AuthState.is_login_view,
                            "Entre na sua conta para continuar.",
                            "Cadastre-se para acompanhar suas recomendações.",
                        ),
                        color="#B5B5B5",
                        size="2",
                        text_align="center",
                        width="100%",
                    ),
                    rx.cond(AuthState.is_login_view, login_form, signup_form),
                    rx.cond(
                        AuthState.auth_error != "",
                        rx.callout(
                            AuthState.auth_error,
                            color_scheme="red",
                            role="alert",
                            width="100%",
                        ),
                        rx.fragment(),
                    ),
                    rx.cond(
                        AuthState.auth_message != "",
                        rx.callout(
                            AuthState.auth_message,
                            color_scheme="green",
                            role="status",
                            width="100%",
                        ),
                        rx.fragment(),
                    ),
                    rx.cond(
                        AuthState.is_login_view,
                        rx.button(
                            "Entrar",
                            on_click=AuthState.login,
                            width="100%",
                            height="48px",
                            background_color="#FFB800",
                            color="#101010",
                            font_weight="bold",
                            border_radius="8px",
                            _hover={"background_color": "#FFC83D"},
                        ),
                        rx.button(
                            "Criar Conta",
                            on_click=AuthState.signup,
                            width="100%",
                            height="48px",
                            background_color="#FFB800",
                            color="#101010",
                            font_weight="bold",
                            border_radius="8px",
                            _hover={"background_color": "#FFC83D"},
                        ),
                    ),
                    rx.divider(color="#333333"),
                    rx.cond(
                        AuthState.is_login_view,
                        rx.hstack(
                            rx.text(
                                "Não tem conta?",
                                color="#B5B5B5",
                                size="2",
                            ),
                            rx.button(
                                "Cadastre-se",
                                on_click=AuthState.alternar_formulario_auth,
                                variant="ghost",
                                color="#FFB800",
                                size="2",
                                weight="bold",
                            ),
                            justify="center",
                            flex_wrap="wrap",
                            spacing="1",
                            width="100%",
                        ),
                        rx.hstack(
                            rx.text(
                                "Já tem uma conta?",
                                color="#B5B5B5",
                                size="2",
                            ),
                            rx.button(
                                "Entrar",
                                on_click=AuthState.alternar_formulario_auth,
                                variant="ghost",
                                color="#FFB800",
                                size="2",
                                weight="bold",
                            ),
                            justify="center",
                            flex_wrap="wrap",
                            spacing="1",
                            width="100%",
                        ),
                    ),
                    align="start",
                    spacing="4",
                    width="100%",
                ),
                width="calc(100% - 2rem)",
                max_width="440px",
                max_height="calc(100vh - 2rem)",
                overflow_y="auto",
                padding="2rem",
                background_color="#1A1A1A",
                color="#F4F4F4",
                border="1px solid #2B2B2B",
                border_radius="16px",
                box_shadow="0 20px 60px rgba(0, 0, 0, 0.5)",
            ),
            position="fixed",
            inset="0",
            z_index="1000",
            display="flex",
            align_items="center",
            justify_content="center",
            padding="1rem",
            background_color="rgba(0, 0, 0, 0.6)",
            backdrop_filter="blur(8px)",
            role="dialog",
            aria_modal="true",
            aria_label="Autenticação Suplementa+",
        ),
        rx.fragment(),
    )


def checkout_field(
    label: str,
    value: str,
    placeholder: str,
    on_change=None,
    on_blur=None,
    field_type: str = "text",
    is_disabled: bool = False,
) -> rx.Component:
    input_props = {
        "type": field_type,
        "value": value,
        "placeholder": placeholder,
        "disabled": is_disabled,
        "width": "100%",
        "color": "#F4F4F4",
        "background_color": "#111111",
        "border": "1px solid #383838",
        "border_radius": "8px",
        "_focus": {
            "border_color": "#FFB800",
            "box_shadow": "0 0 0 1px #FFB800",
        },
    }
    if on_change is not None:
        input_props["on_change"] = on_change
    if on_blur is not None:
        input_props["on_blur"] = on_blur

    return rx.vstack(
        rx.text(label, size="2", color="#D0D0D0", weight="medium"),
        rx.input(**input_props),
        align="start",
        spacing="2",
        width="100%",
    )


def container_enderecos_salvos() -> rx.Component:
    return rx.vstack(
        rx.text(
            "Endereços salvos",
            size="3",
            weight="bold",
            color="#F4F4F4",
        ),
        rx.cond(
            CheckoutState.enderecos_salvos.length() == 0,
            rx.text(
                "Nenhum endereço salvo",
                size="2",
                color="#A6A6A6",
            ),
            rx.vstack(
                rx.foreach(
                    CheckoutState.enderecos_salvos,
                    lambda endereco: rx.box(
                        rx.vstack(
                            rx.text(
                                endereco["rua"],
                                ", ",
                                endereco["numero"],
                                size="3",
                                weight="bold",
                                color="#F4F4F4",
                            ),
                            rx.text(
                                endereco["bairro"],
                                ", ",
                                endereco["cidade"],
                                " - ",
                                endereco["estado"],
                                " · CEP ",
                                endereco["cep"],
                                size="2",
                                color="#D0D0D0",
                            ),
                            align="start",
                            spacing="1",
                            width="100%",
                        ),
                        on_click=CheckoutState.selecionar_endereco(endereco),
                        width="100%",
                        padding="1rem",
                        background_color="#1A1A1A",
                        border="1px solid #333333",
                        border_radius="10px",
                        cursor="pointer",
                        _hover={
                            "border_color": "#FFB800",
                            "background_color": "#202020",
                        },
                        transition="all 150ms ease",
                    ),
                ),
                spacing="2",
                width="100%",
            ),
        ),
        align="start",
        spacing="3",
        width="100%",
    )


def checkout_modal() -> rx.Component:
    return rx.cond(
        CheckoutState.modal_pagamento_aberto,
        rx.box(
            rx.center(
                rx.box(
                    rx.vstack(
                        rx.heading(
                            "Pagamento do Pedido",
                            size="5",
                            color="#F4F4F4",
                            text_align="center",
                        ),
                        rx.text(
                            CheckoutState.valor_cobranca_formatado,
                            size="4",
                            weight="bold",
                            color="#FFB800",
                        ),
                        rx.cond(
                            CheckoutState.pix_qr_code != "",
                            rx.vstack(
                                rx.image(
                                    src=CheckoutState.pix_qr_code,
                                    alt="QR Code Pix",
                                    width="220px",
                                    height="220px",
                                    object_fit="contain",
                                    background_color="#FFFFFF",
                                    border_radius="8px",
                                    padding="2",
                                ),
                                rx.hstack(
                                    rx.input(
                                        value=CheckoutState.pix_payload,
                                        read_only=True,
                                        aria_label="Código Pix para copiar",
                                        width="100%",
                                        color="#F4F4F4",
                                        background_color="#111111",
                                        border="1px solid #383838",
                                        border_radius="8px",
                                    ),
                                    rx.button(
                                        rx.icon("copy", size=18),
                                        on_click=CheckoutState.copiar_codigo_pix,
                                        aria_label="Copiar código Pix",
                                        background_color="#FFB800",
                                        color="#101010",
                                        _hover={"background_color": "#FFC83D"},
                                    ),
                                    align="center",
                                    width="100%",
                                ),
                                align="center",
                                spacing="4",
                                width="100%",
                            ),
                            rx.link(
                                rx.button(
                                    "Abrir página de pagamento",
                                    background_color="#FFB800",
                                    color="#101010",
                                    font_weight="bold",
                                    width="100%",
                                    _hover={"background_color": "#FFC83D"},
                                ),
                                href=CheckoutState.invoice_url,
                                target="_blank",
                                rel="noopener noreferrer",
                                width="100%",
                            ),
                        ),
                        rx.button(
                            "Fechar e ir para Minha Conta",
                            on_click=CheckoutState.fechar_modal_pagamento,
                            variant="outline",
                            color="#FFB800",
                            border="1px solid #6B5012",
                            width="100%",
                            _hover={"background_color": "#252015"},
                        ),
                        align="center",
                        spacing="4",
                        width="100%",
                    ),
                    width="100%",
                    max_width="480px",
                    max_height="calc(100vh - 2rem)",
                    overflow_y="auto",
                    padding="2rem",
                    background_color="#101010",
                    border="1px solid #2B2B2B",
                    border_radius="16px",
                    box_shadow="0 20px 60px rgba(0, 0, 0, 0.5)",
                ),
                width="100%",
                height="100%",
                padding="1rem",
            ),
            position="fixed",
            inset="0",
            z_index="1100",
            background_color="rgba(0, 0, 0, 0.72)",
            backdrop_filter="blur(8px)",
            role="dialog",
            aria_modal="true",
            aria_label="Pagamento do pedido",
        ),
        rx.fragment(),
    )


def checkout_page() -> rx.Component:
    return rx.box(
        rx.cond(
            AuthState.is_logged_in,
            rx.grid(
                rx.vstack(
                    rx.link(
                        rx.text("← Voltar para o carrinho", color="#FFB800"),
                        href="/carrinho",
                        width="fit-content",
                    ),
                    rx.heading("Checkout", size="7", color="#F4F4F4"),
                    rx.text(
                        "Finalize seu pedido com segurança.",
                        color="#B5B5B5",
                        size="3",
                    ),
                    rx.vstack(
                        rx.text(
                            "Dados da conta",
                            size="3",
                            weight="bold",
                            color="#F4F4F4",
                        ),
                        checkout_field(
                            "Nome",
                            AuthState.nome,
                            "Seu nome",
                            is_disabled=True,
                        ),
                        checkout_field(
                            "E-mail",
                            AuthState.email,
                            "seu@email.com",
                            field_type="email",
                            is_disabled=True,
                        ),
                        checkout_field(
                            "CPF",
                            CheckoutState.cpf,
                            "000.000.000-00",
                            on_change=CheckoutState.atualizar_cpf,
                        ),
                        spacing="3",
                        width="100%",
                    ),
                    rx.vstack(
                        rx.text(
                            "Endereço de entrega",
                            size="3",
                            weight="bold",
                            color="#F4F4F4",
                        ),
                        container_enderecos_salvos(),
                        checkout_field(
                            "CEP",
                            CheckoutState.cep,
                            "00000-000",
                            on_change=CheckoutState.atualizar_cep,
                            on_blur=CheckoutState.buscar_cep(
                                CheckoutState.cep
                            ),
                        ),
                        rx.grid(
                            checkout_field(
                                "Rua",
                                CheckoutState.rua,
                                "Rua, Avenida...",
                                on_change=CheckoutState.atualizar_rua,
                            ),
                            checkout_field(
                                "Número",
                                CheckoutState.numero,
                                "123",
                                on_change=CheckoutState.atualizar_numero,
                            ),
                            columns=rx.breakpoints(initial="1", md="2"),
                            gap="3",
                            width="100%",
                        ),
                        checkout_field(
                            "Complemento",
                            CheckoutState.complemento,
                            "Apartamento, bloco, etc.",
                            on_change=CheckoutState.atualizar_complemento,
                        ),
                        rx.grid(
                            checkout_field(
                                "Bairro",
                                CheckoutState.bairro,
                                "Seu bairro",
                                on_change=CheckoutState.atualizar_bairro,
                            ),
                            checkout_field(
                                "Cidade",
                                CheckoutState.cidade,
                                "Sua cidade",
                                on_change=CheckoutState.atualizar_cidade,
                            ),
                            checkout_field(
                                "Estado",
                                CheckoutState.estado,
                                "SP",
                                on_change=CheckoutState.atualizar_estado,
                            ),
                            columns=rx.breakpoints(initial="1", md="3"),
                            gap="3",
                            width="100%",
                        ),
                        rx.button(
                            "Salvar este Endereço",
                            on_click=CheckoutState.salvar_endereco_bd,
                            variant="surface",
                            color_scheme="amber",
                            color="#FFB800",
                            border="1px solid #6B5012",
                            background_color="#1A1A1A",
                            _hover={"background_color": "#252015"},
                        ),
                        spacing="4",
                        width="100%",
                    ),
                    rx.vstack(
                        rx.text(
                            "Pagamento",
                            size="3",
                            weight="bold",
                            color="#F4F4F4",
                        ),
                        rx.radio_group.root(
                            rx.radio_group.item(
                                rx.text("PIX - 5% OFF", color="#F4F4F4"),
                                value="pix",
                            ),
                            rx.radio_group.item(
                                rx.text(
                                    "Cartão de Crédito",
                                    color="#F4F4F4",
                                ),
                                value="cartao",
                            ),
                            value=CheckoutState.metodo_pagamento,
                            on_change=CheckoutState.selecionar_metodo_pagamento,
                            color_scheme="amber",
                            width="100%",
                        ),
                        spacing="3",
                        width="100%",
                    ),
                    spacing="6",
                    width="100%",
                ),
                rx.vstack(
                    rx.box(
                        rx.vstack(
                            rx.text(
                                "Resumo do pedido",
                                size="5",
                                weight="bold",
                                color="#F4F4F4",
                            ),
                            rx.hstack(
                                rx.text("Subtotal", color="#B5B5B5"),
                                rx.text(
                                    ProductState.resumo_carrinho["subtotal"],
                                    color="#F4F4F4",
                                    weight="bold",
                                ),
                                justify="between",
                                width="100%",
                            ),
                            rx.hstack(
                                rx.text("Frete", color="#B5B5B5"),
                                rx.text(
                                    ProductState.resumo_carrinho["frete"],
                                    color="#F4F4F4",
                                    weight="bold",
                                ),
                                justify="between",
                                width="100%",
                            ),
                            rx.cond(
                                CheckoutState.metodo_pagamento == "pix",
                                rx.hstack(
                                    rx.text(
                                        "Desconto (5% PIX)",
                                        color="#10B981",
                                    ),
                                    rx.text(
                                        "- ",
                                        CheckoutState.valor_desconto_pix_formatado,
                                        color="#10B981",
                                        weight="bold",
                                    ),
                                    justify="between",
                                    width="100%",
                                ),
                                rx.fragment(),
                            ),
                            rx.hstack(
                                rx.text("Pagamento", color="#B5B5B5"),
                                rx.text(
                                    rx.cond(
                                        CheckoutState.metodo_pagamento == "pix",
                                        "PIX - 5% OFF",
                                        "Cartão de Crédito",
                                    ),
                                    color="#FFB800",
                                    weight="bold",
                                ),
                                justify="between",
                                width="100%",
                            ),
                            rx.box(
                                width="100%",
                                height="1px",
                                background_color="#2B2B2B",
                            ),
                            rx.hstack(
                                rx.text(
                                    "Total",
                                    size="4",
                                    weight="bold",
                                    color="#F4F4F4",
                                ),
                                rx.text(
                                    CheckoutState.valor_total_formatado,
                                    size="4",
                                    weight="bold",
                                    color="#FFB800",
                                ),
                                justify="between",
                                width="100%",
                            ),
                            spacing="4",
                            width="100%",
                        ),
                        width="100%",
                        background_color="#101010",
                        border="1px solid #2B2B2B",
                        border_radius="16px",
                        padding="1.5rem",
                    ),
                    rx.button(
                        rx.cond(
                            CheckoutState.processando_pedido,
                            "Processando...",
                            "Finalizar Pedido",
                        ),
                        on_click=CheckoutState.finalizar_pedido,
                        disabled=CheckoutState.processando_pedido,
                        width="100%",
                        height="54px",
                        background_color="#FFB800",
                        color="#101010",
                        font_weight="bold",
                        border_radius="10px",
                        _hover={"background_color": "#FFC83D"},
                    ),
                    width="100%",
                    spacing="5",
                    align="stretch",
                ),
                columns=rx.breakpoints(initial="1", lg="1.25fr 0.75fr"),
                gap="6",
                width="100%",
                max_width="1200px",
                margin_x="auto",
            ),
            rx.vstack(
                rx.box(
                    rx.vstack(
                        rx.heading(
                            "Acesso restrito",
                            size="6",
                            color="#F4F4F4",
                        ),
                        rx.text(
                            "Faça login para continuar até o checkout.",
                            color="#D0D0D0",
                            size="3",
                        ),
                        rx.button(
                            "Entrar",
                            on_click=AuthState.toggle_modal,
                            background_color="#FFB800",
                            color="#101010",
                            font_weight="bold",
                            width="100%",
                        ),
                        spacing="4",
                        align="center",
                        width="100%",
                    ),
                    width="100%",
                    max_width="520px",
                    background_color="#101010",
                    border="1px solid #2B2B2B",
                    border_radius="16px",
                    padding="2rem",
                    box_shadow="0 20px 40px rgba(0, 0, 0, 0.4)",
                ),
                align="center",
                justify="center",
                width="100%",
                min_height="60vh",
            ),
        ),
        auth_modal(),
        checkout_modal(),
        width="100%",
        min_height="100vh",
        background_color="#0A0A0A",
        padding=["1rem", "1.5rem", "2.5rem"],
        color="#F4F4F4",
    )


def cartao_endereco_conta(endereco: dict) -> rx.Component:
    return rx.hstack(
        rx.vstack(
            rx.text(
                endereco["rua"],
                ", ",
                endereco["numero"],
                size="3",
                weight="bold",
                color="#FFB800",
            ),
            rx.text(
                endereco["bairro"],
                " · ",
                endereco["cidade"],
                " - ",
                endereco["estado"],
                " · CEP ",
                endereco["cep"],
                size="2",
                color="#B5B5B5",
            ),
            align="start",
            spacing="1",
            min_width="0",
            width="100%",
        ),
        rx.button(
            rx.icon("trash-2"),
            on_click=AccountState.deletar_endereco(endereco["id"]),
            aria_label="Excluir endereço",
            variant="ghost",
            color="#F87171",
            _hover={"background_color": "#2A1717", "color": "#FCA5A5"},
            flex_shrink="0",
        ),
        align="center",
        justify="between",
        spacing="3",
        width="100%",
        padding="1rem",
        background_color="#1A1A1A",
        border="1px solid #333333",
        border_radius="12px",
    )


def aba_enderecos_conta() -> rx.Component:
    return rx.vstack(
        rx.text(
            "Endereços salvos",
            size="3",
            weight="bold",
            color="#F4F4F4",
        ),
        rx.cond(
            AccountState.carregando_enderecos,
            rx.center(
                rx.text(
                    "Carregando endereços...",
                    color="#B5B5B5",
                    size="2",
                ),
                width="100%",
                padding="2rem",
            ),
            rx.cond(
                AccountState.enderecos.length() == 0,
                rx.center(
                    rx.text(
                        "Nenhum endereço cadastrado",
                        color="#B5B5B5",
                        size="2",
                    ),
                    width="100%",
                    padding="2rem",
                    background_color="#1A1A1A",
                    border="1px solid #333333",
                    border_radius="12px",
                ),
                rx.vstack(
                    rx.foreach(
                        AccountState.enderecos,
                        cartao_endereco_conta,
                    ),
                    spacing="3",
                    width="100%",
                ),
            ),
        ),
        align="start",
        spacing="4",
        width="100%",
    )


def aba_seguranca_conta() -> rx.Component:
    return rx.vstack(
        rx.text(
            "Dados da conta",
            size="3",
            weight="bold",
            color="#F4F4F4",
        ),
        rx.card(
            rx.vstack(
                rx.text("Nome", size="1", color="#A6A6A6"),
                rx.text(AuthState.nome, size="2", color="#F4F4F4"),
                rx.text("E-mail", size="1", color="#A6A6A6"),
                rx.text(AuthState.email, size="2", color="#F4F4F4"),
                align="start",
                spacing="2",
                width="100%",
            ),
            width="100%",
            background_color="#1A1A1A",
            border="1px solid #333333",
            border_radius="12px",
        ),
        rx.text(
            "Segurança",
            size="3",
            weight="bold",
            color="#F4F4F4",
        ),
        rx.grid(
            rx.card(
                rx.vstack(
                    rx.heading("Alterar senha", size="3", color="#F4F4F4"),
                    checkout_field(
                        "Senha atual",
                        AccountState.senha_atual,
                        "Digite sua senha atual",
                        on_change=AccountState.set_senha_atual,
                        field_type="password",
                    ),
                    checkout_field(
                        "Nova senha",
                        AccountState.nova_senha,
                        "Mínimo de 6 caracteres",
                        on_change=AccountState.set_nova_senha,
                        field_type="password",
                    ),
                    checkout_field(
                        "Confirmar nova senha",
                        AccountState.confirmar_nova_senha,
                        "Digite novamente a nova senha",
                        on_change=AccountState.set_confirmar_nova_senha,
                        field_type="password",
                    ),
                    rx.button(
                        rx.cond(
                            AccountState.salvando_senha,
                            "Salvando...",
                            "Atualizar Senha",
                        ),
                        on_click=AccountState.alterar_senha,
                        disabled=AccountState.salvando_senha,
                        background_color="#FFB800",
                        color="#111111",
                        _hover={"background_color": "#FFC83D"},
                        width="100%",
                    ),
                    align="start",
                    spacing="3",
                ),
                width="100%",
                background_color="#1A1A1A",
                border="1px solid #333333",
                border_radius="12px",
            ),
            rx.card(
                rx.vstack(
                    rx.heading(
                        "Zona de Perigo",
                        size="3",
                        color="#FCA5A5",
                    ),
                    rx.text(
                        "A exclusão da sua conta é permanente e não pode ser "
                        "desfeita. Seus dados de acesso serão removidos.",
                        size="2",
                        color="#D0D0D0",
                    ),
                    rx.alert_dialog.root(
                        rx.alert_dialog.trigger(
                            rx.button(
                                "Excluir Minha Conta",
                                on_click=(
                                    AccountState.abrir_modal_excluir_conta
                                ),
                                disabled=AccountState.excluindo_conta,
                                background_color="#B91C1C",
                                color="#FFFFFF",
                                _hover={"background_color": "#991B1B"},
                            ),
                        ),
                        rx.alert_dialog.content(
                            rx.alert_dialog.title(
                                "Excluir minha conta?",
                                color="#F4F4F4",
                            ),
                            rx.alert_dialog.description(
                                "Esta ação é permanente e não pode ser "
                                "desfeita. Deseja realmente excluir sua "
                                "conta?",
                                color="#D0D0D0",
                            ),
                            rx.hstack(
                                rx.alert_dialog.cancel(
                                    rx.button(
                                        "Cancelar",
                                        on_click=(
                                            AccountState
                                            .fechar_modal_excluir_conta
                                        ),
                                        disabled=AccountState.excluindo_conta,
                                        variant="soft",
                                        color_scheme="gray",
                                    ),
                                ),
                                rx.button(
                                    rx.cond(
                                        AccountState.excluindo_conta,
                                        "Excluindo...",
                                        "Confirmar exclusão",
                                    ),
                                    on_click=AccountState.excluir_conta,
                                    disabled=AccountState.excluindo_conta,
                                    background_color="#B91C1C",
                                    color="#FFFFFF",
                                    _hover={"background_color": "#991B1B"},
                                ),
                                justify="end",
                                spacing="3",
                                width="100%",
                                margin_top="1rem",
                            ),
                            background_color="#1A1A1A",
                            border="1px solid #7F1D1D",
                            border_radius="12px",
                        ),
                        open=AccountState.modal_excluir_conta_aberto,
                        on_open_change=(
                            AccountState.set_modal_excluir_conta_aberto
                        ),
                    ),
                    align="start",
                    spacing="3",
                ),
                width="100%",
                background_color="#1A1A1A",
                border="1px solid #7F1D1D",
                border_radius="12px",
            ),
            columns=rx.breakpoints(initial="1", md="2"),
            spacing="4",
            width="100%",
        ),
        align="start",
        spacing="4",
        width="100%",
    )


def aba_pedidos_conta() -> rx.Component:
    return rx.cond(
        AccountState.carregando_pedidos,
        rx.center(
            rx.spinner(color="#FFB800"),
            width="100%",
            min_height="260px",
        ),
        rx.cond(
            AccountState.erro_carregamento_pedidos,
            rx.center(
                rx.vstack(
                    rx.icon("circle-alert", size=36, color="#FFB800"),
                    rx.heading(
                        "Não foi possível carregar seus pedidos.",
                        size="4",
                        color="#F4F4F4",
                        text_align="center",
                    ),
                    rx.text(
                        "Tente novamente mais tarde.",
                        size="2",
                        color="#B5B5B5",
                    ),
                    align="center",
                    spacing="3",
                ),
                width="100%",
                min_height="260px",
                padding="2rem",
                background_color="#1A1A1A",
                border="1px solid #333333",
                border_radius="12px",
            ),
            rx.cond(
                AccountState.pedidos.length() > 0,
                rx.vstack(
                    rx.foreach(
                        AccountState.pedidos,
                        lambda pedido: rx.vstack(
                            rx.hstack(
                                rx.heading(
                                    "#",
                                    pedido["id_exibicao"],
                                    size="4",
                                    color="#F4F4F4",
                                ),
                                rx.badge(
                                    pedido["status_exibicao"],
                                    background_color="#FFB800",
                                    color="#111111",
                                ),
                                justify="between",
                                align="center",
                                width="100%",
                                flex_wrap="wrap",
                            ),
                            rx.text(
                                pedido["data_exibicao"],
                                size="2",
                                color="#A6A6A6",
                            ),
                            rx.hstack(
                                rx.text("Pagamento:", size="2", color="#D0D0D0"),
                                rx.text(
                                    pedido["forma_pagamento_exibicao"],
                                    size="2",
                                    color="#D0D0D0",
                                ),
                                spacing="2",
                            ),
                            rx.hstack(
                                rx.text("Entrega:", size="2", color="#D0D0D0"),
                                rx.text(
                                    pedido["endereco_resumo_exibicao"],
                                    size="2",
                                    color="#D0D0D0",
                                ),
                                spacing="2",
                            ),
                            rx.vstack(
                                rx.text(
                                    "Itens",
                                    size="2",
                                    weight="bold",
                                    color="#F4F4F4",
                                ),
                                rx.text(
                                    pedido["itens_resumo"],
                                    size="2",
                                    color="#D0D0D0",
                                ),
                                align="start",
                                spacing="2",
                                width="100%",
                            ),
                            rx.hstack(
                                rx.text(
                                    "Total",
                                    size="2",
                                    weight="bold",
                                    color="#F4F4F4",
                                ),
                                rx.text(
                                    pedido["total_formatado"],
                                    size="3",
                                    weight="bold",
                                    color="#FFB800",
                                ),
                                justify="between",
                                width="100%",
                                padding_top="2",
                                border_top="1px solid #333333",
                            ),
                            rx.cond(
                                pedido["pode_pagar"],
                                rx.link(
                                    rx.button(
                                        "Pagar fatura",
                                        background_color="#FFB800",
                                        color="#111111",
                                        font_weight="bold",
                                        _hover={"background_color": "#FFC83D"},
                                    ),
                                    href=pedido["invoice_url"],
                                    target="_blank",
                                    rel="noopener noreferrer",
                                ),
                                rx.fragment(),
                            ),
                            align="start",
                            spacing="3",
                            width="100%",
                            padding="5",
                            background_color="#1A1A1A",
                            border="1px solid #333333",
                            border_radius="12px",
                        ),
                    ),
                    width="100%",
                    spacing="4",
                ),
                rx.center(
                    rx.vstack(
                        rx.icon("package-open", size=36, color="#FFB800"),
                        rx.heading(
                            "Meus Pedidos",
                            size="4",
                            color="#F4F4F4",
                        ),
                        rx.text(
                            "Você ainda não realizou nenhum pedido.",
                            size="2",
                            color="#B5B5B5",
                            text_align="center",
                        ),
                        rx.link(
                            rx.button(
                                "Voltar para a página inicial",
                                background_color="#FFB800",
                                color="#111111",
                                _hover={"background_color": "#FFC83D"},
                            ),
                            href="/",
                        ),
                        align="center",
                        spacing="4",
                    ),
                    width="100%",
                    min_height="260px",
                    padding="2rem",
                    background_color="#1A1A1A",
                    border="1px solid #333333",
                    border_radius="12px",
                ),
            ),
        ),
    )


def pagina_conta() -> rx.Component:
    return rx.box(
        rx.cond(
            AuthState.is_logged_in,
            rx.vstack(
                rx.hstack(
                    rx.link(
                        "← Página inicial",
                        href="/",
                        color="#FFB800",
                        _hover={"color": "#FFC83D"},
                    ),
                    acao_conta(),
                    justify="between",
                    align="center",
                    width="100%",
                ),
                rx.vstack(
                    rx.heading(
                        "Minha Conta",
                        size="7",
                        weight="bold",
                        color="#F4F4F4",
                    ),
                    rx.text(
                        "Gerencie seus dados e endereços salvos.",
                        size="3",
                        color="#A6A6A6",
                    ),
                    align="start",
                    spacing="2",
                    width="100%",
                ),
                rx.tabs.root(
                    rx.tabs.list(
                        rx.tabs.trigger("Meus Endereços", value="enderecos"),
                        rx.tabs.trigger("Dados e Segurança", value="seguranca"),
                        rx.tabs.trigger("Meus Pedidos", value="pedidos"),
                        background_color="#111111",
                        color="#D0D0D0",
                    ),
                    rx.tabs.content(
                        aba_enderecos_conta(),
                        value="enderecos",
                        padding_top="1.5rem",
                    ),
                    rx.tabs.content(
                        aba_seguranca_conta(),
                        value="seguranca",
                        padding_top="1.5rem",
                    ),
                    rx.tabs.content(
                        aba_pedidos_conta(),
                        value="pedidos",
                        padding_top="1.5rem",
                    ),
                    default_value="enderecos",
                    width="100%",
                ),
                align="start",
                spacing="6",
                width="100%",
                max_width="960px",
                margin_x="auto",
                padding_y="2rem",
                padding_x=["1rem", "1.5rem", "2rem"],
            ),
            rx.fragment(),
        ),
        auth_modal(),
        width="100%",
        min_height="100vh",
        background_color="#0A0A0A",
        color="#F4F4F4",
    )


def admin_metrica(titulo: str, valor: rx.Var, icone: str) -> rx.Component:
    return rx.card(
        rx.hstack(
            rx.vstack(
                rx.text(titulo, size="2", color="#A6A6A6"),
                rx.heading(valor, size="6", color="#F4F4F4"),
                align="start",
                spacing="2",
            ),
            rx.icon(icone, color="#FFB800", size=22),
            align="center",
            justify="between",
            width="100%",
        ),
        width="100%",
        background_color="#1A1A1A",
        border="1px solid #333333",
        border_radius="12px",
        padding="1rem",
    )


def linha_lista_produto_admin(
    campo: str, item: rx.Var, indice: rx.Var
) -> rx.Component:
    return rx.hstack(
        rx.input(
            value=item,
            on_change=lambda valor: AdminState.atualizar_item_lista_produto_admin(
                campo, indice, valor
            ),
            placeholder="Informe um valor",
            background_color="#111111",
            color="#F4F4F4",
            border="1px solid #383838",
            width="100%",
        ),
        rx.button(
            rx.icon("x", size=16),
            on_click=AdminState.remover_item_lista_produto_admin(campo, indice),
            aria_label="Remover item",
            variant="ghost",
            color="#FCA5A5",
        ),
        width="100%",
        spacing="2",
    )


def botao_neutro_admin(texto: str, on_click) -> rx.Component:
    return rx.button(
        texto,
        on_click=on_click,
        background_color="#262626",
        border="1px solid #3f3f46",
        color="white",
        _hover={"background_color": "#333333"},
    )


def botao_excluir_admin(texto: str, on_click, **props) -> rx.Component:
    return rx.button(
        texto,
        on_click=on_click,
        background_color="rgba(239, 68, 68, 0.12)",
        border="1px solid rgba(239, 68, 68, 0.35)",
        color="#f87171",
        _hover={"background_color": "rgba(239, 68, 68, 0.22)"},
        **props,
    )


def linha_variacao_admin(item: rx.Var, indice: rx.Var) -> rx.Component:
    return rx.vstack(
        rx.grid(
            rx.input(
                value=item["sabor"],
                on_change=lambda valor: AdminState.atualizar_variacao_produto_admin(
                    indice, "sabor", valor
                ),
                placeholder="Sabor",
                background_color="#111111",
                color="#F4F4F4",
                border="1px solid #383838",
                width="100%",
            ),
            rx.input(
                value=item["tamanho"],
                on_change=lambda valor: AdminState.atualizar_variacao_produto_admin(
                    indice, "tamanho", valor
                ),
                placeholder="Tamanho",
                background_color="#111111",
                color="#F4F4F4",
                border="1px solid #383838",
                width="100%",
            ),
            rx.input(
                value=item["preco"],
                on_change=lambda valor: AdminState.atualizar_variacao_produto_admin(
                    indice, "preco", valor
                ),
                placeholder="Preço",
                type="number",
                background_color="#111111",
                color="#F4F4F4",
                border="1px solid #383838",
                width="100%",
            ),
            rx.input(
                value=item["estoque"],
                on_change=lambda valor: AdminState.atualizar_variacao_produto_admin(
                    indice, "estoque", valor
                ),
                placeholder="Estoque",
                type="number",
                background_color="#111111",
                color="#F4F4F4",
                border="1px solid #383838",
                width="100%",
            ),
            columns=rx.breakpoints(initial="1", sm="2"),
            gap="2",
            width="100%",
        ),
        rx.button(
            "Remover variação",
            on_click=AdminState.remover_item_lista_produto_admin(
                "variacoes", indice
            ),
            variant="ghost",
            color="#FCA5A5",
            size="1",
        ),
        align="start",
        spacing="3",
        width="100%",
        padding="3",
        background_color="#141414",
        border="1px solid #333333",
        border_radius="8px",
    )


def formulario_produto_admin() -> rx.Component:
    return rx.dialog.root(
        rx.dialog.content(
            rx.vstack(
                rx.hstack(
                    rx.heading(
                        rx.cond(
                            AdminState.produto_id_edicao != "",
                            "Editar produto",
                            "Novo produto",
                        ),
                        size="5",
                        color="#F4F4F4",
                    ),
                    rx.spacer(),
                    rx.button(
                        rx.icon("x"),
                        on_click=AdminState.fechar_modal_produto_admin,
                        variant="ghost",
                        color="#D0D0D0",
                        aria_label="Fechar formulário de produto",
                    ),
                    width="100%",
                    align="center",
                ),
                rx.grid(
                    rx.input(
                        value=AdminState.produto_nome,
                        on_change=lambda value: AdminState.atualizar_campo_produto_admin(
                            "nome", value
                        ),
                        placeholder="Nome do produto",
                        background_color="#111111",
                        color="#F4F4F4",
                        border="1px solid #383838",
                    ),
                    rx.input(
                        value=AdminState.produto_marca,
                        on_change=lambda value: AdminState.atualizar_campo_produto_admin(
                            "marca", value
                        ),
                        placeholder="Marca",
                        background_color="#111111",
                        color="#F4F4F4",
                        border="1px solid #383838",
                    ),
                    rx.select.root(
                        rx.select.trigger(
                            placeholder="Categoria",
                            background_color="#111111",
                            color="#F4F4F4",
                            width="100%",
                        ),
                        rx.select.content(
                            rx.foreach(
                                AdminState.categorias_admin,
                                lambda category: rx.select.item(
                                    category["nome"],
                                    value=category["id"].to_string(),
                                ),
                            ),
                            background_color="#1A1A1A",
                            position="popper",
                            z_index="9999",
                        ),
                        value=AdminState.produto_categoria_id,
                        on_change=lambda value: AdminState.atualizar_campo_produto_admin(
                            "categoria_id", value
                        ),
                        width="100%",
                    ),
                    rx.input(
                        value=AdminState.produto_preco_base,
                        on_change=lambda value: AdminState.atualizar_campo_produto_admin(
                            "preco_base", value
                        ),
                        placeholder="Preço base",
                        type="text",
                        input_mode="decimal",
                        background_color="#111111",
                        color="#F4F4F4",
                        border="1px solid #383838",
                    ),
                    rx.input(
                        value=AdminState.produto_estoque,
                        on_change=lambda value: AdminState.atualizar_campo_produto_admin(
                            "estoque", value
                        ),
                        placeholder="Estoque",
                        type="number",
                        min="0",
                        background_color="#111111",
                        color="#F4F4F4",
                        border="1px solid #383838",
                    ),
                    rx.input(
                        value=AdminState.produto_imagem_url,
                        on_change=lambda value: AdminState.atualizar_campo_produto_admin(
                            "imagem_url", value
                        ),
                        placeholder="URL da imagem principal",
                        background_color="#111111",
                        color="#F4F4F4",
                        border="1px solid #383838",
                    ),
                    columns=rx.breakpoints(initial="1", md="2"),
                    gap="14px",
                    width="100%",
                ),
                rx.text_area(
                    value=AdminState.produto_descricao,
                    on_change=lambda value: AdminState.atualizar_campo_produto_admin(
                        "descricao", value
                    ),
                    placeholder="Descrição",
                    width="100%",
                    background_color="#111111",
                    color="#F4F4F4",
                    border="1px solid #383838",
                ),
                rx.checkbox(
                    text="Produto em destaque",
                    checked=AdminState.produto_destaque,
                    on_change=AdminState.alternar_destaque_formulario_admin,
                    color="#F4F4F4",
                    accent_color="#FFB800",
                ),
                rx.vstack(
                    rx.hstack(
                        rx.text("Objetivos", color="#F4F4F4", weight="bold"),
                        botao_neutro_admin(
                            "Adicionar",
                            AdminState.adicionar_campo_lista_produto_admin(
                                "objetivos"
                            ),
                        ),
                        justify="between",
                        width="100%",
                    ),
                    rx.foreach(
                        AdminState.produto_objetivo_tags,
                        lambda item, index: linha_lista_produto_admin(
                            "objetivos", item, index
                        ),
                    ),
                    width="100%",
                    align="start",
                    spacing="3",
                ),
                rx.vstack(
                    rx.hstack(
                        rx.text("Variações", color="#F4F4F4", weight="bold"),
                        botao_neutro_admin(
                            "Adicionar variação",
                            AdminState.adicionar_campo_lista_produto_admin(
                                "variacoes"
                            ),
                        ),
                        justify="between",
                        width="100%",
                    ),
                    rx.foreach(AdminState.produto_variacoes, linha_variacao_admin),
                    width="100%",
                    align="start",
                    spacing="3",
                ),
                rx.vstack(
                    rx.hstack(
                        rx.text("Alertas de restrição", color="#F4F4F4", weight="bold"),
                        botao_neutro_admin(
                            "Adicionar alerta",
                            AdminState.adicionar_campo_lista_produto_admin(
                                "alertas"
                            ),
                        ),
                        justify="between",
                        width="100%",
                    ),
                    rx.foreach(
                        AdminState.produto_alertas,
                        lambda item, index: linha_lista_produto_admin(
                            "alertas", item, index
                        ),
                    ),
                    width="100%",
                    align="start",
                    spacing="3",
                ),
                rx.vstack(
                    rx.hstack(
                        rx.text("Imagens extras", color="#F4F4F4", weight="bold"),
                        botao_neutro_admin(
                            "Adicionar imagem",
                            AdminState.adicionar_campo_lista_produto_admin(
                                "imagens"
                            ),
                        ),
                        justify="between",
                        width="100%",
                    ),
                    rx.foreach(
                        AdminState.produto_imagens_extras,
                        lambda item, index: linha_lista_produto_admin(
                            "imagens", item, index
                        ),
                    ),
                    width="100%",
                    align="start",
                    spacing="3",
                ),
                rx.cond(
                    AdminState.erro_admin != "",
                    rx.text(AdminState.erro_admin, color="#FCA5A5", size="2"),
                    rx.fragment(),
                ),
                rx.hstack(
                    botao_neutro_admin(
                        "Cancelar",
                        AdminState.fechar_modal_produto_admin,
                    ),
                    rx.button(
                        rx.cond(AdminState.salvando_admin, "Salvando...", "Salvar produto"),
                        on_click=AdminState.salvar_produto_admin,
                        disabled=AdminState.salvando_admin,
                        background_color="#F59E0B",
                        color="#111111",
                        font_weight="bold",
                    ),
                    justify="end",
                    width="100%",
                ),
                align="start",
                spacing="4",
                width="100%",
                max_height="80vh",
                overflow_y="auto",
                overflow_x="hidden",
            ),
            background_color="#1A1A1A",
            border="1px solid #383838",
            width="min(900px, calc(100vw - 2rem))",
            padding="24px",
        ),
        open=AdminState.modal_produto_aberto,
        on_open_change=AdminState.atualizar_modal_produto_admin,
    )


def formulario_categoria_admin() -> rx.Component:
    return rx.dialog.root(
        rx.dialog.content(
            rx.vstack(
                rx.heading(
                    rx.cond(
                        AdminState.categoria_id_edicao != "",
                        "Editar categoria",
                        "Nova categoria",
                    ),
                    color="#F4F4F4",
                ),
                rx.input(
                    value=AdminState.categoria_nome,
                    on_change=lambda value: AdminState.atualizar_campo_categoria_admin(
                        "nome", value
                    ),
                    placeholder="Nome",
                    background_color="#111111",
                    color="#F4F4F4",
                ),
                rx.text_area(
                    value=AdminState.categoria_descricao,
                    on_change=lambda value: AdminState.atualizar_campo_categoria_admin(
                        "descricao", value
                    ),
                    placeholder="Descrição",
                    background_color="#111111",
                    color="#F4F4F4",
                ),
                rx.button(
                    "Salvar categoria",
                    on_click=AdminState.salvar_categoria_admin,
                    background_color="#FFB800",
                    color="#111111",
                    width="100%",
                ),
                align="start",
                spacing="3",
                width="100%",
            ),
            background_color="#1A1A1A",
        ),
        open=AdminState.modal_categoria_aberto,
        on_open_change=AdminState.atualizar_modal_categoria_admin,
    )


def card_produto_admin(product: rx.Var) -> rx.Component:
    return rx.card(
        rx.vstack(
            rx.hstack(
                rx.box(
                    rx.cond(
                        product["imagem_url"] != "",
                        rx.image(
                            src=product["imagem_url"],
                            alt=product["Nome"],
                            width="100%",
                            height="100%",
                            object_fit="contain",
                        ),
                        rx.center(
                            rx.icon("image", size=22, color="#737373"),
                            rx.text("Sem imagem", size="1", color="#737373"),
                            direction="column",
                            spacing="1",
                            width="100%",
                            height="100%",
                        ),
                    ),
                    width="76px",
                    height="76px",
                    min_width="76px",
                    background_color="white",
                    padding="4px",
                    border_radius="10px",
                    overflow="hidden",
                    display="flex",
                    align_items="center",
                    justify_content="center",
                ),
                rx.vstack(
                    rx.text(product["Nome"], weight="bold", color="#F4F4F4"),
                    rx.text(
                        product["marca"],
                        " • ",
                        product["categoria_nome"],
                        size="2",
                        color="#A6A6A6",
                    ),
                    rx.text(
                        "Estoque: ",
                        product["estoque"],
                        size="2",
                        color="#D0D0D0",
                    ),
                    align="start",
                    spacing="1",
                    flex="1",
                    min_width="0",
                ),
                rx.checkbox(
                    text="Destaque",
                    checked=product["destaque"],
                    on_change=lambda _: AdminState.alternar_destaque_produto_admin(
                        product["id"].to_string()
                    ),
                    color="#F4F4F4",
                    accent_color="#FFB800",
                ),
                align="center",
                width="100%",
                spacing="3",
            ),
            rx.hstack(
                botao_neutro_admin(
                    "Editar",
                    AdminState.editar_produto_admin(
                        product["id"].to_string()
                    ),
                ),
                botao_excluir_admin(
                    "Excluir",
                    AdminState.solicitar_exclusao_admin(
                        "produto", product["id"].to_string()
                    ),
                ),
                spacing="3",
                width="100%",
            ),
            spacing="4",
            width="100%",
        ),
        width="100%",
        background_color="#1A1A1A",
        border="1px solid #333333",
        padding="18px",
    )


def card_categoria_admin(category: rx.Var) -> rx.Component:
    return rx.card(
        rx.hstack(
            rx.vstack(
                rx.text(category["nome"], weight="bold", color="#F4F4F4"),
                rx.text(category["descricao"], size="2", color="#A6A6A6"),
                align="start",
                min_width="0",
                flex="1",
            ),
            botao_neutro_admin(
                "Editar",
                AdminState.editar_categoria_admin(
                    category["id"].to_string()
                ),
            ),
            botao_excluir_admin(
                rx.icon("trash-2"),
                AdminState.solicitar_exclusao_admin(
                    "categoria", category["id"].to_string()
                ),
                aria_label="Excluir categoria",
            ),
            align="center",
            width="100%",
            spacing="3",
        ),
        width="100%",
        background_color="#1A1A1A",
        border="1px solid #333333",
        padding="18px",
    )


def card_pedido_admin(order: rx.Var) -> rx.Component:
    return rx.card(
        rx.vstack(
            rx.hstack(
                rx.vstack(
                    rx.text(
                        "Pedido #",
                        order["id"],
                        weight="bold",
                        color="#F4F4F4",
                    ),
                    rx.text(order["user_nome"], size="2", color="#D0D0D0"),
                    rx.text(order["user_email"], size="2", color="#A6A6A6"),
                    align="start",
                    spacing="1",
                    min_width="0",
                ),
                rx.spacer(),
                rx.vstack(
                    rx.text("R$ ", order["total"], color="#FFB800"),
                    rx.text(order["forma_pagamento"], size="2", color="#D0D0D0"),
                    align="end",
                ),
                justify="between",
                align="center",
                width="100%",
            ),
            rx.text("Endereço: ", order["endereco_resumo"], color="#A6A6A6"),
            rx.text("Itens: ", order["itens_admin_resumo"], color="#D0D0D0"),
            rx.select.root(
                rx.select.trigger(
                    placeholder="Status do pedido",
                    background_color="#111111",
                    color="#F4F4F4",
                    width="100%",
                ),
                rx.select.content(
                    *[
                        rx.select.item(status, value=status)
                        for status in (
                            "Aguardando Pagamento",
                            "Pago",
                            "Em Separação",
                            "Enviado",
                            "Entregue",
                            "Cancelado",
                        )
                    ],
                    background_color="#1A1A1A",
                ),
                value=order["status"],
                on_change=lambda status: AdminState.atualizar_status_pedido_admin(
                    order["id"].to_string(), status
                ),
                width="100%",
            ),
            align="start",
            spacing="3",
            width="100%",
        ),
        width="100%",
        background_color="#1A1A1A",
        border="1px solid #333333",
        padding="18px",
    )


def painel_admin_conteudo() -> rx.Component:
    return rx.vstack(
        rx.hstack(
            rx.vstack(
                rx.heading("Painel Administrativo", size="7", color="#F4F4F4"),
                rx.text("Gestão do catálogo e dos pedidos.", color="#A6A6A6"),
                align="start",
                spacing="1",
            ),
            rx.spacer(),
            rx.link("Voltar à loja", href="/", color="#FFB800"),
            justify="between",
            align="center",
            width="100%",
            flex_wrap="wrap",
        ),
        rx.grid(
            admin_metrica(
                "Total de Produtos",
                AdminState.total_produtos_admin.to_string(),
                "package",
            ),
            admin_metrica(
                "Estoque Baixo/Zerado",
                AdminState.estoque_baixo_admin.to_string(),
                "triangle-alert",
            ),
            admin_metrica(
                "Total de Pedidos",
                AdminState.total_pedidos_admin.to_string(),
                "shopping-bag",
            ),
            admin_metrica(
                "Faturamento Total",
                AdminState.faturamento_total_formatado,
                "banknote",
            ),
            columns=rx.breakpoints(initial="1", sm="2", xl="4"),
            spacing="4",
            width="100%",
        ),
        rx.cond(
            AdminState.erro_admin != "",
            rx.callout(
                AdminState.erro_admin,
                icon="triangle-alert",
                color_scheme="red",
                width="100%",
            ),
            rx.fragment(),
        ),
        rx.tabs.root(
            rx.tabs.list(
                rx.tabs.trigger("Produtos", value="produtos"),
                rx.tabs.trigger("Categorias", value="categorias"),
                rx.tabs.trigger("Pedidos", value="pedidos"),
                background_color="#151515",
            ),
            rx.tabs.content(
                rx.vstack(
                    rx.input(
                        value=AdminState.busca_admin,
                        on_change=AdminState.atualizar_busca_admin,
                        placeholder="Buscar produtos...",
                        background_color="#111111",
                        color="#F4F4F4",
                        width="100%",
                    ),
                    rx.hstack(
                        rx.select.root(
                            rx.select.trigger(
                                placeholder="Todas as categorias",
                                background_color="#111111",
                                color="#F4F4F4",
                            ),
                            rx.select.content(
                                rx.select.item(
                                    "Todas as categorias", value="todas"
                                ),
                                rx.foreach(
                                    AdminState.categorias_admin,
                                    lambda category: rx.select.item(
                                        category["nome"],
                                        value=category["id"].to_string(),
                                    ),
                                ),
                                background_color="#1A1A1A",
                            ),
                            value=rx.cond(
                                AdminState.filtro_categoria_admin != "",
                                AdminState.filtro_categoria_admin,
                                "todas",
                            ),
                            on_change=AdminState.atualizar_filtro_categoria_admin,
                            width="100%",
                        ),
                        rx.button(
                            "Novo produto",
                            on_click=AdminState.novo_produto_admin,
                            background_color="#FFB800",
                            color="#111111",
                            font_weight="bold",
                            flex_shrink="0",
                        ),
                        width="100%",
                        flex_wrap="wrap",
                        spacing="3",
                    ),
                    rx.cond(
                        AdminState.carregando_admin,
                        rx.center(rx.spinner(color="#FFB800"), width="100%"),
                        rx.cond(
                            AdminState.produtos_filtrados_admin.length() == 0,
                            rx.center(
                                rx.text("Nenhum produto encontrado.", color="#A6A6A6"),
                                width="100%",
                                padding="2rem",
                            ),
                            rx.grid(
                                rx.foreach(
                                    AdminState.produtos_filtrados_admin,
                                    card_produto_admin,
                                ),
                                columns=rx.breakpoints(initial="1", md="2"),
                                gap="16px",
                                width="100%",
                            ),
                        ),
                    ),
                    align="start",
                    spacing="4",
                    width="100%",
                    padding_top="16px",
                ),
                value="produtos",
                width="100%",
                padding_top="16px",
            ),
            rx.tabs.content(
                rx.vstack(
                    rx.button(
                        "Nova categoria",
                        on_click=AdminState.nova_categoria_admin,
                        background_color="#FFB800",
                        color="#111111",
                    ),
                    rx.cond(
                        AdminState.categorias_admin.length() == 0,
                        rx.center(
                            rx.text("Nenhuma categoria cadastrada.", color="#A6A6A6"),
                            width="100%",
                            padding="2rem",
                        ),
                        rx.grid(
                            rx.foreach(
                                AdminState.categorias_admin,
                                card_categoria_admin,
                            ),
                            columns=rx.breakpoints(initial="1", md="2"),
                            gap="16px",
                            width="100%",
                        ),
                    ),
                    align="start",
                    spacing="4",
                    width="100%",
                    padding_top="16px",
                ),
                value="categorias",
                width="100%",
                padding_top="16px",
            ),
            rx.tabs.content(
                rx.vstack(
                    rx.select.root(
                        rx.select.trigger(
                            placeholder="Todos os status",
                            background_color="#111111",
                            color="#F4F4F4",
                        ),
                        rx.select.content(
                            rx.select.item("Todos os status", value="todos"),
                            *[
                                rx.select.item(status, value=status)
                                for status in (
                                    "Aguardando Pagamento",
                                    "Pago",
                                    "Em Separação",
                                    "Enviado",
                                    "Entregue",
                                    "Cancelado",
                                )
                            ],
                            background_color="#1A1A1A",
                        ),
                        value=rx.cond(
                            AdminState.filtro_status_pedido != "",
                            AdminState.filtro_status_pedido,
                            "todos",
                        ),
                        on_change=AdminState.atualizar_filtro_status_pedido,
                        width="100%",
                        max_width="320px",
                    ),
                    rx.cond(
                        AdminState.pedidos_filtrados_admin.length() == 0,
                        rx.center(
                            rx.text("Nenhum pedido encontrado.", color="#A6A6A6"),
                            width="100%",
                            padding="2rem",
                        ),
                        rx.vstack(
                            rx.foreach(
                                AdminState.pedidos_filtrados_admin,
                                card_pedido_admin,
                            ),
                            width="100%",
                            spacing="4",
                        ),
                    ),
                    align="start",
                    spacing="4",
                    width="100%",
                    padding_top="16px",
                ),
                value="pedidos",
                width="100%",
                padding_top="16px",
            ),
            default_value="produtos",
            width="100%",
        ),
        formulario_produto_admin(),
        formulario_categoria_admin(),
        rx.alert_dialog.root(
            rx.alert_dialog.content(
                rx.alert_dialog.title("Confirmar exclusão?", color="#F4F4F4"),
                rx.alert_dialog.description(
                    "Esta ação não pode ser desfeita.",
                    color="#D0D0D0",
                ),
                rx.hstack(
                    rx.alert_dialog.cancel(
                        rx.button(
                            "Cancelar",
                            on_click=AdminState.cancelar_exclusao_admin,
                            variant="soft",
                            color="#D0D0D0",
                        ),
                    ),
                    rx.button(
                        "Excluir",
                        on_click=AdminState.confirmar_exclusao_admin,
                        background_color="#B91C1C",
                        color="#FFFFFF",
                    ),
                    justify="end",
                    width="100%",
                    padding_top="3",
                ),
                background_color="#1A1A1A",
            ),
            open=AdminState.confirmacao_exclusao_aberta,
            on_open_change=AdminState.atualizar_confirmacao_exclusao_admin,
        ),
        align="start",
        spacing="6",
        width="100%",
    )


def pagina_admin() -> rx.Component:
    return rx.box(
        rx.cond(
            AdminState.is_admin,
            rx.box(
                cabecalho_loja(),
                rx.box(
                    painel_admin_conteudo(),
                    width="100%",
                    max_width="1600px",
                    margin_x="auto",
                    padding_y="2rem",
                    padding_x=["1rem", "1.5rem", "2rem"],
                ),
            ),
            rx.center(
                rx.text("Redirecionando...", color="#A6A6A6"),
                min_height="100vh",
                width="100%",
            ),
        ),
        min_height="100vh",
        width="100%",
        background_color="#0A0A0A",
        color="#F4F4F4",
    )


app = rx.App(stylesheets=["/storefront.css"])
app.add_page(index, title="Suplementa+ | E-commerce")
app.add_page(
    pagina_catalogo,
    route="/produtos",
    title="Suplementa+ | Catálogo",
)
app.add_page(
    pagina_detalhe_produto,
    route="/produto/[id]",
    title="Suplementa+ | Detalhes do produto",
    on_load=[
        ProductDetailState.carregar_catalogo_detalhe_se_necessario,
        ProductDetailState.carregar_produto,
    ],
)
app.add_page(
    pagina_carrinho,
    route="/carrinho",
    title="Suplementa+ | Carrinho",
)
app.add_page(
    checkout_page,
    route="/checkout",
    title="Suplementa+ | Checkout",
    on_load=[AuthState.check_session, CheckoutState.carregar_enderecos],
)
app.add_page(
    pagina_conta,
    route="/conta",
    title="Suplementa+ | Minha Conta",
    on_load=[
        AuthState.check_session,
        AccountState.carregar_enderecos,
        AccountState.carregar_pedidos,
    ],
)
app.add_page(
    pagina_admin,
    route="/admin",
    title="Suplementa+ | Painel Admin",
    on_load=[AdminState.inicializar_painel_admin],
)
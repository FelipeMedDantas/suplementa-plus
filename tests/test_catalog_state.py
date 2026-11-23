import copy
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import requests

from projeto_suplementos.projeto_suplementos import (
    acao_conta,
    app,
    cabecalho_loja,
    index,
    pagina_catalogo,
    pagina_carrinho,
    rodape_loja,
)
from state import (
    ProductState,
    _catalog_product_views,
    _catalog_price_slider_range,
    _filter_catalog_products,
)


PRODUCTS = [
    {
        "id": 1,
        "nome": "Whey Baunilha",
        "descricao": "Proteína concentrada",
        "marca": "Marca A",
        "preco_base": "100.00",
        "categoria_id": 1,
        "imagem": "whey.png",
    },
    {
        "id": 2,
        "nome": "Creatina",
        "descricao": "Força e potência",
        "marca": "Marca B",
        "preco_base": "75.50",
        "categoria_id": 2,
        "imagem": "creatina.png",
    },
    {
        "id": 3,
        "Nome": "Whey Chocolate",
        "descricao": "Proteína sabor cacau",
        "preco_base": "150.00",
        "categoria_id": 1,
    },
    {
        "id": 4,
        "nome": "Produto sem preço",
        "preco_base": "inválido",
        "categoria_id": 2,
    },
]

CATEGORIES = [
    {"id": 1, "nome": "Proteínas"},
    {"id": 2, "nome": "Creatina"},
]


class MockResponse:
    def __init__(self, payload, status_code=200):
        self.payload = payload
        self.status_code = status_code

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError("Xano indisponível")

    def json(self):
        return self.payload


class CatalogStateTests(unittest.TestCase):
    def test_cart_page_shows_cart_content_without_category_shelves(self):
        cart = repr(pagina_carrinho())

        self.assertIn("Meu Carrinho", cart)
        self.assertIn("Itens da compra", cart)
        self.assertIn("Cupom de desconto", cart)
        self.assertIn("Resumo do Pedido", cart)
        self.assertNotIn("prateleiras_catalogo", cart)
        self.assertIn("/produto/", cart)
        self.assertIn("product_key", cart)

    def test_removing_cart_shelves_does_not_change_home_or_catalog(self):
        home = repr(index())
        catalog = repr(pagina_catalogo())

        self.assertIn("CATEGORIAS", home)
        self.assertIn("Suplementos", catalog)
        self.assertIn("Aplicar filtros", catalog)

    def test_catalog_page_is_registered_with_shared_storefront_components(self):
        self.assertIn("produtos", app._unevaluated_pages)

        page = repr(pagina_catalogo())
        self.assertTrue("Suplementos" in page)
        self.assertTrue("Aplicar filtros" in page)
        self.assertTrue("Limpar tudo" in page)
        self.assertTrue("de Suplementos" in page)
        self.assertTrue("R$ 0,00" in page)
        self.assertTrue("Sem limite" in page)
        self.assertTrue("do produto..." in page)
        self.assertIn("overflowX", page)
        self.assertIn("minWidth", page)
        self.assertIn("3vw", page)
        self.assertIn("boxShadow", page)
        self.assertIn("boxSizing", page)
        self.assertIn("290px", page)
        self.assertIn("maxWidth", page)
        self.assertTrue("Boleto" in page)

        header = repr(cabecalho_loja())
        self.assertIn("3vw", header)

    def test_header_account_menu_and_login_use_requested_labels(self):
        account_actions = repr(acao_conta())
        header = repr(cabecalho_loja())

        self.assertIn("Minha conta", account_actions)
        self.assertIn("Sair da conta", account_actions)
        self.assertIn("Fazer login", account_actions)
        self.assertIn("/conta", account_actions)
        self.assertIn("nome", account_actions)
        self.assertIn("email", account_actions)
        self.assertNotIn("Minha Conta", header)
        self.assertIn("#FFB800", header)
        self.assertIn("#101010", header)
        self.assertIn("#FFD166", header)

    def test_home_category_scroller_has_bidirectional_controls(self):
        home = repr(index())
        stylesheet = (
            Path(__file__).resolve().parents[1] / "assets" / "storefront.css"
        ).read_text()

        self.assertIn("home-categories-list", home)
        self.assertIn("home-categories-scroll", home)
        self.assertIn("Ver categorias anteriores", home)
        self.assertIn("left: -280", home)
        self.assertIn("LucideChevronRight", home)
        self.assertIn("left: 280", home)
        self.assertIn("home-categories-track", home)
        self.assertIn("nowrap", home)
        self.assertIn("scroll-behavior: smooth", stylesheet)
        self.assertIn("::-webkit-scrollbar", stylesheet)

    def test_public_storefront_surfaces_do_not_use_narrow_fixed_widths(self):
        public_surfaces = (
            repr(cabecalho_loja()),
            repr(index()),
            repr(pagina_catalogo()),
            repr(rodape_loja()),
        )

        for surface in public_surfaces:
            self.assertNotIn("1440px", surface)
            self.assertNotIn("1600px", surface)

    def test_loads_products_and_categories_from_existing_endpoints(self):
        state = SimpleNamespace(
            carregando_dados=False,
            produtos_carregados=False,
            produtos=[],
            categorias=[],
            erro_carregamento="",
        )
        responses = [
            MockResponse(PRODUCTS),
            MockResponse(CATEGORIES),
        ]

        with patch("state.requests.get", side_effect=responses) as get:
            ProductState.carregar_dados.fn(state)

        self.assertEqual(len(state.produtos), 4)
        self.assertEqual(state.categorias, CATEGORIES)
        self.assertTrue(state.produtos_carregados)
        self.assertFalse(state.carregando_dados)
        self.assertEqual(state.erro_carregamento, "")
        self.assertEqual(
            [call.args[0] for call in get.call_args_list],
            [
                "https://x8ki-letl-twmt.n7.xano.io/api:vForgZRM/produto",
                "https://x8ki-letl-twmt.n7.xano.io/api:vForgZRM/categoria",
            ],
        )

    def test_load_error_clears_loading_flag_and_keeps_error_visible(self):
        state = SimpleNamespace(
            carregando_dados=False,
            produtos_carregados=False,
            produtos=[],
            categorias=[],
            erro_carregamento="",
        )

        with patch(
            "state.requests.get",
            side_effect=requests.ConnectionError("Xano indisponível"),
        ):
            ProductState.carregar_dados.fn(state)

        self.assertFalse(state.carregando_dados)
        self.assertFalse(state.produtos_carregados)
        self.assertIn("Xano indisponível", state.erro_carregamento)

    def test_search_matches_normalized_name_or_description(self):
        by_name = _filter_catalog_products(
            PRODUCTS, CATEGORIES, "baunilha", "Todas", "", "", "Destaques"
        )
        by_description = _filter_catalog_products(
            PRODUCTS, CATEGORIES, "FORCA", "Todas", "", "", "Destaques"
        )

        self.assertEqual([item["product_key"] for item in by_name], ["1"])
        self.assertEqual([item["product_key"] for item in by_description], ["2"])

    def test_category_filter_accepts_id_and_name(self):
        by_id = _filter_catalog_products(
            PRODUCTS, CATEGORIES, "", "1", "", "", "Destaques"
        )
        by_name = _filter_catalog_products(
            PRODUCTS, CATEGORIES, "", "Creatina", "", "", "Destaques"
        )

        self.assertEqual([item["product_key"] for item in by_id], ["1", "3"])
        self.assertEqual([item["product_key"] for item in by_name], ["2", "4"])

    def test_home_category_selection_redirects_with_category_filter_applied(self):
        state = SimpleNamespace(categoria_catalogo="Todas")

        redirect = ProductState.abrir_categoria_catalogo.fn(state, "1")
        results = _filter_catalog_products(
            PRODUCTS,
            CATEGORIES,
            "",
            state.categoria_catalogo,
            "",
            "",
            "Destaques",
        )

        self.assertTrue(redirect)
        self.assertIn('"/produtos"', repr(redirect))
        self.assertEqual(state.categoria_catalogo, "1")
        self.assertEqual([item["product_key"] for item in results], ["1", "3"])
        self.assertIn("abrir_categoria_catalogo", repr(index()))

    def test_price_filter_includes_bounds_and_excludes_invalid_prices(self):
        results = _filter_catalog_products(
            PRODUCTS, CATEGORIES, "", "Todas", "75.50", "100", "Destaques"
        )

        self.assertEqual([item["product_key"] for item in results], ["1", "2"])

    def test_sorting_supports_featured_price_and_alphabetical_orders(self):
        featured = _filter_catalog_products(
            PRODUCTS, CATEGORIES, "", "Todas", "", "", "Destaques"
        )
        cheapest = _filter_catalog_products(
            PRODUCTS, CATEGORIES, "", "Todas", "", "", "Menor Preço"
        )
        most_expensive = _filter_catalog_products(
            PRODUCTS, CATEGORIES, "", "Todas", "", "", "Maior Preço"
        )
        alphabetical = _filter_catalog_products(
            PRODUCTS, CATEGORIES, "", "Todas", "", "", "A-Z"
        )

        self.assertEqual(
            [item["product_key"] for item in featured],
            ["1", "2", "3", "4"],
        )
        self.assertEqual(
            [item["product_key"] for item in cheapest],
            ["2", "1", "3", "4"],
        )
        self.assertEqual(
            [item["product_key"] for item in most_expensive],
            ["3", "1", "2", "4"],
        )
        self.assertEqual(
            [item["product_key"] for item in alphabetical],
            ["2", "4", "1", "3"],
        )

    def test_price_display_has_pix_discount_and_invalid_price_fallback(self):
        products = _catalog_product_views(PRODUCTS, CATEGORIES)

        self.assertEqual(products[0]["preco_original_formatado"], "R$ 100,00")
        self.assertEqual(products[0]["preco_pix_formatado"], "R$ 95,00")
        self.assertTrue(products[3]["preco_invalido"])
        self.assertEqual(
            products[3]["preco_original_formatado"],
            "Preço indisponível",
        )

    def test_invalid_price_range_is_reported_and_not_applied(self):
        state = SimpleNamespace(
            preco_minimo_catalogo="",
            preco_maximo_catalogo="",
            preco_minimo_catalogo_pendente="200",
            preco_maximo_catalogo_pendente="100",
            categoria_catalogo="Todas",
            categoria_catalogo_pendente="1",
            erro_filtros_catalogo="",
        )

        ProductState.aplicar_filtros_catalogo.fn(state)

        self.assertIn("não pode superar", state.erro_filtros_catalogo)
        self.assertEqual(state.categoria_catalogo, "Todas")
        self.assertEqual(state.preco_minimo_catalogo, "")
        results = _filter_catalog_products(
            PRODUCTS,
            CATEGORIES,
            "",
            "Todas",
            state.preco_minimo_catalogo,
            state.preco_maximo_catalogo,
            "Destaques",
        )
        self.assertEqual(len(results), len(PRODUCTS))

    def test_apply_catalog_filters_copies_pending_values_to_active_filters(self):
        state = SimpleNamespace(
            preco_minimo_catalogo="",
            preco_maximo_catalogo="",
            preco_minimo_catalogo_pendente="75.50",
            preco_maximo_catalogo_pendente="100",
            categoria_catalogo="Todas",
            categoria_catalogo_pendente="1",
            erro_filtros_catalogo="",
        )

        ProductState.aplicar_filtros_catalogo.fn(state)

        self.assertEqual(state.categoria_catalogo, "1")
        self.assertEqual(state.preco_minimo_catalogo, "75.50")
        self.assertEqual(state.preco_maximo_catalogo, "100")

    def test_price_slider_and_inputs_keep_the_same_range(self):
        state = SimpleNamespace(
            preco_maximo_catalogo_slider=15000,
            preco_minimo_catalogo_pendente="",
            preco_maximo_catalogo_pendente="",
            erro_filtros_catalogo="",
        )

        ProductState.atualizar_intervalo_preco_catalogo_slider.fn(
            state,
            [7550, 10000],
        )

        self.assertEqual(state.preco_minimo_catalogo_pendente, "75.50")
        self.assertEqual(state.preco_maximo_catalogo_pendente, "100.00")
        self.assertEqual(
            _catalog_price_slider_range(
                state.preco_minimo_catalogo_pendente,
                state.preco_maximo_catalogo_pendente,
                15000,
            ),
            [7550, 10000],
        )

        ProductState.atualizar_intervalo_preco_catalogo_slider.fn(
            state,
            [7550, 15000],
        )
        self.assertEqual(state.preco_maximo_catalogo_pendente, "")
        self.assertEqual(
            _catalog_price_slider_range(
                state.preco_minimo_catalogo_pendente,
                state.preco_maximo_catalogo_pendente,
                15000,
            ),
            [7550, 15000],
        )

    def test_clear_filters_restores_defaults_without_mutating_products(self):
        original_products = copy.deepcopy(PRODUCTS)
        state = SimpleNamespace(
            busca_catalogo="creatina",
            categoria_catalogo="2",
            preco_minimo_catalogo="50",
            preco_maximo_catalogo="100",
            categoria_catalogo_pendente="2",
            preco_minimo_catalogo_pendente="50",
            preco_maximo_catalogo_pendente="100",
            ordenacao_catalogo="Menor Preço",
            erro_filtros_catalogo="erro",
        )

        ProductState.limpar_filtros_catalogo.fn(state)

        self.assertEqual(state.busca_catalogo, "")
        self.assertEqual(state.categoria_catalogo, "Todas")
        self.assertEqual(state.preco_minimo_catalogo, "")
        self.assertEqual(state.preco_maximo_catalogo, "")
        self.assertEqual(state.categoria_catalogo_pendente, "Todas")
        self.assertEqual(state.preco_minimo_catalogo_pendente, "")
        self.assertEqual(state.preco_maximo_catalogo_pendente, "")
        self.assertEqual(state.ordenacao_catalogo, "Destaques")
        self.assertEqual(state.erro_filtros_catalogo, "")
        self.assertEqual(PRODUCTS, original_products)


if __name__ == "__main__":
    unittest.main()

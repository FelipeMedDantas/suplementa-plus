import asyncio
import unittest
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import Mock, patch

import httpx

from projeto_suplementos.projeto_suplementos import (
    app,
    cabecalho_loja,
    card_produto,
    conteudo_produto_detalhe,
    estado_produto_detalhe,
    simulador_frete_produto,
)
import requests

from state import (
    ProductDetailState,
    _catalog_product_view,
    _detail_pix_price,
    _detail_price,
    _detail_shipping_estimates,
    _detail_stock,
    _detail_variation,
    _format_cep,
    _merge_cart_item,
    _normalize_detail_product,
    _normalize_detail_restriction_alerts,
    _related_detail_products,
)


class MockAsyncClient:
    def __init__(self, response=None, error=None):
        self.response = response
        self.error = error
        self.get_calls = []

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_value, traceback):
        return False

    async def get(self, url, **kwargs):
        self.get_calls.append((url, kwargs))
        if self.error is not None:
            raise self.error
        return self.response


def product_response(status_code, payload):
    return httpx.Response(
        status_code,
        request=httpx.Request(
            "GET",
            "https://x8ki-letl-twmt.n7.xano.io/api:vForgZRM/produto/7",
        ),
        json=payload,
    )


def detail_state(products=None, product_id="7"):
    state = SimpleNamespace(
        router=SimpleNamespace(
            page=SimpleNamespace(params={"id": product_id})
        ),
        produtos=products or [],
        produto_detalhe={},
        produto_detalhe_id="",
        produto_detalhe_status="",
        produto_detalhe_erro="",
        produto_detalhe_fallback=False,
        imagem_detalhe_selecionada="",
        variacao_detalhe_selecionada="",
        quantidade_detalhe=1,
        cep_produto_detalhe="",
        cidade_produto_detalhe="",
        uf_produto_detalhe="",
        cep_produto_detalhe_status="",
        cep_produto_detalhe_erro="",
        carrinho=[],
        mensagem_carrinho="",
        carrinho_erro=False,
    )
    state._definir_produto_detalhe = (
        lambda product, fallback: ProductDetailState._definir_produto_detalhe(
            state,
            product,
            fallback,
        )
    )
    state._usar_produto_detalhe_fallback = (
        lambda product: ProductDetailState._usar_produto_detalhe_fallback(
            state,
            product,
        )
    )
    return state


class ProductDetailLoadingTests(unittest.TestCase):
    def test_dynamic_route_loads_catalog_and_product(self):
        page = app._unevaluated_pages["produto/[id]"]

        self.assertEqual(
            [handler.fn.__name__ for handler in page.on_load],
            [
                "carregar_catalogo_detalhe_se_necessario",
                "carregar_produto",
            ],
        )

    def test_detail_and_error_components_expose_required_actions(self):
        detail = repr(conteudo_produto_detalhe())
        not_found = repr(
            estado_produto_detalhe(
                "Produto indisponível.",
                "Produto não encontrado",
            )
        )

        self.assertIn("Adicionar ao Carrinho", detail)
        self.assertIn("5% OFF no Pix", detail)
        self.assertIn("Produto n", not_found)
        self.assertIn("/produtos", not_found)

    def test_detail_route_preserves_loaded_catalog_for_fallback(self):
        state = SimpleNamespace(
            produtos=[{"id": 7, "Nome": "Creatina"}],
            carregar_dados=Mock(),
        )

        ProductDetailState.carregar_catalogo_detalhe_se_necessario.fn(state)

        state.carregar_dados.assert_not_called()

    def test_detail_route_loads_catalog_when_memory_is_empty(self):
        state = SimpleNamespace(
            produtos=[],
            carregar_dados=Mock(),
        )

        ProductDetailState.carregar_catalogo_detalhe_se_necessario.fn(state)

        state.carregar_dados.assert_called_once_with()

    def test_freight_and_related_products_are_in_detail_content(self):
        detail = repr(conteudo_produto_detalhe())
        freight = repr(simulador_frete_produto())

        self.assertIn("Calcular", freight)
        self.assertIn("180px", freight)
        self.assertIn('gap:\\"2\\"', freight)
        self.assertIn("Econ", freight)
        self.assertIn("Expresso", freight)
        self.assertIn("Produtos relacionados", detail)
        self.assertIn("dias", freight)

    def test_detail_copy_trust_seals_and_compact_freight_order(self):
        detail = repr(conteudo_produto_detalhe())
        header = repr(cabecalho_loja())

        self.assertIn("\\\\u00edcio", detail)
        self.assertIn("\\\\u00edcio", header)
        self.assertIn("5% OFF no Pix", detail)
        self.assertIn("Produto 100% Original", detail)
        self.assertIn("Compra Segura", detail)
        self.assertIn("Calcule o frete", detail)
        self.assertIn('\\"flexWrap\\"] : \\"wrap\\"', detail)
        self.assertIn('\\"gap\\"] : \\"3\\"', detail)
        self.assertIn('\\"gap\\"] : \\"12px\\"', detail)
        self.assertIn('\\"width\\"] : \\"72px\\"', detail)
        self.assertIn('\\"height\\"] : \\"72px\\"', detail)
        self.assertIn("2px solid #F59E0B", detail)
        self.assertIn('\\"width\\"] : \\"100%\\"', detail)
        self.assertLess(
            detail.index("Produto 100% Original"),
            detail.index("Calcule o frete"),
        )
        self.assertLess(
            detail.index("Calcule o frete"),
            detail.index("Produtos relacionados"),
        )
        self.assertNotIn("Não se trata de uma questão de", detail)
        self.assertNotIn("5% de desconto sem fins", detail)
        self.assertNotIn("Calculadora", detail)

    def test_product_card_keeps_detail_links_separate_from_cart_action(self):
        product = _catalog_product_view(
            {
                "id": 7,
                "Nome": "Creatina",
                "marca": "Marca A",
                "preco_base": 50,
                "estoque": 3,
                "imagem_url": "https://example.test/creatina.png",
            },
            [],
        )
        card = repr(card_produto(product))

        self.assertIn("/produto/", card)
        self.assertIn("Adicionar ao Carrinho", card)
        self.assertIn("adicionar_produto_catalogo", card)

    def test_load_product_from_xano(self):
        product = {"id": 7, "Nome": "Creatina", "preco_base": 89.9}
        client = MockAsyncClient(response=product_response(200, product))
        state = detail_state()

        with patch("state.httpx.AsyncClient", return_value=client):
            asyncio.run(ProductDetailState.carregar_produto.fn(state))

        self.assertEqual(state.produto_detalhe["id"], product["id"])
        self.assertEqual(state.produto_detalhe["nome"], "Creatina")
        self.assertEqual(state.produto_detalhe_status, "ready")
        self.assertFalse(state.produto_detalhe_fallback)
        self.assertEqual(
            client.get_calls[0][0],
            "https://x8ki-letl-twmt.n7.xano.io/api:vForgZRM/produto/7",
        )

    def test_normalize_product_detail_contract(self):
        product = _normalize_detail_product(
            {
                "id": 7,
                "Nome": "Whey Protein",
                "marca": "Marca A",
                "categoria_nome": "Proteínas",
                "imagem_url": " https://example.test/main.png ",
                "imagens_extras": [
                    "https://example.test/side.png",
                    "",
                    "   ",
                    None,
                ],
                "variacoes": [
                    {"sabor": "Baunilha", "tamanho": "900g", "preco": 99.9},
                    "ignorar",
                ],
                "descricao": "Descrição do produto",
                "alertas_restricao": "Contém lactose",
            }
        )

        self.assertEqual(product["Nome"], "Whey Protein")
        self.assertEqual(product["nome"], "Whey Protein")
        self.assertEqual(product["marca"], "Marca A")
        self.assertEqual(product["categoria_nome"], "Proteínas")
        self.assertEqual(
            product["imagem_url"],
            "https://example.test/main.png",
        )
        self.assertEqual(product["imagem"], product["imagem_url"])
        self.assertEqual(
            product["imagens_extras"],
            ["https://example.test/side.png"],
        )
        self.assertEqual(
            product["variacoes"],
            [{"sabor": "Baunilha", "tamanho": "900g", "preco": 99.9}],
        )
        self.assertEqual(product["descricao"], "Descrição do produto")
        self.assertEqual(product["alertas_restricao"], "Contém lactose")

    def test_normalize_product_detail_handles_missing_images_and_variations(self):
        product = _normalize_detail_product({"id": 8, "Nome": "Produto"})

        self.assertEqual(product["imagem_url"], "")
        self.assertEqual(product["imagens_extras"], [])
        self.assertEqual(product["variacoes"], [])
        self.assertEqual(product["descricao"], "")
        self.assertEqual(product["alertas_restricao"], "")

    def test_normalize_detail_restriction_alerts_from_list_and_json(self):
        expected = "Contém: Lactose • Origem Animal"

        self.assertEqual(
            _normalize_detail_restriction_alerts(
                ["Lactose", "Origem Animal"]
            ),
            expected,
        )
        self.assertEqual(
            _normalize_detail_restriction_alerts(
                '["Lactose", "Origem Animal"]'
            ),
            expected,
        )
        self.assertEqual(
            _normalize_detail_product(
                {"alertas_restricao": '["Lactose", "Origem Animal"]'}
            )["alertas_restricao"],
            expected,
        )

    def test_normalize_detail_restriction_alerts_omits_empty_values(self):
        for value in (None, [], '[]', '[" ", null]'):
            with self.subTest(value=value):
                self.assertEqual(
                    _normalize_detail_restriction_alerts(value),
                    "",
                )

        self.assertEqual(
            _normalize_detail_restriction_alerts("Contém lactose"),
            "Contém lactose",
        )

    def test_selects_first_available_variation_and_updates_price_stock(self):
        state = detail_state()
        product = {
            "id": 7,
            "Nome": "Whey",
            "preco_base": 80,
            "estoque": 20,
            "variacoes": [
                {"sabor": "Chocolate", "tamanho": "900g", "preco": 90, "estoque": 0},
                {"sabor": "Baunilha", "tamanho": "900g", "preco": 100, "estoque": 5},
            ],
        }

        ProductDetailState._definir_produto_detalhe(state, product, False)

        self.assertEqual(state.variacao_detalhe_selecionada, "1")
        selected = product["variacoes"][int(state.variacao_detalhe_selecionada)]
        self.assertEqual(_detail_price(product, selected), Decimal("100"))
        self.assertEqual(_detail_pix_price(product, selected), Decimal("95.00"))
        self.assertEqual(_detail_stock(product, selected), 5)

        state.quantidade_detalhe = 4
        ProductDetailState.selecionar_variacao_detalhe.fn(state, "0")

        selected = product["variacoes"][int(state.variacao_detalhe_selecionada)]
        self.assertEqual(state.quantidade_detalhe, 1)
        self.assertEqual(_detail_price(product, selected), Decimal("90"))
        self.assertEqual(_detail_pix_price(product, selected), Decimal("85.50"))
        self.assertEqual(_detail_stock(product, selected), 0)

    def test_selects_first_variation_when_all_are_out_of_stock(self):
        state = detail_state()
        product = {
            "id": 7,
            "Nome": "Whey",
            "variacoes": [
                {"sabor": "Chocolate", "estoque": 0},
                {"sabor": "Baunilha", "estoque": 0},
            ],
        }

        ProductDetailState._definir_produto_detalhe(state, product, False)

        self.assertEqual(state.variacao_detalhe_selecionada, "0")
        self.assertEqual(
            _detail_stock(
                state.produto_detalhe,
                _detail_variation(
                    state.produto_detalhe,
                    state.variacao_detalhe_selecionada,
                ),
            ),
            0,
        )

    def test_select_image_and_use_product_price_without_variations(self):
        state = detail_state()
        product = {
            "id": 8,
            "Nome": "Creatina",
            "preco_base": 59.9,
            "estoque": 3,
            "imagem_url": "https://example.test/main.png",
            "imagens_extras": ["https://example.test/side.png"],
            "variacoes": [],
        }

        ProductDetailState._definir_produto_detalhe(state, product, False)
        ProductDetailState.selecionar_imagem_detalhe.fn(
            state,
            "https://example.test/side.png",
        )

        self.assertEqual(
            state.imagem_detalhe_selecionada,
            "https://example.test/side.png",
        )
        self.assertEqual(
            _detail_price(state.produto_detalhe),
            Decimal("59.9"),
        )
        self.assertEqual(_detail_stock(state.produto_detalhe), 3)

    def test_quantity_is_clamped_to_selected_variation_stock(self):
        state = detail_state()
        product = {
            "id": 7,
            "Nome": "Whey",
            "variacoes": [{"sabor": "Baunilha", "estoque": 3}],
        }
        ProductDetailState._definir_produto_detalhe(state, product, False)
        state.estoque_produto_detalhe = _detail_stock(
            state.produto_detalhe,
            _detail_variation(
                state.produto_detalhe,
                state.variacao_detalhe_selecionada,
            ),
        )
        state.quantidade_detalhe = 3

        ProductDetailState.ajustar_quantidade_detalhe.fn(state, 1)
        self.assertEqual(state.quantidade_detalhe, 3)
        ProductDetailState.ajustar_quantidade_detalhe.fn(state, -1)
        self.assertEqual(state.quantidade_detalhe, 2)
        state.quantidade_detalhe = 1
        ProductDetailState.ajustar_quantidade_detalhe.fn(state, -1)
        self.assertEqual(state.quantidade_detalhe, 1)

    def test_add_product_preserves_selected_variation_price_and_quantity(self):
        state = detail_state()
        product = {
            "id": 7,
            "Nome": "Whey",
            "imagem_url": "https://example.test/whey.png",
            "preco_base": 80,
            "estoque": 9,
            "variacoes": [
                {"sabor": "Chocolate", "tamanho": "900g", "preco": 90, "estoque": 4},
                {"sabor": "Baunilha", "tamanho": "900g", "preco": 100, "estoque": 2},
            ],
        }
        ProductDetailState._definir_produto_detalhe(state, product, False)
        ProductDetailState.selecionar_variacao_detalhe.fn(state, "1")
        state.quantidade_detalhe = 2

        list(ProductDetailState.adicionar_produto_detalhe.fn(state))

        self.assertEqual(len(state.carrinho), 1)
        item = state.carrinho[0]
        self.assertEqual(item["id"], 7)
        self.assertEqual(item["variacao"], product["variacoes"][1])
        self.assertEqual(item["preco_unitario"], "100.00")
        self.assertEqual(item["quantidade"], 2)
        self.assertEqual(item["em_estoque"], True)
        self.assertFalse(state.carrinho_erro)

    def test_merge_cart_item_adds_requested_quantity(self):
        merged = _merge_cart_item(
            [
                {
                    "id": 7,
                    "variacao": {"sabor": "Baunilha"},
                    "quantidade": 1,
                }
            ],
            {
                "id": 7,
                "variacao": {"sabor": "Baunilha"},
                "quantidade": 2,
            },
        )

        self.assertEqual(merged[0]["quantidade"], 3)

    def test_add_product_does_not_exceed_stock_already_in_cart(self):
        state = detail_state()
        product = {
            "id": 7,
            "Nome": "Creatina",
            "preco_base": 50,
            "estoque": 3,
            "variacoes": [],
        }
        ProductDetailState._definir_produto_detalhe(state, product, False)
        state.quantidade_detalhe = 2
        state.carrinho = [
            {
                "id": 7,
                "nome": "Creatina",
                "preco_unitario": "50.00",
                "quantidade": 2,
                "variacao": {},
            }
        ]

        list(ProductDetailState.adicionar_produto_detalhe.fn(state))

        self.assertEqual(state.carrinho[0]["quantidade"], 2)
        self.assertTrue(state.carrinho_erro)

    def test_add_product_is_blocked_when_out_of_stock(self):
        state = detail_state()
        ProductDetailState._definir_produto_detalhe(
            state,
            {"id": 7, "Nome": "Creatina", "preco_base": 50, "estoque": 0},
            False,
        )

        events = list(ProductDetailState.adicionar_produto_detalhe.fn(state))

        self.assertEqual(state.carrinho, [])
        self.assertTrue(state.carrinho_erro)
        self.assertTrue(events)

    def test_valid_cep_returns_city_and_state_without_checkout_fields(self):
        state = detail_state()
        state.cep_produto_detalhe = "20000-000"
        response = SimpleNamespace(
            status_code=200,
            json=lambda: {
                "localidade": "Rio de Janeiro",
                "uf": "RJ",
            },
        )

        with patch("state.requests.get", return_value=response) as get:
            asyncio.run(
                ProductDetailState.buscar_cep_produto_detalhe.fn(state)
            )

        get.assert_called_once_with(
            "https://viacep.com.br/ws/20000000/json/",
            timeout=10,
        )
        self.assertEqual(state.cep_produto_detalhe, "20000-000")
        self.assertEqual(state.cidade_produto_detalhe, "Rio de Janeiro")
        self.assertEqual(state.uf_produto_detalhe, "RJ")
        self.assertEqual(state.cep_produto_detalhe_status, "ready")
        self.assertFalse(hasattr(state, "cidade"))

    def test_cep_input_is_formatted_and_limited_to_eight_digits(self):
        state = detail_state()

        ProductDetailState.atualizar_cep_produto_detalhe.fn(
            state,
            "200000001234",
        )

        self.assertEqual(_format_cep("200000001234"), "20000-000")
        self.assertEqual(state.cep_produto_detalhe, "20000-000")

    def test_invalid_cep_does_not_call_viacep(self):
        state = detail_state()
        state.cep_produto_detalhe = "1234"

        with patch("state.requests.get") as get:
            asyncio.run(
                ProductDetailState.buscar_cep_produto_detalhe.fn(state)
            )

        get.assert_not_called()
        self.assertEqual(state.cep_produto_detalhe_status, "error")
        self.assertIn("8 dígitos", state.cep_produto_detalhe_erro)

    def test_nonexistent_cep_is_reported(self):
        state = detail_state()
        state.cep_produto_detalhe = "20000000"
        response = SimpleNamespace(
            status_code=200,
            json=lambda: {"erro": True},
        )

        with patch("state.requests.get", return_value=response):
            asyncio.run(
                ProductDetailState.buscar_cep_produto_detalhe.fn(state)
            )

        self.assertEqual(state.cep_produto_detalhe_status, "error")
        self.assertIn("não encontrado", state.cep_produto_detalhe_erro)
        self.assertEqual(state.cidade_produto_detalhe, "")

    def test_viacep_http_failure_is_reported(self):
        state = detail_state()
        state.cep_produto_detalhe = "20000000"
        response = SimpleNamespace(status_code=503)

        with patch("state.requests.get", return_value=response):
            asyncio.run(
                ProductDetailState.buscar_cep_produto_detalhe.fn(state)
            )

        self.assertEqual(state.cep_produto_detalhe_status, "error")
        self.assertNotEqual(state.cep_produto_detalhe_erro, "")

    def test_viacep_network_failure_is_reported(self):
        state = detail_state()
        state.cep_produto_detalhe = "20000000"

        with patch(
            "state.requests.get",
            side_effect=requests.Timeout("timed out"),
        ):
            asyncio.run(
                ProductDetailState.buscar_cep_produto_detalhe.fn(state)
            )

        self.assertEqual(state.cep_produto_detalhe_status, "error")
        self.assertIn("Não foi possível", state.cep_produto_detalhe_erro)

    def test_shipping_estimates_follow_checkout_threshold_and_quantity(self):
        product = {"preco_base": "100.00"}

        self.assertEqual(
            _detail_shipping_estimates(product, None, 2),
            (Decimal("18.00"), Decimal("30.00")),
        )
        self.assertEqual(
            _detail_shipping_estimates(product, None, 3),
            (Decimal("0.00"), Decimal("30.00")),
        )
        self.assertEqual(
            _detail_shipping_estimates(
                {"preco_base": "299.99"},
                None,
                1,
            ),
            (Decimal("18.00"), Decimal("30.00")),
        )
        self.assertEqual(
            _detail_shipping_estimates(
                {"preco_base": "300.00"},
                None,
                1,
            ),
            (Decimal("0.00"), Decimal("30.00")),
        )

    def test_related_products_match_category_exclude_current_and_limit_four(self):
        current = {
            "id": 7,
            "categoria_id": 2,
            "categoria_nome": "Creatina",
        }
        products = [
            current,
            *[
                {
                    "id": product_id,
                    "Nome": f"Produto {product_id}",
                    "categoria_id": 2,
                    "categoria_nome": "Creatina",
                    "preco_base": 10,
                }
                for product_id in range(8, 14)
            ],
            {
                "id": 20,
                "Nome": "Whey",
                "categoria_id": 1,
                "categoria_nome": "Creatina",
                "preco_base": 10,
            },
        ]

        related = _related_detail_products(
            products,
            [{"id": 2, "nome": "Proteínas"}],
            current,
        )

        self.assertEqual(
            [product["product_key"] for product in related],
            ["8", "9", "10", "11"],
        )
        self.assertNotIn("7", [product["product_key"] for product in related])
        self.assertEqual(len(related), 4)

    def test_related_products_fall_back_to_category_name(self):
        current = {
            "id": 7,
            "categoria_nome": "Proteínas",
        }
        products = [
            {
                "id": 8,
                "Nome": "Whey",
                "categoria_id": 2,
                "preco_base": 100,
            },
            {
                "id": 9,
                "Nome": "Creatina",
                "categoria_nome": "Creatina",
                "preco_base": 50,
            },
        ]

        related = _related_detail_products(
            products,
            [{"id": 2, "nome": "Proteínas"}],
            current,
        )

        self.assertEqual([product["product_key"] for product in related], ["8"])

    def test_load_product_uses_catalog_fallback_for_not_found(self):
        product = {"id": 7, "Nome": "Creatina"}
        client = MockAsyncClient(response=product_response(404, {}))
        state = detail_state(products=[product])

        with patch("state.httpx.AsyncClient", return_value=client):
            asyncio.run(ProductDetailState.carregar_produto.fn(state))

        self.assertEqual(state.produto_detalhe["id"], product["id"])
        self.assertEqual(state.produto_detalhe["nome"], "Creatina")
        self.assertEqual(state.produto_detalhe_status, "ready")
        self.assertTrue(state.produto_detalhe_fallback)

    def test_load_product_reports_not_found_without_fallback(self):
        client = MockAsyncClient(response=product_response(404, {}))
        state = detail_state()

        with patch("state.httpx.AsyncClient", return_value=client):
            asyncio.run(ProductDetailState.carregar_produto.fn(state))

        self.assertEqual(state.produto_detalhe_status, "not_found")
        self.assertEqual(state.produto_detalhe, {})

    def test_load_product_reports_service_failure_without_fallback(self):
        client = MockAsyncClient(
            response=product_response(503, {"message": "unavailable"})
        )
        state = detail_state()

        with patch("state.httpx.AsyncClient", return_value=client):
            asyncio.run(ProductDetailState.carregar_produto.fn(state))

        self.assertEqual(state.produto_detalhe_status, "error")
        self.assertNotEqual(state.produto_detalhe_erro, "")

    def test_load_product_uses_fallback_on_network_failure(self):
        product = {"id": 7, "Nome": "Creatina"}
        client = MockAsyncClient(
            error=httpx.ConnectError("offline")
        )
        state = detail_state(products=[product])

        with patch("state.httpx.AsyncClient", return_value=client):
            asyncio.run(ProductDetailState.carregar_produto.fn(state))

        self.assertEqual(state.produto_detalhe["id"], product["id"])
        self.assertEqual(state.produto_detalhe["nome"], "Creatina")
        self.assertTrue(state.produto_detalhe_fallback)
        self.assertEqual(state.produto_detalhe_status, "ready")

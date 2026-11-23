import asyncio
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import httpx

from projeto_suplementos.projeto_suplementos import (
    acao_conta,
    app,
    formulario_produto_admin,
    painel_admin_conteudo,
)
from state import (
    AdminState,
    _admin_items_summary,
    _admin_low_stock_count,
    _admin_revenue,
    _xano_product_records,
)


async def collect_events(async_event):
    return [event async for event in async_event]


class MockAsyncClient:
    def __init__(self, responses):
        self.responses = list(responses)
        self.get_calls = []
        self.request_call = None

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_value, traceback):
        return False

    async def get(self, url, **kwargs):
        self.get_calls.append((url, kwargs))
        response = self.responses.pop(0)
        if isinstance(response, Exception):
            raise response
        return response

    async def request(self, method, url, **kwargs):
        self.request_call = (method, url, kwargs)
        return self.response

    async def patch(self, url, **kwargs):
        self.request_call = ("PATCH", url, kwargs)
        return self.response

    async def delete(self, url, **kwargs):
        self.request_call = ("DELETE", url, kwargs)
        return self.response


class AdminStateAccessTests(unittest.TestCase):
    def test_admin_route_runs_session_and_role_guards_before_loading(self):
        page = app._unevaluated_pages["admin"]

        self.assertEqual(
            [handler.fn.__name__ for handler in page.on_load],
            ["inicializar_painel_admin"],
        )

    def test_admin_initialization_dispatches_auth_check_before_data_loading(self):
        state = SimpleNamespace()

        events = asyncio.run(
            collect_events(AdminState.inicializar_painel_admin.fn(state))
        )

        self.assertEqual(
            [event.fn.__name__ for event in events],
            ["check_session", "carregar_dados_admin"],
        )

    def test_admin_menu_entry_is_conditioned_on_admin_role(self):
        menu = repr(acao_conta())

        self.assertIn("Painel Admin", menu)
        self.assertIn("role", menu)

    def test_route_guard_redirects_when_user_is_not_admin(self):
        state = SimpleNamespace(
            token="user-token",
            role="user",
            _tem_acesso_admin=lambda: False,
        )

        event = AdminState.proteger_painel.fn(state)

        self.assertIsNotNone(event)

    def test_admin_data_handler_rejects_non_admin_without_requests(self):
        state = SimpleNamespace(
            token="user-token",
            role="user",
            erro_admin="",
            _tem_acesso_admin=lambda: False,
            _nega_acesso_admin=lambda: ["denied"],
        )

        with patch("state.httpx.AsyncClient") as client:
            events = asyncio.run(
                collect_events(AdminState.carregar_dados_admin.fn(state))
            )

        client.assert_not_called()
        self.assertEqual(events, ["denied"])

    def test_admin_state_declares_isolated_collections_and_loading_flags(self):
        self.assertTrue(
            {
                "produtos_admin",
                "categorias_admin",
                "pedidos_admin",
                "carregando_admin",
                "erro_admin",
            }.issubset(AdminState.__annotations__)
        )


class AdminStateMetricsTests(unittest.TestCase):
    def response(self, endpoint, payload):
        return httpx.Response(
            200,
            request=httpx.Request(
                "GET",
                f"https://x8ki-letl-twmt.n7.xano.io/api:vForgZRM/{endpoint}",
            ),
            json=payload,
        )

    def state(self):
        state = SimpleNamespace(
            token="admin-token",
            role="admin",
            produtos_admin=[{"id": 99}],
            categorias_admin=[],
            pedidos_admin=[],
            carregando_admin=False,
            erro_admin="",
            _tem_acesso_admin=lambda: True,
            _nega_acesso_admin=lambda: ["denied"],
            _estoque_produto=lambda product: AdminState._estoque_produto(product),
        )
        return state

    def test_load_admin_collections_uses_contract_endpoints_and_bearer_token(self):
        state = self.state()
        client = MockAsyncClient(
            [
                self.response(
                    "produto",
                    [{"id": 1, "Nome": "Creatina", "estoque": 5}],
                ),
                self.response("categoria", [{"id": 2, "nome": "Creatina"}]),
                self.response(
                    "admin/pedidos",
                    [
                        {
                            "id": 3,
                            "status": "Pago",
                            "total": 42.5,
                            "itens_json": [{"nome": "Creatina", "quantidade": 2}],
                        }
                    ],
                ),
            ]
        )

        with patch("state.httpx.AsyncClient", return_value=client):
            events = asyncio.run(
                collect_events(AdminState.carregar_dados_admin.fn(state))
            )

        self.assertEqual(
            [call[0].rsplit("/api:vForgZRM/", 1)[-1] for call in client.get_calls],
            ["produto", "categoria", "admin/pedidos"],
        )
        self.assertTrue(
            all(
                call[1]["headers"] == {"Authorization": "Bearer admin-token"}
                for call in client.get_calls
            )
        )
        self.assertEqual(state.produtos_admin[0]["Nome"], "Creatina")
        self.assertEqual(state.categorias_admin[0]["nome"], "Creatina")
        self.assertEqual(
            state.pedidos_admin[0]["itens_admin_resumo"],
            "2 × Creatina",
        )
        self.assertEqual(AdminState.total_produtos_admin.fget(state), 1)
        self.assertEqual(AdminState.estoque_baixo_admin.fget(state), 1)
        self.assertFalse(state.carregando_admin)
        self.assertEqual(events, [])

    def test_product_parser_matches_storefront_direct_list_contract(self):
        products = [{"id": 1, "Nome": "Whey", "estoque": 4}]

        self.assertIs(_xano_product_records(products), products)
        with self.assertRaisesRegex(ValueError, "resposta de produtos"):
            _xano_product_records({"items": products})

    def test_collection_failures_are_independent_and_preserve_failed_data(self):
        state = self.state()
        state.categorias_admin = [{"id": 10, "nome": "Categoria anterior"}]
        state.pedidos_admin = [{"id": 20, "status": "Pago", "total": 10}]
        previous_categories = state.categorias_admin
        client = MockAsyncClient(
            [
                self.response(
                    "produto",
                    [{"id": 1, "Nome": "Whey", "estoque": 3}],
                ),
                httpx.Response(
                    503,
                    request=httpx.Request(
                        "GET",
                        "https://x8ki-letl-twmt.n7.xano.io/api:vForgZRM/categoria",
                    ),
                    json={"message": "temporariamente indisponível"},
                ),
                self.response(
                    "admin/pedidos",
                    [
                        {
                            "id": 21,
                            "status": "Enviado",
                            "total": 75,
                            "itens_json": [],
                        }
                    ],
                ),
            ]
        )

        with patch("state.httpx.AsyncClient", return_value=client):
            events = asyncio.run(
                collect_events(AdminState.carregar_dados_admin.fn(state))
            )

        self.assertEqual(len(client.get_calls), 3)
        self.assertTrue(client.get_calls[2][0].endswith("/admin/pedidos"))
        self.assertEqual(state.produtos_admin[0]["Nome"], "Whey")
        self.assertIs(state.categorias_admin, previous_categories)
        self.assertEqual(state.pedidos_admin[0]["id"], 21)
        self.assertEqual(state.erro_admin, "Não foi possível carregar: categorias.")
        self.assertFalse(state.carregando_admin)
        self.assertTrue(events)

    def test_each_endpoint_failure_keeps_other_collections_and_continues_loading(self):
        failed_product = httpx.Response(
            500,
            request=httpx.Request(
                "GET",
                "https://x8ki-letl-twmt.n7.xano.io/api:vForgZRM/produto",
            ),
        )
        failed_order = httpx.Response(
            500,
            request=httpx.Request(
                "GET",
                "https://x8ki-letl-twmt.n7.xano.io/api:vForgZRM/admin/pedidos",
            ),
        )
        state = self.state()
        state.produtos_admin = [{"id": 30, "Nome": "Anterior", "estoque": 9}]
        state.pedidos_admin = [{"id": 40, "status": "Pago", "total": 20}]
        previous_products = state.produtos_admin
        previous_orders = state.pedidos_admin
        client = MockAsyncClient(
            [
                failed_product,
                self.response("categoria", [{"id": 4, "nome": "Nova categoria"}]),
                failed_order,
            ]
        )

        with patch("state.httpx.AsyncClient", return_value=client):
            events = asyncio.run(
                collect_events(AdminState.carregar_dados_admin.fn(state))
            )

        self.assertEqual(len(client.get_calls), 3)
        self.assertIs(state.produtos_admin, previous_products)
        self.assertEqual(
            state.categorias_admin,
            [{"id": 4, "nome": "Nova categoria"}],
        )
        self.assertIs(state.pedidos_admin, previous_orders)
        self.assertEqual(
            state.erro_admin,
            "Não foi possível carregar: produtos, pedidos.",
        )
        self.assertTrue(events)

    def test_category_loader_fetches_categories_with_admin_token(self):
        state = SimpleNamespace(
            token="admin-token",
            role="admin",
            categorias_admin=[],
            carregando_categorias_admin=False,
            erro_admin="",
            _tem_acesso_admin=lambda: True,
            _nega_acesso_admin=lambda: ["denied"],
        )
        response = httpx.Response(
            200,
            request=httpx.Request(
                "GET",
                "https://x8ki-letl-twmt.n7.xano.io/api:vForgZRM/categoria",
            ),
            json=[{"id": 7, "nome": "Proteínas"}],
        )
        client = MockAsyncClient([response])

        with patch("state.httpx.AsyncClient", return_value=client):
            events = asyncio.run(
                collect_events(AdminState.carregar_categorias_admin.fn(state))
            )

        self.assertTrue(client.get_calls[0][0].endswith("/categoria"))
        self.assertEqual(
            client.get_calls[0][1]["headers"],
            {"Authorization": "Bearer admin-token"},
        )
        self.assertEqual(state.categorias_admin, [{"id": 7, "nome": "Proteínas"}])
        self.assertFalse(state.carregando_categorias_admin)
        self.assertEqual(events, [])

    def test_metrics_count_stock_at_five_and_sum_every_non_cancelled_order(self):
        self.assertEqual(
            _admin_low_stock_count(
                [{"estoque": 0}, {"estoque": 5}, {"estoque": 6}]
            ),
            2,
        )
        self.assertEqual(
            _admin_revenue(
                [
                    {"status": "Pago", "total": 20},
                    {"status": "Em Separação", "total": "7.50"},
                    {"status": "Cancelado", "total": 999},
                ]
            ),
            27.5,
        )

    def test_invalid_metric_data_is_not_converted_to_a_success_value(self):
        with self.assertRaises(ValueError):
            _admin_low_stock_count([{"estoque": "indisponível"}])
        with self.assertRaises(ValueError):
            _admin_revenue([{"status": "Pago", "total": "inválido"}])

    def test_order_items_accept_json_lists_and_report_malformed_data(self):
        self.assertEqual(
            _admin_items_summary('[{"nome":"Creatina","quantidade":2}]'),
            "2 × Creatina",
        )
        self.assertEqual(
            _admin_items_summary("{invalid"),
            "Itens indisponíveis (dados inválidos)",
        )
        self.assertEqual(
            _admin_items_summary([{"nome": "Whey"}]),
            "1 × Whey",
        )

    def test_metrics_and_product_search_category_filter_are_derived(self):
        state = SimpleNamespace(
            produtos_admin=[
                {
                    "Nome": "Whey Baunilha",
                    "marca": "Nutri",
                    "categoria_id": 7,
                    "estoque": 5,
                },
                {
                    "Nome": "Creatina",
                    "marca": "Nutri",
                    "categoria_id": "2",
                    "estoque": 20,
                },
            ],
            pedidos_admin=[
                {"status": "Pago", "total": 25},
                {"status": "Cancelado", "total": 100},
            ],
            busca_admin="",
            filtro_categoria_admin="",
            _texto_produto=AdminState._texto_produto,
        )

        self.assertEqual(AdminState.total_produtos_admin.fget(state), 2)
        self.assertEqual(AdminState.estoque_baixo_admin.fget(state), 1)
        self.assertEqual(AdminState.faturamento_total_admin.fget(state), 25)
        self.assertEqual(
            AdminState.produtos_filtrados_admin.fget(state),
            state.produtos_admin,
        )
        state.filtro_categoria_admin = "7"
        self.assertEqual(
            AdminState.produtos_filtrados_admin.fget(state),
            [state.produtos_admin[0]],
        )
        state.filtro_categoria_admin = "2"
        self.assertEqual(
            AdminState.produtos_filtrados_admin.fget(state),
            [state.produtos_admin[1]],
        )
        state.produtos_admin = [{"Nome": "Creatina", "estoque": 0}]
        state.pedidos_admin = [{"status": "Pago", "total": 80}]
        self.assertEqual(AdminState.total_produtos_admin.fget(state), 1)
        self.assertEqual(AdminState.estoque_baixo_admin.fget(state), 1)
        self.assertEqual(AdminState.total_pedidos_admin.fget(state), 1)
        self.assertEqual(AdminState.faturamento_total_admin.fget(state), 80)

    def test_orders_can_be_filtered_by_status(self):
        state = SimpleNamespace(
            pedidos_admin=[
                {"id": 1, "status": "Pago"},
                {"id": 2, "status": "Enviado"},
            ],
            filtro_status_pedido="Enviado",
        )

        self.assertEqual(
            AdminState.pedidos_filtrados_admin.fget(state),
            [{"id": 2, "status": "Enviado"}],
        )

    def test_load_failure_keeps_previous_confirmed_data_and_sets_error(self):
        state = self.state()
        client = MockAsyncClient(
            [
                self.response("produto", [{"id": 1, "estoque": "inválido"}]),
                self.response("categoria", []),
                self.response("pedidos", []),
            ]
        )
        previous_products = state.produtos_admin

        with patch("state.httpx.AsyncClient", return_value=client):
            events = asyncio.run(
                collect_events(AdminState.carregar_dados_admin.fn(state))
            )

        self.assertIs(state.produtos_admin, previous_products)
        self.assertTrue(state.erro_admin)
        self.assertFalse(state.carregando_admin)
        self.assertTrue(events)


class AdminProductPayloadTests(unittest.TestCase):
    def product_form_state(self, product_id=""):
        state = SimpleNamespace(
            token="admin-token",
            role="admin",
            produto_id_edicao=product_id,
            produto_nome="Whey",
            produto_marca="Marca",
            produto_categoria_id="7",
            produto_preco_base="99.90",
            produto_estoque="12",
            produto_objetivo_tags=["Hipertrofia"],
            produto_variacoes=[],
            produto_imagem_url="https://example.test/whey.png",
            produto_descricao="Descrição",
            produto_alertas=[],
            produto_destaque=False,
            produto_imagens_extras=[],
            modal_produto_aberto=True,
            salvando_admin=False,
            erro_admin="",
            _tem_acesso_admin=lambda: True,
            _nega_acesso_admin=lambda: ["denied"],
            _payload_produto_admin=lambda: AdminState._payload_produto_admin(state),
        )
        return state

    def test_product_form_normalizes_exact_xano_payload_fields(self):
        state = SimpleNamespace(
            produto_nome=" Whey ",
            produto_marca=" Marca ",
            produto_categoria_id="7",
            produto_preco_base="99.90",
            produto_estoque="12",
            produto_objetivo_tags=[" Hipertrofia ", ""],
            produto_variacoes=[
                {
                    "sabor": "Baunilha",
                    "tamanho": "900g",
                    "preco": "109.9",
                    "estoque": "4",
                }
            ],
            produto_imagem_url=" https://example.test/whey.png ",
            produto_descricao=" Descrição ",
            produto_alertas=[" Lactose "],
            produto_destaque=True,
            produto_imagens_extras=[" https://example.test/extra.png ", ""],
        )
        self.assertEqual(
            AdminState._payload_produto_admin(state),
            {
                "Nome": "Whey",
                "marca": "Marca",
                "categoria_id": 7,
                "preco_base": 99.9,
                "estoque": 12,
                "objetivo_tag": ["Hipertrofia"],
                "variacoes": [
                    {
                        "sabor": "Baunilha",
                        "tamanho": "900g",
                        "preco": 109.9,
                        "estoque": 4,
                    }
                ],
                "imagem_url": "https://example.test/whey.png",
                "descricao": "Descrição",
                "alertas_restricao": ["Lactose"],
                "destaque": True,
                "imagens_extras": ["https://example.test/extra.png"],
            },
        )

    def test_product_price_accepts_comma_and_stock_zero(self):
        state = self.product_form_state()
        state.produto_categoria_id = "7"
        state.produto_preco_base = "89,90"
        state.produto_estoque = "0"

        payload = AdminState._payload_produto_admin(state)

        self.assertEqual(payload["preco_base"], 89.9)
        self.assertEqual(payload["estoque"], 0)

    def test_opening_new_product_modal_loads_categories_if_missing(self):
        state = SimpleNamespace(
            token="admin-token",
            role="admin",
            categorias_admin=[],
            modal_produto_aberto=False,
            erro_admin="",
            _tem_acesso_admin=lambda: True,
            _nega_acesso_admin=lambda: ["denied"],
        )

        events = asyncio.run(
            collect_events(AdminState.novo_produto_admin.fn(state))
        )

        self.assertTrue(state.modal_produto_aberto)
        self.assertEqual(
            [event.fn.__name__ for event in events],
            ["carregar_categorias_admin"],
        )

    def test_opening_edit_product_modal_loads_categories_if_missing(self):
        state = SimpleNamespace(
            token="admin-token",
            role="admin",
            produtos_admin=[
                {
                    "id": 7,
                    "Nome": "Whey",
                    "categoria_id": 3,
                    "preco_base": 0,
                    "estoque": 0,
                    "objetivo_tag": [],
                    "variacoes": [],
                    "alertas_restricao": [],
                    "imagens_extras": [],
                }
            ],
            categorias_admin=[],
            modal_produto_aberto=False,
            erro_admin="",
            produto_id_edicao="",
            produto_nome="",
            produto_marca="",
            produto_categoria_id="",
            produto_preco_base="",
            produto_estoque="",
            produto_objetivo_tags=[],
            produto_variacoes=[],
            produto_imagem_url="",
            produto_descricao="",
            produto_alertas=[],
            produto_destaque=False,
            produto_imagens_extras=[],
            _tem_acesso_admin=lambda: True,
            _nega_acesso_admin=lambda: ["denied"],
        )

        events = asyncio.run(
            collect_events(AdminState.editar_produto_admin.fn(state, "7"))
        )

        self.assertTrue(state.modal_produto_aberto)
        self.assertEqual(state.produto_preco_base, "0")
        self.assertEqual(state.produto_estoque, "0")
        self.assertEqual(
            [event.fn.__name__ for event in events],
            ["carregar_categorias_admin"],
        )

    def test_product_save_requires_a_selected_category_with_specific_error(self):
        state = self.product_form_state()
        state.produto_categoria_id = ""

        with self.assertRaisesRegex(ValueError, "Selecione uma categoria"):
            AdminState._payload_produto_admin(state)

    def test_create_and_update_product_use_exact_endpoints_and_payload(self):
        payload = {
            "Nome": "Whey",
            "marca": "Marca",
            "categoria_id": 7,
            "preco_base": 99.9,
            "estoque": 12,
            "objetivo_tag": ["Hipertrofia"],
            "variacoes": [],
            "imagem_url": "https://example.test/whey.png",
            "descricao": "Descrição",
            "alertas_restricao": [],
            "destaque": False,
            "imagens_extras": [],
        }
        for product_id, method, endpoint in (
            ("", "POST", "produto"),
            ("42", "PATCH", "produto/42"),
        ):
            with self.subTest(method=method):
                state = self.product_form_state(product_id)
                client = MockAsyncClient([])
                client.response = httpx.Response(
                    200,
                    request=httpx.Request(
                        method,
                        f"https://x8ki-letl-twmt.n7.xano.io/api:vForgZRM/{endpoint}",
                    ),
                    json={},
                )

                with patch("state.httpx.AsyncClient", return_value=client):
                    asyncio.run(
                        collect_events(AdminState.salvar_produto_admin.fn(state))
                    )

                request_method, request_url, request_kwargs = client.request_call
                self.assertEqual(request_method, method)
                self.assertEqual(request_url.rsplit("/api:vForgZRM/", 1)[-1], endpoint)
                self.assertEqual(
                    request_kwargs["headers"],
                    {"Authorization": "Bearer admin-token"},
                )
                self.assertEqual(request_kwargs["json"], payload)

    def test_featured_toggle_updates_xano_and_only_changes_after_success(self):
        product = {
            "id": 8,
            "Nome": "Whey",
            "marca": "Marca",
            "categoria_id": 7,
            "preco_base": 99.9,
            "estoque": 12,
            "objetivo_tag": ["Hipertrofia"],
            "variacoes": [],
            "imagem_url": "https://example.test/whey.png",
            "descricao": "Descrição",
            "alertas_restricao": [],
            "destaque": False,
            "imagens_extras": [],
        }
        state = SimpleNamespace(
            token="admin-token",
            role="admin",
            produtos_admin=[product],
            erro_admin="",
            _tem_acesso_admin=lambda: True,
            _nega_acesso_admin=lambda: ["denied"],
            _payload_produto_from_record=AdminState._payload_produto_from_record,
        )
        client = MockAsyncClient([])
        client.response = httpx.Response(
            200,
            request=httpx.Request(
                "PATCH",
                "https://x8ki-letl-twmt.n7.xano.io/api:vForgZRM/produto/8",
            ),
            json={},
        )

        with patch("state.httpx.AsyncClient", return_value=client):
            events = asyncio.run(
                collect_events(
                    AdminState.alternar_destaque_produto_admin.fn(state, "8")
                )
            )

        self.assertEqual(
            client.request_call[1].rsplit("/api:vForgZRM/", 1)[-1],
            "produto/8",
        )
        self.assertTrue(client.request_call[2]["json"]["destaque"])
        self.assertEqual(state.produtos_admin[0]["destaque"], True)
        self.assertTrue(events)

    def test_failed_featured_toggle_preserves_confirmed_product_value(self):
        product = {
            "id": 8,
            "Nome": "Whey",
            "marca": "Marca",
            "categoria_id": 7,
            "preco_base": 99.9,
            "estoque": 12,
            "objetivo_tag": [],
            "variacoes": [],
            "imagem_url": "",
            "descricao": "",
            "alertas_restricao": [],
            "destaque": False,
            "imagens_extras": [],
        }
        state = SimpleNamespace(
            token="admin-token",
            role="admin",
            produtos_admin=[product],
            erro_admin="",
            _tem_acesso_admin=lambda: True,
            _nega_acesso_admin=lambda: ["denied"],
            _payload_produto_from_record=AdminState._payload_produto_from_record,
        )
        client = MockAsyncClient([])
        client.response = httpx.Response(
            500,
            request=httpx.Request(
                "PATCH",
                "https://x8ki-letl-twmt.n7.xano.io/api:vForgZRM/produto/8",
            ),
            json={"message": "failed"},
        )

        with patch("state.httpx.AsyncClient", return_value=client):
            events = asyncio.run(
                collect_events(
                    AdminState.alternar_destaque_produto_admin.fn(state, "8")
                )
            )

        self.assertFalse(state.produtos_admin[0]["destaque"])
        self.assertTrue(events)


class AdminCategoryAndOrderTests(unittest.TestCase):
    def test_create_and_update_category_send_contract_payload(self):
        for category_id, method, endpoint in (
            ("", "POST", "categoria"),
            ("9", "PATCH", "categoria/9"),
        ):
            with self.subTest(method=method):
                state = SimpleNamespace(
                    token="admin-token",
                    role="admin",
                    categoria_id_edicao=category_id,
                    categoria_nome="Proteínas",
                    categoria_descricao="Produtos proteicos",
                    modal_categoria_aberto=True,
                    erro_admin="",
                    _tem_acesso_admin=lambda: True,
                    _nega_acesso_admin=lambda: ["denied"],
                )
                client = MockAsyncClient([])
                client.response = httpx.Response(
                    200,
                    request=httpx.Request(
                        method,
                        f"https://x8ki-letl-twmt.n7.xano.io/api:vForgZRM/{endpoint}",
                    ),
                    json={},
                )

                with patch("state.httpx.AsyncClient", return_value=client):
                    asyncio.run(
                        collect_events(AdminState.salvar_categoria_admin.fn(state))
                    )

                request_method, request_url, kwargs = client.request_call
                self.assertEqual(request_method, method)
                self.assertTrue(request_url.endswith(f"/{endpoint}"))
                self.assertEqual(
                    kwargs["headers"],
                    {"Authorization": "Bearer admin-token"},
                )
                self.assertEqual(
                    kwargs["json"],
                    {"nome": "Proteínas", "descricao": "Produtos proteicos"},
                )

    def test_cancel_delete_does_not_call_xano_and_success_removes_confirmed_item(self):
        state = SimpleNamespace(
            token="admin-token",
            role="admin",
            exclusao_tipo="produto",
            exclusao_id="4",
            confirmacao_exclusao_aberta=True,
            produtos_admin=[{"id": 4}, {"id": 5}],
            categorias_admin=[],
            erro_admin="",
            _tem_acesso_admin=lambda: True,
            _nega_acesso_admin=lambda: ["denied"],
        )

        AdminState.cancelar_exclusao_admin.fn(state)
        with patch("state.httpx.AsyncClient") as client:
            self.assertFalse(state.confirmacao_exclusao_aberta)
            client.assert_not_called()

        state.exclusao_tipo = "produto"
        state.exclusao_id = "4"
        state.confirmacao_exclusao_aberta = True
        client = MockAsyncClient([])
        client.response = httpx.Response(
            200,
            request=httpx.Request(
                "DELETE",
                "https://x8ki-letl-twmt.n7.xano.io/api:vForgZRM/produto/4",
            ),
        )
        with patch("state.httpx.AsyncClient", return_value=client):
            events = asyncio.run(
                collect_events(AdminState.confirmar_exclusao_admin.fn(state))
            )

        self.assertTrue(client.request_call[1].endswith("/produto/4"))
        self.assertEqual(state.produtos_admin, [{"id": 5}])
        self.assertFalse(state.confirmacao_exclusao_aberta)
        self.assertTrue(events)
        self.assertIn(
            "carregar_dados_admin",
            [event.fn.__name__ for event in events if hasattr(event, "fn")],
        )

    def test_category_deletion_uses_category_endpoint(self):
        state = SimpleNamespace(
            token="admin-token",
            role="admin",
            exclusao_tipo="categoria",
            exclusao_id="9",
            confirmacao_exclusao_aberta=True,
            produtos_admin=[],
            categorias_admin=[{"id": 9}, {"id": 10}],
            erro_admin="",
            _tem_acesso_admin=lambda: True,
            _nega_acesso_admin=lambda: ["denied"],
        )
        client = MockAsyncClient([])
        client.response = httpx.Response(
            200,
            request=httpx.Request(
                "DELETE",
                "https://x8ki-letl-twmt.n7.xano.io/api:vForgZRM/categoria/9",
            ),
        )

        with patch("state.httpx.AsyncClient", return_value=client):
            asyncio.run(
                collect_events(AdminState.confirmar_exclusao_admin.fn(state))
            )

        self.assertTrue(client.request_call[1].endswith("/categoria/9"))
        self.assertEqual(state.categorias_admin, [{"id": 10}])

    def test_order_status_update_uses_allowed_status_and_keeps_confirmed_value_on_error(self):
        for status_code, expected in ((200, "Enviado"), (500, "Pago")):
            with self.subTest(status_code=status_code):
                state = SimpleNamespace(
                    token="admin-token",
                    role="admin",
                    pedidos_admin=[{"id": 15, "status": "Pago"}],
                    erro_admin="",
                    _tem_acesso_admin=lambda: True,
                    _nega_acesso_admin=lambda: ["denied"],
                )
                client = MockAsyncClient([])
                client.response = httpx.Response(
                    status_code,
                    request=httpx.Request(
                        "PATCH",
                        "https://x8ki-letl-twmt.n7.xano.io/api:vForgZRM/pedidos/15",
                    ),
                    json={},
                )

                with patch("state.httpx.AsyncClient", return_value=client):
                    events = asyncio.run(
                        collect_events(
                            AdminState.atualizar_status_pedido_admin.fn(
                                state, "15", "Enviado"
                            )
                        )
                    )

                self.assertEqual(client.request_call[2]["json"], {"status": "Enviado"})
                self.assertEqual(state.pedidos_admin[0]["status"], expected)
                self.assertTrue(events)

    def test_invalid_order_status_is_rejected_without_request(self):
        state = SimpleNamespace(
            token="admin-token",
            role="admin",
            pedidos_admin=[{"id": 15, "status": "Pago"}],
            erro_admin="",
            _tem_acesso_admin=lambda: True,
            _nega_acesso_admin=lambda: ["denied"],
        )

        with patch("state.httpx.AsyncClient") as client:
            events = asyncio.run(
                collect_events(
                    AdminState.atualizar_status_pedido_admin.fn(
                        state, "15", "Not a status"
                    )
                )
            )

        client.assert_not_called()
        self.assertEqual(state.pedidos_admin[0]["status"], "Pago")
        self.assertTrue(events)


class AdminInterfaceTests(unittest.TestCase):
    def test_admin_panel_contains_metrics_and_three_management_tabs(self):
        page = repr(painel_admin_conteudo())

        for text in (
            "Painel Administrativo",
            "Total de Produtos",
            "Estoque Baixo/Zerado",
            "Total de Pedidos",
            "Faturamento Total",
            "Produtos",
            "Categorias",
            "Pedidos",
            "Novo produto",
            "Nova categoria",
        ):
            self.assertIn(text, page)

    def test_admin_cards_have_product_images_spacing_and_standard_action_styles(self):
        page = repr(painel_admin_conteudo())

        for style in (
            "76px",
            "Sem imagem",
            "contain",
            "18px",
            "16px",
            "#262626",
            "#3f3f46",
            "rgba(239, 68, 68, 0.12)",
            "rgba(239, 68, 68, 0.35)",
            "#f87171",
            "rgba(239, 68, 68, 0.22)",
        ):
            self.assertIn(style, page)

    def test_product_dialog_contains_expected_spacing_and_dropdown_layering(self):
        dialog = repr(formulario_produto_admin())

        self.assertIn("14px", dialog)
        self.assertIn("24px", dialog)
        self.assertIn("9999", dialog)
        self.assertIn("popper", dialog)
        self.assertIn("#F59E0B", dialog)
        self.assertIn("#262626", dialog)
        self.assertIn("#3f3f46", dialog)


if __name__ == "__main__":
    unittest.main()

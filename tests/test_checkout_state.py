import asyncio
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import httpx
import requests

from projeto_suplementos.projeto_suplementos import (
    app,
    checkout_field,
    checkout_page,
    container_enderecos_salvos,
)
from state import CheckoutState, _cart_totals


async def collect_events(async_event):
    return [event async for event in async_event]


def cep_state(**overrides):
    values = {
        "cep": "",
        "rua": "Rua preenchida",
        "numero": "42",
        "complemento": "Casa",
        "bairro": "Centro",
        "cidade": "Cidade manual",
        "estado": "SP",
    }
    values.update(overrides)
    return SimpleNamespace(**values)


class MockAsyncClient:
    def __init__(self, response, post_responses=None):
        self.response = response
        self.post_responses = list(post_responses or [])
        self.get_calls = []
        self.post_calls = []

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_value, traceback):
        return False

    async def get(self, url, **kwargs):
        self.get_calls.append((url, kwargs))
        return self.response

    async def post(self, url, **kwargs):
        self.post_calls.append((url, kwargs))
        if self.post_responses:
            return self.post_responses.pop(0)
        return self.response


def saved_address_state(**overrides):
    values = {
        "cep": "01310-100",
        "rua": "Avenida Paulista",
        "numero": "1000",
        "complemento": "Apto 10",
        "bairro": "Bela Vista",
        "cidade": "São Paulo",
        "estado": "SP",
        "token": "test-token",
        "user_id": "user-42",
        "enderecos_salvos": [],
    }
    values.update(overrides)
    state = SimpleNamespace(**values)
    state._validar_endereco = lambda: CheckoutState._validar_endereco(state)
    return state


def checkout_finalization_state(**overrides):
    values = {
        "cep": "01310-100",
        "rua": "Avenida Paulista",
        "numero": "1000",
        "complemento": "Apto 10",
        "bairro": "Bela Vista",
        "cidade": "São Paulo",
        "estado": "SP",
        "token": "test-token",
        "cpf": "57125107826",
        "processando_pedido": False,
        "pedido_cobranca_id": 0,
        "pix_qr_code": "",
        "pix_payload": "",
        "invoice_url": "",
        "valor_cobranca_formatado": "",
        "pix_copiado": False,
        "modal_pagamento_aberto": False,
        "metodo_pagamento": "pix",
        "frete_modalidade": "economico",
        "subtotal": 51.0,
        "valor_desconto_pix": 2.55,
        "valor_total": 66.45,
        "carrinho": [
            {
                "id": 7,
                "nome": "Creatina",
                "preco_unitario": "25.50",
                "quantidade": 2,
                "variacao": {"nome": "300g"},
            }
        ],
        "variacoes_selecionadas": {"7": "0"},
        "mensagem_carrinho": "",
        "carrinho_erro": False,
    }
    values.update(overrides)
    state = SimpleNamespace(**values)
    state._validar_endereco = lambda: CheckoutState._validar_endereco(state)
    return state


class CheckoutStateTests(unittest.TestCase):
    def test_address_fields_and_payment_have_expected_initial_values(self):
        fields = CheckoutState.__fields__

        self.assertEqual(fields["cep"].default, "")
        self.assertEqual(fields["rua"].default, "")
        self.assertEqual(fields["numero"].default, "")
        self.assertEqual(fields["complemento"].default, "")
        self.assertEqual(fields["bairro"].default, "")
        self.assertEqual(fields["cidade"].default, "")
        self.assertEqual(fields["estado"].default, "")
        self.assertFalse(fields["salvar_endereco"].default)
        self.assertEqual(fields["metodo_pagamento"].default, "cartao")

    def test_subtotal_and_shipping_are_derived_from_cart(self):
        state = SimpleNamespace(
            carrinho=[
                {"preco_unitario": "25.50", "quantidade": 2},
                {"preco_unitario": "10.00", "quantidade": 1},
            ],
            frete_modalidade="economico",
        )

        subtotal = CheckoutState.__dict__["subtotal"].fget(state)
        shipping = CheckoutState.__dict__["frete"].fget(state)

        self.assertEqual(subtotal, 61.0)
        self.assertEqual(shipping, 18.0)

    def test_payment_computed_values_discount_only_pix_subtotal(self):
        state = SimpleNamespace(
            metodo_pagamento="cartao",
            subtotal=100.0,
            frete=18.0,
        )

        CheckoutState.selecionar_metodo_pagamento.fn(state, "pix")
        pix_discount = CheckoutState.__dict__["valor_desconto_pix"].fget(state)
        pix_total = CheckoutState.__dict__["valor_total"].fget(
            SimpleNamespace(
                subtotal=state.subtotal,
                frete=state.frete,
                valor_desconto_pix=pix_discount,
            )
        )

        CheckoutState.selecionar_metodo_pagamento.fn(state, "cartao")
        card_discount = CheckoutState.__dict__["valor_desconto_pix"].fget(state)
        card_total = CheckoutState.__dict__["valor_total"].fget(
            SimpleNamespace(
                subtotal=state.subtotal,
                frete=state.frete,
                valor_desconto_pix=card_discount,
            )
        )

        self.assertEqual(state.metodo_pagamento, "cartao")
        self.assertEqual(pix_discount, 5.0)
        self.assertEqual(card_discount, 0.0)
        self.assertEqual(pix_total, 113.0)
        self.assertEqual(card_total, 118.0)

        page = repr(checkout_page().children[0])
        self.assertIn("selecionar_metodo_pagamento", page)
        self.assertIn("Desconto (5% PIX)", page)
        self.assertIn("valor_desconto_pix_formatado", page)

    def test_finalization_registers_order_before_clearing_cart(self):
        state = checkout_finalization_state()
        order_response = SimpleNamespace(
            status_code=200,
            json=lambda: {"id": 42},
        )
        charge_response = SimpleNamespace(
            status_code=200,
            json=lambda: {
                "pix_qr_code": "aGVsbG8=",
                "pix_payload": "000201payload",
                "invoice_url": "https://example.test/invoice",
            },
        )
        client = MockAsyncClient(None, [order_response, charge_response])

        with patch("state.httpx.AsyncClient", return_value=client):
            events = asyncio.run(
                collect_events(CheckoutState.finalizar_pedido.fn(state))
            )

        self.assertEqual(state.carrinho, [])
        self.assertEqual(state.variacoes_selecionadas, {})
        self.assertEqual(state.mensagem_carrinho, "")
        self.assertFalse(state.carrinho_erro)
        self.assertTrue(state.modal_pagamento_aberto)
        self.assertEqual(state.pedido_cobranca_id, 42)
        self.assertEqual(state.pix_payload, "000201payload")
        self.assertEqual(
            state.pix_qr_code,
            "data:image/png;base64,aGVsbG8=",
        )
        self.assertEqual(len(client.post_calls), 2)
        url, request = client.post_calls[0]
        self.assertEqual(
            url,
            "https://x8ki-letl-twmt.n7.xano.io/api:vForgZRM/pedidos",
        )
        self.assertEqual(
            request["headers"],
            {"Authorization": "Bearer test-token"},
        )
        self.assertEqual(request["json"]["forma_pagamento"], "pix")
        self.assertEqual(request["json"]["subtotal"], 51.0)
        self.assertEqual(request["json"]["desconto_pix"], 2.55)
        self.assertEqual(request["json"]["total"], 66.45)
        self.assertEqual(
            request["json"]["itens_json"],
            [
                {
                    "id": 7,
                    "nome": "Creatina",
                    "variacao": {"nome": "300g"},
                    "quantidade": 2,
                    "preco_unitario": "25.50",
                }
            ],
        )
        charge_url, charge_request = client.post_calls[1]
        self.assertEqual(
            charge_url,
            "https://x8ki-letl-twmt.n7.xano.io/api:vForgZRM/pedidos/cobrar",
        )
        self.assertEqual(
            charge_request["headers"],
            {"Authorization": "Bearer test-token"},
        )
        self.assertEqual(
            charge_request["json"],
            {"pedido_id": 42, "cpf": "57125107826"},
        )

    def test_finalization_error_preserves_cart_and_checkout(self):
        state = checkout_finalization_state()
        cart = list(state.carrinho)
        variations = dict(state.variacoes_selecionadas)
        order_response = SimpleNamespace(status_code=200, json=lambda: {"id": 42})
        charge_response = SimpleNamespace(
            status_code=400,
            json=lambda: {"message": "Pedido inválido"},
        )
        client = MockAsyncClient(None, [order_response, charge_response])

        with patch("state.httpx.AsyncClient", return_value=client):
            events = asyncio.run(
                collect_events(CheckoutState.finalizar_pedido.fn(state))
            )

        self.assertEqual(state.carrinho, cart)
        self.assertEqual(state.variacoes_selecionadas, variations)
        self.assertEqual(state.rua, "Avenida Paulista")
        self.assertIn("Pedido inválido", repr(events))
        self.assertEqual(len(client.post_calls), 2)
        self.assertIn("/pedidos/cobrar", client.post_calls[1][0])

    def test_finalization_with_missing_address_keeps_cart_and_reports_error(self):
        cart = [{"id": 7, "quantidade": 2}]
        selected_variations = {"7": "0"}
        state = checkout_finalization_state(
            numero="",
            carrinho=cart,
            variacoes_selecionadas=selected_variations,
        )

        events = asyncio.run(
            collect_events(CheckoutState.finalizar_pedido.fn(state))
        )

        self.assertEqual(state.carrinho, cart)
        self.assertEqual(state.variacoes_selecionadas, selected_variations)
        self.assertIn("número", repr(events))
        self.assertNotIn("Pedido finalizado!", repr(events))

    def test_cart_totals_remain_zero_for_empty_cart(self):
        self.assertEqual(
            _cart_totals([], "economico"),
            (0, 0, 0),
        )

    def test_checkout_route_loads_auth_and_address_data_and_guards_form(self):
        page = app._unevaluated_pages["checkout"]
        checkout_component = checkout_page()
        auth_condition = checkout_component.children[0].children[0]

        self.assertEqual(page.route, "checkout")
        self.assertEqual(
            [handler.fn.__name__ for handler in page.on_load],
            ["check_session", "carregar_enderecos"],
        )
        self.assertIn("is_logged_in", str(auth_condition.cond))
        self.assertIn("Checkout", repr(auth_condition.children[0]))
        self.assertIn("Acesso restrito", repr(auth_condition.children[1]))

    def test_checkout_form_fields_saved_addresses_and_responsive_layout(self):
        disabled_input = checkout_field(
            "E-mail",
            "user@example.com",
            "seu@email.com",
            is_disabled=True,
        ).children[1]
        self.assertEqual(str(disabled_input.disabled), "true")
        self.assertIsNone(disabled_input.on_change)

        page = repr(checkout_page().children[0])
        self.assertIn("buscar_cep", page)
        self.assertIn("onBlur", page)
        self.assertIn("atualizar_rua", page)
        self.assertIn("atualizar_numero", page)
        self.assertIn("atualizar_complemento", page)
        self.assertIn("atualizar_bairro", page)
        self.assertIn("atualizar_cidade", page)
        self.assertIn("atualizar_estado", page)
        self.assertIn("Salvar este ", page)
        self.assertIn("salvar_endereco_bd", page)
        self.assertIn("initial", page)
        self.assertIn("1.25fr 0.75fr", page)

        saved_addresses = repr(container_enderecos_salvos())
        self.assertIn("Nenhum endere", saved_addresses)
        self.assertIn("selecionar_endereco", saved_addresses)
        for field in ("rua", "numero", "bairro", "cidade", "estado", "cep"):
            self.assertIn(field, saved_addresses)

    def test_valid_cep_fills_address_fields(self):
        state = cep_state()
        response = SimpleNamespace(
            status_code=200,
            json=lambda: {
                "logradouro": "Rua Nova",
                "bairro": "Bairro Novo",
                "localidade": "Cidade Nova",
                "uf": "RJ",
                "complemento": "",
            },
        )

        with patch("state.requests.get", return_value=response) as get:
            events = asyncio.run(
                collect_events(CheckoutState.buscar_cep.fn(state, "20000-000"))
            )

        get.assert_called_once_with(
            "https://viacep.com.br/ws/20000000/json/",
            timeout=10,
        )
        self.assertEqual(state.cep, "20000000")
        self.assertEqual(state.rua, "Rua Nova")
        self.assertEqual(state.bairro, "Bairro Novo")
        self.assertEqual(state.cidade, "Cidade Nova")
        self.assertEqual(state.estado, "RJ")
        self.assertEqual(state.complemento, "Casa")
        self.assertTrue(events)

    def test_invalid_cep_does_not_make_request_or_clear_manual_fields(self):
        state = cep_state()

        with patch("state.requests.get") as get:
            events = asyncio.run(
                collect_events(CheckoutState.buscar_cep.fn(state, "12-34"))
            )

        get.assert_not_called()
        self.assertEqual(state.cep, "1234")
        self.assertEqual(state.rua, "Rua preenchida")
        self.assertEqual(state.bairro, "Centro")
        self.assertTrue(events)

    def test_nonexistent_cep_preserves_manual_fields(self):
        state = cep_state()
        response = SimpleNamespace(
            status_code=200,
            json=lambda: {"erro": True},
        )

        with patch("state.requests.get", return_value=response):
            events = asyncio.run(
                collect_events(
                    CheckoutState.buscar_cep.fn(state, "20000000")
                )
            )

        self.assertEqual(state.rua, "Rua preenchida")
        self.assertEqual(state.bairro, "Centro")
        self.assertEqual(state.cidade, "Cidade manual")
        self.assertEqual(state.estado, "SP")
        self.assertTrue(events)

    def test_malformed_cep_response_preserves_manual_fields(self):
        state = cep_state()
        response = SimpleNamespace(
            status_code=200,
            json=lambda: (_ for _ in ()).throw(ValueError("invalid json")),
        )

        with patch("state.requests.get", return_value=response):
            events = asyncio.run(
                collect_events(
                    CheckoutState.buscar_cep.fn(state, "20000000")
                )
            )

        self.assertEqual(state.rua, "Rua preenchida")
        self.assertEqual(state.bairro, "Centro")
        self.assertEqual(state.cidade, "Cidade manual")
        self.assertTrue(events)

    def test_network_failure_preserves_manual_fields(self):
        state = cep_state()

        with patch(
            "state.requests.get",
            side_effect=requests.Timeout("timed out"),
        ):
            events = asyncio.run(
                collect_events(
                    CheckoutState.buscar_cep.fn(state, "20000000")
                )
            )

        self.assertEqual(state.rua, "Rua preenchida")
        self.assertEqual(state.bairro, "Centro")
        self.assertEqual(state.cidade, "Cidade manual")
        self.assertTrue(events)

    def test_load_saved_addresses_sends_bearer_token(self):
        addresses = [
            {
                "cep": "01310-100",
                "rua": "Avenida Paulista",
                "numero": "1000",
            }
        ]
        response = SimpleNamespace(
            raise_for_status=lambda: None,
            json=lambda: addresses,
        )
        client = MockAsyncClient(response)
        state = saved_address_state()

        with patch("state.httpx.AsyncClient", return_value=client):
            events = asyncio.run(
                collect_events(CheckoutState.carregar_enderecos.fn(state))
            )

        self.assertEqual(events, [])
        self.assertEqual(state.enderecos_salvos, addresses)
        self.assertEqual(
            client.get_calls,
            [
                (
                    "https://x8ki-letl-twmt.n7.xano.io/api:vForgZRM/enderecos",
                    {"headers": {"Authorization": "Bearer test-token"}},
                )
            ],
        )

    def test_load_saved_addresses_without_token_clears_list_without_request(self):
        client = MockAsyncClient(SimpleNamespace())
        state = saved_address_state(
            token=" ",
            enderecos_salvos=[{"rua": "Endereço antigo"}],
        )

        with patch("state.httpx.AsyncClient", return_value=client):
            events = asyncio.run(
                collect_events(CheckoutState.carregar_enderecos.fn(state))
            )

        self.assertEqual(events, [])
        self.assertEqual(state.enderecos_salvos, [])
        self.assertEqual(client.get_calls, [])

    def test_load_saved_addresses_empty_response_shows_empty_list(self):
        response = SimpleNamespace(
            raise_for_status=lambda: None,
            json=lambda: [],
        )
        client = MockAsyncClient(response)
        state = saved_address_state(
            enderecos_salvos=[{"rua": "Endereço antigo"}]
        )

        with patch("state.httpx.AsyncClient", return_value=client):
            events = asyncio.run(
                collect_events(CheckoutState.carregar_enderecos.fn(state))
            )

        self.assertEqual(events, [])
        self.assertEqual(state.enderecos_salvos, [])

    def test_load_saved_addresses_rejects_non_list_response(self):
        response = SimpleNamespace(
            raise_for_status=lambda: None,
            json=lambda: {"items": [{"rua": "Rua"}]},
        )
        client = MockAsyncClient(response)
        state = saved_address_state(
            enderecos_salvos=[{"rua": "Endereço antigo"}]
        )

        with patch("state.httpx.AsyncClient", return_value=client):
            events = asyncio.run(
                collect_events(CheckoutState.carregar_enderecos.fn(state))
            )

        self.assertTrue(events)
        self.assertEqual(state.enderecos_salvos, [])

    def test_load_saved_addresses_http_error_keeps_manual_form_available(self):
        request = httpx.Request(
            "GET",
            "https://x8ki-letl-twmt.n7.xano.io/api:vForgZRM/enderecos",
        )
        response = httpx.Response(500, request=request)
        client = MockAsyncClient(response)
        state = saved_address_state(rua="Rua digitada")

        with patch("state.httpx.AsyncClient", return_value=client):
            events = asyncio.run(
                collect_events(CheckoutState.carregar_enderecos.fn(state))
            )

        self.assertTrue(events)
        self.assertEqual(state.enderecos_salvos, [])
        self.assertEqual(state.rua, "Rua digitada")

    def test_select_saved_address_copies_all_address_fields(self):
        state = saved_address_state()
        address = {
            "cep": "20000-000",
            "rua": "Rua Nova",
            "numero": 55,
            "complemento": "Casa",
            "bairro": "Centro",
            "cidade": "Rio de Janeiro",
            "estado": "RJ",
        }

        CheckoutState.selecionar_endereco.fn(state, address)

        self.assertEqual(state.cep, "20000-000")
        self.assertEqual(state.rua, "Rua Nova")
        self.assertEqual(state.numero, "55")
        self.assertEqual(state.complemento, "Casa")
        self.assertEqual(state.bairro, "Centro")
        self.assertEqual(state.cidade, "Rio de Janeiro")
        self.assertEqual(state.estado, "RJ")

    def test_save_address_posts_complete_payload_with_user_and_bearer(self):
        response = SimpleNamespace(is_success=True, status_code=201)
        client = MockAsyncClient(response)
        state = saved_address_state()

        with patch("state.httpx.AsyncClient", return_value=client):
            events = asyncio.run(
                collect_events(CheckoutState.salvar_endereco_bd.fn(state))
            )

        self.assertEqual(len(client.post_calls), 1)
        url, kwargs = client.post_calls[0]
        self.assertEqual(
            url,
            "https://x8ki-letl-twmt.n7.xano.io/api:vForgZRM/enderecos",
        )
        self.assertEqual(
            kwargs["json"],
            {
                "user_id": "user-42",
                "cep": "01310-100",
                "rua": "Avenida Paulista",
                "numero": "1000",
                "complemento": "Apto 10",
                "bairro": "Bela Vista",
                "cidade": "São Paulo",
                "estado": "SP",
            },
        )
        self.assertEqual(
            kwargs["headers"],
            {"Authorization": "Bearer test-token"},
        )
        self.assertTrue(events)

    def test_save_address_http_failure_preserves_form_state(self):
        response = SimpleNamespace(is_success=False, status_code=500)
        client = MockAsyncClient(response)
        state = saved_address_state()
        original_address = {
            field: getattr(state, field)
            for field in (
                "cep",
                "rua",
                "numero",
                "complemento",
                "bairro",
                "cidade",
                "estado",
            )
        }

        with patch("state.httpx.AsyncClient", return_value=client):
            events = asyncio.run(
                collect_events(CheckoutState.salvar_endereco_bd.fn(state))
            )

        self.assertTrue(events)
        self.assertEqual(
            {
                field: getattr(state, field)
                for field in original_address
            },
            original_address,
        )


if __name__ == "__main__":
    unittest.main()
import asyncio
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import httpx

from projeto_suplementos.projeto_suplementos import (
    aba_pedidos_conta,
    app,
)
from state import AccountState


async def collect_events(async_event):
    return [event async for event in async_event]


class MockAsyncClient:
    def __init__(self, response):
        self.response = response
        self.get_calls = []

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_value, traceback):
        return False

    async def get(self, url, **kwargs):
        self.get_calls.append((url, kwargs))
        return self.response


class OrdersStateTests(unittest.TestCase):
    def account_state(self):
        return SimpleNamespace(
            token="test-token",
            pedidos=[],
            carregando_pedidos=False,
            erro_carregamento_pedidos=False,
        )

    def response(self, status_code, payload):
        response = httpx.Response(
            status_code,
            request=httpx.Request(
                "GET",
                "https://x8ki-letl-twmt.n7.xano.io/api:vForgZRM/pedidos",
            ),
            json=payload,
        )
        return response

    def test_load_orders_accepts_empty_list(self):
        state = self.account_state()
        client = MockAsyncClient(self.response(200, []))

        with patch("state.httpx.AsyncClient", return_value=client):
            events = asyncio.run(
                collect_events(AccountState.carregar_pedidos.fn(state))
            )

        self.assertEqual(state.pedidos, [])
        self.assertFalse(state.erro_carregamento_pedidos)
        self.assertFalse(state.carregando_pedidos)
        self.assertEqual(events, [])
        self.assertEqual(
            client.get_calls[0][1]["headers"],
            {"Authorization": "Bearer test-token"},
        )

    def test_load_orders_normalizes_order_for_account_history(self):
        state = self.account_state()
        payload = [
            {
                "id": 42,
                "created_at": "2026-01-15",
                "forma_pagamento": "pix",
                "endereco_resumo": "Rua Um, 10 - Centro",
                "itens_json": [
                    {"nome": "Creatina", "quantidade": 2},
                ],
                "total": 123.45,
            }
        ]
        client = MockAsyncClient(self.response(200, payload))

        with patch("state.httpx.AsyncClient", return_value=client):
            events = asyncio.run(
                collect_events(AccountState.carregar_pedidos.fn(state))
            )

        self.assertEqual(state.pedidos[0]["id_exibicao"], "42")
        self.assertEqual(state.pedidos[0]["data_exibicao"], "2026-01-15")
        self.assertEqual(
            state.pedidos[0]["status_exibicao"],
            "Aguardando Pagamento",
        )
        self.assertEqual(state.pedidos[0]["itens_resumo"], "2 × Creatina")
        self.assertEqual(state.pedidos[0]["total_formatado"], "R$ 123,45")
        self.assertEqual(state.pedidos[0]["invoice_url"], "")
        self.assertFalse(state.pedidos[0]["pode_pagar"])
        self.assertEqual(events, [])

    def test_load_orders_allows_payment_only_for_pending_invoice(self):
        state = self.account_state()
        payload = [
            {
                "id": 42,
                "status": "pendente",
                "invoice_url": "https://example.test/pending",
                "itens_json": [],
                "total": 123.45,
            },
            {
                "id": 43,
                "status": "pago",
                "invoice_url": "https://example.test/paid",
                "itens_json": [],
                "total": 123.45,
            },
            {
                "id": 44,
                "status": "pendente",
                "invoice_url": None,
                "itens_json": [],
                "total": 123.45,
            },
        ]
        client = MockAsyncClient(self.response(200, payload))

        with patch("state.httpx.AsyncClient", return_value=client):
            asyncio.run(
                collect_events(AccountState.carregar_pedidos.fn(state))
            )

        self.assertEqual(
            state.pedidos[0]["invoice_url"],
            "https://example.test/pending",
        )
        self.assertTrue(state.pedidos[0]["pode_pagar"])
        self.assertFalse(state.pedidos[1]["pode_pagar"])
        self.assertEqual(state.pedidos[2]["invoice_url"], "")
        self.assertFalse(state.pedidos[2]["pode_pagar"])

    def test_load_orders_http_error_is_not_empty_success(self):
        state = self.account_state()
        client = MockAsyncClient(self.response(500, {"message": "erro"}))

        with patch("state.httpx.AsyncClient", return_value=client):
            events = asyncio.run(
                collect_events(AccountState.carregar_pedidos.fn(state))
            )

        self.assertEqual(state.pedidos, [])
        self.assertTrue(state.erro_carregamento_pedidos)
        self.assertFalse(state.carregando_pedidos)
        self.assertTrue(events)

    def test_load_orders_invalid_payload_is_reported(self):
        state = self.account_state()
        client = MockAsyncClient(self.response(200, {"orders": []}))

        with patch("state.httpx.AsyncClient", return_value=client):
            events = asyncio.run(
                collect_events(AccountState.carregar_pedidos.fn(state))
            )

        self.assertEqual(state.pedidos, [])
        self.assertTrue(state.erro_carregamento_pedidos)
        self.assertTrue(events)

    def test_account_route_loads_addresses_and_orders(self):
        page = app._unevaluated_pages["conta"]

        self.assertEqual(
            [handler.fn.__name__ for handler in page.on_load],
            ["check_session", "carregar_enderecos", "carregar_pedidos"],
        )

    def test_orders_tab_contains_empty_and_order_history_content(self):
        page = repr(aba_pedidos_conta())

        self.assertIn("nenhum pedido.", page)
        self.assertIn("status_exibicao", page)
        self.assertIn("Entrega:", page)
        self.assertIn("total_formatado", page)
        self.assertIn("Pagar fatura", page)
        self.assertIn("invoice_url", page)


if __name__ == "__main__":
    unittest.main()

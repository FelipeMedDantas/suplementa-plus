import asyncio
import unittest
from types import SimpleNamespace

from state import AuthState


def checkout_state(*, cart, logged_in):
    return SimpleNamespace(
        carrinho=cart,
        variacoes_selecionadas={"7": "0"},
        checkout_mensagem="",
        mensagem_carrinho="",
        carrinho_erro=False,
        is_logged_in=logged_in,
        show_modal=False,
        auth_error="",
        auth_message="",
        password="",
        confirm_password="",
        is_login_view=True,
        _limpar_formulario_auth=lambda: None,
    )


async def run_checkout(state):
    return [
        event async for event in AuthState.iniciar_checkout.fn(state)
    ]


class CheckoutProtectionTests(unittest.TestCase):
    def test_empty_cart_shows_validation_without_authentication_events(self):
        state = checkout_state(cart=[], logged_in=False)
        selected_variations = dict(state.variacoes_selecionadas)

        events = asyncio.run(run_checkout(state))

        self.assertEqual(events, [])
        self.assertEqual(state.mensagem_carrinho,
                         "Adicione pelo menos um item antes de finalizar.")
        self.assertTrue(state.carrinho_erro)
        self.assertFalse(state.show_modal)
        self.assertEqual(state.carrinho, [])
        self.assertEqual(state.variacoes_selecionadas, selected_variations)

    def test_guest_keeps_cart_and_queues_modal_then_warning(self):
        cart = [{"id": 7, "quantidade": 2}]
        state = checkout_state(cart=cart, logged_in=False)
        selected_variations = dict(state.variacoes_selecionadas)

        events = asyncio.run(run_checkout(state))

        self.assertEqual(state.carrinho, cart)
        self.assertEqual(state.variacoes_selecionadas, selected_variations)
        self.assertEqual(state.mensagem_carrinho, "")
        self.assertFalse(state.carrinho_erro)
        self.assertEqual(events[0], AuthState.toggle_modal)
        self.assertIn("warning", repr(events[1].args))
        self.assertIn("finalizar a compra", repr(events[1].args))

    def test_authenticated_user_keeps_cart_and_redirects_to_checkout(self):
        cart = [{"id": 7, "quantidade": 2}]
        state = checkout_state(cart=cart, logged_in=True)
        selected_variations = dict(state.variacoes_selecionadas)

        events = asyncio.run(run_checkout(state))

        self.assertEqual(state.carrinho, cart)
        self.assertEqual(state.variacoes_selecionadas, selected_variations)
        self.assertEqual(len(events), 1)
        self.assertIn("_redirect", repr(events[0].handler))
        self.assertIn("/checkout", repr(events[0].args))


if __name__ == "__main__":
    unittest.main()

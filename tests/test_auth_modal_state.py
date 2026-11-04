import unittest
from types import SimpleNamespace
from unittest.mock import patch

from state import AuthState


class AuthModalStateTests(unittest.TestCase):
    def test_login_success_yields_toast_after_accepting_token(self):
        state = SimpleNamespace(
            auth_error="",
            auth_message="",
            email="ana@example.com",
            password="secret",
            confirm_password="secret",
            token="",
            nome="",
            role="",
            show_modal=True,
            is_login_view=False,
        )
        response = SimpleNamespace(
            ok=True,
            status_code=200,
            json=lambda: {
                "authToken": "token-value",
                "user": {
                    "email": "ana@example.com",
                    "name": "Ana",
                    "role": "cliente",
                },
            },
        )

        with patch("state.requests.post", return_value=response):
            events = list(AuthState.login.fn(state))

        self.assertEqual(len(events), 1)
        self.assertEqual(state.token, "token-value")
        self.assertFalse(state.show_modal)
        self.assertEqual(state.password, "")
        self.assertEqual(state.nome, "Ana")

    def test_login_without_valid_token_does_not_yield_success_toast(self):
        state = SimpleNamespace(
            auth_error="",
            auth_message="",
            email="ana@example.com",
            password="secret",
            confirm_password="secret",
            token="",
            nome="",
            role="",
            show_modal=True,
            is_login_view=True,
        )
        response = SimpleNamespace(
            ok=True,
            status_code=200,
            json=lambda: {"user": {"email": "ana@example.com"}},
        )

        with patch("state.requests.post", return_value=response):
            events = list(AuthState.login.fn(state))

        self.assertEqual(events, [])
        self.assertIn("token válido", state.auth_error)
        self.assertTrue(state.show_modal)

    def test_toggle_modal_opens_and_cleans_up_on_close(self):
        state = SimpleNamespace(
            show_modal=False,
            password="secret",
            confirm_password="secret",
            auth_error="old error",
            auth_message="old message",
            is_login_view=False,
        )
        state._limpar_formulario_auth = lambda: AuthState._limpar_formulario_auth(
            state
        )

        AuthState.toggle_modal.fn(state)
        self.assertTrue(state.show_modal)

        AuthState.toggle_modal.fn(state)
        self.assertFalse(state.show_modal)
        self.assertEqual(state.password, "")
        self.assertEqual(state.confirm_password, "")
        self.assertEqual(state.auth_error, "")
        self.assertEqual(state.auth_message, "")
        self.assertTrue(state.is_login_view)

    def test_signup_rejects_mismatched_passwords_without_request(self):
        state = SimpleNamespace(
            nome="Ana",
            email="ana@example.com",
            password="secret-1",
            confirm_password="secret-2",
            auth_error="",
            auth_message="",
        )

        with patch("state.requests.post") as post:
            AuthState.signup.fn(state)

        post.assert_not_called()
        self.assertEqual(state.auth_error, "As senhas não coincidem")

    def test_signup_requires_name_without_request(self):
        state = SimpleNamespace(
            nome=" ",
            email="ana@example.com",
            password="secret",
            confirm_password="secret",
            auth_error="",
            auth_message="",
        )

        with patch("state.requests.post") as post:
            AuthState.signup.fn(state)

        post.assert_not_called()
        self.assertEqual(state.auth_error, "Informe seu nome para criar a conta.")

    def test_signup_sends_name_and_customer_role(self):
        state = SimpleNamespace(
            nome=" Ana ",
            email=" ana@example.com ",
            password="secret",
            confirm_password="secret",
            auth_error="",
            auth_message="",
            is_login_view=False,
        )
        response = SimpleNamespace(ok=True, status_code=200)

        with patch("state.requests.post", return_value=response) as post:
            AuthState.signup.fn(state)

        self.assertEqual(
            post.call_args.kwargs["json"],
            {
                "name": "Ana",
                "email": "ana@example.com",
                "password": "secret",
                "role": "cliente",
            },
        )
        self.assertEqual(state.password, "")
        self.assertEqual(state.confirm_password, "")
        self.assertTrue(state.is_login_view)
        self.assertIn("Conta criada com sucesso", state.auth_message)


if __name__ == "__main__":
    unittest.main()

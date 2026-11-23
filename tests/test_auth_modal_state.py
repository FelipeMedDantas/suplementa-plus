import unittest
from types import SimpleNamespace
from unittest.mock import patch

from state import AuthState, _auth_role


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
                    "role": "user",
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
        self.assertEqual(state.role, "user")

    def test_login_preserves_admin_role_from_xano(self):
        state = SimpleNamespace(
            auth_error="",
            auth_message="",
            email="admin@example.com",
            password="secret",
            confirm_password="",
            token="",
            nome="",
            role="",
            show_modal=True,
            is_login_view=True,
        )
        response = SimpleNamespace(
            ok=True,
            status_code=200,
            json=lambda: {
                "authToken": "admin-token",
                "user": {
                    "email": "admin@example.com",
                    "role": "admin",
                },
            },
        )

        with patch("state.requests.post", return_value=response):
            list(AuthState.login.fn(state))

        self.assertEqual(state.role, "admin")

    def test_unknown_role_is_not_authorized(self):
        self.assertEqual(_auth_role({"role": "cliente"}), "")
        self.assertEqual(_auth_role({"role": "owner"}), "")
        self.assertEqual(_auth_role({"role": None}), "")
        self.assertEqual(
            AuthState.user_role.fget(SimpleNamespace(role="admin")),
            "admin",
        )

    def test_session_loads_role_from_auth_me(self):
        state = SimpleNamespace(
            auth_error="",
            auth_message="",
            token="valid-token",
            user_id="",
            email="old@example.com",
            nome="",
            role="",
        )
        response = SimpleNamespace(
            status_code=200,
            ok=True,
            json=lambda: {
                "user": {
                    "id": 5,
                    "email": "admin@example.com",
                    "name": "Admin",
                    "role": "admin",
                }
            },
        )

        with patch("state.requests.get", return_value=response) as get:
            AuthState.check_session.fn(state)

        self.assertEqual(state.role, "admin")
        self.assertEqual(state.nome, "Admin")
        self.assertEqual(state.email, "admin@example.com")
        self.assertEqual(
            get.call_args.kwargs["headers"],
            {"Authorization": "Bearer valid-token"},
        )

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

    def test_signup_sends_name_and_user_role(self):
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
                "role": "user",
            },
        )
        self.assertEqual(state.password, "")
        self.assertEqual(state.confirm_password, "")
        self.assertTrue(state.is_login_view)
        self.assertIn("Conta criada com sucesso", state.auth_message)


if __name__ == "__main__":
    unittest.main()

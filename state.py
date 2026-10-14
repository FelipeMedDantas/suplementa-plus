from decimal import Decimal, InvalidOperation
from typing import Any

import reflex as rx
import requests


def product_name(product: dict[str, Any]) -> str:
    return str(product.get("nome") or product.get("Nome") or "Produto sem nome")


def _positive_stock(product: dict[str, Any]) -> bool:
    try:
        stock = Decimal(str(product.get("estoque", "")))
    except (InvalidOperation, ValueError):
        return False
    return stock.is_finite() and stock > 0


def _objective_for_product(product: dict[str, Any]) -> str:
    objective = product.get("objetivo_tag")
    if isinstance(objective, str) and objective.strip():
        return objective.strip()
    return ""


def available_objectives(products: list[dict[str, Any]]) -> list[str]:
    objectives: list[str] = []
    for product in products:
        if not _positive_stock(product):
            continue
        objective = _objective_for_product(product)
        if objective and objective not in objectives:
            objectives.append(objective)
    return objectives


def _parse_budget(value: str) -> Decimal:
    try:
        budget = Decimal(value.strip())
    except (InvalidOperation, ValueError, AttributeError):
        raise ValueError("Informe um orçamento numérico válido.")
    if not budget.is_finite() or budget <= 0:
        raise ValueError("O orçamento deve ser maior que zero.")
    return budget


def _parse_product_price(product: dict[str, Any]) -> Decimal:
    try:
        price = Decimal(str(product.get("preco", "")).strip())
    except (InvalidOperation, ValueError):
        raise ValueError(
            f"O produto '{product_name(product)}' possui preço inválido."
        )
    if not price.is_finite() or price < 0:
        raise ValueError(
            f"O produto '{product_name(product)}' possui preço inválido."
        )
    return price


def build_recommendation(
    products: list[dict[str, Any]],
    objective: str,
    budget_value: str,
) -> tuple[list[dict[str, Any]], Decimal]:
    budget = _parse_budget(budget_value)
    selected_objective = objective.strip()
    if selected_objective not in available_objectives(products):
        raise ValueError("Selecione um objetivo disponível no catálogo.")

    eligible_products: list[tuple[dict[str, Any], Decimal]] = []
    for product in products:
        if (
            _objective_for_product(product) != selected_objective
            or not _positive_stock(product)
        ):
            continue
        eligible_products.append((product, _parse_product_price(product)))

    recommended: list[dict[str, Any]] = []
    total = Decimal("0.00")
    remaining = budget
    for product, price in eligible_products:
        if price <= remaining:
            recommended.append(product)
            total += price
            remaining -= price
    return recommended, total


class ProductState(rx.State):
    produtos: list[dict] = []
    categorias: list[dict] = []
    categoria_selecionada: str = "Todas"
    produtos_carregados: bool = False
    erro_carregamento: str = ""
    assistente_aberto: bool = False
    objetivo_selecionado: str = ""
    orcamento_input: str = ""
    produtos_recomendados: list[dict] = []
    total_recomendado: str = "0.00"
    mensagem_assistente: str = ""
    assistente_erro: bool = False

    @rx.var
    def objetivos_disponiveis(self) -> list[str]:
        return available_objectives(self.produtos)

    @rx.event
    def alternar_assistente(self):
        self.assistente_aberto = not self.assistente_aberto

    def carregar_dados(self):
        url_produtos = "https://x8ki-letl-twmt.n7.xano.io/api:vForgZRM/produto"
        url_categorias = "https://x8ki-letl-twmt.n7.xano.io/api:vForgZRM/categoria"

        self.produtos_carregados = False
        self.produtos = []
        self.erro_carregamento = ""
        try:
            res_prod = requests.get(url_produtos, timeout=10)
            res_prod.raise_for_status()
            produtos = res_prod.json()
            if not isinstance(produtos, list) or not all(
                isinstance(produto, dict) for produto in produtos
            ):
                raise ValueError("A resposta de produtos do Xano é inválida.")
            self.produtos = produtos
            self.produtos_carregados = True

            res_cat = requests.get(url_categorias, timeout=10)
            res_cat.raise_for_status()
            categorias = res_cat.json()
            if not isinstance(categorias, list) or not all(
                isinstance(categoria, dict) for categoria in categorias
            ):
                raise ValueError("A resposta de categorias do Xano é inválida.")
            self.categorias = categorias
            print("Dados carregados do Xano com sucesso!")
        except (requests.RequestException, ValueError) as error:
            self.erro_carregamento = f"Erro ao carregar dados do Xano: {error}"
            print(self.erro_carregamento)

    @rx.event
    def selecionar_objetivo(self, objective: str):
        self.objetivo_selecionado = objective
        self.produtos_recomendados = []
        self.total_recomendado = "0.00"
        self.mensagem_assistente = ""
        self.assistente_erro = False

    @rx.event
    def atualizar_orcamento(self, value: str):
        self.orcamento_input = value
        self.produtos_recomendados = []
        self.total_recomendado = "0.00"
        self.mensagem_assistente = ""
        self.assistente_erro = False

    @rx.event
    def gerar_recomendacao(self):
        self.produtos_recomendados = []
        self.total_recomendado = "0.00"
        self.mensagem_assistente = ""
        self.assistente_erro = False

        if not self.produtos_carregados:
            self.mensagem_assistente = (
                self.erro_carregamento or "Aguarde o carregamento do catálogo."
            )
            self.assistente_erro = True
            return

        try:
            produtos, total = build_recommendation(
                self.produtos,
                self.objetivo_selecionado,
                self.orcamento_input,
            )
        except ValueError as error:
            self.mensagem_assistente = str(error)
            self.assistente_erro = True
            return

        self.produtos_recomendados = produtos
        self.total_recomendado = f"{total:.2f}"
        if produtos:
            self.mensagem_assistente = "Recomendação gerada dentro do seu orçamento."
        else:
            self.mensagem_assistente = (
                "Não há produtos disponíveis para esse objetivo dentro do orçamento."
            )
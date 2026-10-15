from decimal import Decimal, InvalidOperation
from itertools import combinations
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


def _objectives_for_product(product: dict[str, Any]) -> list[str]:
    raw_objectives = product.get("objetivo_tags")
    if not isinstance(raw_objectives, list):
        raw_objectives = product.get("objetivo_tag")
    if not isinstance(raw_objectives, list):
        return []

    objectives: list[str] = []
    for objective in raw_objectives:
        if not isinstance(objective, str):
            continue
        normalized = objective.strip()
        if normalized and normalized not in objectives:
            objectives.append(normalized)
    return objectives


def _canonical_product(product: dict[str, Any]) -> dict[str, Any]:
    canonical = dict(product)
    objectives = _objectives_for_product(product)
    if not isinstance(canonical.get("objetivo_tags"), list) and objectives:
        canonical["objetivo_tags"] = objectives
    if not canonical.get("nome") and product.get("Nome"):
        canonical["nome"] = product["Nome"]
    if not canonical.get("imagem") and product.get("imagem_url"):
        canonical["imagem"] = product["imagem_url"]
    return canonical


def _category_id(product: dict[str, Any]) -> str | None:
    category_id = product.get("categoria_id")
    if isinstance(category_id, bool) or not isinstance(category_id, (int, str)):
        return None
    normalized = str(category_id).strip()
    return normalized or None


def _format_variations(variations: Any) -> str:
    if not isinstance(variations, list):
        return "Opções: não informadas"

    options: list[str] = []
    for variation in variations:
        if not isinstance(variation, dict):
            continue
        flavor = variation.get("sabor") or variation.get("nome")
        size = variation.get("tamanho")
        if flavor and size:
            label = f"{flavor} ({size})"
        elif flavor or size:
            label = str(flavor or size)
        else:
            continue
        if label not in options:
            options.append(label)

    return f"Opções: {', '.join(options)}" if options else "Opções: não informadas"


def available_objectives(products: list[dict[str, Any]]) -> list[str]:
    objectives: list[str] = []
    for product in products:
        if not _positive_stock(product):
            continue
        for objective in _objectives_for_product(product):
            if objective not in objectives:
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
        price = Decimal(str(product.get("preco_base", "")).strip())
    except (InvalidOperation, ValueError):
        raise ValueError(
            f"O produto '{product_name(product)}' possui preço base inválido."
        )
    if not price.is_finite() or price < 0:
        raise ValueError(
            f"O produto '{product_name(product)}' possui preço base inválido."
        )
    return price


def build_recommendation(
    products: list[dict[str, Any]],
    objective: str,
    budget_value: str,
) -> tuple[list[dict[str, Any]], Decimal]:
    recommendations, total, _ = _build_recommendation_details(
        products,
        objective,
        budget_value,
    )
    return recommendations, total


def _build_recommendation_details(
    products: list[dict[str, Any]],
    objective: str,
    budget_value: str,
) -> tuple[list[dict[str, Any]], Decimal, bool]:
    budget = _parse_budget(budget_value)
    selected_objective = objective.strip()
    if selected_objective not in available_objectives(products):
        raise ValueError("Selecione um objetivo disponível no catálogo.")

    eligible_products: list[tuple[int, dict[str, Any], str, Decimal, int]] = []
    for index, product in enumerate(products):
        tags = _objectives_for_product(product)
        category_id = _category_id(product)
        if (
            not _positive_stock(product)
            or selected_objective not in tags
            or category_id is None
        ):
            continue

        price = _parse_product_price(product)
        if price <= budget:
            eligible_products.append(
                (index, product, category_id, price, len(tags))
            )

    for kit_size in (3, 2):
        max_item_price = budget * Decimal("0.60")
        kit_candidates = [
            candidate
            for candidate in eligible_products
            if candidate[3] <= max_item_price
        ]
        best_kit: tuple[
            tuple[int, dict[str, Any], str, Decimal, int], ...
        ] | None = None
        best_score: tuple[int, Decimal] | None = None

        for kit in combinations(kit_candidates, kit_size):
            categories = [candidate[2] for candidate in kit]
            if len(set(categories)) != kit_size:
                continue

            total = sum((candidate[3] for candidate in kit), Decimal("0.00"))
            if total > budget:
                continue

            score = (
                sum(candidate[4] for candidate in kit),
                total,
            )
            if best_score is None or score > best_score:
                best_kit = kit
                best_score = score

        if best_kit is not None:
            return [
                _canonical_product(candidate[1]) for candidate in best_kit
            ], best_score[1], False

    individual_candidates = sorted(
        eligible_products,
        key=lambda candidate: (
            -candidate[4],
            -candidate[3],
            candidate[0],
        ),
    )
    alternatives = individual_candidates[:2]
    if alternatives:
        return (
            [_canonical_product(candidate[1]) for candidate in alternatives],
            alternatives[0][3],
            len(alternatives) == 2,
        )

    return [], Decimal("0.00"), False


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
    recomendacao_com_alternativa: bool = False
    mensagem_assistente: str = ""
    assistente_erro: bool = False

    @rx.var
    def objetivos_disponiveis(self) -> list[str]:
        return available_objectives(self.produtos)

    @rx.var
    def produtos_recomendados_visualizacao(self) -> list[dict[str, Any]]:
        return [
            {
                **product,
                "variacoes_texto": _format_variations(
                    product.get("variacoes")
                ),
                "is_alternative": (
                    self.recomendacao_com_alternativa and index == 1
                ),
                "is_primary": (
                    self.recomendacao_com_alternativa and index == 0
                ),
            }
            for index, product in enumerate(self.produtos_recomendados)
        ]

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
        self.recomendacao_com_alternativa = False
        self.mensagem_assistente = ""
        self.assistente_erro = False

    @rx.event
    def atualizar_orcamento(self, value: str):
        self.orcamento_input = value
        self.produtos_recomendados = []
        self.total_recomendado = "0.00"
        self.recomendacao_com_alternativa = False
        self.mensagem_assistente = ""
        self.assistente_erro = False

    @rx.event
    def gerar_recomendacao(self):
        self.produtos_recomendados = []
        self.total_recomendado = "0.00"
        self.recomendacao_com_alternativa = False
        self.mensagem_assistente = ""
        self.assistente_erro = False

        if not self.produtos_carregados:
            self.mensagem_assistente = (
                self.erro_carregamento or "Aguarde o carregamento do catálogo."
            )
            self.assistente_erro = True
            return

        try:
            produtos, total, has_alternative = _build_recommendation_details(
                self.produtos,
                self.objetivo_selecionado,
                self.orcamento_input,
            )
        except ValueError as error:
            self.mensagem_assistente = str(error)
            self.assistente_erro = True
            return

        self.produtos_recomendados = produtos
        self.recomendacao_com_alternativa = has_alternative
        self.total_recomendado = f"{total:.2f}"
        if produtos:
            self.mensagem_assistente = "Recomendação gerada dentro do seu orçamento."
        else:
            self.mensagem_assistente = (
                "Não há produtos disponíveis para esse objetivo dentro do orçamento."
            )
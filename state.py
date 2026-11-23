import json
from decimal import Decimal, InvalidOperation, ROUND_CEILING, ROUND_HALF_UP
from itertools import combinations
from typing import Any, TypedDict
import unicodedata

import asyncio

import httpx
import reflex as rx
import requests


RESTRICTION_ALERTS = {
    "lactose": "Lactose",
    "acucar": "Açúcar",
    "origem_animal": "Origem Animal",
}
RESTRICTION_LABELS = {
    "lactose": "Intolerância à Lactose",
    "acucar": "Diabetes (Restrição de Açúcar)",
    "origem_animal": "Vegano (Restrição de Origem Animal)",
}
CATEGORY_BENEFITS = {
    1: (
        "Suplementos de proteínas podem ajudar a complementar o aporte "
        "proteico, importante para a construção e recuperação muscular, como "
        "parte do seu objetivo de {objective}."
    ),
    2: (
        "A creatina é utilizada como suporte à força e à potência muscular; "
        "pode contribuir para o seu objetivo de {objective}."
    ),
    3: (
        "Suplementos hipercalóricos podem facilitar o aumento do aporte "
        "energético, que pode ser útil para o seu objetivo de {objective}."
    ),
    4: (
        "Produtos de pré-treino são formulados para apoiar energia e foco "
        "durante a atividade física, como suporte ao seu objetivo de "
        "{objective}."
    ),
    5: (
        "Aminoácidos participam de processos de recuperação e manutenção "
        "muscular; este produto pode complementar o seu objetivo de "
        "{objective}."
    ),
    6: (
        "Produtos termogênicos são comercializados como suporte ao gasto "
        "energético; os efeitos variam e não garantem perda de gordura para "
        "o objetivo de {objective}."
    ),
    7: (
        "Produtos desta categoria podem complementar cuidados gerais de "
        "nutrição e bem-estar durante o seu objetivo de {objective}; não "
        "substituem alimentação equilibrada ou orientação profissional."
    ),
    8: (
        "Este acessório pode facilitar o preparo e a organização da sua "
        "rotina de suplementação."
    ),
}
CATEGORY_NAME_ALIASES = (
    (1, ("proteína", "proteina")),
    (2, ("creatina",)),
    (3, ("hipercalórico", "hipercalorico")),
    (4, ("pré-treino", "pre-treino")),
    (5, ("aminoácido", "aminoacido", "bcaa")),
    (6, ("termogênico", "termogenico")),
    (7, ("saúde geral", "saude geral", "bem-estar", "bem estar")),
    (8, ("acessório", "acessorio", "utilidade")),
)


class VariationOptionView(TypedDict):
    valor: str
    rotulo: str


class RecommendationCardView(TypedDict, total=False):
    product_key: str
    nome: str
    Nome: str
    imagem: str
    marca: str
    descricao: str
    preco_base: str
    justificativa: str
    variacoes_texto: str
    is_primary: bool
    is_alternative: bool
    opcoes_variacao: list[VariationOptionView]
    variacao_selecionada: str


class CartItemView(TypedDict):
    cart_index: str
    product_key: str
    nome: str
    imagem: str
    em_estoque: bool
    variacao_texto: str
    variacao_indice: str
    tem_variacoes: bool
    opcoes_variacao: list[VariationOptionView]
    preco_unitario_formatado: str
    subtotal_formatado: str
    quantidade: int


class CatalogProductView(TypedDict):
    product_key: str
    nome: str
    marca: str
    descricao: str
    imagem: str
    preco_base: str
    categoria: str
    preco_original_formatado: str
    preco_pix_formatado: str
    preco_invalido: bool


class CatalogCategoryView(TypedDict):
    categoria_key: str
    nome: str


class CatalogShelfView(TypedDict):
    categoria_key: str
    nome: str
    produtos: list[CatalogProductView]


class AccessorySuggestionView(TypedDict):
    product_key: str
    nome: str
    imagem: str
    preco_formatado: str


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


def _restriction_alerts_for_product(product: dict[str, Any]) -> list[str]:
    raw_alerts = product.get("alertas_restricao")
    if not isinstance(raw_alerts, list):
        return []

    alerts: list[str] = []
    for alert in raw_alerts:
        if not isinstance(alert, str):
            continue
        normalized = alert.strip()
        if normalized and normalized not in alerts:
            alerts.append(normalized)
    return alerts


def _has_valid_restriction_alerts(product: dict[str, Any]) -> bool:
    raw_alerts = product.get("alertas_restricao")
    return isinstance(raw_alerts, list) and all(
        isinstance(alert, str) and bool(alert.strip())
        for alert in raw_alerts
    )


def _selected_restriction_alerts(restrictions: list[str]) -> set[str]:
    return {
        RESTRICTION_ALERTS[restriction].casefold()
        for restriction in restrictions
        if restriction in RESTRICTION_ALERTS
    }


def _recommendation_justification(
    product: dict[str, Any],
    objective: str,
    restrictions: list[str],
    categories: list[dict[str, Any]] | None = None,
) -> str:
    category_name = _category_name(product, categories or [])
    category_id = _category_id(product)
    benefit_category_id = None
    if category_id is not None and category_id.isdigit():
        numeric_category_id = int(category_id)
        if numeric_category_id in CATEGORY_BENEFITS:
            benefit_category_id = numeric_category_id
    if benefit_category_id is None:
        benefit_category_id = _benefit_category_id_for_name(category_name)
    template = CATEGORY_BENEFITS.get(benefit_category_id)
    if template is None:
        reason = (
            f"Produto da categoria {category_name}, selecionado para o "
            f"objetivo de {objective}. Consulte a descrição e composição do "
            "produto para informações específicas."
        )
    elif benefit_category_id == 8:
        reason = template
    else:
        reason = template.format(objective=objective)

    if restrictions:
        labels = [
            RESTRICTION_LABELS[restriction]
            for restriction in restrictions
            if restriction in RESTRICTION_LABELS
        ]
        if labels and _has_valid_restriction_alerts(product):
            reason += (
                " Os alertas cadastrados não indicam correspondência com "
                f"{', '.join(labels)}; isso não confirma ausência de outros "
                "componentes nem garante segurança."
            )
        elif labels:
            reason += (
                " Os alertas de restrição deste produto estão ausentes ou "
                "inválidos; não é possível confirmar correspondência com "
                f"{', '.join(labels)} nem garantir segurança."
            )

    return reason


def _benefit_category_id_for_name(category_name: str) -> int | None:
    normalized_name = category_name.casefold()
    for category_id, aliases in CATEGORY_NAME_ALIASES:
        if any(alias in normalized_name for alias in aliases):
            return category_id
    return None


def _category_name(
    product: dict[str, Any],
    categories: list[dict[str, Any]],
) -> str:
    category_id = _category_id(product)
    for category in categories:
        raw_category_id = category.get(
            "id",
            category.get("id_categoria", category.get("categoria_id")),
        )
        if category_id is None or str(raw_category_id).strip() != category_id:
            continue

        name = category.get("nome") or category.get("Nome") or category.get(
            "name"
        )
        if isinstance(name, str) and name.strip():
            return name.strip()

    product_category = product.get("categoria")
    if isinstance(product_category, dict):
        name = (
            product_category.get("nome")
            or product_category.get("Nome")
            or product_category.get("name")
        )
        if isinstance(name, str) and name.strip():
            return name.strip()
    if isinstance(product_category, str) and product_category.strip():
        return product_category.strip()
    return "não identificada"


def _normalize_catalog_text(value: Any) -> str:
    normalized = unicodedata.normalize("NFKD", str(value or ""))
    return "".join(
        character
        for character in normalized
        if not unicodedata.combining(character)
    ).casefold().strip()


def _parse_catalog_price_bound(value: str, label: str) -> Decimal | None:
    if not value.strip():
        return None
    try:
        price = Decimal(value.strip().replace(",", "."))
    except (InvalidOperation, ValueError):
        raise ValueError(f"O preço {label} deve ser um número válido.")
    if not price.is_finite() or price < 0:
        raise ValueError(f"O preço {label} deve ser maior ou igual a zero.")
    return price


def _catalog_price_bounds(
    minimum_value: str,
    maximum_value: str,
) -> tuple[Decimal | None, Decimal | None]:
    minimum = _parse_catalog_price_bound(minimum_value, "mínimo")
    maximum = _parse_catalog_price_bound(maximum_value, "máximo")
    if minimum is not None and maximum is not None and minimum > maximum:
        raise ValueError("O preço mínimo não pode superar o preço máximo.")
    return minimum, maximum


def _catalog_price_slider_max(products: list[dict[str, Any]]) -> int:
    prices: list[Decimal] = []
    for product in products:
        try:
            prices.append(_parse_product_price(product))
        except ValueError:
            continue
    if not prices:
        return 100
    return max(
        100,
        int((max(prices) * 100).to_integral_value(rounding=ROUND_CEILING)),
    )


def _catalog_price_slider_range(
    minimum_value: str,
    maximum_value: str,
    slider_max: int,
) -> list[int]:
    try:
        minimum, maximum = _catalog_price_bounds(minimum_value, maximum_value)
    except ValueError:
        return [0, slider_max]

    minimum_cents = (
        0
        if minimum is None
        else int((minimum * 100).to_integral_value(rounding=ROUND_HALF_UP))
    )
    maximum_cents = (
        slider_max
        if maximum is None
        else int((maximum * 100).to_integral_value(rounding=ROUND_HALF_UP))
    )
    minimum_cents = min(max(minimum_cents, 0), slider_max)
    maximum_cents = min(max(maximum_cents, 0), slider_max)
    if minimum_cents > maximum_cents:
        return [0, slider_max]
    return [minimum_cents, maximum_cents]


def _catalog_price_range_error(
    minimum_value: str,
    maximum_value: str,
) -> str:
    try:
        _catalog_price_bounds(minimum_value, maximum_value)
    except ValueError as error:
        return str(error)
    return ""


def _catalog_product_view(
    product: dict[str, Any],
    categories: list[dict[str, Any]],
) -> CatalogProductView:
    try:
        price = _parse_product_price(product)
    except ValueError:
        price = None

    return {
        "product_key": str(product.get("id", "")),
        "nome": product_name(product),
        "marca": str(product.get("marca") or ""),
        "descricao": str(product.get("descricao") or ""),
        "imagem": str(product.get("imagem") or product.get("imagem_url") or ""),
        "preco_base": str(product.get("preco_base", "")),
        "categoria": _category_name(product, categories),
        "preco_original_formatado": (
            _format_brl(price) if price is not None else "Preço indisponível"
        ),
        "preco_pix_formatado": (
            _format_brl(price * Decimal("0.95"))
            if price is not None
            else ""
        ),
        "preco_invalido": price is None,
    }


def _catalog_product_views(
    products: list[dict[str, Any]],
    categories: list[dict[str, Any]],
) -> list[CatalogProductView]:
    return [_catalog_product_view(product, categories) for product in products]


def _filter_catalog_products(
    products: list[dict[str, Any]],
    categories: list[dict[str, Any]],
    search_value: str,
    category_value: str,
    minimum_value: str,
    maximum_value: str,
    sort_value: str,
) -> list[CatalogProductView]:
    search = _normalize_catalog_text(search_value)
    try:
        minimum, maximum = _catalog_price_bounds(minimum_value, maximum_value)
    except ValueError:
        minimum, maximum = None, None

    filtered_products = []
    for product in products:
        view = _catalog_product_view(product, categories)
        if search and search not in _normalize_catalog_text(
            f"{view['nome']} {view['descricao']}"
        ):
            continue

        if category_value not in ("Todas", "Todos", ""):
            category_id = _category_id(product) or ""
            if (
                category_value != category_id
                and _normalize_catalog_text(category_value)
                != _normalize_catalog_text(view["categoria"])
            ):
                continue

        if minimum is not None or maximum is not None:
            try:
                price = _parse_product_price(product)
            except ValueError:
                continue
            if minimum is not None and price < minimum:
                continue
            if maximum is not None and price > maximum:
                continue

        filtered_products.append((product, view))

    if sort_value == "A-Z":
        filtered_products.sort(
            key=lambda entry: _normalize_catalog_text(entry[1]["nome"])
        )
    elif sort_value in ("Menor Preço", "Maior Preço"):
        valid_products = []
        invalid_products = []
        for product, view in filtered_products:
            try:
                price = _parse_product_price(product)
            except ValueError:
                invalid_products.append(view)
            else:
                valid_products.append((price, view))
        valid_products.sort(
            key=lambda entry: entry[0],
            reverse=sort_value == "Maior Preço",
        )
        return [view for _, view in valid_products] + invalid_products

    return [view for _, view in filtered_products]


def _catalog_category_views(
    categories: list[dict[str, Any]],
) -> list[CatalogCategoryView]:
    category_views = []
    for category in categories:
        category_id = category.get(
            "id",
            category.get("id_categoria", category.get("categoria_id", "")),
        )
        name = (
            category.get("nome")
            or category.get("Nome")
            or category.get("name")
            or ""
        )
        if str(category_id).strip() and str(name).strip():
            category_views.append(
                {
                    "categoria_key": str(category_id).strip(),
                    "nome": str(name).strip(),
                }
            )
    return category_views


def _catalog_shelves(
    products: list[dict[str, Any]],
    categories: list[dict[str, Any]],
) -> list[CatalogShelfView]:
    product_views = _catalog_product_views(products, categories)
    shelves = []
    for category in _catalog_category_views(categories):
        category_id = category["categoria_key"]
        category_name = _normalize_catalog_text(category["nome"])
        shelf_products = [
            view
            for product, view in zip(products, product_views)
            if (
                (_category_id(product) or "") == category_id
                or _normalize_catalog_text(view["categoria"]) == category_name
            )
        ]
        if shelf_products:
            shelves.append(
                {
                    "categoria_key": category_id,
                    "nome": category["nome"],
                    "produtos": shelf_products,
                }
            )
    return shelves


def _format_brl(value: Decimal) -> str:
    rounded_value = value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    integer, cents = f"{rounded_value:.2f}".split(".")
    return f"R$ {int(integer):,}".replace(",", ".") + f",{cents}"


def _financial_summary(
    budget_value: str,
    total_value: str,
) -> dict[str, str]:
    budget = _parse_budget(budget_value)
    total = Decimal(total_value)
    remaining = max(Decimal("0.00"), budget - total)
    return {
        "orcamento": _format_brl(budget),
        "total": _format_brl(total),
        "saldo": _format_brl(remaining),
    }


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


def _normalize_detail_restriction_alerts(value: Any) -> str:
    if isinstance(value, str):
        value = value.strip()
        if not value:
            return ""
        try:
            parsed = json.loads(value)
        except json.JSONDecodeError:
            return value
        if parsed is None:
            return ""
        value = parsed
        if isinstance(value, str):
            return value.strip()

    if not isinstance(value, list):
        return ""

    alerts: list[str] = []
    for alert in value:
        if not isinstance(alert, str):
            continue
        normalized = alert.strip()
        if normalized and normalized not in alerts:
            alerts.append(normalized)
    return f"Contém: {' • '.join(alerts)}" if alerts else ""


def _normalize_detail_product(product: dict[str, Any]) -> dict[str, Any]:
    normalized = _canonical_product(product)
    image_url = product.get("imagem_url") or product.get("imagem") or ""
    extra_images = product.get("imagens_extras")
    normalized["imagem_url"] = str(image_url).strip()
    normalized["imagem"] = normalized["imagem_url"]
    normalized["imagens_extras"] = (
        [
            image.strip()
            for image in extra_images
            if isinstance(image, str) and image.strip()
        ]
        if isinstance(extra_images, list)
        else []
    )
    normalized["variacoes"] = _variation_options(
        product.get("variacoes")
    )
    normalized["nome"] = product_name(product)
    normalized["marca"] = str(product.get("marca") or "")
    normalized["categoria_nome"] = str(
        product.get("categoria_nome") or product.get("categoria") or ""
    )
    normalized["descricao"] = str(product.get("descricao") or "")
    normalized["alertas_restricao"] = _normalize_detail_restriction_alerts(
        product.get("alertas_restricao")
    )
    return normalized


def _detail_images(product: dict[str, Any]) -> list[str]:
    candidates = [product.get("imagem_url"), *product.get("imagens_extras", [])]
    images: list[str] = []
    for candidate in candidates:
        if not isinstance(candidate, str):
            continue
        image = candidate.strip()
        if image and image not in images:
            images.append(image)
    return images


def _detail_stock(
    product: dict[str, Any],
    variation: dict[str, Any] | None = None,
) -> int:
    stock_value = (
        variation.get("estoque", 0)
        if variation is not None and "estoque" in variation
        else product.get("estoque", 0)
    )
    try:
        stock = Decimal(str(stock_value))
    except (InvalidOperation, ValueError):
        return 0
    if not stock.is_finite() or stock <= 0:
        return 0
    return int(stock)


def _detail_variation(
    product: dict[str, Any],
    variation_index: str,
) -> dict[str, Any] | None:
    variations = _variation_options(product.get("variacoes"))
    if not variations:
        return None
    if not variation_index.isdigit() or int(variation_index) >= len(variations):
        raise ValueError("Variação de produto inválida.")
    return variations[int(variation_index)]


def _detail_price(
    product: dict[str, Any],
    variation: dict[str, Any] | None = None,
) -> Decimal:
    price = (
        variation["preco"]
        if variation is not None and "preco" in variation
        else product.get("preco_base", "")
    )
    return _parse_cart_price(price, product, "preço do produto")


def _detail_pix_price(
    product: dict[str, Any],
    variation: dict[str, Any] | None = None,
) -> Decimal:
    return (_detail_price(product, variation) * Decimal("0.95")).quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP,
    )


def _detail_shipping_estimates(
    product: dict[str, Any],
    variation: dict[str, Any] | None,
    quantity: int,
) -> tuple[Decimal, Decimal]:
    if quantity < 1:
        raise ValueError("A quantidade do produto é inválida.")
    subtotal = (
        _detail_price(product, variation) * quantity
    ).quantize(Decimal("0.01"))
    economic = (
        Decimal("0.00")
        if subtotal >= Decimal("300.00")
        else Decimal("18.00")
    )
    return economic, Decimal("30.00")


def _related_detail_products(
    products: list[dict[str, Any]],
    categories: list[dict[str, Any]],
    current_product: dict[str, Any],
) -> list[CatalogProductView]:
    current_id = str(current_product.get("id", ""))
    current_category_id = _category_id(current_product)
    current_category_name = _normalize_catalog_text(
        str(
            current_product.get("categoria_nome")
            or _category_name(current_product, categories)
        )
    )
    related: list[CatalogProductView] = []
    for product in products:
        if str(product.get("id", "")) == current_id:
            continue
        product_category_id = _category_id(product)
        if current_category_id and product_category_id:
            same_category = current_category_id == product_category_id
        else:
            category_name = _normalize_catalog_text(
                str(
                    product.get("categoria_nome")
                    or _category_name(product, categories)
                )
            )
            same_category = bool(
                current_category_name
                and current_category_name != "nao identificada"
                and category_name
                and category_name != "nao identificada"
                and current_category_name == category_name
            )
        if not same_category:
            continue
        related.append(_catalog_product_view(product, categories))
        if len(related) == 4:
            break
    return related


def _default_detail_variation_index(product: dict[str, Any]) -> str:
    variations = _variation_options(product.get("variacoes"))
    if not variations:
        return ""
    available_index = next(
        (
            index
            for index, variation in enumerate(variations)
            if _detail_stock(product, variation) > 0
        ),
        0,
    )
    return str(available_index)


async def _consultar_viacep(cep_digits: str) -> tuple[int, Any]:
    response = await asyncio.to_thread(
        requests.get,
        f"https://viacep.com.br/ws/{cep_digits}/json/",
        timeout=10,
    )
    if response.status_code != 200:
        return response.status_code, None
    return response.status_code, response.json()


def _format_cep(cep_value: str) -> str:
    digits = "".join(character for character in cep_value if character.isdigit())[
        :8
    ]
    return f"{digits[:5]}-{digits[5:]}" if len(digits) > 5 else digits


def _category_id(product: dict[str, Any]) -> str | None:
    category_id = product.get("categoria_id")
    if isinstance(category_id, bool) or not isinstance(category_id, (int, str)):
        return None
    normalized = str(category_id).strip()
    return normalized or None


def _format_variations(variations: Any) -> str:
    options: list[str] = []
    for variation in _variation_options(variations):
        label = _variation_label(variation)
        if not label:
            continue
        if label not in options:
            options.append(label)

    return f"Opções: {', '.join(options)}" if options else "Opções: não informadas"


def _variation_options(variations: Any) -> list[dict[str, Any]]:
    if isinstance(variations, list):
        return [item for item in variations if isinstance(item, dict)]
    if isinstance(variations, dict):
        return [
            item
            for value in variations.values()
            if isinstance(value, list)
            for item in value
            if isinstance(item, dict)
        ]
    return []


def _variation_label(variation: dict[str, Any]) -> str:
    flavor = variation.get("sabor") or variation.get("nome")
    size = variation.get("tamanho")
    if flavor and size:
        return f"{flavor} ({size})"
    if flavor or size:
        return str(flavor or size)
    return ""


def _variation_choice_label(variation: dict[str, Any]) -> str:
    label = _variation_label(variation) or "Variação"
    if "preco" in variation:
        return f"{label} — R$ {variation['preco']}"
    return label


def _parse_cart_price(value: Any, product: dict[str, Any], field: str) -> Decimal:
    try:
        price = Decimal(str(value).strip())
    except (InvalidOperation, ValueError, AttributeError):
        raise ValueError(
            f"O produto '{product_name(product)}' possui {field} inválido."
        )
    if not price.is_finite() or price < 0:
        raise ValueError(
            f"O produto '{product_name(product)}' possui {field} inválido."
        )
    return price


def _build_cart_item(
    product: dict[str, Any],
    variation: dict[str, Any] | None = None,
    variation_index: str = "",
) -> dict[str, Any]:
    product_id = product.get("id")
    if product_id is None or str(product_id).strip() == "":
        raise ValueError("Não é possível adicionar um produto sem ID.")

    price_value = product.get("preco_base")
    price_field = "preço base"
    if variation is not None and "preco" in variation:
        price_value = variation["preco"]
        price_field = "preço da variação"
    unit_price = _parse_cart_price(price_value, product, price_field)

    variations = _variation_options(product.get("variacoes"))
    if variation is not None and not variation_index:
        variation_index = str(
            next(
                (
                    index
                    for index, option in enumerate(variations)
                    if option == variation
                ),
                "",
            )
        )

    variation_label = _variation_label(variation) if variation else ""
    return {
        "id": product_id,
        "nome": product_name(product),
        "imagem": product.get("imagem") or product.get("imagem_url") or "",
        "em_estoque": _positive_stock(product),
        "preco_base": str(product.get("preco_base", "")),
        "preco_unitario": str(unit_price.quantize(Decimal("0.01"))),
        "quantidade": 1,
        "variacao": variation or {},
        "variacao_texto": variation_label,
        "variacao_indice": variation_index,
        "variacoes_disponiveis": variations,
    }


def _merge_cart_item(
    cart: list[dict[str, Any]],
    new_item: dict[str, Any],
) -> list[dict[str, Any]]:
    merged_cart = [dict(item) for item in cart]
    quantity_to_add = _cart_quantity(new_item)
    existing_index = next(
        (
            index
            for index, item in enumerate(merged_cart)
            if str(item.get("id")) == str(new_item["id"])
            and item.get("variacao", {}) == new_item["variacao"]
        ),
        None,
    )
    if existing_index is None:
        merged_cart.append(new_item)
    else:
        merged_cart[existing_index]["quantidade"] += quantity_to_add
    return merged_cart


def _cart_price(item: dict[str, Any]) -> Decimal:
    return _parse_cart_price(
        item.get("preco_unitario", ""),
        {"nome": item.get("nome", "Produto sem nome")},
        "preço do carrinho",
    )


def _cart_quantity(item: dict[str, Any]) -> int:
    try:
        quantity = int(item.get("quantidade", 0))
    except (TypeError, ValueError):
        raise ValueError("A quantidade do item do carrinho é inválida.")
    if quantity < 1:
        raise ValueError("A quantidade do item do carrinho é inválida.")
    return quantity


def _cart_totals(
    cart: list[dict[str, Any]],
    shipping_method: str,
) -> tuple[Decimal, Decimal, Decimal]:
    if shipping_method not in ("economico", "expresso"):
        raise ValueError("Modalidade de frete inválida.")
    if not cart:
        return Decimal("0.00"), Decimal("0.00"), Decimal("0.00")

    subtotal = sum(
        (_cart_price(item) * _cart_quantity(item) for item in cart),
        Decimal("0.00"),
    ).quantize(Decimal("0.01"))
    if shipping_method == "economico":
        shipping = (
            Decimal("0.00")
            if subtotal >= Decimal("300.00")
            else Decimal("18.00")
        )
    elif shipping_method == "expresso":
        shipping = Decimal("30.00")
    total = (subtotal + shipping).quantize(Decimal("0.01"))
    return subtotal, shipping, total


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
    restrictions: list[str] | None = None,
) -> tuple[list[dict[str, Any]], Decimal]:
    recommendations, total, _ = _build_recommendation_details(
        products,
        objective,
        budget_value,
        restrictions,
    )
    return recommendations, total


def _build_recommendation_details(
    products: list[dict[str, Any]],
    objective: str,
    budget_value: str,
    restrictions: list[str] | None = None,
) -> tuple[list[dict[str, Any]], Decimal, bool]:
    budget = _parse_budget(budget_value)
    selected_objective = objective.strip()
    selected_alerts = _selected_restriction_alerts(restrictions or [])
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
            or any(
                alert.casefold() in selected_alerts
                for alert in _restriction_alerts_for_product(product)
            )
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
    carregando_dados: bool = False
    erro_carregamento: str = ""
    busca_catalogo: str = ""
    categoria_catalogo: str = "Todas"
    preco_minimo_catalogo: str = ""
    preco_maximo_catalogo: str = ""
    categoria_catalogo_pendente: str = "Todas"
    preco_minimo_catalogo_pendente: str = ""
    preco_maximo_catalogo_pendente: str = ""
    ordenacao_catalogo: str = "Destaques"
    erro_filtros_catalogo: str = ""
    menu_catalogo_aberto: bool = False
    assistente_aberto: bool = False
    objetivo_selecionado: str = ""
    orcamento_input: str = ""
    restricoes_selecionadas: list[str] = []
    produtos_recomendados: list[dict] = []
    total_recomendado: str = "0.00"
    recomendacao_com_alternativa: bool = False
    recomendacao_processada: bool = False
    mensagem_assistente: str = ""
    assistente_erro: bool = False
    carrinho: list[dict[str, Any]] = []
    variacoes_selecionadas: dict[str, str] = {}
    frete_modalidade: str = "economico"
    mensagem_carrinho: str = ""
    carrinho_erro: bool = False
    checkout_mensagem: str = ""

    @rx.var
    def objetivos_disponiveis(self) -> list[str]:
        return available_objectives(self.produtos)

    @rx.var
    def produtos_catalogo_visualizacao(self) -> list[CatalogProductView]:
        return _catalog_product_views(self.produtos, self.categorias)

    @rx.var
    def produtos_catalogo_filtrados(self) -> list[CatalogProductView]:
        return _filter_catalog_products(
            self.produtos,
            self.categorias,
            self.busca_catalogo,
            self.categoria_catalogo,
            self.preco_minimo_catalogo,
            self.preco_maximo_catalogo,
            self.ordenacao_catalogo,
        )

    @rx.var
    def categorias_catalogo_visualizacao(self) -> list[CatalogCategoryView]:
        return _catalog_category_views(self.categorias)

    @rx.var
    def preco_maximo_catalogo_slider(self) -> int:
        return _catalog_price_slider_max(self.produtos)

    @rx.var
    def intervalo_preco_catalogo_slider(self) -> list[int]:
        return _catalog_price_slider_range(
            self.preco_minimo_catalogo_pendente,
            self.preco_maximo_catalogo_pendente,
            self.preco_maximo_catalogo_slider,
        )

    @rx.var
    def prateleiras_catalogo(self) -> list[CatalogShelfView]:
        return _catalog_shelves(self.produtos, self.categorias)

    @rx.event
    def atualizar_busca_catalogo(self, value: str):
        self.busca_catalogo = value

    @rx.event
    def selecionar_categoria_catalogo(self, category: str):
        self.categoria_catalogo_pendente = category or "Todas"

    @rx.event
    def abrir_categoria_catalogo(self, category: str):
        self.categoria_catalogo = category or "Todas"
        self.categoria_catalogo_pendente = self.categoria_catalogo
        return rx.redirect("/produtos")

    def _atualizar_erro_faixa_catalogo(self):
        self.erro_filtros_catalogo = _catalog_price_range_error(
            self.preco_minimo_catalogo_pendente,
            self.preco_maximo_catalogo_pendente,
        )

    @rx.event
    def atualizar_preco_minimo_catalogo(self, value: str):
        self.preco_minimo_catalogo_pendente = value
        self._atualizar_erro_faixa_catalogo()

    @rx.event
    def atualizar_preco_maximo_catalogo(self, value: str):
        self.preco_maximo_catalogo_pendente = value
        self._atualizar_erro_faixa_catalogo()

    @rx.event
    def atualizar_intervalo_preco_catalogo_slider(
        self,
        value: list[float | int],
    ):
        slider_max = self.preco_maximo_catalogo_slider
        if len(value) != 2:
            raise ValueError("O intervalo de preço selecionado é inválido.")
        minimum = min(max(int(round(value[0])), 0), slider_max)
        maximum = min(max(int(round(value[1])), minimum), slider_max)
        self.preco_minimo_catalogo_pendente = f"{minimum / 100:.2f}"
        self.preco_maximo_catalogo_pendente = (
            "" if maximum == slider_max else f"{maximum / 100:.2f}"
        )
        self.erro_filtros_catalogo = _catalog_price_range_error(
            self.preco_minimo_catalogo_pendente,
            self.preco_maximo_catalogo_pendente,
        )

    @rx.event
    def aplicar_filtros_catalogo(self):
        self.erro_filtros_catalogo = _catalog_price_range_error(
            self.preco_minimo_catalogo_pendente,
            self.preco_maximo_catalogo_pendente,
        )
        if self.erro_filtros_catalogo:
            return
        self.categoria_catalogo = self.categoria_catalogo_pendente
        self.preco_minimo_catalogo = self.preco_minimo_catalogo_pendente
        self.preco_maximo_catalogo = self.preco_maximo_catalogo_pendente

    @rx.event
    def selecionar_ordenacao_catalogo(self, value: str):
        if value not in (
            "Destaques",
            "Menor Preço",
            "Maior Preço",
            "A-Z",
        ):
            raise ValueError("Ordenação de catálogo inválida.")
        self.ordenacao_catalogo = value

    @rx.event
    def alternar_menu_catalogo(self):
        self.menu_catalogo_aberto = not self.menu_catalogo_aberto

    @rx.event
    def limpar_filtros_catalogo(self):
        self.busca_catalogo = ""
        self.categoria_catalogo = "Todas"
        self.preco_minimo_catalogo = ""
        self.preco_maximo_catalogo = ""
        self.categoria_catalogo_pendente = "Todas"
        self.preco_minimo_catalogo_pendente = ""
        self.preco_maximo_catalogo_pendente = ""
        self.ordenacao_catalogo = "Destaques"
        self.erro_filtros_catalogo = ""

    @rx.var
    def quantidade_carrinho(self) -> int:
        return sum(_cart_quantity(item) for item in self.carrinho)

    @rx.var
    def carrinho_visualizacao(self) -> list[CartItemView]:
        displayed_items = []
        for index, item in enumerate(self.carrinho):
            unit_price = _cart_price(item)
            quantity = _cart_quantity(item)
            line_subtotal = unit_price * quantity
            variations = _variation_options(
                item.get("variacoes_disponiveis")
            )
            displayed_items.append(
                {
                    **item,
                    "cart_index": str(index),
                    "product_key": str(item.get("id", "")),
                    "tem_variacoes": bool(variations),
                    "opcoes_variacao": [
                        {
                            "valor": str(variation_index),
                            "rotulo": _variation_choice_label(variation),
                        }
                        for variation_index, variation in enumerate(variations)
                    ],
                    "preco_unitario_formatado": _format_brl(unit_price),
                    "subtotal_formatado": _format_brl(line_subtotal),
                }
            )
        return displayed_items

    @rx.var
    def sugestoes_acessorios(self) -> list[AccessorySuggestionView]:
        suggestions = []
        for product in self.produtos:
            if _category_id(product) != "8":
                continue
            variations = _variation_options(product.get("variacoes"))
            default_variation = variations[0] if variations else None
            cart_item = _build_cart_item(product, default_variation)
            suggestions.append(
                {
                    "product_key": str(product.get("id", "")),
                    "nome": product_name(product),
                    "imagem": str(
                        product.get("imagem")
                        or product.get("imagem_url")
                        or ""
                    ),
                    "preco_formatado": _format_brl(
                        _cart_price(cart_item)
                    ),
                }
            )
        return suggestions

    @rx.var
    def resumo_carrinho(self) -> dict[str, str]:
        subtotal, shipping, total = _cart_totals(
            self.carrinho,
            self.frete_modalidade,
        )
        return {
            "subtotal": _format_brl(subtotal),
            "frete": _format_brl(shipping),
            "total": _format_brl(total),
        }

    @rx.var
    def produtos_recomendados_com_variacoes(
        self,
    ) -> list[RecommendationCardView]:
        products: list[RecommendationCardView] = []
        for product in self.produtos_recomendados_visualizacao:
            options = _variation_options(product.get("variacoes"))
            product_id = str(product.get("id", ""))
            products.append(
                {
                    **product,
                    "product_key": product_id,
                    "opcoes_variacao": [
                        {
                            "valor": str(index),
                            "rotulo": _variation_choice_label(option),
                        }
                        for index, option in enumerate(options)
                    ],
                    "variacao_selecionada": (
                        self.variacoes_selecionadas.get(product_id, "")
                    ),
                }
            )
        return products

    @rx.var
    def resumo_financeiro(self) -> dict[str, str]:
        if not self.recomendacao_processada:
            return {}
        return _financial_summary(
            self.orcamento_input,
            self.total_recomendado,
        )

    @rx.var
    def produtos_recomendados_visualizacao(self) -> list[dict[str, Any]]:
        return [
            {
                **product,
                "justificativa": _recommendation_justification(
                    product,
                    self.objetivo_selecionado,
                    self.restricoes_selecionadas,
                    self.categorias,
                ),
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

    @rx.event
    def selecionar_variacao(self, product_id: str, variation_index: str):
        product = next(
            (
                item
                for item in self.produtos_recomendados
                if str(item.get("id", "")) == product_id
            ),
            None,
        )
        if product is None:
            raise ValueError("Produto recomendado não encontrado.")
        options = _variation_options(product.get("variacoes"))
        if not variation_index.isdigit() or int(variation_index) >= len(options):
            raise ValueError("Variação de produto inválida.")

        self.variacoes_selecionadas = {
            **self.variacoes_selecionadas,
            product_id: variation_index,
        }
        self.mensagem_carrinho = ""
        self.carrinho_erro = False

    @rx.event
    def adicionar_ao_carrinho(self, product_id: str):
        product = next(
            (
                item
                for item in self.produtos_recomendados
                if str(item.get("id", "")) == product_id
            ),
            None,
        )
        if product is None:
            raise ValueError("Produto recomendado não encontrado.")

        options = _variation_options(product.get("variacoes"))
        selected_variation: dict[str, Any] | None = None
        if options:
            selected_index = self.variacoes_selecionadas.get(product_id, "")
            if not selected_index:
                self.mensagem_carrinho = (
                    "Selecione uma variação antes de adicionar o produto."
                )
                self.carrinho_erro = True
                return
            if not selected_index.isdigit() or int(selected_index) >= len(options):
                raise ValueError("Variação de produto inválida.")
            selected_variation = options[int(selected_index)]

        new_item = _build_cart_item(
            product,
            selected_variation,
            selected_index if options else "",
        )
        self.carrinho = _merge_cart_item(self.carrinho, new_item)
        self.mensagem_carrinho = (
            f"{new_item['nome']} adicionado ao carrinho."
        )
        self.carrinho_erro = False

    @rx.event
    def adicionar_produto_catalogo(self, product_id: str):
        product = next(
            (
                item
                for item in self.produtos
                if str(item.get("id", "")) == product_id
            ),
            None,
        )
        if product is None:
            raise ValueError("Produto do catálogo não encontrado.")

        options = _variation_options(product.get("variacoes"))
        default_variation = options[0] if options else None
        new_item = _build_cart_item(
            product,
            default_variation,
            "0" if options else "",
        )
        self.carrinho = _merge_cart_item(self.carrinho, new_item)
        yield rx.toast.success(f"{new_item['nome']} adicionado ao carrinho.")

    @rx.event
    def adicionar_kit_ao_carrinho(self):
        if not self.produtos_recomendados:
            yield rx.toast.error("Não há recomendações para adicionar.")
            return

        items_to_add: list[dict[str, Any]] = []
        for product in self.produtos_recomendados:
            product_id = str(product.get("id", ""))
            options = _variation_options(product.get("variacoes"))
            selected_variation = None
            if options:
                selected_index = self.variacoes_selecionadas.get(
                    product_id,
                    "",
                )
                if not selected_index:
                    self.mensagem_carrinho = (
                        "Selecione uma variação para cada produto do kit."
                    )
                    self.carrinho_erro = True
                    yield rx.toast.error(self.mensagem_carrinho)
                    return
                if (
                    not selected_index.isdigit()
                    or int(selected_index) >= len(options)
                ):
                    raise ValueError("Variação de produto inválida.")
                selected_variation = options[int(selected_index)]
            items_to_add.append(
                _build_cart_item(
                    product,
                    selected_variation,
                    selected_index if options else "",
                )
            )

        cart = [dict(item) for item in self.carrinho]
        for item in items_to_add:
            cart = _merge_cart_item(cart, item)
        self.carrinho = cart
        self.mensagem_carrinho = ""
        self.carrinho_erro = False
        yield rx.toast.success("Kit completo adicionado ao carrinho.")

    @rx.event
    def remover_item_carrinho(self, item_index: str):
        if not item_index.isdigit():
            raise ValueError("Item do carrinho não encontrado.")
        parsed_index = int(item_index)
        if parsed_index < 0 or parsed_index >= len(self.carrinho):
            raise ValueError("Item do carrinho não encontrado.")
        self.carrinho = [
            dict(item)
            for index, item in enumerate(self.carrinho)
            if index != parsed_index
        ]
        self.mensagem_carrinho = "Item removido do carrinho."
        self.carrinho_erro = False

    @rx.event
    def alterar_variacao_item(
        self,
        item_index: str,
        variation_index: str,
    ):
        if not item_index.isdigit():
            raise ValueError("Item do carrinho não encontrado.")
        parsed_index = int(item_index)
        if parsed_index < 0 or parsed_index >= len(self.carrinho):
            raise ValueError("Item do carrinho não encontrado.")

        cart = [dict(item) for item in self.carrinho]
        item = cart[parsed_index]
        variations = _variation_options(
            item.get("variacoes_disponiveis")
        )
        if (
            not variation_index.isdigit()
            or int(variation_index) >= len(variations)
        ):
            raise ValueError("Variação de produto inválida.")

        variation = variations[int(variation_index)]
        product = {
            "nome": item.get("nome", "Produto sem nome"),
            "preco_base": item.get("preco_base", ""),
        }
        price_value = variation.get("preco", item.get("preco_base", ""))
        price_field = (
            "preço da variação" if "preco" in variation else "preço base"
        )
        unit_price = _parse_cart_price(price_value, product, price_field)
        item["variacao"] = variation
        item["variacao_texto"] = _variation_label(variation)
        item["variacao_indice"] = variation_index
        item["preco_unitario"] = str(unit_price.quantize(Decimal("0.01")))

        duplicate_index = next(
            (
                index
                for index, existing in enumerate(cart)
                if index != parsed_index
                and str(existing.get("id")) == str(item.get("id"))
                and existing.get("variacao", {}) == variation
            ),
            None,
        )
        if duplicate_index is not None:
            cart[duplicate_index]["quantidade"] += item["quantidade"]
            cart.pop(parsed_index)

        self.carrinho = cart
        self.mensagem_carrinho = ""
        self.carrinho_erro = False

    @rx.event
    def limpar_carrinho(self):
        self.carrinho = []
        self.variacoes_selecionadas = {}
        self.mensagem_carrinho = ""
        self.carrinho_erro = False
        yield rx.toast.success("Carrinho limpo.")

    @rx.event
    def alterar_quantidade_carrinho(self, item_index: str, delta: int):
        if not item_index.isdigit():
            raise ValueError("Item do carrinho não encontrado.")
        parsed_index = int(item_index)
        if parsed_index < 0 or parsed_index >= len(self.carrinho):
            raise ValueError("Item do carrinho não encontrado.")
        if delta not in (-1, 1):
            raise ValueError("A quantidade só pode ser alterada em uma unidade.")

        cart = [dict(item) for item in self.carrinho]
        cart[parsed_index]["quantidade"] = max(
            1,
            int(cart[parsed_index]["quantidade"]) + delta,
        )
        self.carrinho = cart
        self.mensagem_carrinho = ""
        self.carrinho_erro = False

    @rx.event
    def selecionar_frete(self, shipping_method: str):
        if shipping_method not in ("economico", "expresso"):
            raise ValueError("Modalidade de frete inválida.")
        self.frete_modalidade = shipping_method

    @rx.event
    def finalizar_compra(self):
        if not self.carrinho:
            self.checkout_mensagem = ""
            self.mensagem_carrinho = "Adicione pelo menos um item antes de finalizar."
            self.carrinho_erro = True
            return

        self.carrinho = []
        self.variacoes_selecionadas = {}
        self.mensagem_carrinho = ""
        self.carrinho_erro = False
        self.checkout_mensagem = "Pedido finalizado com sucesso!"
        return rx.redirect("/")

    def carregar_dados(self):
        url_produtos = "https://x8ki-letl-twmt.n7.xano.io/api:vForgZRM/produto"
        url_categorias = "https://x8ki-letl-twmt.n7.xano.io/api:vForgZRM/categoria"

        self.carregando_dados = True
        self.produtos_carregados = False
        self.produtos = []
        self.categorias = []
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
        finally:
            self.carregando_dados = False

    @rx.event
    def selecionar_objetivo(self, objective: str):
        self.objetivo_selecionado = objective
        self.produtos_recomendados = []
        self.total_recomendado = "0.00"
        self.recomendacao_com_alternativa = False
        self.recomendacao_processada = False
        self.mensagem_assistente = ""
        self.assistente_erro = False

    @rx.event
    def atualizar_restricao(self, restriction: str, checked: bool):
        if restriction not in RESTRICTION_ALERTS:
            raise ValueError("Restrição de saúde desconhecida.")

        selected = set(self.restricoes_selecionadas)
        if checked:
            selected.add(restriction)
        else:
            selected.discard(restriction)
        self.restricoes_selecionadas = [
            option for option in RESTRICTION_ALERTS if option in selected
        ]
        self.produtos_recomendados = []
        self.total_recomendado = "0.00"
        self.recomendacao_com_alternativa = False
        self.recomendacao_processada = False
        self.mensagem_assistente = ""
        self.assistente_erro = False

    @rx.event
    def atualizar_orcamento(self, value: str):
        self.orcamento_input = value
        self.produtos_recomendados = []
        self.total_recomendado = "0.00"
        self.recomendacao_com_alternativa = False
        self.recomendacao_processada = False
        self.mensagem_assistente = ""
        self.assistente_erro = False

    @rx.event
    def gerar_recomendacao(self):
        self.produtos_recomendados = []
        self.total_recomendado = "0.00"
        self.recomendacao_com_alternativa = False
        self.recomendacao_processada = False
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
                self.restricoes_selecionadas,
            )
        except ValueError as error:
            self.mensagem_assistente = str(error)
            self.assistente_erro = True
            return

        self.produtos_recomendados = produtos
        self.recomendacao_com_alternativa = has_alternative
        self.total_recomendado = f"{total:.2f}"
        self.recomendacao_processada = True
        if produtos:
            self.mensagem_assistente = "Recomendação gerada dentro do seu orçamento."
        else:
            self.mensagem_assistente = (
                "Não há produtos disponíveis para esse objetivo dentro do orçamento."
            )


class ProductDetailState(ProductState):
    produto_detalhe: dict[str, Any] = {}
    produto_detalhe_id: str = ""
    produto_detalhe_status: str = ""
    produto_detalhe_erro: str = ""
    produto_detalhe_fallback: bool = False
    imagem_detalhe_selecionada: str = ""
    variacao_detalhe_selecionada: str = ""
    quantidade_detalhe: int = 1
    cep_produto_detalhe: str = ""
    cidade_produto_detalhe: str = ""
    uf_produto_detalhe: str = ""
    cep_produto_detalhe_status: str = ""
    cep_produto_detalhe_erro: str = ""

    @rx.var
    def imagens_produto_detalhe(self) -> list[dict[str, Any]]:
        return [
            {
                "url": image,
                "selecionada": image == self.imagem_detalhe_selecionada,
            }
            for image in _detail_images(self.produto_detalhe)
        ]

    @rx.var
    def variacoes_produto_detalhe(self) -> list[dict[str, Any]]:
        return [
            {
                "indice": str(index),
                "rotulo": _variation_label(variation) or "Variação",
                "selecionada": (
                    str(index) == self.variacao_detalhe_selecionada
                ),
                "disponivel": _detail_stock(
                    self.produto_detalhe,
                    variation,
                )
                > 0,
            }
            for index, variation in enumerate(
                _variation_options(self.produto_detalhe.get("variacoes"))
            )
        ]

    @rx.var
    def tem_variacoes_produto_detalhe(self) -> bool:
        return bool(_variation_options(self.produto_detalhe.get("variacoes")))

    @rx.var
    def preco_produto_detalhe(self) -> float:
        if not self.produto_detalhe:
            return 0.0
        variation = _detail_variation(
            self.produto_detalhe,
            self.variacao_detalhe_selecionada,
        )
        return float(_detail_price(self.produto_detalhe, variation))

    @rx.var
    def preco_pix_produto_detalhe(self) -> float:
        if not self.produto_detalhe:
            return 0.0
        variation = _detail_variation(
            self.produto_detalhe,
            self.variacao_detalhe_selecionada,
        )
        return float(_detail_pix_price(self.produto_detalhe, variation))

    @rx.var
    def preco_produto_detalhe_formatado(self) -> str:
        return _format_brl(Decimal(str(self.preco_produto_detalhe)))

    @rx.var
    def preco_pix_produto_detalhe_formatado(self) -> str:
        return _format_brl(Decimal(str(self.preco_pix_produto_detalhe)))

    @rx.var
    def estoque_produto_detalhe(self) -> int:
        if not self.produto_detalhe:
            return 0
        variation = _detail_variation(
            self.produto_detalhe,
            self.variacao_detalhe_selecionada,
        )
        return _detail_stock(self.produto_detalhe, variation)

    @rx.var
    def produto_detalhe_esgotado(self) -> bool:
        return self.estoque_produto_detalhe <= 0

    @rx.var
    def produtos_relacionados_detalhe(self) -> list[CatalogProductView]:
        if not self.produto_detalhe:
            return []
        return _related_detail_products(
            self.produtos,
            self.categorias,
            self.produto_detalhe,
        )

    @rx.var
    def subtotal_produto_detalhe_formatado(self) -> str:
        subtotal = (
            Decimal(str(self.preco_produto_detalhe))
            * max(self.quantidade_detalhe, 1)
        )
        return _format_brl(subtotal)

    @rx.var
    def frete_economico_produto_detalhe_formatado(self) -> str:
        if not self.produto_detalhe:
            return _format_brl(Decimal("18.00"))
        variation = _detail_variation(
            self.produto_detalhe,
            self.variacao_detalhe_selecionada,
        )
        economic, _ = _detail_shipping_estimates(
            self.produto_detalhe,
            variation,
            max(self.quantidade_detalhe, 1),
        )
        return _format_brl(economic)

    @rx.var
    def frete_expresso_produto_detalhe_formatado(self) -> str:
        return _format_brl(Decimal("30.00"))

    def _definir_produto_detalhe(
        self,
        product: dict[str, Any],
        fallback: bool,
    ):
        self.produto_detalhe = _normalize_detail_product(product)
        self.produto_detalhe_fallback = fallback
        self.variacao_detalhe_selecionada = (
            _default_detail_variation_index(self.produto_detalhe)
        )
        images = _detail_images(self.produto_detalhe)
        self.imagem_detalhe_selecionada = images[0] if images else ""
        self.quantidade_detalhe = 1
        self.produto_detalhe_status = "ready"

    @rx.event
    def selecionar_imagem_detalhe(self, image_url: str):
        if image_url not in _detail_images(self.produto_detalhe):
            raise ValueError("Imagem de produto inválida.")
        self.imagem_detalhe_selecionada = image_url

    @rx.event
    def selecionar_variacao_detalhe(self, variation_index: str):
        _detail_variation(self.produto_detalhe, variation_index)
        self.variacao_detalhe_selecionada = variation_index
        self.quantidade_detalhe = 1

    @rx.event
    def carregar_catalogo_detalhe_se_necessario(self):
        if not self.produtos:
            self.carregar_dados()

    @rx.event
    def ajustar_quantidade_detalhe(self, delta: int):
        if delta not in (-1, 1):
            raise ValueError("A alteração de quantidade é inválida.")
        stock = self.estoque_produto_detalhe
        if stock <= 0:
            self.quantidade_detalhe = 1
            return
        self.quantidade_detalhe = min(
            max(self.quantidade_detalhe + delta, 1),
            stock,
        )

    @rx.event
    def adicionar_produto_detalhe(self):
        if not self.produto_detalhe:
            raise ValueError("Nenhum produto foi carregado para adicionar.")

        variation = _detail_variation(
            self.produto_detalhe,
            self.variacao_detalhe_selecionada,
        )
        stock = _detail_stock(self.produto_detalhe, variation)
        if stock <= 0:
            self.mensagem_carrinho = "Este produto está esgotado."
            self.carrinho_erro = True
            yield rx.toast.error(self.mensagem_carrinho)
            return

        quantity = min(max(self.quantidade_detalhe, 1), stock)
        existing_quantity = sum(
            _cart_quantity(item)
            for item in self.carrinho
            if str(item.get("id")) == str(self.produto_detalhe.get("id"))
            and item.get("variacao", {}) == (variation or {})
        )
        if existing_quantity + quantity > stock:
            self.mensagem_carrinho = (
                "A quantidade selecionada ultrapassa o estoque disponível."
            )
            self.carrinho_erro = True
            yield rx.toast.error(self.mensagem_carrinho)
            return

        item = _build_cart_item(
            self.produto_detalhe,
            variation,
            self.variacao_detalhe_selecionada,
        )
        item["em_estoque"] = True
        item["quantidade"] = quantity
        self.carrinho = _merge_cart_item(self.carrinho, item)
        self.mensagem_carrinho = f"{item['nome']} adicionado ao carrinho."
        self.carrinho_erro = False
        yield rx.toast.success(self.mensagem_carrinho)

    @rx.event
    def atualizar_cep_produto_detalhe(self, value: str):
        self.cep_produto_detalhe = _format_cep(value)

    @rx.event
    async def buscar_cep_produto_detalhe(self):
        cep_digits = "".join(
            character
            for character in self.cep_produto_detalhe
            if character.isdigit()
        )
        self.cep_produto_detalhe = _format_cep(cep_digits)
        self.cidade_produto_detalhe = ""
        self.uf_produto_detalhe = ""
        self.cep_produto_detalhe_erro = ""
        if len(cep_digits) != 8:
            self.cep_produto_detalhe_status = "error"
            self.cep_produto_detalhe_erro = (
                "Informe um CEP válido com 8 dígitos."
            )
            return

        self.cep_produto_detalhe_status = "loading"
        try:
            status_code, payload = await _consultar_viacep(cep_digits)
        except requests.RequestException as error:
            self.cep_produto_detalhe_status = "error"
            self.cep_produto_detalhe_erro = (
                "Não foi possível consultar o CEP. Tente novamente."
            )
            print(f"Falha ao consultar CEP do produto: {error}")
            return
        except ValueError as error:
            self.cep_produto_detalhe_status = "error"
            self.cep_produto_detalhe_erro = (
                "Resposta inválida do serviço de CEP. Tente novamente."
            )
            print(f"Resposta inválida do ViaCEP: {error}")
            return

        if status_code != 200:
            self.cep_produto_detalhe_status = "error"
            self.cep_produto_detalhe_erro = (
                "Não foi possível consultar o CEP. Tente novamente."
            )
            return
        if not isinstance(payload, dict) or payload.get("erro"):
            self.cep_produto_detalhe_status = "error"
            self.cep_produto_detalhe_erro = (
                "CEP não encontrado. Confira o número e tente novamente."
            )
            return

        city = payload.get("localidade")
        state = payload.get("uf")
        if not isinstance(city, str) or not city.strip():
            self.cep_produto_detalhe_status = "error"
            self.cep_produto_detalhe_erro = (
                "O ViaCEP não retornou a cidade para este CEP."
            )
            return
        if not isinstance(state, str) or not state.strip():
            self.cep_produto_detalhe_status = "error"
            self.cep_produto_detalhe_erro = (
                "O ViaCEP não retornou o estado para este CEP."
            )
            return

        self.cidade_produto_detalhe = city.strip()
        self.uf_produto_detalhe = state.strip()
        self.cep_produto_detalhe_status = "ready"

    @rx.event
    async def carregar_produto(self):
        route_params = self.router.page.params
        product_id = str(route_params.get("id", "")).strip()
        self.produto_detalhe_id = product_id
        self.produto_detalhe = {}
        self.produto_detalhe_erro = ""
        self.produto_detalhe_fallback = False
        self.produto_detalhe_status = "loading"

        if not product_id.isdigit():
            self.produto_detalhe_status = "not_found"
            return

        cached_product = next(
            (
                product
                for product in self.produtos
                if str(product.get("id", "")) == product_id
            ),
            None,
        )
        url = (
            "https://x8ki-letl-twmt.n7.xano.io/api:vForgZRM/produto/"
            f"{product_id}"
        )

        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(url)
            if response.status_code == 404:
                if cached_product is not None:
                    self._usar_produto_detalhe_fallback(cached_product)
                else:
                    self.produto_detalhe_status = "not_found"
                return

            response.raise_for_status()
            payload = response.json()
            if not isinstance(payload, dict):
                raise ValueError("A resposta do produto no Xano é inválida.")
            if str(payload.get("id", "")) != product_id:
                if cached_product is not None:
                    self._usar_produto_detalhe_fallback(cached_product)
                else:
                    self.produto_detalhe_status = "not_found"
                return

            self._definir_produto_detalhe(payload, fallback=False)
        except httpx.HTTPStatusError as error:
            if cached_product is not None:
                self._usar_produto_detalhe_fallback(cached_product)
            else:
                self.produto_detalhe_status = "error"
                self.produto_detalhe_erro = (
                    "Não foi possível carregar este produto no momento."
                )
                print(f"Erro HTTP ao carregar produto {product_id}: {error}")
        except (httpx.RequestError, ValueError) as error:
            if cached_product is not None:
                self._usar_produto_detalhe_fallback(cached_product)
            else:
                self.produto_detalhe_status = "error"
                self.produto_detalhe_erro = (
                    "Não foi possível carregar este produto no momento."
                )
                print(f"Erro ao carregar produto {product_id}: {error}")

    def _usar_produto_detalhe_fallback(self, product: dict[str, Any]):
        self._definir_produto_detalhe(product, fallback=True)


XANO_AUTH_BASE_URL = "https://x8ki-letl-twmt.n7.xano.io/api:vForgZRM/auth"


def _auth_error_message(response: requests.Response | None) -> str:
    """Return a safe, useful error message supplied by the authentication API."""
    if response is None:
        return ""
    try:
        payload = response.json()
    except ValueError:
        return ""
    if not isinstance(payload, dict):
        return ""
    message = payload.get("message") or payload.get("error")
    return message.strip() if isinstance(message, str) else ""


def _xano_error_message(response: httpx.Response) -> str:
    try:
        payload = response.json()
    except ValueError:
        return ""
    if not isinstance(payload, dict):
        return ""
    message = payload.get("message") or payload.get("error")
    return message.strip() if isinstance(message, str) else ""


def _auth_user(payload: dict[str, Any]) -> dict[str, Any]:
    """Extract the user whether Xano returns it nested or at the top level."""
    user = payload.get("user")
    return user if isinstance(user, dict) else payload


class AuthState(ProductState):
    email: str = ""
    password: str = ""
    confirm_password: str = ""
    nome: str = ""
    user_id: str = ""
    token: str = rx.LocalStorage("", name="suplementa_plus_auth_token")
    role: str = ""
    auth_error: str = ""
    auth_message: str = ""
    show_modal: bool = False
    is_login_view: bool = True

    @rx.var
    def is_logged_in(self) -> bool:
        return bool(self.token.strip())

    @rx.event
    def atualizar_email(self, value: str):
        self.email = value
        self.auth_error = ""
        self.auth_message = ""

    @rx.event
    def atualizar_senha(self, value: str):
        self.password = value
        self.auth_error = ""
        self.auth_message = ""

    @rx.event
    def atualizar_confirmacao_senha(self, value: str):
        self.confirm_password = value
        self.auth_error = ""
        self.auth_message = ""

    @rx.event
    def atualizar_nome(self, value: str):
        self.nome = value
        self.auth_error = ""
        self.auth_message = ""

    @rx.event
    def toggle_modal(self):
        self.show_modal = not self.show_modal
        if not self.show_modal:
            self._limpar_formulario_auth()
        else:
            self.auth_error = ""
            self.auth_message = ""

    @rx.event
    async def iniciar_checkout(self):
        self.checkout_mensagem = ""
        if not self.carrinho:
            self.mensagem_carrinho = (
                "Adicione pelo menos um item antes de finalizar."
            )
            self.carrinho_erro = True
            return

        self.mensagem_carrinho = ""
        self.carrinho_erro = False
        if not self.is_logged_in:
            if not self.show_modal:
                yield AuthState.toggle_modal
            yield rx.toast.warning(
                "Inicie sessão ou crie conta para finalizar a compra."
            )
            return

        yield rx.redirect("/checkout")

    @rx.event
    def alternar_formulario_auth(self):
        self.is_login_view = not self.is_login_view
        self.auth_error = ""
        self.auth_message = ""
        self.confirm_password = ""

    def _limpar_formulario_auth(self):
        self.password = ""
        self.confirm_password = ""
        self.auth_error = ""
        self.auth_message = ""
        self.is_login_view = True

    @rx.event
    def login(self):
        self.auth_error = ""
        self.auth_message = ""
        email = self.email.strip()
        if not email or not self.password:
            self.auth_error = "Informe o e-mail e a senha."
            return

        try:
            response = requests.post(
                f"{XANO_AUTH_BASE_URL}/login",
                json={"email": email, "password": self.password},
                timeout=10,
            )
        except requests.RequestException as error:
            print(f"Falha na requisição de login ao Xano: {error}")
            self.auth_error = (
                "Não foi possível conectar ao serviço de autenticação. "
                "Tente novamente."
            )
            return

        if not response.ok:
            self.auth_error = _auth_error_message(response) or (
                f"Não foi possível entrar (HTTP {response.status_code})."
            )
            return

        try:
            payload = response.json()
        except ValueError:
            self.auth_error = (
                "O serviço de autenticação retornou uma resposta inválida."
            )
            return
        if not isinstance(payload, dict):
            self.auth_error = (
                "O serviço de autenticação retornou uma resposta inválida."
            )
            return

        token = payload.get("authToken") or payload.get("auth_token") or payload.get(
            "token"
        )
        if not isinstance(token, str) or not token.strip():
            self.auth_error = (
                "O serviço de autenticação não retornou um token válido."
            )
            return

        user = _auth_user(payload)
        role = user.get("role")
        self.token = token.strip()
        self.user_id = str(user.get("id") or user.get("user_id") or "")
        self.email = str(user.get("email") or email)
        self.nome = str(user.get("nome") or user.get("name") or "")
        self.role = (
            role
            if isinstance(role, str) and role in {"cliente", "admin"}
            else ""
        )
        self.password = ""
        self.confirm_password = ""
        self.show_modal = False
        self.is_login_view = True
        yield rx.toast.success(
            "Login realizado com sucesso!",
            position="top-right",
        )

    @rx.event
    def signup(self):
        self.auth_error = ""
        self.auth_message = ""
        email = self.email.strip()
        nome = self.nome.strip()
        if not nome:
            self.auth_error = "Informe seu nome para criar a conta."
            return
        if not email or not self.password:
            self.auth_error = "Informe o e-mail e a senha para criar a conta."
            return
        if self.password != self.confirm_password:
            self.auth_error = "As senhas não coincidem"
            return

        try:
            response = requests.post(
                f"{XANO_AUTH_BASE_URL}/signup",
                json={
                    "name": nome,
                    "email": email,
                    "password": self.password,
                    "role": "cliente",
                },
                timeout=10,
            )
        except requests.RequestException as error:
            print(f"Falha na requisição de cadastro ao Xano: {error}")
            self.auth_error = (
                "Não foi possível conectar ao serviço de autenticação. "
                "Tente novamente."
            )
            return

        if not response.ok:
            self.auth_error = _auth_error_message(response) or (
                f"Não foi possível criar a conta (HTTP {response.status_code})."
            )
            return

        self.password = ""
        self.confirm_password = ""
        self.is_login_view = True
        self.auth_message = "Conta criada com sucesso. Faça login para continuar."

    @rx.event
    def logout(self):
        self.token = ""
        self.email = ""
        self.password = ""
        self.confirm_password = ""
        self.nome = ""
        self.user_id = ""
        self.role = ""
        self.auth_error = ""
        self.auth_message = ""
        self.show_modal = False
        self.is_login_view = True

    @rx.event
    def check_session(self):
        self.auth_error = ""
        self.auth_message = ""
        if not self.token.strip():
            self.nome = ""
            self.user_id = ""
            self.role = ""
            return

        try:
            response = requests.get(
                f"{XANO_AUTH_BASE_URL}/me",
                headers={"Authorization": f"Bearer {self.token}"},
                timeout=10,
            )
        except requests.RequestException as error:
            print(f"Falha ao validar a sessão no Xano: {error}")
            self.auth_error = (
                "Não foi possível validar a sessão. Verifique a conexão e tente "
                "novamente."
            )
            return

        if response.status_code in {401, 403}:
            self.logout()
            self.auth_error = "Sua sessão expirou. Entre novamente."
            return
        if not response.ok:
            self.auth_error = _auth_error_message(response) or (
                f"Não foi possível validar a sessão "
                f"(HTTP {response.status_code})."
            )
            return

        try:
            payload = response.json()
        except ValueError:
            self.auth_error = (
                "O serviço de autenticação retornou uma resposta inválida."
            )
            return
        if not isinstance(payload, dict):
            self.auth_error = (
                "O serviço de autenticação retornou uma resposta inválida."
            )
            return

        user = _auth_user(payload)
        role = user.get("role")
        self.user_id = str(user.get("id") or user.get("user_id") or "")
        self.email = str(user.get("email") or self.email)
        self.nome = str(user.get("nome") or user.get("name") or "")
        self.role = (
            role
            if isinstance(role, str) and role in {"cliente", "admin"}
            else ""
        )


class CheckoutState(AuthState):
    cep: str = ""
    rua: str = ""
    numero: str = ""
    complemento: str = ""
    bairro: str = ""
    cidade: str = ""
    estado: str = ""
    salvar_endereco: bool = False
    metodo_pagamento: str = "cartao"
    enderecos_salvos: list[dict[str, Any]] = []
    cpf: str = ""
    processando_pedido: bool = False
    modal_pagamento_aberto: bool = False
    pedido_cobranca_id: int = 0
    valor_cobranca_formatado: str = ""
    pix_qr_code: str = ""
    pix_payload: str = ""
    invoice_url: str = ""
    pix_copiado: bool = False

    @rx.var
    def subtotal(self) -> float:
        subtotal, _, _ = _cart_totals(
            self.carrinho,
            self.frete_modalidade,
        )
        return float(subtotal)

    @rx.var
    def frete(self) -> float:
        _, frete, _ = _cart_totals(
            self.carrinho,
            self.frete_modalidade,
        )
        return float(frete)

    @rx.var
    def valor_desconto_pix(self) -> float:
        if self.metodo_pagamento == "pix":
            return round(self.subtotal * 0.05, 2)
        return 0.0

    @rx.var
    def valor_desconto_pix_formatado(self) -> str:
        return _format_brl(Decimal(str(self.valor_desconto_pix)))

    @rx.var
    def valor_total(self) -> float:
        return round(
            self.subtotal + self.frete - self.valor_desconto_pix,
            2,
        )

    @rx.var
    def valor_total_formatado(self) -> str:
        return _format_brl(Decimal(str(self.valor_total)))

    @rx.event
    def atualizar_cep(self, value: str):
        self.cep = value

    @rx.event
    def atualizar_rua(self, value: str):
        self.rua = value

    @rx.event
    def atualizar_numero(self, value: str):
        self.numero = value

    @rx.event
    def atualizar_complemento(self, value: str):
        self.complemento = value

    @rx.event
    def atualizar_bairro(self, value: str):
        self.bairro = value

    @rx.event
    def atualizar_cidade(self, value: str):
        self.cidade = value

    @rx.event
    def atualizar_estado(self, value: str):
        self.estado = value

    @rx.event
    def atualizar_salvar_endereco(self, checked: bool):
        self.salvar_endereco = bool(checked)

    @rx.event
    def selecionar_metodo_pagamento(self, value: str):
        if value not in {"pix", "cartao"}:
            raise ValueError("Método de pagamento inválido.")
        self.metodo_pagamento = value

    @rx.event
    def atualizar_cpf(self, value: str):
        self.cpf = value

    @rx.event
    def copiar_codigo_pix(self):
        if not self.pix_payload:
            yield rx.toast.error(
                "O código Pix não está disponível para copiar.",
                position="top-right",
            )
            return
        yield rx.set_clipboard(self.pix_payload)
        self.pix_copiado = True
        yield rx.toast.success(
            "Código Pix copiado!",
            position="top-right",
        )

    @rx.event
    def fechar_modal_pagamento(self):
        self.modal_pagamento_aberto = False
        self.pedido_cobranca_id = 0
        self.valor_cobranca_formatado = ""
        self.pix_qr_code = ""
        self.pix_payload = ""
        self.invoice_url = ""
        self.pix_copiado = False
        yield rx.redirect("/conta")

    @rx.event
    async def carregar_enderecos(self):
        token = self.token.strip()
        if not token:
            self.enderecos_salvos = []
            return

        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(
                    "https://x8ki-letl-twmt.n7.xano.io/api:vForgZRM/enderecos",
                    headers={"Authorization": f"Bearer {token}"},
                )
                response.raise_for_status()
            payload = response.json()
        except httpx.HTTPError as error:
            self.enderecos_salvos = []
            print(f"Falha ao carregar endereços salvos: {error}")
            yield rx.toast.error(
                "Não foi possível carregar os endereços salvos.",
                position="top-right",
            )
            return
        except ValueError as error:
            self.enderecos_salvos = []
            print(f"Resposta inválida ao carregar endereços salvos: {error}")
            yield rx.toast.error(
                "O serviço de endereços retornou uma resposta inválida.",
                position="top-right",
            )
            return

        if not isinstance(payload, list) or not all(
            isinstance(endereco, dict) for endereco in payload
        ):
            self.enderecos_salvos = []
            yield rx.toast.error(
                "O serviço de endereços retornou uma lista inválida.",
                position="top-right",
            )
            return

        self.enderecos_salvos = payload

    @rx.event
    def selecionar_endereco(self, endereco: dict[str, Any]):
        self.cep = str(endereco.get("cep") or "")
        self.rua = str(endereco.get("rua") or "")
        self.numero = str(endereco.get("numero") or "")
        self.complemento = str(endereco.get("complemento") or "")
        self.bairro = str(endereco.get("bairro") or "")
        self.cidade = str(endereco.get("cidade") or "")
        self.estado = str(endereco.get("estado") or "")

    @rx.event
    async def buscar_cep(self, cep_input: str):
        cep_digits = "".join(ch for ch in (cep_input or "") if ch.isdigit())
        self.cep = cep_digits
        if len(cep_digits) != 8:
            yield rx.toast.warning(
                "Informe um CEP válido com 8 dígitos antes de consultar.",
                position="top-right",
            )
            return

        try:
            status_code, payload = await _consultar_viacep(cep_digits)
        except requests.RequestException:
            yield rx.toast.warning(
                "Não foi possível consultar o CEP. Preencha o endereço manualmente.",
                position="top-right",
            )
            return
        except ValueError:
            yield rx.toast.warning(
                "Resposta inválida do serviço de CEP. Tente novamente.",
                position="top-right",
            )
            return

        if status_code != 200:
            yield rx.toast.warning(
                "Não foi possível localizar este CEP no momento. Tente novamente.",
                position="top-right",
            )
            return

        if not isinstance(payload, dict):
            yield rx.toast.warning(
                "Resposta inválida do serviço de CEP. Tente novamente.",
                position="top-right",
            )
            return

        if payload.get("erro"):
            yield rx.toast.warning(
                "CEP não encontrado. Preencha o endereço manualmente.",
                position="top-right",
            )
            return

        self.rua = payload.get("logradouro") or self.rua
        self.bairro = payload.get("bairro") or self.bairro
        self.cidade = payload.get("localidade") or self.cidade
        self.estado = payload.get("uf") or self.estado
        self.complemento = payload.get("complemento") or self.complemento
        yield rx.toast.success(
            "Endereço preenchido automaticamente.",
            position="top-right",
        )

    def _validar_endereco(self) -> list[str]:
        required_fields = {
            "CEP": self.cep,
            "rua": self.rua,
            "número": self.numero,
            "bairro": self.bairro,
            "cidade": self.cidade,
            "estado": self.estado,
        }
        return [
            label for label, value in required_fields.items() if not value.strip()
        ]

    @rx.event
    async def salvar_endereco_bd(self):
        missing_fields = self._validar_endereco()
        if missing_fields:
            yield rx.toast.error(
                "Preencha os campos obrigatórios do endereço: "
                + ", ".join(missing_fields)
                + ".",
                position="top-right",
            )
            return

        token = self.token.strip()
        if not token:
            yield rx.toast.error(
                "Sua sessão expirou. Entre novamente para salvar o endereço.",
                position="top-right",
            )
            return
        if not self.user_id.strip():
            yield rx.toast.error(
                "Não foi possível identificar sua conta. Entre novamente.",
                position="top-right",
            )
            return

        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.post(
                    "https://x8ki-letl-twmt.n7.xano.io/api:vForgZRM/enderecos",
                    json={
                        "user_id": self.user_id,
                        "cep": self.cep,
                        "rua": self.rua,
                        "numero": self.numero,
                        "complemento": self.complemento,
                        "bairro": self.bairro,
                        "cidade": self.cidade,
                        "estado": self.estado,
                    },
                    headers={"Authorization": f"Bearer {token}"},
                )
        except httpx.RequestError:
            yield rx.toast.error(
                "Não foi possível salvar o endereço. Tente novamente.",
                position="top-right",
            )
            return

        if not response.is_success:
            yield rx.toast.error(
                "Falha ao salvar o endereço "
                f"(HTTP {response.status_code}).",
                position="top-right",
            )
            return

        yield rx.toast.success(
            "Endereço salvo com sucesso!",
            position="top-right",
        )

    @rx.event
    async def finalizar_pedido(self):
        if self.processando_pedido:
            return

        if not self.carrinho:
            yield rx.toast.error(
                "Adicione pelo menos um item antes de finalizar.",
                position="top-right",
            )
            return

        missing_fields = self._validar_endereco()
        if missing_fields:
            yield rx.toast.error(
                "Preencha os campos obrigatórios do endereço: "
                + ", ".join(missing_fields)
                + ".",
                position="top-right",
            )
            return

        cpf_limpo = "".join(ch for ch in self.cpf if ch.isdigit())
        if len(cpf_limpo) != 11:
            yield rx.toast.error(
                "Informe um CPF válido com 11 dígitos.",
                position="top-right",
            )
            return

        token = self.token.strip()
        if not token:
            yield rx.toast.error(
                "Sua sessão expirou. Entre novamente para registrar o pedido.",
                position="top-right",
            )
            return

        endereco_resumo = (
            f"{self.rua}, {self.numero}"
            + (f", {self.complemento}" if self.complemento.strip() else "")
            + f" - {self.bairro}, {self.cidade} - {self.estado}, CEP {self.cep}"
        )
        itens_json = [
            {
                "id": item.get("id"),
                "nome": str(item.get("nome") or "Produto"),
                "variacao": item.get("variacao") or {},
                "quantidade": _cart_quantity(item),
                "preco_unitario": str(_cart_price(item)),
            }
            for item in self.carrinho
        ]
        payload = {
            "endereco_resumo": endereco_resumo,
            "itens_json": itens_json,
            "subtotal": self.subtotal,
            "desconto_pix": self.valor_desconto_pix,
            "total": self.valor_total,
            "forma_pagamento": self.metodo_pagamento,
        }

        self.processando_pedido = True
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                if self.pedido_cobranca_id <= 0:
                    response = await client.post(
                        "https://x8ki-letl-twmt.n7.xano.io/api:vForgZRM/pedidos",
                        json=payload,
                        headers={"Authorization": f"Bearer {token}"},
                    )
                    if response.status_code != 200:
                        yield rx.toast.error(
                            _xano_error_message(response)
                            or "Não foi possível registrar o pedido.",
                            position="top-right",
                        )
                        return
                    try:
                        pedido = response.json()
                    except ValueError as error:
                        print(f"Resposta inválida ao criar pedido no Xano: {error}")
                        yield rx.toast.error(
                            "O serviço de pedidos retornou uma resposta inválida.",
                            position="top-right",
                        )
                        return
                    if not isinstance(pedido, dict) or type(pedido.get("id")) is not int:
                        print("Resposta inválida ao criar pedido no Xano: ID ausente.")
                        yield rx.toast.error(
                            "O serviço de pedidos não retornou um identificador válido.",
                            position="top-right",
                        )
                        return
                    self.pedido_cobranca_id = pedido["id"]

                response = await client.post(
                    "https://x8ki-letl-twmt.n7.xano.io/api:vForgZRM/pedidos/cobrar",
                    json={
                        "pedido_id": self.pedido_cobranca_id,
                        "cpf": cpf_limpo,
                    },
                    headers={"Authorization": f"Bearer {token}"},
                )
                if response.status_code != 200:
                    yield rx.toast.error(
                        _xano_error_message(response)
                        or "Não foi possível gerar a cobrança.",
                        position="top-right",
                    )
                    return

                try:
                    cobranca = response.json()
                except ValueError as error:
                    print(f"Resposta inválida ao gerar cobrança no Xano: {error}")
                    yield rx.toast.error(
                        "O serviço de pagamentos retornou uma resposta inválida.",
                        position="top-right",
                    )
                    return

                if not isinstance(cobranca, dict):
                    yield rx.toast.error(
                        "O serviço de pagamentos retornou uma resposta inválida.",
                        position="top-right",
                    )
                    return

                pix_qr_code = cobranca.get("pix_qr_code") or ""
                pix_payload = cobranca.get("pix_payload") or ""
                invoice_url = cobranca.get("invoice_url") or ""
                if not all(
                    isinstance(value, str)
                    for value in (pix_qr_code, pix_payload, invoice_url)
                ):
                    yield rx.toast.error(
                        "O serviço de pagamentos retornou dados inválidos.",
                        position="top-right",
                    )
                    return
                if not pix_qr_code and not invoice_url:
                    yield rx.toast.error(
                        "A cobrança foi criada sem QR Code Pix ou link de pagamento.",
                        position="top-right",
                    )
                    return

                self.pix_qr_code = (
                    pix_qr_code
                    if not pix_qr_code or pix_qr_code.startswith("data:image/")
                    else f"data:image/png;base64,{pix_qr_code}"
                )
                self.pix_payload = pix_payload
                self.invoice_url = invoice_url
                self.valor_cobranca_formatado = _format_brl(
                    Decimal(str(self.valor_total))
                )
                self.pix_copiado = False
                self.carrinho = []
                self.variacoes_selecionadas = {}
                self.mensagem_carrinho = ""
                self.carrinho_erro = False
                self.modal_pagamento_aberto = True
                yield rx.toast.success(
                    "Pedido registrado e cobrança gerada!",
                    position="top-right",
                )
        except httpx.RequestError as error:
            print(f"Falha ao registrar pedido/cobrança no Xano: {error}")
            yield rx.toast.error(
                "Não foi possível registrar o pedido ou gerar a cobrança. "
                "Tente novamente.",
                position="top-right",
            )
        finally:
            self.processando_pedido = False


class AccountState(AuthState):
    enderecos: list[dict[str, Any]] = []
    carregando_enderecos: bool = False
    pedidos: list[dict[str, Any]] = []
    carregando_pedidos: bool = False
    erro_carregamento_pedidos: bool = False
    senha_atual: str = ""
    nova_senha: str = ""
    confirmar_nova_senha: str = ""
    salvando_senha: bool = False
    modal_excluir_conta_aberto: bool = False
    excluindo_conta: bool = False

    @rx.event
    def set_senha_atual(self, valor: str):
        self.senha_atual = valor

    @rx.event
    def set_nova_senha(self, valor: str):
        self.nova_senha = valor

    @rx.event
    def set_confirmar_nova_senha(self, valor: str):
        self.confirmar_nova_senha = valor

    @rx.event
    def set_modal_excluir_conta_aberto(self, aberto: bool):
        self.modal_excluir_conta_aberto = aberto

    @rx.event
    async def carregar_pedidos(self):
        token = self.token.strip()
        if not token:
            self.pedidos = []
            self.show_modal = True
            self.is_login_view = True
            self.auth_error = "Faça login para acessar sua conta."
            yield rx.redirect("/")
            return

        self.carregando_pedidos = True
        self.erro_carregamento_pedidos = False
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(
                    "https://x8ki-letl-twmt.n7.xano.io/api:vForgZRM/pedidos",
                    headers={"Authorization": f"Bearer {token}"},
                )
                response.raise_for_status()
                payload = response.json()
        except httpx.HTTPError as error:
            self.pedidos = []
            self.erro_carregamento_pedidos = True
            print(f"Falha ao carregar pedidos da conta: {error}")
            yield rx.toast.error(
                "Não foi possível carregar os pedidos.",
                position="top-right",
            )
        except ValueError as error:
            self.pedidos = []
            self.erro_carregamento_pedidos = True
            print(f"Resposta inválida ao carregar pedidos da conta: {error}")
            yield rx.toast.error(
                "O serviço de pedidos retornou uma resposta inválida.",
                position="top-right",
            )
        else:
            if not isinstance(payload, list) or not all(
                isinstance(pedido, dict) for pedido in payload
            ):
                self.pedidos = []
                self.erro_carregamento_pedidos = True
                yield rx.toast.error(
                    "O serviço de pedidos retornou uma lista inválida.",
                    position="top-right",
                )
            else:
                try:
                    pedidos_normalizados = []
                    for pedido in payload:
                        pedido_id = pedido.get("id", pedido.get("pedido_id"))
                        if not isinstance(pedido_id, (int, str)) or not str(
                            pedido_id
                        ).strip():
                            raise ValueError("Pedido sem identificador válido.")

                        itens = pedido.get("itens_json") or pedido.get("itens") or []
                        if not isinstance(itens, list) or not all(
                            isinstance(item, dict) for item in itens
                        ):
                            raise ValueError("Lista de itens inválida.")

                        total = Decimal(str(pedido.get("total", 0)))
                        if not total.is_finite():
                            raise ValueError("Total do pedido inválido.")

                        invoice_url = pedido.get("invoice_url") or ""
                        if not isinstance(invoice_url, str):
                            raise ValueError("URL da fatura inválida.")
                        invoice_url = invoice_url.strip()
                        status = str(
                            pedido.get("status") or "Aguardando Pagamento"
                        )
                        status_pendente = status.strip().casefold() in {
                            "pendente",
                            "pending",
                            "aguardando pagamento",
                            "aguardando_pagamento",
                        }

                        pedidos_normalizados.append(
                            {
                                **pedido,
                                "id_exibicao": str(pedido_id),
                                "data_exibicao": str(
                                    pedido.get("created_at")
                                    or pedido.get("data")
                                    or "Data não informada"
                                ),
                                "status_exibicao": status,
                                "forma_pagamento_exibicao": str(
                                    pedido.get("forma_pagamento")
                                    or "Não informada"
                                ),
                                "endereco_resumo_exibicao": str(
                                    pedido.get("endereco_resumo")
                                    or "Endereço não informado"
                                ),
                                "itens_resumo": ", ".join(
                                    f"{item.get('quantidade', 1)} × "
                                    f"{str(item.get('nome') or 'Produto')}"
                                    for item in itens
                                ),
                                "total_formatado": _format_brl(total),
                                "invoice_url": invoice_url,
                                "pode_pagar": bool(invoice_url) and status_pendente,
                            }
                        )
                except (InvalidOperation, TypeError, ValueError) as error:
                    self.pedidos = []
                    self.erro_carregamento_pedidos = True
                    print(f"Resposta inválida ao carregar pedidos da conta: {error}")
                    yield rx.toast.error(
                        "O serviço de pedidos retornou uma lista inválida.",
                        position="top-right",
                    )
                else:
                    self.pedidos = pedidos_normalizados
        finally:
            self.carregando_pedidos = False

    @rx.event
    async def carregar_enderecos(self):
        token = self.token.strip()
        if not token:
            self.enderecos = []
            self.show_modal = True
            self.is_login_view = True
            self.auth_error = "Faça login para acessar sua conta."
            yield rx.redirect("/")
            return

        self.carregando_enderecos = True
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(
                    "https://x8ki-letl-twmt.n7.xano.io/api:vForgZRM/enderecos",
                    headers={"Authorization": f"Bearer {token}"},
                )
                response.raise_for_status()
                payload = response.json()
        except httpx.HTTPError as error:
            self.enderecos = []
            print(f"Falha ao carregar endereços da conta: {error}")
            yield rx.toast.error(
                "Não foi possível carregar os endereços.",
                position="top-right",
            )
        except ValueError as error:
            self.enderecos = []
            print(f"Resposta inválida ao carregar endereços da conta: {error}")
            yield rx.toast.error(
                "O serviço de endereços retornou uma resposta inválida.",
                position="top-right",
            )
        else:
            if not isinstance(payload, list) or not all(
                isinstance(endereco, dict)
                and type(endereco.get("id")) is int
                for endereco in payload
            ):
                self.enderecos = []
                yield rx.toast.error(
                    "O serviço de endereços retornou uma lista inválida.",
                    position="top-right",
                )
            else:
                campos_endereco = (
                    "rua",
                    "numero",
                    "bairro",
                    "cidade",
                    "estado",
                    "cep",
                )
                self.enderecos = [
                    {
                        **endereco,
                        **{
                            campo: str(endereco.get(campo) or "")
                            for campo in campos_endereco
                        },
                    }
                    for endereco in payload
                ]
        finally:
            self.carregando_enderecos = False

    @rx.event
    async def deletar_endereco(self, endereco_id: int):
        token = self.token.strip()
        if not token:
            self.show_modal = True
            self.is_login_view = True
            self.auth_error = "Faça login para acessar sua conta."
            yield rx.redirect("/")
            return

        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.delete(
                    "https://x8ki-letl-twmt.n7.xano.io/api:vForgZRM/"
                    f"enderecos/{endereco_id}",
                    headers={"Authorization": f"Bearer {token}"},
                )
                response.raise_for_status()
        except httpx.HTTPError as error:
            print(f"Falha ao remover endereço da conta: {error}")
            yield rx.toast.error(
                "Não foi possível remover o endereço.",
                position="top-right",
            )
            return

        self.enderecos = [
            endereco
            for endereco in self.enderecos
            if str(endereco.get("id")) != str(endereco_id)
        ]
        yield rx.toast.success("Endereço removido!", position="top-right")

    @rx.event
    async def alterar_senha(self):
        if (
            not self.senha_atual.strip()
            or not self.nova_senha.strip()
            or not self.confirmar_nova_senha.strip()
        ):
            yield rx.toast.error(
                "Preencha todos os campos de senha.",
                position="top-right",
            )
            return
        if self.nova_senha != self.confirmar_nova_senha:
            yield rx.toast.error(
                "A nova senha e a confirmação não coincidem.",
                position="top-right",
            )
            return
        if len(self.nova_senha) < 6:
            yield rx.toast.error(
                "A nova senha deve ter pelo menos 6 caracteres.",
                position="top-right",
            )
            return

        token = self.token.strip()
        if not token:
            yield rx.toast.error(
                "Sua sessão expirou. Entre novamente para alterar a senha.",
                position="top-right",
            )
            return

        self.salvando_senha = True
        response: httpx.Response | None = None
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.post(
                    "https://x8ki-letl-twmt.n7.xano.io/api:vForgZRM/"
                    "auth/change_password",
                    json={
                        "senha_atual": self.senha_atual,
                        "nova_senha": self.nova_senha,
                    },
                    headers={"Authorization": f"Bearer {token}"},
                )
        except httpx.RequestError as error:
            print(f"Falha ao alterar senha no Xano: {error}")
        finally:
            self.salvando_senha = False

        if response is None:
            yield rx.toast.error(
                "Não foi possível alterar a senha. Tente novamente.",
                position="top-right",
            )
            return
        if response.status_code != 200:
            yield rx.toast.error(
                _xano_error_message(response)
                or "Não foi possível alterar a senha.",
                position="top-right",
            )
            return

        self.senha_atual = ""
        self.nova_senha = ""
        self.confirmar_nova_senha = ""
        yield rx.toast.success(
            "Senha alterada com sucesso!",
            position="top-right",
        )

    @rx.event
    def abrir_modal_excluir_conta(self):
        self.modal_excluir_conta_aberto = True

    @rx.event
    def fechar_modal_excluir_conta(self):
        if not self.excluindo_conta:
            self.modal_excluir_conta_aberto = False

    @rx.event
    async def excluir_conta(self):
        token = self.token.strip()
        if not token:
            yield rx.toast.error(
                "Sua sessão expirou. Entre novamente para excluir a conta.",
                position="top-right",
            )
            return
        if self.excluindo_conta:
            return

        self.excluindo_conta = True
        response: httpx.Response | None = None
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.delete(
                    "https://x8ki-letl-twmt.n7.xano.io/api:vForgZRM/"
                    "auth/delete_account",
                    headers={"Authorization": f"Bearer {token}"},
                )
        except httpx.RequestError as error:
            print(f"Falha ao excluir conta no Xano: {error}")
        finally:
            self.excluindo_conta = False

        if response is None:
            yield rx.toast.error(
                "Não foi possível excluir a conta. Tente novamente.",
                position="top-right",
            )
            return
        if response.status_code != 200:
            yield rx.toast.error(
                _xano_error_message(response)
                or "Não foi possível excluir a conta.",
                position="top-right",
            )
            return

        self.logout()
        self.enderecos = []
        self.carregando_enderecos = False
        self.senha_atual = ""
        self.nova_senha = ""
        self.confirmar_nova_senha = ""
        self.modal_excluir_conta_aberto = False
        self.carrinho = []
        self.variacoes_selecionadas = {}
        self.mensagem_carrinho = ""
        self.carrinho_erro = False
        self.checkout_mensagem = ""
        yield rx.toast.info("Sua conta foi excluída.", position="top-right")
        yield rx.redirect("/")
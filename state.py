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
            produtos = _xano_product_records(res_prod.json())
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


def _auth_role(user: dict[str, Any]) -> str:
    role = user.get("role")
    return role if isinstance(role, str) and role in {"admin", "user"} else ""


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

    @rx.var
    def user_role(self) -> str:
        return self.role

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
        user = _auth_user(payload)
        self.token = token.strip()
        self.user_id = str(user.get("id") or user.get("user_id") or "")
        self.email = str(user.get("email") or email)
        self.nome = str(user.get("nome") or user.get("name") or "")
        self.role = _auth_role(user)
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
                    "role": "user",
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
        user = _auth_user(payload)
        self.user_id = str(user.get("id") or user.get("user_id") or "")
        self.email = str(user.get("email") or self.email)
        self.nome = str(user.get("nome") or user.get("name") or "")
        self.role = _auth_role(user)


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


ADMIN_API_BASE_URL = "https://x8ki-letl-twmt.n7.xano.io/api:vForgZRM"
ADMIN_ORDER_STATUSES = (
    "Aguardando Pagamento",
    "Pago",
    "Em Separação",
    "Enviado",
    "Entregue",
    "Cancelado",
)


def _admin_json_list(value: Any, field_name: str) -> list[Any]:
    if value is None or value == "":
        return []
    if isinstance(value, str):
        try:
            value = json.loads(value)
        except json.JSONDecodeError as error:
            raise ValueError(f"{field_name} contém JSON inválido.") from error
    if not isinstance(value, list):
        raise ValueError(f"{field_name} deve ser uma lista.")
    return value


def _admin_records(payload: Any, label: str) -> list[dict[str, Any]]:
    if not isinstance(payload, list) or not all(
        isinstance(item, dict) for item in payload
    ):
        raise ValueError(f"A resposta de {label} não é uma lista válida.")
    return payload


def _xano_product_records(payload: Any) -> list[dict[str, Any]]:
    if not isinstance(payload, list) or not all(
        isinstance(product, dict) for product in payload
    ):
        raise ValueError("A resposta de produtos do Xano é inválida.")
    return payload


def _admin_items_summary(value: Any) -> str:
    try:
        items = _admin_json_list(value, "itens_json")
    except ValueError:
        return "Itens indisponíveis (dados inválidos)"
    if not all(isinstance(item, dict) for item in items):
        return "Itens indisponíveis (dados inválidos)"
    return ", ".join(
        f"{item.get('quantidade', 1)} × "
        f"{str(item.get('nome') or item.get('Nome') or 'Produto')}"
        for item in items
    ) or "Sem itens"


def _admin_low_stock_count(products: list[dict[str, Any]]) -> int:
    count = 0
    for product in products:
        try:
            stock = Decimal(str(product["estoque"]))
        except (KeyError, InvalidOperation, TypeError) as error:
            raise ValueError("Produto contém um estoque inválido.") from error
        if not stock.is_finite() or stock != stock.to_integral_value():
            raise ValueError("Produto contém um estoque inválido.")
        if stock <= 5:
            count += 1
    return count


def _admin_revenue(orders: list[dict[str, Any]]) -> Decimal:
    revenue = Decimal("0")
    for order in orders:
        if str(order.get("status", "")).strip().casefold() == "cancelado":
            continue
        try:
            total = Decimal(str(order["total"]))
        except (KeyError, InvalidOperation, TypeError) as error:
            raise ValueError("Pedido contém um total inválido.") from error
        if not total.is_finite():
            raise ValueError("Pedido contém um total inválido.")
        revenue += total
    return revenue


class AdminState(AuthState):
    produtos_admin: list[dict[str, Any]] = []
    categorias_admin: list[dict[str, Any]] = []
    pedidos_admin: list[dict[str, Any]] = []
    carregando_admin: bool = False
    carregando_produtos_admin: bool = False
    carregando_categorias_admin: bool = False
    carregando_pedidos_admin: bool = False
    erro_admin: str = ""
    busca_admin: str = ""
    filtro_categoria_admin: str = ""
    filtro_status_pedido: str = ""
    filtro_confirmacao: str = ""
    modal_produto_aberto: bool = False
    modal_categoria_aberto: bool = False
    confirmacao_exclusao_aberta: bool = False
    exclusao_tipo: str = ""
    exclusao_id: str = ""
    produto_id_edicao: str = ""
    categoria_id_edicao: str = ""
    produto_nome: str = ""
    produto_marca: str = ""
    produto_categoria_id: str = ""
    produto_preco_base: str = ""
    produto_estoque: str = ""
    produto_objetivo_tags: list[str] = []
    produto_variacoes: list[dict[str, str]] = []
    produto_imagem_url: str = ""
    produto_descricao: str = ""
    produto_alertas: list[str] = []
    produto_destaque: bool = False
    produto_imagens_extras: list[str] = []
    categoria_nome: str = ""
    categoria_descricao: str = ""
    salvando_admin: bool = False

    @rx.var
    def is_admin(self) -> bool:
        return bool(self.token.strip()) and self.user_role == "admin"

    @rx.var
    def total_produtos_admin(self) -> int:
        return len(self.produtos_admin)

    @rx.var
    def estoque_baixo_admin(self) -> int:
        return _admin_low_stock_count(self.produtos_admin)

    @rx.var
    def total_pedidos_admin(self) -> int:
        return len(self.pedidos_admin)

    @rx.var
    def faturamento_total_admin(self) -> float:
        return float(_admin_revenue(self.pedidos_admin))

    @rx.var
    def faturamento_total_formatado(self) -> str:
        return _format_brl(Decimal(str(self.faturamento_total_admin)))

    @rx.var
    def produtos_filtrados_admin(self) -> list[dict[str, Any]]:
        query = self.busca_admin.strip().casefold()
        return [
            product
            for product in self.produtos_admin
            if (not query or query in self._texto_produto(product))
            and (
                not self.filtro_categoria_admin
                or str(product.get("categoria_id", "")) == self.filtro_categoria_admin
            )
        ]

    @rx.var
    def pedidos_filtrados_admin(self) -> list[dict[str, Any]]:
        return [
            order
            for order in self.pedidos_admin
            if not self.filtro_status_pedido
            or order.get("status") == self.filtro_status_pedido
        ]

    @staticmethod
    def _estoque_produto(product: dict[str, Any]) -> int:
        try:
            stock = Decimal(str(product["estoque"]))
        except (KeyError, InvalidOperation, TypeError) as error:
            raise ValueError("Produto contém um estoque inválido.") from error
        if not stock.is_finite() or stock != stock.to_integral_value():
            raise ValueError("Produto contém um estoque inválido.")
        return int(stock)

    @staticmethod
    def _texto_produto(product: dict[str, Any]) -> str:
        return " ".join(
            str(product.get(key) or "")
            for key in ("Nome", "nome", "marca", "descricao", "categoria_nome")
        ).casefold()

    def _tem_acesso_admin(self) -> bool:
        return bool(self.token.strip()) and self.user_role == "admin"

    def _nega_acesso_admin(self):
        if not self.token.strip():
            self.erro_admin = "Entre com uma conta administradora para continuar."
            self.show_modal = True
            self.is_login_view = True
        else:
            self.erro_admin = "Acesso restrito a administradores."
        events = [rx.toast.error(self.erro_admin, position="top-right")]
        if not self.token.strip() or self.role != "admin":
            events.append(rx.redirect("/"))
        return events

    @rx.event
    def proteger_painel(self):
        if not self._tem_acesso_admin():
            return rx.redirect("/")

    @rx.event
    def atualizar_busca_admin(self, valor: str):
        self.busca_admin = valor

    @rx.event
    def atualizar_filtro_categoria_admin(self, valor: str):
        self.filtro_categoria_admin = "" if valor == "todas" else valor

    @rx.event
    def atualizar_filtro_status_pedido(self, valor: str):
        self.filtro_status_pedido = "" if valor == "todos" else valor

    @rx.event
    def limpar_filtros_admin(self):
        self.busca_admin = ""
        self.filtro_categoria_admin = ""
        self.filtro_status_pedido = ""

    @rx.event
    async def inicializar_painel_admin(self):
        yield AuthState.check_session
        yield AdminState.carregar_dados_admin

    @rx.event
    async def carregar_categorias_admin(self):
        if not self._tem_acesso_admin():
            for event in self._nega_acesso_admin():
                yield event
            return

        self.carregando_categorias_admin = True
        headers = {"Authorization": f"Bearer {self.token.strip()}"}
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                response = await client.get(
                    f"{ADMIN_API_BASE_URL}/categoria",
                    headers=headers,
                )
                response.raise_for_status()
                categories = _admin_records(response.json(), "categorias")
            self.categorias_admin = categories
            self.erro_admin = ""
        except (httpx.HTTPError, ValueError) as error:
            self.erro_admin = "Não foi possível carregar as categorias."
            print(f"Falha ao carregar categorias administrativas: {error}")
            yield rx.toast.error(self.erro_admin, position="top-right")
        finally:
            self.carregando_categorias_admin = False

    @rx.event
    async def carregar_dados_admin(self):
        if not self._tem_acesso_admin():
            for event in self._nega_acesso_admin():
                yield event
            return

        self.carregando_admin = True
        self.erro_admin = ""
        headers = {"Authorization": f"Bearer {self.token.strip()}"}
        falhas: list[str] = []
        try:
            try:
                async with httpx.AsyncClient(timeout=15.0) as client:
                    response = await client.get(
                        f"{ADMIN_API_BASE_URL}/produto", headers=headers
                    )
                    response.raise_for_status()
                    products = _xano_product_records(response.json())
                for product in products:
                    self._estoque_produto(product)
                self.produtos_admin = products
            except (
                httpx.HTTPError,
                ValueError,
                InvalidOperation,
                TypeError,
            ) as error:
                falhas.append("produtos")
                print(f"Falha ao carregar produtos administrativos: {error}")

            try:
                async with httpx.AsyncClient(timeout=15.0) as client:
                    response = await client.get(
                        f"{ADMIN_API_BASE_URL}/categoria", headers=headers
                    )
                    response.raise_for_status()
                    categories = _admin_records(response.json(), "categorias")
                self.categorias_admin = categories
            except (httpx.HTTPError, ValueError, TypeError) as error:
                falhas.append("categorias")
                print(f"Falha ao carregar categorias administrativas: {error}")

            try:
                async with httpx.AsyncClient(timeout=15.0) as client:
                    response = await client.get(
                        f"{ADMIN_API_BASE_URL}/admin/pedidos", headers=headers
                    )
                    response.raise_for_status()
                    orders = _admin_records(response.json(), "pedidos")
                _admin_revenue(orders)
                self.pedidos_admin = [
                    {
                        **order,
                        "itens_admin_resumo": _admin_items_summary(
                            order.get("itens_json", [])
                        ),
                    }
                    for order in orders
                ]
            except (
                httpx.HTTPError,
                ValueError,
                InvalidOperation,
                TypeError,
            ) as error:
                falhas.append("pedidos")
                print(f"Falha ao carregar pedidos administrativos: {error}")

            if falhas:
                self.erro_admin = (
                    "Não foi possível carregar: " + ", ".join(falhas) + "."
                )
                yield rx.toast.error(self.erro_admin, position="top-right")
        finally:
            self.carregando_admin = False

    @rx.event
    async def novo_produto_admin(self):
        if not self._tem_acesso_admin():
            for event in self._nega_acesso_admin():
                yield event
            return
        self.produto_id_edicao = ""
        self.produto_nome = ""
        self.produto_marca = ""
        self.produto_categoria_id = ""
        self.produto_preco_base = ""
        self.produto_estoque = ""
        self.produto_objetivo_tags = []
        self.produto_variacoes = []
        self.produto_imagem_url = ""
        self.produto_descricao = ""
        self.produto_alertas = []
        self.produto_destaque = False
        self.produto_imagens_extras = []
        self.erro_admin = ""
        self.modal_produto_aberto = True
        if not self.categorias_admin:
            yield AdminState.carregar_categorias_admin

    @rx.event
    async def editar_produto_admin(self, produto_id: str):
        if not self._tem_acesso_admin():
            for event in self._nega_acesso_admin():
                yield event
            return
        product = next(
            (
                item
                for item in self.produtos_admin
                if str(item.get("id")) == str(produto_id)
            ),
            None,
        )
        if product is None:
            self.erro_admin = "O produto selecionado não está disponível."
            return
        try:
            goals = _admin_json_list(product.get("objetivo_tag"), "objetivo_tag")
            variations = _admin_json_list(product.get("variacoes"), "variacoes")
            alerts = _admin_json_list(
                product.get("alertas_restricao"), "alertas_restricao"
            )
            extra_images = _admin_json_list(
                product.get("imagens_extras"), "imagens_extras"
            )
            if not all(isinstance(value, str) for value in goals + alerts + extra_images):
                raise ValueError("Os campos de lista do produto são inválidos.")
            if not all(isinstance(value, dict) for value in variations):
                raise ValueError("As variações do produto são inválidas.")
        except ValueError as error:
            self.erro_admin = str(error)
            return

        self.produto_id_edicao = str(product.get("id"))
        self.produto_nome = str(product.get("Nome") or "")
        self.produto_marca = str(product.get("marca") or "")
        self.produto_categoria_id = (
            str(product["categoria_id"])
            if product.get("categoria_id") is not None
            else ""
        )
        self.produto_preco_base = (
            str(product["preco_base"])
            if product.get("preco_base") is not None
            else ""
        )
        self.produto_estoque = (
            str(product["estoque"])
            if product.get("estoque") is not None
            else ""
        )
        self.produto_objetivo_tags = list(goals)
        self.produto_variacoes = [
            {
                "sabor": str(item.get("sabor") or ""),
                "tamanho": str(item.get("tamanho") or ""),
                "preco": str(item.get("preco") or ""),
                "estoque": str(item.get("estoque") or ""),
            }
            for item in variations
        ]
        self.produto_imagem_url = str(product.get("imagem_url") or "")
        self.produto_descricao = str(product.get("descricao") or "")
        self.produto_alertas = list(alerts)
        self.produto_destaque = bool(product.get("destaque", False))
        self.produto_imagens_extras = list(extra_images)
        self.erro_admin = ""
        self.modal_produto_aberto = True
        if not self.categorias_admin:
            yield AdminState.carregar_categorias_admin

    @rx.event
    def fechar_modal_produto_admin(self):
        self.modal_produto_aberto = False

    @rx.event
    def atualizar_modal_produto_admin(self, aberto: bool):
        self.modal_produto_aberto = aberto

    @rx.event
    def atualizar_campo_produto_admin(self, campo: str, valor: str):
        allowed = {
            "nome": "produto_nome",
            "marca": "produto_marca",
            "categoria_id": "produto_categoria_id",
            "preco_base": "produto_preco_base",
            "estoque": "produto_estoque",
            "imagem_url": "produto_imagem_url",
            "descricao": "produto_descricao",
        }
        attribute = allowed.get(campo)
        if attribute:
            setattr(self, attribute, valor)

    @rx.event
    def alternar_destaque_formulario_admin(self, valor: bool):
        self.produto_destaque = valor

    @rx.event
    def adicionar_campo_lista_produto_admin(self, campo: str):
        if campo == "objetivos":
            self.produto_objetivo_tags = [*self.produto_objetivo_tags, ""]
        elif campo == "alertas":
            self.produto_alertas = [*self.produto_alertas, ""]
        elif campo == "imagens":
            self.produto_imagens_extras = [*self.produto_imagens_extras, ""]
        elif campo == "variacoes":
            self.produto_variacoes = [
                *self.produto_variacoes,
                {"sabor": "", "tamanho": "", "preco": "", "estoque": ""},
            ]

    @rx.event
    def atualizar_item_lista_produto_admin(
        self, campo: str, indice: int, valor: str
    ):
        collections = {
            "objetivos": self.produto_objetivo_tags,
            "alertas": self.produto_alertas,
            "imagens": self.produto_imagens_extras,
        }
        if campo in collections and 0 <= indice < len(collections[campo]):
            values = list(collections[campo])
            values[indice] = valor
            if campo == "objetivos":
                self.produto_objetivo_tags = values
            elif campo == "alertas":
                self.produto_alertas = values
            else:
                self.produto_imagens_extras = values

    @rx.event
    def remover_item_lista_produto_admin(self, campo: str, indice: int):
        collections = {
            "objetivos": self.produto_objetivo_tags,
            "alertas": self.produto_alertas,
            "imagens": self.produto_imagens_extras,
            "variacoes": self.produto_variacoes,
        }
        if campo not in collections or not 0 <= indice < len(collections[campo]):
            return
        values = list(collections[campo])
        values.pop(indice)
        if campo == "objetivos":
            self.produto_objetivo_tags = values
        elif campo == "alertas":
            self.produto_alertas = values
        elif campo == "imagens":
            self.produto_imagens_extras = values
        else:
            self.produto_variacoes = values

    @rx.event
    def atualizar_variacao_produto_admin(
        self, indice: int, campo: str, valor: str
    ):
        if campo not in {"sabor", "tamanho", "preco", "estoque"}:
            return
        if not 0 <= indice < len(self.produto_variacoes):
            return
        variations = [dict(item) for item in self.produto_variacoes]
        variations[indice][campo] = valor
        self.produto_variacoes = variations

    def _payload_produto_admin(self) -> dict[str, Any]:
        nome = self.produto_nome.strip()
        if not nome:
            raise ValueError("Informe o nome do produto.")
        categoria_id_value = self.produto_categoria_id.strip()
        if not categoria_id_value:
            raise ValueError("Selecione uma categoria para o produto.")
        try:
            category_id = int(categoria_id_value)
        except (TypeError, ValueError) as error:
            raise ValueError("Selecione uma categoria válida para o produto.") from error
        try:
            price = Decimal(self.produto_preco_base.strip().replace(",", "."))
            stock = int(self.produto_estoque)
        except (InvalidOperation, TypeError, ValueError) as error:
            raise ValueError(
                "Categoria, preço e estoque devem conter valores válidos."
            ) from error
        if not price.is_finite() or price < 0 or stock < 0:
            raise ValueError("Preço e estoque devem ser valores não negativos.")

        variations: list[dict[str, Any]] = []
        for variation in self.produto_variacoes:
            sabor = variation.get("sabor", "").strip()
            tamanho = variation.get("tamanho", "").strip()
            price_value = variation.get("preco", "").strip()
            stock_value = variation.get("estoque", "").strip()
            if not any((sabor, tamanho, price_value, stock_value)):
                continue
            if not all((sabor, tamanho, price_value, stock_value)):
                raise ValueError(
                    "Preencha sabor, tamanho, preço e estoque de cada variação."
                )
            try:
                variation_price = Decimal(price_value)
                variation_stock = int(stock_value)
            except (InvalidOperation, TypeError, ValueError) as error:
                raise ValueError("Uma variação contém valores inválidos.") from error
            if (
                not variation_price.is_finite()
                or variation_price < 0
                or variation_stock < 0
            ):
                raise ValueError(
                    "Preço e estoque da variação devem ser não negativos."
                )
            variations.append(
                {
                    "sabor": sabor,
                    "tamanho": tamanho,
                    "preco": float(variation_price),
                    "estoque": variation_stock,
                }
            )

        return {
            "Nome": nome,
            "marca": self.produto_marca.strip(),
            "categoria_id": category_id,
            "preco_base": float(price),
            "estoque": stock,
            "objetivo_tag": [
                value.strip()
                for value in self.produto_objetivo_tags
                if value.strip()
            ],
            "variacoes": variations,
            "imagem_url": self.produto_imagem_url.strip(),
            "descricao": self.produto_descricao.strip(),
            "alertas_restricao": [
                value.strip() for value in self.produto_alertas if value.strip()
            ],
            "destaque": self.produto_destaque,
            "imagens_extras": [
                value.strip()
                for value in self.produto_imagens_extras
                if value.strip()
            ],
        }

    @rx.event
    async def salvar_produto_admin(self):
        if not self._tem_acesso_admin():
            for event in self._nega_acesso_admin():
                yield event
            return
        try:
            payload = self._payload_produto_admin()
        except ValueError as error:
            self.erro_admin = str(error)
            yield rx.toast.error(self.erro_admin, position="top-right")
            return

        product_id = self.produto_id_edicao.strip()
        url = f"{ADMIN_API_BASE_URL}/produto"
        method = "POST"
        if product_id:
            url = f"{url}/{product_id}"
            method = "PATCH"
        self.salvando_admin = True
        self.erro_admin = ""
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                response = await client.request(
                    method,
                    url,
                    headers={"Authorization": f"Bearer {self.token.strip()}"},
                    json=payload,
                )
                response.raise_for_status()
            self.modal_produto_aberto = False
            yield rx.toast.success("Produto salvo com sucesso!", position="top-right")
            yield AdminState.carregar_dados_admin
        except httpx.HTTPError as error:
            self.erro_admin = "Não foi possível salvar o produto."
            print(f"Falha ao salvar produto administrativo: {error}")
            yield rx.toast.error(self.erro_admin, position="top-right")
        finally:
            self.salvando_admin = False

    @rx.event
    async def alternar_destaque_produto_admin(self, produto_id: str):
        if not self._tem_acesso_admin():
            for event in self._nega_acesso_admin():
                yield event
            return
        product = next(
            (
                item
                for item in self.produtos_admin
                if str(item.get("id")) == str(produto_id)
            ),
            None,
        )
        if product is None:
            self.erro_admin = "O produto selecionado não está disponível."
            yield rx.toast.error(self.erro_admin, position="top-right")
            return
        try:
            payload = self._payload_produto_from_record(
                product, destaque=not bool(product.get("destaque", False))
            )
        except ValueError as error:
            self.erro_admin = str(error)
            yield rx.toast.error(self.erro_admin, position="top-right")
            return
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                response = await client.patch(
                    f"{ADMIN_API_BASE_URL}/produto/{produto_id}",
                    headers={"Authorization": f"Bearer {self.token.strip()}"},
                    json=payload,
                )
                response.raise_for_status()
            self.produtos_admin = [
                {**item, "destaque": payload["destaque"]}
                if str(item.get("id")) == str(produto_id)
                else item
                for item in self.produtos_admin
            ]
            yield rx.toast.success("Destaque atualizado!", position="top-right")
        except httpx.HTTPError as error:
            self.erro_admin = "Não foi possível atualizar o destaque."
            print(f"Falha ao atualizar destaque do produto: {error}")
            yield rx.toast.error(self.erro_admin, position="top-right")

    @staticmethod
    def _payload_produto_from_record(
        product: dict[str, Any], destaque: bool | None = None
    ) -> dict[str, Any]:
        try:
            goals = _admin_json_list(product.get("objetivo_tag"), "objetivo_tag")
            variations = _admin_json_list(product.get("variacoes"), "variacoes")
            alerts = _admin_json_list(
                product.get("alertas_restricao"), "alertas_restricao"
            )
            extra_images = _admin_json_list(
                product.get("imagens_extras"), "imagens_extras"
            )
            category_id = int(product["categoria_id"])
            price = float(product["preco_base"])
            stock = int(product["estoque"])
        except (KeyError, TypeError, ValueError, InvalidOperation) as error:
            raise ValueError("Os dados do produto não são válidos para atualização.") from error
        if (
            not all(isinstance(item, str) for item in goals + alerts + extra_images)
            or not all(isinstance(item, dict) for item in variations)
        ):
            raise ValueError("As listas do produto contêm dados inválidos.")
        normalized_variations = []
        for item in variations:
            try:
                normalized_variations.append(
                    {
                        "sabor": str(item["sabor"]),
                        "tamanho": str(item["tamanho"]),
                        "preco": float(item["preco"]),
                        "estoque": int(item["estoque"]),
                    }
                )
            except (KeyError, TypeError, ValueError, InvalidOperation) as error:
                raise ValueError("Uma variação contém dados inválidos.") from error
        return {
            "Nome": str(product.get("Nome") or ""),
            "marca": str(product.get("marca") or ""),
            "categoria_id": category_id,
            "preco_base": price,
            "estoque": stock,
            "objetivo_tag": goals,
            "variacoes": normalized_variations,
            "imagem_url": str(product.get("imagem_url") or ""),
            "descricao": str(product.get("descricao") or ""),
            "alertas_restricao": alerts,
            "destaque": (
                bool(product.get("destaque", False))
                if destaque is None
                else destaque
            ),
            "imagens_extras": extra_images,
        }

    @rx.event
    def solicitar_exclusao_admin(self, tipo: str, item_id: str):
        if tipo not in {"produto", "categoria"}:
            return
        self.exclusao_tipo = tipo
        self.exclusao_id = str(item_id)
        self.confirmacao_exclusao_aberta = True

    @rx.event
    def cancelar_exclusao_admin(self):
        self.exclusao_tipo = ""
        self.exclusao_id = ""
        self.confirmacao_exclusao_aberta = False

    @rx.event
    async def confirmar_exclusao_admin(self):
        if not self._tem_acesso_admin():
            for event in self._nega_acesso_admin():
                yield event
            return
        if self.exclusao_tipo not in {"produto", "categoria"} or not self.exclusao_id:
            self.erro_admin = "Selecione um item válido para excluir."
            yield rx.toast.error(self.erro_admin, position="top-right")
            return
        resource = self.exclusao_tipo
        item_id = self.exclusao_id
        endpoint = "produto" if resource == "produto" else "categoria"
        collection = self.produtos_admin if resource == "produto" else self.categorias_admin
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                response = await client.delete(
                    f"{ADMIN_API_BASE_URL}/{endpoint}/{item_id}",
                    headers={"Authorization": f"Bearer {self.token.strip()}"},
                )
                response.raise_for_status()
            if resource == "produto":
                self.produtos_admin = [
                    item for item in collection if str(item.get("id")) != item_id
                ]
            else:
                self.categorias_admin = [
                    item for item in collection if str(item.get("id")) != item_id
                ]
            self.exclusao_tipo = ""
            self.exclusao_id = ""
            self.confirmacao_exclusao_aberta = False
            yield rx.toast.success(
                "Item excluído com sucesso!", position="top-right"
            )
            if resource == "produto":
                yield AdminState.carregar_dados_admin
        except httpx.HTTPError as error:
            self.erro_admin = "Não foi possível excluir o item."
            print(f"Falha ao excluir {resource} administrativo: {error}")
            yield rx.toast.error(self.erro_admin, position="top-right")

    @rx.event
    def nova_categoria_admin(self):
        self.categoria_id_edicao = ""
        self.categoria_nome = ""
        self.categoria_descricao = ""
        self.erro_admin = ""
        self.modal_categoria_aberto = True

    @rx.event
    def editar_categoria_admin(self, categoria_id: str):
        category = next(
            (
                item
                for item in self.categorias_admin
                if str(item.get("id")) == str(categoria_id)
            ),
            None,
        )
        if category is None:
            self.erro_admin = "A categoria selecionada não está disponível."
            return
        self.categoria_id_edicao = str(category.get("id"))
        self.categoria_nome = str(category.get("nome") or "")
        self.categoria_descricao = str(category.get("descricao") or "")
        self.erro_admin = ""
        self.modal_categoria_aberto = True

    @rx.event
    def atualizar_campo_categoria_admin(self, campo: str, valor: str):
        if campo == "nome":
            self.categoria_nome = valor
        elif campo == "descricao":
            self.categoria_descricao = valor

    @rx.event
    def fechar_modal_categoria_admin(self):
        self.modal_categoria_aberto = False

    @rx.event
    def atualizar_modal_categoria_admin(self, aberto: bool):
        self.modal_categoria_aberto = aberto

    @rx.event
    def atualizar_confirmacao_exclusao_admin(self, aberta: bool):
        self.confirmacao_exclusao_aberta = aberta
        if not aberta:
            self.exclusao_tipo = ""
            self.exclusao_id = ""

    @rx.event
    async def salvar_categoria_admin(self):
        if not self._tem_acesso_admin():
            for event in self._nega_acesso_admin():
                yield event
            return
        nome = self.categoria_nome.strip()
        if not nome:
            self.erro_admin = "Informe o nome da categoria."
            yield rx.toast.error(self.erro_admin, position="top-right")
            return
        category_id = self.categoria_id_edicao.strip()
        endpoint = f"{ADMIN_API_BASE_URL}/categoria"
        method = "POST"
        if category_id:
            endpoint = f"{endpoint}/{category_id}"
            method = "PATCH"
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                response = await client.request(
                    method,
                    endpoint,
                    headers={"Authorization": f"Bearer {self.token.strip()}"},
                    json={"nome": nome, "descricao": self.categoria_descricao.strip()},
                )
                response.raise_for_status()
            self.modal_categoria_aberto = False
            yield rx.toast.success("Categoria salva com sucesso!", position="top-right")
            yield AdminState.carregar_dados_admin
        except httpx.HTTPError as error:
            self.erro_admin = "Não foi possível salvar a categoria."
            print(f"Falha ao salvar categoria administrativa: {error}")
            yield rx.toast.error(self.erro_admin, position="top-right")

    @rx.event
    async def atualizar_status_pedido_admin(self, pedido_id: str, status: str):
        if not self._tem_acesso_admin():
            for event in self._nega_acesso_admin():
                yield event
            return
        if status not in ADMIN_ORDER_STATUSES:
            self.erro_admin = "O status selecionado não é válido."
            yield rx.toast.error(self.erro_admin, position="top-right")
            return
        order = next(
            (
                item
                for item in self.pedidos_admin
                if str(item.get("id")) == str(pedido_id)
            ),
            None,
        )
        if order is None:
            self.erro_admin = "O pedido selecionado não está disponível."
            yield rx.toast.error(self.erro_admin, position="top-right")
            return
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                response = await client.patch(
                    f"{ADMIN_API_BASE_URL}/pedidos/{pedido_id}",
                    headers={"Authorization": f"Bearer {self.token.strip()}"},
                    json={"status": status},
                )
                response.raise_for_status()
            self.pedidos_admin = [
                {**item, "status": status}
                if str(item.get("id")) == str(pedido_id)
                else item
                for item in self.pedidos_admin
            ]
            yield rx.toast.success(
                "Status do pedido atualizado!", position="top-right"
            )
        except httpx.HTTPError as error:
            self.erro_admin = "Não foi possível atualizar o status do pedido."
            print(f"Falha ao atualizar status do pedido: {error}")
            yield rx.toast.error(self.erro_admin, position="top-right")
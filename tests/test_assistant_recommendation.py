import unittest
from decimal import Decimal

from state import (
    _build_recommendation_details,
    _format_variations,
    available_objectives,
    build_recommendation,
)


def product(
    product_id,
    category_id,
    price,
    tags,
    *,
    stock=1,
    name=None,
    variations=None,
):
    return {
        "id": product_id,
        "nome": name or f"Produto {product_id}",
        "marca": "Suplementa+",
        "categoria_id": category_id,
        "preco_base": price,
        "estoque": stock,
        "descricao": f"Descrição {product_id}",
        "imagem": f"https://example.com/{product_id}.png",
        "objetivo_tags": tags,
        "variacoes": variations
        if variations is not None
        else {"tamanhos": [{"nome": "Padrão", "preco": "999.00"}]},
    }


class AssistantRecommendationTests(unittest.TestCase):
    def test_available_objectives_are_distinct_and_in_stock(self):
        products = [
            product(1, 1, "20.00", ["Massa", "Saúde", "Massa"]),
            product(2, 2, "30.00", ["Saúde", "Emagrecimento"]),
            product(3, 3, "25.00", ["Sem estoque"], stock=0),
            product(4, 4, "20.00", "Não é uma lista"),
            product(5, 5, "20.00", [" ", None, 1]),
        ]

        self.assertEqual(
            available_objectives(products),
            ["Massa", "Saúde", "Emagrecimento"],
        )

    def test_selects_three_categories_by_total_tag_coverage(self):
        products = [
            product(1, 1, "50.00", ["Massa", "Força"]),
            product(2, 2, "40.00", ["Massa", "Força", "Recuperação"]),
            product(3, 3, "35.00", ["Massa"]),
            product(
                4,
                4,
                "30.00",
                ["Massa", "Força", "Recuperação", "Saúde"],
            ),
        ]

        recommended, total = build_recommendation(products, "Massa", "150")

        self.assertEqual([item["id"] for item in recommended], [1, 2, 4])
        self.assertEqual(total, Decimal("120.00"))
        self.assertEqual(
            len({item["categoria_id"] for item in recommended}),
            len(recommended),
        )
        self.assertLessEqual(total, Decimal("150"))

    def test_breaks_equal_coverage_by_highest_total_base_price(self):
        products = [
            product(1, 1, "20.00", ["Massa"]),
            product(2, 2, "30.00", ["Massa"]),
            product(3, 3, "40.00", ["Massa"]),
            product(4, 4, "50.00", ["Massa"]),
        ]

        recommended, total = build_recommendation(products, "Massa", "160")

        self.assertEqual([item["id"] for item in recommended], [2, 3, 4])
        self.assertEqual(total, Decimal("120.00"))

    def test_uses_catalog_order_for_full_kit_ties(self):
        products = [
            product(1, 1, "20.00", ["Massa"]),
            product(2, 1, "20.00", ["Massa"]),
            product(3, 2, "20.00", ["Massa"]),
            product(4, 3, "20.00", ["Massa"]),
        ]

        recommended, _ = build_recommendation(products, "Massa", "100")

        self.assertEqual([item["id"] for item in recommended], [1, 3, 4])

    def test_falls_back_to_two_products_when_no_trio_fits(self):
        products = [
            product(1, 1, "50.00", ["Massa"]),
            product(2, 2, "50.00", ["Massa"]),
            product(3, 3, "50.00", ["Massa"]),
        ]

        recommended, total = build_recommendation(products, "Massa", "100")

        self.assertEqual([item["id"] for item in recommended], [1, 2])
        self.assertEqual(total, Decimal("100.00"))

    def test_falls_back_to_two_single_product_options_when_no_pair_fits(self):
        products = [
            product(1, 1, "60.00", ["Massa"]),
            product(2, 2, "60.00", ["Massa", "Força"]),
        ]

        recommended, total = build_recommendation(products, "Massa", "100")

        self.assertEqual([item["id"] for item in recommended], [2, 1])
        self.assertEqual(total, Decimal("60.00"))

    def test_marks_individual_fallback_as_primary_and_alternative(self):
        products = [
            product(1, 1, "90.00", ["Massa"]),
            product(2, 2, "55.00", ["Massa", "Força"]),
        ]

        recommended, total, has_alternative = _build_recommendation_details(
            products,
            "Massa",
            "100",
        )

        self.assertEqual([item["id"] for item in recommended], [2, 1])
        self.assertEqual(total, Decimal("55.00"))
        self.assertTrue(has_alternative)

    def test_rejects_products_over_individual_sixty_percent_limit(self):
        products = [
            product(1, 1, "60.01", ["Massa"]),
            product(2, 2, "90.00", ["Massa"]),
        ]

        recommended, total = build_recommendation(products, "Massa", "100")

        self.assertEqual([item["id"] for item in recommended], [2, 1])
        self.assertEqual(total, Decimal("90.00"))

    def test_one_product_fallback_returns_one_option_if_no_alternative_exists(self):
        products = [
            product(1, 1, "90.00", ["Massa"]),
            product(2, 2, "110.00", ["Massa", "Força"]),
        ]

        recommended, total = build_recommendation(products, "Massa", "100")

        self.assertEqual([item["id"] for item in recommended], [1])
        self.assertEqual(total, Decimal("90.00"))

    def test_sixty_percent_limit_applies_only_to_multi_product_kits(self):
        products = [
            product(1, 1, "90.00", ["Massa"]),
            product(2, 2, "40.00", ["Massa"]),
            product(3, 3, "30.00", ["Massa"]),
        ]

        recommended, total = build_recommendation(products, "Massa", "100")

        self.assertEqual([item["id"] for item in recommended], [2, 3])
        self.assertEqual(total, Decimal("70.00"))

    def test_filters_stock_objective_and_missing_category(self):
        products = [
            product(1, 1, "20.00", ["Outro objetivo"]),
            product(2, 2, "20.00", ["Massa"], stock=0),
            product(3, None, "20.00", ["Massa"]),
            product(4, "", "20.00", ["Massa"]),
        ]

        recommended, total = build_recommendation(products, "Massa", "100")

        self.assertEqual(recommended, [])
        self.assertEqual(total, Decimal("0.00"))

    def test_returns_complete_product_and_uses_only_base_price(self):
        variations = {
            "tamanhos": [
                {"nome": "Grande", "preco": "900.00"},
                {"nome": "Pequeno", "preco": "500.00"},
            ]
        }
        item = product(1, 1, "40.00", ["Massa"], variations=variations)

        recommended, total = build_recommendation([item], "Massa", "70")

        self.assertEqual(recommended, [item])
        self.assertEqual(recommended[0]["imagem"], item["imagem"])
        self.assertEqual(recommended[0]["descricao"], item["descricao"])
        self.assertIs(recommended[0]["variacoes"], variations)
        self.assertEqual(total, Decimal("40.00"))

    def test_formats_variations_as_readable_options(self):
        item = product(
            1,
            1,
            "40.00",
            ["Massa"],
            variations=[
                {"sabor": "Chocolate", "tamanho": "1kg"},
                {"sabor": "Morango", "tamanho": "1kg"},
                {"sabor": "Chocolate", "tamanho": "1kg"},
            ],
        )

        self.assertEqual(
            _format_variations(item["variacoes"]),
            "Opções: Chocolate (1kg), Morango (1kg)",
        )

    def test_normalizes_current_xano_aliases_without_dropping_original_fields(self):
        variations = [{"sabor": "Laranja", "preco": 999.00}]
        legacy_product = {
            "id": 7,
            "Nome": "Produto legado",
            "marca": "Marca",
            "categoria_id": 5,
            "preco_base": "40.00",
            "estoque": 4,
            "descricao": "Descrição do produto legado",
            "imagem_url": "https://example.com/legacy.png",
            "objetivo_tag": ["Massa", "Força"],
            "variacoes": variations,
        }

        recommended, total = build_recommendation(
            [legacy_product],
            "Massa",
            "70",
        )

        self.assertEqual(len(recommended), 1)
        normalized = recommended[0]
        self.assertEqual(normalized["objetivo_tags"], ["Massa", "Força"])
        self.assertEqual(normalized["nome"], legacy_product["Nome"])
        self.assertEqual(normalized["imagem"], legacy_product["imagem_url"])
        self.assertEqual(normalized["Nome"], legacy_product["Nome"])
        self.assertEqual(normalized["imagem_url"], legacy_product["imagem_url"])
        self.assertIs(normalized["variacoes"], variations)
        self.assertEqual(total, Decimal("40.00"))

    def test_rejects_missing_objective_and_invalid_budget(self):
        products = [product(1, 1, "20.00", ["Massa"])]
        for objective, budget in (
            ("", "100"),
            ("Outro", "100"),
            ("Massa", ""),
            ("Massa", "abc"),
            ("Massa", "0"),
            ("Massa", "-1"),
        ):
            with self.subTest(objective=objective, budget=budget):
                with self.assertRaises(ValueError):
                    build_recommendation(products, objective, budget)

    def test_invalid_base_price_fails_without_partial_recommendation(self):
        products = [
            product(1, 1, "25.00", ["Massa"]),
            product(2, 2, "indisponível", ["Massa"]),
        ]

        with self.assertRaisesRegex(ValueError, "preço base"):
            build_recommendation(products, "Massa", "100")


if __name__ == "__main__":
    unittest.main()

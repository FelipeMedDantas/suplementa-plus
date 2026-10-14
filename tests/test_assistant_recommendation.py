import unittest
from decimal import Decimal

from state import available_objectives, build_recommendation


class AssistantRecommendationTests(unittest.TestCase):
    def setUp(self):
        self.products = [
            {
                "id": 1,
                "nome": "Whey",
                "objetivo_tag": "Ganho de massa",
                "estoque": 3,
                "preco": "79.90",
            },
            {
                "id": 2,
                "nome": "Creatina",
                "objetivo_tag": "Ganho de massa",
                "estoque": 2,
                "preco": "39.90",
            },
            {
                "id": 3,
                "nome": "Cafeína",
                "objetivo_tag": "Emagrecimento",
                "estoque": 0,
                "preco": "29.90",
            },
            {
                "id": 4,
                "nome": "Vitamina",
                "objetivo_tag": "Emagrecimento",
                "estoque": 4,
                "preco": "19.90",
            },
        ]

    def test_available_objectives_are_distinct_and_in_stock(self):
        self.products.append(
            {
                "id": 5,
                "nome": "Whey extra",
                "objetivo_tag": "Ganho de massa",
                "estoque": 1,
                "preco": "55.00",
            }
        )
        self.products.append(
            {
                "id": 6,
                "nome": "Produto sem objetivo",
                "objetivo_tag": " ",
                "estoque": 1,
                "preco": "10.00",
            }
        )

        self.assertEqual(
            available_objectives(self.products),
            ["Ganho de massa", "Emagrecimento"],
        )

    def test_uses_xano_tags_and_does_not_infer_objectives_from_product_ids(self):
        products = [
            {
                "id": 1,
                "Nome": "Whey Protein Concentrate 1kg Natural",
                "objetivo_tag": "Hipertrofia",
                "estoque": 15,
                "preco": 179.9,
            },
            {
                "id": 2,
                "Nome": "Creatina monoidratada 300g",
                "objetivo_tag": "Hipertrofia",
                "estoque": 8,
                "preco": 39.9,
            },
            {
                "id": 3,
                "Nome": "Whey Protein colágeno morango",
                "objetivo_tag": "",
                "estoque": 30,
                "preco": 89.9,
            },
            {
                "id": 4,
                "Nome": "Omega 3",
                "objetivo_tag": "",
                "estoque": 20,
                "preco": 59.9,
            },
        ]

        self.assertEqual(
            available_objectives(products),
            ["Hipertrofia"],
        )
        recommended, total = build_recommendation(
            products,
            "Hipertrofia",
            "220",
        )
        self.assertEqual(
            [product["id"] for product in recommended],
            [1, 2],
        )
        self.assertEqual(total, Decimal("219.8"))

        with self.assertRaisesRegex(ValueError, "objetivo"):
            build_recommendation(products, "Saúde geral", "100")

        untagged_products = [products[2], products[3]]
        self.assertEqual(available_objectives(untagged_products), [])
        with self.assertRaisesRegex(ValueError, "objetivo"):
            build_recommendation(untagged_products, "Saúde geral", "100")

    def test_rejects_missing_objective_and_invalid_budget(self):
        for objective, budget in (
            ("", "100"),
            ("Ganho de massa", ""),
            ("Ganho de massa", "abc"),
            ("Ganho de massa", "0"),
            ("Ganho de massa", "-1"),
        ):
            with self.subTest(objective=objective, budget=budget):
                with self.assertRaises(ValueError):
                    build_recommendation(self.products, objective, budget)

    def test_recommends_matching_products_without_exceeding_budget(self):
        products, total = build_recommendation(
            self.products,
            "Ganho de massa",
            "100",
        )

        self.assertEqual([product["nome"] for product in products], ["Whey"])
        self.assertEqual(total, Decimal("79.90"))
        self.assertLessEqual(total, Decimal("100"))

    def test_skips_unaffordable_product_and_checks_later_products(self):
        products = [
            {
                "id": 1,
                "nome": "Produto caro",
                "objetivo_tag": "Ganho de massa",
                "estoque": 1,
                "preco": "110.00",
            },
            {
                "id": 2,
                "nome": "Produto acessível",
                "objetivo_tag": "Ganho de massa",
                "estoque": 1,
                "preco": "60.00",
            },
            {
                "id": 3,
                "nome": "Produto posterior",
                "objetivo_tag": "Ganho de massa",
                "estoque": 1,
                "preco": "40.00",
            },
        ]

        recommended, total = build_recommendation(
            products,
            "Ganho de massa",
            "100",
        )

        self.assertEqual(
            [product["nome"] for product in recommended],
            ["Produto acessível", "Produto posterior"],
        )
        self.assertEqual(total, Decimal("100.00"))

    def test_excludes_out_of_stock_and_other_objectives(self):
        products, _ = build_recommendation(
            self.products,
            "Emagrecimento",
            "100",
        )

        self.assertEqual([product["nome"] for product in products], ["Vitamina"])

    def test_returns_no_products_when_none_fit_budget(self):
        products, total = build_recommendation(
            self.products,
            "Ganho de massa",
            "10",
        )

        self.assertEqual(products, [])
        self.assertEqual(total, Decimal("0.00"))

    def test_invalid_price_fails_without_partial_recommendation(self):
        products = [
            {
                "id": 1,
                "nome": "Produto válido",
                "objetivo_tag": "Ganho de massa",
                "estoque": 1,
                "preco": "25.00",
            },
            {
                "id": 2,
                "nome": "Produto com preço inválido",
                "objetivo_tag": "Ganho de massa",
                "estoque": 1,
                "preco": "indisponível",
            },
        ]

        with self.assertRaisesRegex(ValueError, "preço"):
            build_recommendation(products, "Ganho de massa", "100")


if __name__ == "__main__":
    unittest.main()

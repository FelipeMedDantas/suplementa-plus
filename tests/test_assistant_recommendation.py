import unittest
from decimal import Decimal
from types import SimpleNamespace

from state import (
    ProductState,
    _build_recommendation_details,
    _financial_summary,
    _format_brl,
    _recommendation_justification,
    _format_variations,
    _restriction_alerts_for_product,
    _selected_restriction_alerts,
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
    def test_changing_restrictions_clears_previous_recommendation(self):
        state = SimpleNamespace(
            restricoes_selecionadas=["lactose"],
            produtos_recomendados=[product(1, 1, "20.00", ["Massa"])],
            total_recomendado="20.00",
            recomendacao_com_alternativa=True,
            recomendacao_processada=True,
            mensagem_assistente="Recomendação anterior",
            assistente_erro=True,
        )

        ProductState.atualizar_restricao.fn(state, "acucar", True)

        self.assertEqual(state.restricoes_selecionadas, ["lactose", "acucar"])
        self.assertEqual(state.produtos_recomendados, [])
        self.assertEqual(state.total_recomendado, "0.00")
        self.assertFalse(state.recomendacao_com_alternativa)
        self.assertFalse(state.recomendacao_processada)
        self.assertEqual(state.mensagem_assistente, "")
        self.assertFalse(state.assistente_erro)

    def test_maps_restrictions_to_canonical_xano_alerts(self):
        self.assertEqual(
            _selected_restriction_alerts(
                ["lactose", "acucar", "origem_animal"]
            ),
            {"lactose", "açúcar", "origem animal"},
        )
        self.assertEqual(_selected_restriction_alerts([]), set())

    def test_excludes_restricted_products_before_kit_selection(self):
        products = [
            {
                **product(1, 1, "50.00", ["Massa"]),
                "alertas_restricao": [" Lactose "],
            },
            {
                **product(2, 2, "40.00", ["Massa"]),
                "alertas_restricao": ["AÇÚCAR"],
            },
            {
                **product(3, 3, "30.00", ["Massa"]),
                "alertas_restricao": ["Origem Animal"],
            },
            {
                **product(4, 4, "40.00", ["Massa"]),
                "alertas_restricao": ["Lactose-free"],
            },
        ]

        recommended, total, has_alternative = _build_recommendation_details(
            products,
            "Massa",
            "100",
            ["lactose", "acucar"],
        )

        self.assertEqual([item["id"] for item in recommended], [3, 4])
        self.assertEqual(total, Decimal("70.00"))
        self.assertFalse(has_alternative)

    def test_restricted_products_are_not_returned_as_individual_alternatives(self):
        products = [
            {
                **product(1, 1, "90.00", ["Massa"]),
                "alertas_restricao": ["Lactose"],
            },
            product(2, 2, "80.00", ["Massa"]),
        ]

        recommended, total, has_alternative = _build_recommendation_details(
            products,
            "Massa",
            "100",
            ["lactose"],
        )

        self.assertEqual([item["id"] for item in recommended], [2])
        self.assertEqual(total, Decimal("80.00"))
        self.assertFalse(has_alternative)

    def test_each_restriction_excludes_its_matching_alert(self):
        for restriction, alert in (
            ("lactose", "Lactose"),
            ("acucar", "Açúcar"),
            ("origem_animal", "Origem Animal"),
        ):
            with self.subTest(restriction=restriction):
                products = [
                    {
                        **product(1, 1, "90.00", ["Massa"]),
                        "alertas_restricao": [alert],
                    },
                    product(2, 2, "80.00", ["Massa"]),
                ]

                recommended, total = build_recommendation(
                    products,
                    "Massa",
                    "100",
                    [restriction],
                )

                self.assertEqual([item["id"] for item in recommended], [2])
                self.assertEqual(total, Decimal("80.00"))

    def test_returns_no_recommendation_when_all_products_are_restricted(self):
        products = [
            {
                **product(1, 1, "40.00", ["Massa"]),
                "alertas_restricao": ["Lactose"],
            }
        ]

        recommended, total = build_recommendation(
            products,
            "Massa",
            "100",
            ["lactose"],
        )

        self.assertEqual(recommended, [])
        self.assertEqual(total, Decimal("0.00"))

    def test_absent_or_invalid_alerts_and_no_selected_restrictions_are_eligible(self):
        products_with_invalid_alerts = [
            product(1, 1, "20.00", ["Massa"]),
            {
                **product(2, 2, "20.00", ["Massa"]),
                "alertas_restricao": "Lactose",
            },
            {
                **product(3, 3, "20.00", ["Massa"]),
                "alertas_restricao": [" ", None, 1],
            },
        ]

        recommended_with_restrictions, _ = build_recommendation(
            products_with_invalid_alerts,
            "Massa",
            "100",
            ["lactose"],
        )
        recommended_without_restrictions, _ = build_recommendation(
            [
                {
                    **product(4, 4, "20.00", ["Massa"]),
                    "alertas_restricao": ["Lactose"],
                }
            ],
            "Massa",
            "100",
        )

        self.assertEqual(
            [item["id"] for item in recommended_with_restrictions],
            [1, 2, 3],
        )
        self.assertEqual(
            [item["id"] for item in recommended_without_restrictions],
            [4],
        )

    def test_reads_only_non_empty_string_restriction_alerts(self):
        product_without_alerts = product(1, 1, "20.00", ["Massa"])
        invalid_product = {
            **product(2, 2, "20.00", ["Massa"]),
            "alertas_restricao": "Lactose",
        }
        invalid_tags_product = {
            **product(3, 3, "20.00", ["Massa"]),
            "alertas_restricao": [" ", None, 1],
        }
        valid_product = {
            **product(4, 4, "20.00", ["Massa"]),
            "alertas_restricao": [" Lactose ", "Açúcar", "Lactose"],
        }

        self.assertEqual(
            _restriction_alerts_for_product(product_without_alerts),
            [],
        )
        self.assertEqual(_restriction_alerts_for_product(invalid_product), [])
        self.assertEqual(
            _restriction_alerts_for_product(invalid_tags_product),
            [],
        )
        self.assertEqual(
            _restriction_alerts_for_product(valid_product),
            ["Lactose", "Açúcar"],
        )
        self.assertEqual(
            valid_product["alertas_restricao"],
            [" Lactose ", "Açúcar", "Lactose"],
        )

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

    def test_kit_justification_explains_selection_without_clinical_claims(self):
        item = {
            **product(1, 1, "40.00", ["Massa", "Força"]),
            "alertas_restricao": ["Açúcar"],
        }
        categories = [
            {"id": 1, "nome": "Proteínas"},
            {"id": 2, "nome": "Creatinas"},
        ]

        primary_reason = _recommendation_justification(
            item,
            "Massa",
            [],
            categories,
        )
        complementary_reason = _recommendation_justification(
            {
                **product(2, 2, "35.00", ["Massa"]),
                "alertas_restricao": ["Açúcar"],
            },
            "Massa",
            [],
            categories,
        )

        self.assertEqual(
            primary_reason,
            "Suplementos de proteínas podem ajudar a complementar o aporte "
            "proteico, importante para a construção e recuperação muscular, "
            "como parte do seu objetivo de Massa.",
        )
        self.assertEqual(
            complementary_reason,
            "A creatina é utilizada como suporte à força e à potência "
            "muscular; pode contribuir para o seu objetivo de Massa.",
        )
        self.assertNotEqual(primary_reason, complementary_reason)
        for forbidden_term in ("orçamento", "saldo", "combinação", "kit"):
            self.assertNotIn(forbidden_term, primary_reason.casefold())
            self.assertNotIn(forbidden_term, complementary_reason.casefold())

    def test_individual_justifications_follow_primary_and_alternative_ranking(self):
        products = [
            product(1, 1, "90.00", ["Massa"]),
            product(2, 2, "55.00", ["Massa", "Força"]),
        ]
        categories = [
            {"id": 1, "nome": "Proteínas"},
            {"id": 2, "nome": "Creatinas"},
        ]
        recommendations, _, has_alternative = _build_recommendation_details(
            products,
            "Massa",
            "100",
        )

        primary_reason = _recommendation_justification(
            recommendations[0], "Massa", [], categories
        )
        alternative_reason = _recommendation_justification(
            recommendations[1], "Massa", [], categories
        )

        self.assertIn("A creatina", primary_reason)
        self.assertIn("objetivo de Massa", primary_reason)
        self.assertIn("Suplementos de proteínas", alternative_reason)
        self.assertNotEqual(primary_reason, alternative_reason)

    def test_single_product_fallback_uses_category_and_objective(self):
        reason = _recommendation_justification(
            product(1, 1, "40.00", ["Massa"]),
            "Massa",
            [],
            [{"id": 1, "nome": "Proteínas"}],
        )

        self.assertEqual(
            reason,
            "Suplementos de proteínas podem ajudar a complementar o aporte "
            "proteico, importante para a construção e recuperação muscular, "
            "como parte do seu objetivo de Massa.",
        )

    def test_restriction_justification_does_not_confirm_missing_or_invalid_alerts(self):
        for alerts in (None, "Lactose", [" ", None]):
            with self.subTest(alerts=alerts):
                item = product(1, 1, "40.00", ["Massa"])
                if alerts is not None:
                    item["alertas_restricao"] = alerts

                reason = _recommendation_justification(
                    item,
                    "Massa",
                    ["lactose"],
                    [{"id": 1, "nome": "Proteínas"}],
                )

                self.assertIn("não é possível confirmar", reason)
                self.assertIn("nem garantir segurança", reason)
                self.assertNotIn("seguro", reason.casefold())

    def test_restriction_adendum_is_added_only_when_restrictions_are_selected(self):
        item = {
            **product(1, 1, "40.00", ["Massa"]),
            "alertas_restricao": ["Açúcar"],
        }
        category = [{"id": 1, "nome": "Proteínas"}]

        without_restrictions = _recommendation_justification(
            item, "Massa", [], category
        )
        with_restrictions = _recommendation_justification(
            item, "Massa", ["lactose"], category
        )

        self.assertNotIn("alertas cadastrados", without_restrictions)
        self.assertIn("alertas cadastrados não indicam correspondência", with_restrictions)
        self.assertIn("nem garante segurança", with_restrictions)

    def test_benefit_templates_are_selected_by_category_id(self):
        expected_phrases = {
            1: "aporte proteico",
            2: "força e à potência",
            3: "aporte energético",
            4: "energia e foco",
            5: "Aminoácidos participam",
            6: "gasto energético",
            7: "nutrição e bem-estar",
            8: "facilitar o preparo",
        }

        for category_id, expected_phrase in expected_phrases.items():
            with self.subTest(category_id=category_id):
                reason = _recommendation_justification(
                    product(category_id, category_id, "40.00", ["Massa"]),
                    "Emagrecimento",
                    [],
                    [],
                )

                self.assertIn(expected_phrase, reason)
                self.assertNotIn("orçamento", reason.casefold())
                self.assertNotIn("saldo", reason.casefold())
                self.assertNotIn("combinação", reason.casefold())
                self.assertNotIn("kit", reason.casefold())
                if category_id != 8:
                    self.assertIn("Emagrecimento", reason)

    def test_category_benefit_can_be_resolved_by_category_name(self):
        reason = _recommendation_justification(
            product(9, 9, "40.00", ["Massa"]),
            "Ganho de massa",
            [],
            [{"id": 9, "nome": "Creatinas"}],
        )

        self.assertIn("força e à potência", reason)
        self.assertIn("Ganho de massa", reason)

    def test_financial_summary_formats_brl_and_excludes_alternative(self):
        summary = _financial_summary("100.00", "55.00")

        self.assertEqual(summary["orcamento"], "R$ 100,00")
        self.assertEqual(summary["total"], "R$ 55,00")
        self.assertEqual(summary["saldo"], "R$ 45,00")
        self.assertEqual(_format_brl(Decimal("1234.565")), "R$ 1.234,57")

    def test_financial_summary_for_kit_uses_sum_of_base_prices(self):
        recommendations, total = build_recommendation(
            [
                product(1, 1, "40.25", ["Massa"]),
                product(2, 2, "30.15", ["Massa"]),
            ],
            "Massa",
            "100.00",
        )
        summary = _financial_summary("100.00", str(total))

        self.assertEqual([item["id"] for item in recommendations], [1, 2])
        self.assertEqual(summary["total"], "R$ 70,40")
        self.assertEqual(summary["saldo"], "R$ 29,60")

    def test_financial_summary_for_no_recommendation_has_zero_total(self):
        summary = _financial_summary("75.25", "0.00")

        self.assertEqual(summary["orcamento"], "R$ 75,25")
        self.assertEqual(summary["total"], "R$ 0,00")
        self.assertEqual(summary["saldo"], "R$ 75,25")

    def test_state_marks_successful_fallback_as_processed_and_totals_primary_only(
        self,
    ):
        state = SimpleNamespace(
            produtos_carregados=True,
            produtos=[
                product(1, 1, "90.00", ["Massa"]),
                product(2, 2, "55.00", ["Massa", "Força"]),
            ],
            objetivo_selecionado="Massa",
            orcamento_input="100",
            restricoes_selecionadas=[],
            produtos_recomendados=[],
            total_recomendado="0.00",
            recomendacao_com_alternativa=False,
            recomendacao_processada=False,
            mensagem_assistente="",
            assistente_erro=False,
            erro_carregamento="",
        )

        ProductState.gerar_recomendacao.fn(state)

        self.assertTrue(state.recomendacao_processada)
        self.assertTrue(state.recomendacao_com_alternativa)
        self.assertEqual(
            [item["id"] for item in state.produtos_recomendados],
            [2, 1],
        )
        self.assertEqual(state.total_recomendado, "55.00")
        self.assertEqual(
            _financial_summary(state.orcamento_input, state.total_recomendado),
            {
                "orcamento": "R$ 100,00",
                "total": "R$ 55,00",
                "saldo": "R$ 45,00",
            },
        )

    def test_state_marks_valid_empty_result_as_processed_with_full_balance(self):
        state = SimpleNamespace(
            produtos_carregados=True,
            produtos=[product(1, None, "20.00", ["Massa"])],
            objetivo_selecionado="Massa",
            orcamento_input="75.25",
            restricoes_selecionadas=[],
            produtos_recomendados=[],
            total_recomendado="0.00",
            recomendacao_com_alternativa=False,
            recomendacao_processada=False,
            mensagem_assistente="",
            assistente_erro=False,
            erro_carregamento="",
        )

        ProductState.gerar_recomendacao.fn(state)

        self.assertTrue(state.recomendacao_processada)
        self.assertEqual(state.produtos_recomendados, [])
        self.assertEqual(state.total_recomendado, "0.00")
        self.assertEqual(
            _financial_summary(state.orcamento_input, state.total_recomendado)[
                "saldo"
            ],
            "R$ 75,25",
        )


if __name__ == "__main__":
    unittest.main()

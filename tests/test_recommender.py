"""Pruebas del recomendador con el mini-dataset de conftest.py."""

import pandas as pd
import pytest

from foodcheck import config
from foodcheck.recommender import DatasetNotFoundError, RecipeRecommender, load_recipes

USER = {"egg", "tomato", "onion"}


@pytest.fixture
def recommender(recipes) -> RecipeRecommender:
    return RecipeRecommender().fit(recipes)


def names(group) -> list[str]:
    return [item.recipe["name"] for item in group]


def test_matrix_has_one_row_per_recipe_and_one_column_per_ingredient(recommender, recipes):
    assert recommender._matrix.shape == (len(recipes), len(config.VOCABULARY))


def test_ready_only_contains_recipes_with_available_ingredients(recommender):
    """CP-09 y CA-04."""
    result = recommender.recommend(USER)
    assert set(names(result.ready)) == {"tomato omelette", "tomato salad", "eggs with pantry"}
    for item in result.ready:
        assert item.missing == []
        assert set(item.recipe["ingredients"]) - set(config.PANTRY) <= USER


def test_almost_lists_the_missing_ingredients(recommender):
    """CP-10 y CA-05."""
    result = recommender.recommend({"egg", "tomato"})
    missing = {item.recipe["name"]: item.missing for item in result.almost}
    assert missing["ham and cheese eggs"] == ["cheese", "ham"]
    assert all(1 <= len(item.missing) <= 2 for item in result.almost)


def test_three_missing_ingredients_are_excluded(recommender):
    """CP-11."""
    result = recommender.recommend(USER)
    assert "fruit cake" not in names(result.ready) + names(result.almost)


def test_pantry_does_not_count_as_missing(recommender):
    """CP-12."""
    result = recommender.recommend({"egg"})
    assert "eggs with pantry" in names(result.ready)


def test_each_group_respects_top_n(recipes):
    """CP-13 y CA-06."""
    many = pd.concat([recipes] * 3, ignore_index=True)
    result = RecipeRecommender().fit(many).recommend(USER, top_n=3)
    assert len(result.ready) == 3
    assert len(result.almost) == 3


def test_default_top_n(recipes):
    many = pd.concat([recipes] * 4, ignore_index=True)
    result = RecipeRecommender().fit(many).recommend(USER)
    assert len(result.ready) == config.DEFAULT_TOP_N
    assert len(result.almost) == config.DEFAULT_TOP_N


def test_vegetarian_profile_excludes_meat(recommender):
    """CP-14 y CA-07."""
    result = recommender.recommend({"egg", "chicken", "rice"}, config.PROFILE_VEGETARIAN)
    shown = result.ready + result.almost
    assert shown
    for item in shown:
        assert config.MEAT_INGREDIENTS.isdisjoint(item.recipe["ingredients"])


def test_almost_is_sorted_by_missing_then_score(recommender):
    result = recommender.recommend(USER, config.PROFILE_HIGH_PROTEIN)
    keys = [(len(item.missing), -item.rank_score) for item in result.almost]
    assert keys == sorted(keys)


@pytest.mark.parametrize("profile", config.PROFILES)
def test_ready_is_sorted_by_score(recommender, profile):
    scores = [item.rank_score for item in recommender.recommend(USER, profile).ready]
    assert scores == sorted(scores, reverse=True)


def test_balanced_uses_only_similarity(recommender):
    result = recommender.recommend(USER, config.PROFILE_BALANCED)
    # Una receta con exactamente los ingredientes del usuario tiene similitud 1.
    assert result.ready[0].recipe["name"] == "tomato omelette"
    assert result.ready[0].rank_score == pytest.approx(1.0)


def test_profile_score_weighs_in_the_ranking(recommender):
    result = recommender.recommend(USER, config.PROFILE_LOW_CALORIE)
    best = result.ready[0]
    expected = config.SIMILARITY_WEIGHT * 1.0 + config.PROFILE_WEIGHT * best.recipe[
        "score_low_calorie"
    ]
    assert best.rank_score == pytest.approx(expected)


def test_low_calorie_first_dish_is_not_heavier_than_indulgent(recommender):
    """CA-08."""
    light = recommender.recommend(USER, config.PROFILE_LOW_CALORIE)
    heavy = recommender.recommend(USER, config.PROFILE_INDULGENT)
    assert light.ready[0].recipe["calories"] <= heavy.ready[0].recipe["calories"]


def test_missing_dataset_has_clear_message(tmp_path):
    with pytest.raises(DatasetNotFoundError, match="Falta el dataset procesado"):
        load_recipes(tmp_path / "no_existe.csv")


def test_load_recipes_restores_lists(tmp_path):
    path = tmp_path / "recipes.csv"
    path.write_text("ingredients,steps,profile_labels\negg|tomato,mix|cook,Saludable\n", "utf-8")
    row = load_recipes(path).iloc[0]
    assert row["ingredients"] == ["egg", "tomato"]
    assert row["steps"] == ["mix", "cook"]
    assert row["profile_labels"] == ["Saludable"]

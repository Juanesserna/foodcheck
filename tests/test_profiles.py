"""Pruebas de puntajes y etiquetas de perfil."""

import pandas as pd
import pytest

from foodcheck import config
from foodcheck.profiles import (
    SCORE_COLUMNS,
    add_profile_labels,
    add_profile_scores,
    get_profile_score,
)


@pytest.fixture
def recipes() -> pd.DataFrame:
    """Cuatro recetas ficticias: liviana, proteica (con pollo), intermedia y pesada."""
    df = pd.DataFrame(
        {
            "name": ["salad", "chicken", "middle", "cake"],
            "calories": [100, 400, 300, 900],
            "total_fat": [2, 15, 10, 60],
            "saturated_fat": [1, 10, 5, 70],
            "sugar": [3, 1, 40, 150],
            "sodium": [2, 20, 30, 40],
            "protein": [5, 90, 7, 8],
            "ingredients": [
                ["lettuce", "tomato"],
                ["chicken", "garlic"],
                ["beef", "onion"],
                ["flour", "chocolate"],
            ],
            "is_vegetarian": [True, False, False, True],
        }
    )
    return add_profile_labels(add_profile_scores(df)).set_index("name")


def test_scores_are_between_zero_and_one(recipes):
    scores = recipes[list(SCORE_COLUMNS.values())]
    assert ((scores >= 0) & (scores <= 1)).all().all()


def test_scores_follow_percentiles(recipes):
    # "chicken" tiene la mayor proteína (percentil 1) y la segunda mayor caloría (0.25).
    assert recipes.loc["chicken", "score_high_protein"] == 1.0
    assert recipes.loc["chicken", "score_low_calorie"] == 0.25
    assert recipes.loc["cake", "score_indulgent"] == 1.0


def test_most_protein_gets_high_protein_label(recipes):
    """CP-15."""
    assert config.PROFILE_HIGH_PROTEIN in recipes.loc["chicken", "profile_labels"]


def test_recipe_with_chicken_is_not_vegetarian(recipes):
    assert config.PROFILE_VEGETARIAN not in recipes.loc["chicken", "profile_labels"]
    assert config.PROFILE_VEGETARIAN in recipes.loc["salad", "profile_labels"]


def test_recipe_without_high_scores_is_balanced(recipes):
    assert recipes.loc["middle", "profile_labels"] == [config.PROFILE_BALANCED]


def test_get_profile_score(recipes):
    healthy = get_profile_score(recipes, config.PROFILE_HEALTHY)
    assert healthy.idxmax() == "salad"
    assert get_profile_score(recipes, config.PROFILE_BALANCED) is None
    assert get_profile_score(recipes, config.PROFILE_VEGETARIAN) is None


def test_unknown_profile_raises(recipes):
    with pytest.raises(ValueError, match="Perfil desconocido"):
        get_profile_score(recipes, "Keto")

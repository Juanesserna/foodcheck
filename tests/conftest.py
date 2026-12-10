"""Datos de prueba compartidos.

Las recetas son ficticias y existen solo para las pruebas: la aplicación nunca las usa.
"""

import pandas as pd
import pytest

from foodcheck import config
from foodcheck.profiles import add_profile_labels, add_profile_scores

# (nombre, ingredientes, calorías, proteína, grasa total, grasa saturada, azúcar, sodio)
# Con un usuario que tiene {egg, tomato, onion}:
_RECIPES = [
    ("tomato omelette", ["egg", "tomato", "onion"], 220, 25, 20, 18, 8, 10),  # preparable ya
    ("tomato salad", ["tomato", "onion"], 80, 4, 5, 3, 12, 4),  # preparable ya
    ("eggs with pantry", ["egg", "salt", "oil"], 180, 22, 22, 15, 0, 12),  # con despensa
    ("cheese omelette", ["egg", "tomato", "cheese"], 350, 40, 40, 55, 4, 25),  # 1 faltante
    ("ham and cheese eggs", ["egg", "tomato", "cheese", "ham"], 480, 55, 50, 60, 5, 48),  # 2
    ("chicken rice", ["chicken", "rice", "onion"], 520, 60, 18, 14, 3, 22),  # 2, con carne
    ("fruit cake", ["flour", "butter", "banana", "egg"], 900, 15, 70, 90, 180, 30),  # 3
]


@pytest.fixture
def recipes() -> pd.DataFrame:
    """Mini-dataset con el mismo formato que recipes_clean.csv ya cargado."""
    rows = []
    for number, (name, ingredients, calories, protein, fat, saturated, sugar, sodium) in enumerate(
        _RECIPES, start=1
    ):
        rows.append(
            {
                "id": number,
                "name": name,
                "minutes": 10 + number,
                "ingredients": ingredients,
                "steps": ["mix everything", "cook"],
                "calories": calories,
                "total_fat": fat,
                "sugar": sugar,
                "sodium": sodium,
                "protein": protein,
                "saturated_fat": saturated,
                "carbohydrates": 10,
                "is_vegetarian": config.MEAT_INGREDIENTS.isdisjoint(ingredients),
            }
        )
    return add_profile_labels(add_profile_scores(pd.DataFrame(rows)))

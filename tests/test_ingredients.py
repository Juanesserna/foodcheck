"""Pruebas de traducción y normalización de ingredientes."""

import pytest

from foodcheck import config
from foodcheck.ingredients import (
    PANTRY_MARK,
    is_pantry,
    normalize_ingredient,
    to_english,
    to_spanish,
)


def test_translates_between_english_and_spanish():
    assert to_spanish("egg") == "huevo"
    assert to_english("huevo") == "egg"


def test_every_ingredient_survives_round_trip():
    for name in config.VOCABULARY:
        assert to_english(to_spanish(name)) == name


@pytest.mark.parametrize("function", [to_spanish, to_english])
def test_unknown_name_raises_clear_error(function):
    with pytest.raises(ValueError, match="Ingrediente desconocido"):
        function("saffron")


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("eggs", "egg"),
        ("2 large eggs", "egg"),
        ("ground beef", "ground beef"),
        ("bell pepper", "bell pepper"),
        ("black pepper", PANTRY_MARK),
        ("garlic powder", PANTRY_MARK),
        ("salt", PANTRY_MARK),
        ("salt and pepper", PANTRY_MARK),
        ("saffron", None),
        ("saffron threads", None),
        ("2 large boneless skinless chicken breasts", "chicken"),
        ("sweet potatoes", "sweet potato"),
        ("peanut butter", "peanut butter"),
        ("  Cheddar   CHEESE ", "cheese"),
    ],
)
def test_normalizes_free_text(text, expected):
    assert normalize_ingredient(text) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        # Contienen el nombre de un ingrediente, pero son otra cosa
        ("chicken broth", None),
        ("strawberry ice cream", None),
        ("vanilla bean", None),
        ("graham crackers", None),
        ("hamburger buns", "bread"),
        ("tuna in water", "tuna"),
        ("coconut oil", PANTRY_MARK),
        ("sugar snap peas", "peas"),
    ],
)
def test_avoids_false_positives(text, expected):
    assert normalize_ingredient(text) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("tuna in vegetable oil", "tuna"),
        ("tuna in olive oil", "tuna"),
        ("pepper bacon", "bacon"),
        ("apple-smoked bacon", "bacon"),
        ("honey-baked ham", "ham"),
        ("pork and beans", "pork"),
        # Animales fuera del vocabulario: la receta se descarta
        ("honey roasted turkey breast", None),
        ("anchovies packed in oil", None),
        ("spaghetti sauce with meat", None),
    ],
)
def test_meat_is_never_hidden(text, expected):
    assert normalize_ingredient(text) == expected


def test_is_pantry():
    assert is_pantry("olive oil")
    assert not is_pantry("tomato")


def test_synonyms_point_to_known_terms():
    known = config.VOCABULARY.keys() | config.PANTRY.keys()
    assert set(config.SYNONYMS.values()) <= known

"""Traducción y normalización de ingredientes.

Normalizar es convertir un texto libre de Food.com (por ejemplo,
"boneless skinless chicken breasts") en un término del vocabulario ("chicken").
"""

import re

from foodcheck import config

# Marca que devuelve normalize_ingredient para los ingredientes de la despensa básica.
PANTRY_MARK = "PANTRY"

_ENGLISH_BY_SPANISH = {spanish: english for english, spanish in config.VOCABULARY.items()}


def _whole_words(phrase: str) -> re.Pattern:
    """Crea un patrón que solo coincide con la frase completa ("ham" no está en "graham")."""
    return re.compile(rf"(?<![a-z]){re.escape(phrase)}(?![a-z])")


def _build_rules() -> list[tuple[str, re.Pattern, str]]:
    """Une vocabulario, despensa y sinónimos en reglas de la frase más larga a la más corta."""
    results: dict[str, str] = {name: name for name in config.VOCABULARY}
    results.update({name: PANTRY_MARK for name in config.PANTRY})
    for variant, target in config.SYNONYMS.items():
        results[variant] = PANTRY_MARK if target in config.PANTRY else target
    # El orden importa: "ground beef" debe revisarse antes que "beef".
    phrases = sorted(results, key=lambda phrase: (-len(phrase), phrase))
    return [(phrase, _whole_words(phrase), results[phrase]) for phrase in phrases]


_RULES = _build_rules()
_EXCLUDED = [_whole_words(term) for term in config.EXCLUDED_TERMS]


def normalize_ingredient(text: str) -> str | None:
    """Convierte un texto libre en un término del vocabulario.

    Devuelve el nombre canónico en inglés, PANTRY_MARK si es de la despensa básica,
    o None si no se reconoce.
    """
    cleaned = " ".join(text.lower().split())
    if any(pattern.search(cleaned) for pattern in _EXCLUDED):
        return None
    matches = [(phrase, result) for phrase, pattern, result in _RULES if pattern.search(cleaned)]
    if not matches:
        return None
    longest_phrase, longest_result = matches[0]
    for phrase, result in matches:
        # La carne gana aunque haya una frase más larga ("tuna in olive oil" es atún),
        # salvo que esa frase la contenga ("hamburger buns" es pan).
        if result in config.MEAT_INGREDIENTS and phrase not in longest_phrase:
            return result
    return longest_result


def is_pantry(text: str) -> bool:
    """Indica si el texto corresponde a un ingrediente de la despensa básica."""
    return normalize_ingredient(text) == PANTRY_MARK


def to_spanish(name: str) -> str:
    """Traduce un ingrediente del vocabulario del inglés al español."""
    try:
        return config.VOCABULARY[name]
    except KeyError:
        raise ValueError(f"Ingrediente desconocido en inglés: '{name}'") from None


def to_english(name: str) -> str:
    """Traduce un ingrediente del vocabulario del español al inglés."""
    try:
        return _ENGLISH_BY_SPANISH[name]
    except KeyError:
        raise ValueError(f"Ingrediente desconocido en español: '{name}'") from None

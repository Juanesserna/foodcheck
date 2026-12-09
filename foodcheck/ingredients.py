"""Traducción y normalización de ingredientes."""

from foodcheck import config

_ENGLISH_BY_SPANISH = {spanish: english for english, spanish in config.VOCABULARY.items()}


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

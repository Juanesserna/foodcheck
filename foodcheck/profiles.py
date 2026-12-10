"""Puntajes de perfil nutricional de cada receta (RN-06).

Los puntajes usan percentiles: la posición de una receta frente a todas las demás,
de 0 a 1. Un percentil de proteína de 0.9 significa que tiene igual o más proteína
que el 90 % de las recetas.
"""

import pandas as pd

from foodcheck import config

# Perfiles con puntaje propio. Balanceado usa solo la similitud y Vegetariano es un filtro.
SCORE_COLUMNS = {
    config.PROFILE_HEALTHY: "score_healthy",
    config.PROFILE_HIGH_PROTEIN: "score_high_protein",
    config.PROFILE_LOW_CALORIE: "score_low_calorie",
    config.PROFILE_INDULGENT: "score_indulgent",
}


def add_profile_scores(df: pd.DataFrame) -> pd.DataFrame:
    """Devuelve una copia del DataFrame con las columnas score_* (entre 0 y 1)."""

    def percentile(column: str) -> pd.Series:
        return df[column].rank(pct=True)

    return df.assign(
        # Saludable: mejor cuanto MENOS grasa saturada, azúcar, sodio y calorías tenga.
        score_healthy=(
            (1 - percentile("saturated_fat"))
            + (1 - percentile("sugar"))
            + (1 - percentile("sodium"))
            + (1 - percentile("calories"))
        )
        / 4,
        score_high_protein=percentile("protein"),
        score_low_calorie=1 - percentile("calories"),
        score_indulgent=(percentile("calories") + percentile("total_fat") + percentile("sugar"))
        / 3,
    )


def add_profile_labels(df: pd.DataFrame) -> pd.DataFrame:
    """Devuelve una copia con la columna profile_labels (las etiquetas de cada receta).

    Necesita las columnas score_* y is_vegetarian.
    """

    def labels_for(recipe: dict) -> list[str]:
        labels = [
            profile
            for profile, column in SCORE_COLUMNS.items()
            if recipe[column] >= config.LABEL_THRESHOLD
        ]
        if recipe["is_vegetarian"]:
            labels.append(config.PROFILE_VEGETARIAN)
        return labels or [config.PROFILE_BALANCED]

    columns = [*SCORE_COLUMNS.values(), "is_vegetarian"]
    labels = [labels_for(recipe) for recipe in df[columns].to_dict("records")]
    return df.assign(profile_labels=pd.Series(labels, index=df.index, dtype=object))


def get_profile_score(df: pd.DataFrame, profile: str) -> pd.Series | None:
    """Devuelve el puntaje de cada receta para el perfil, o None si no tiene puntaje propio."""
    if profile not in config.PROFILES:
        raise ValueError(f"Perfil desconocido: '{profile}'")
    column = SCORE_COLUMNS.get(profile)
    return None if column is None else df[column]

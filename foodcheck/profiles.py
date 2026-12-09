"""Puntajes de perfil nutricional de cada receta (RN-06).

Los puntajes usan percentiles: la posición de una receta frente a todas las demás,
de 0 a 1. Un percentil de proteína de 0.9 significa que tiene igual o más proteína
que el 90 % de las recetas.
"""

import pandas as pd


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

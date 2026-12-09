"""Recomendación de platos a partir de los ingredientes disponibles.

Es una recomendación basada en contenido: cada receta se representa como un vector con
una posición por ingrediente del vocabulario (1 si lo usa, 0 si no). El usuario se
representa igual, y así se pueden comparar con operaciones de matrices.
"""

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.preprocessing import MultiLabelBinarizer

from foodcheck import config

# Columnas que en el CSV se guardan como texto separado por "|".
LIST_COLUMNS = ("ingredients", "steps", "profile_labels")


class DatasetNotFoundError(Exception):
    """No existe el CSV procesado."""


def load_recipes(path: Path = config.PROCESSED_RECIPES_PATH) -> pd.DataFrame:
    """Lee el dataset procesado y convierte sus columnas de texto en listas."""
    if not path.exists():
        raise DatasetNotFoundError(
            "Falta el dataset procesado. Ejecuta `python scripts/build_dataset.py`."
        )
    df = pd.read_csv(path)
    for column in LIST_COLUMNS:
        df[column] = df[column].str.split("|")
    return df


class RecipeRecommender:
    """Guarda las recetas vectorizadas y recomienda a partir de ellas."""

    def __init__(self) -> None:
        self._binarizer = MultiLabelBinarizer(classes=list(config.VOCABULARY))
        self._recipes: pd.DataFrame | None = None
        self._matrix: np.ndarray | None = None

    def fit(self, df: pd.DataFrame) -> "RecipeRecommender":
        """Convierte cada receta en un vector de 0 y 1 (matriz de recetas x ingredientes)."""
        self._recipes = df.reset_index(drop=True)
        self._matrix = self._vectorize(self._recipes["ingredients"])
        return self

    def _vectorize(self, ingredient_lists) -> np.ndarray:
        """Vectoriza listas de ingredientes. La despensa no está en el vocabulario y se omite."""
        known = [[name for name in names if name in config.VOCABULARY] for names in ingredient_lists]
        return self._binarizer.fit_transform(known)

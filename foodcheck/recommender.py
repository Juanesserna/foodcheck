"""Recomendación de platos a partir de los ingredientes disponibles."""

from pathlib import Path

import pandas as pd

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

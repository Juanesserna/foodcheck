"""Construye el dataset procesado de recetas (se ejecuta una sola vez).

Lee el CSV crudo de Food.com y lo deja listo para la aplicación.

Uso: python scripts/build_dataset.py
"""

import ast
import sys
from pathlib import Path

# Permite importar el paquete foodcheck al ejecutar el script directamente.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd  # noqa: E402

from foodcheck import config  # noqa: E402

REQUIRED_COLUMNS = ("name", "id", "minutes", "tags", "nutrition", "steps", "ingredients")
LIST_COLUMNS = ("ingredients", "steps", "tags")
# Orden en que Food.com guarda los valores dentro de la columna nutrition.
NUTRITION_COLUMNS = (
    "calories",
    "total_fat",
    "sugar",
    "sodium",
    "protein",
    "saturated_fat",
    "carbohydrates",
)


class DatasetError(Exception):
    """El dataset crudo no existe o no tiene el formato esperado."""


def _parse_list(text: object) -> list:
    """Convierte un texto como "['a', 'b']" en una lista. Si no puede, devuelve una vacía."""
    try:
        # literal_eval solo interpreta datos: no ejecuta código que venga en el archivo.
        value = ast.literal_eval(str(text))
    except (ValueError, SyntaxError):
        return []
    return value if isinstance(value, list) else []


def load_raw(path: Path = config.RAW_RECIPES_PATH) -> pd.DataFrame:
    """Lee el CSV crudo, valida sus columnas y convierte los textos en listas."""
    if not path.exists():
        raise DatasetError(f"No se encontró {path}. Descárgalo de Kaggle y cópialo ahí.")
    df = pd.read_csv(path)
    missing = [column for column in REQUIRED_COLUMNS if column not in df.columns]
    if missing:
        raise DatasetError(f"Al CSV le faltan estas columnas: {', '.join(missing)}")
    for column in LIST_COLUMNS:
        df[column] = df[column].map(_parse_list)
    return df


def parse_nutrition(df: pd.DataFrame) -> pd.DataFrame:
    """Separa nutrition en 7 columnas numéricas. Los datos inválidos quedan como NaN."""
    empty = [None] * len(NUTRITION_COLUMNS)
    rows = [
        values if len(values) == len(NUTRITION_COLUMNS) else empty
        for values in df["nutrition"].map(_parse_list)
    ]
    nutrients = pd.DataFrame(rows, columns=list(NUTRITION_COLUMNS), index=df.index)
    nutrients = nutrients.apply(pd.to_numeric, errors="coerce")
    return pd.concat([df.drop(columns="nutrition"), nutrients], axis=1)


def main() -> None:
    """Ejecuta la construcción del dataset e informa el avance en consola."""
    try:
        df = parse_nutrition(load_raw())
    except DatasetError as error:
        print(error)
        sys.exit(1)
    print(f"Recetas leídas: {len(df)}")


if __name__ == "__main__":
    main()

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
from foodcheck.ingredients import PANTRY_MARK, normalize_ingredient  # noqa: E402
from foodcheck.profiles import SCORE_COLUMNS, add_profile_labels, add_profile_scores  # noqa: E402

SUMMARY_PATH = config.BASE_DIR / "docs" / "evidencias" / "T-18_resumen_dataset.txt"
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


def normalize_recipe_ingredients(df: pd.DataFrame) -> pd.DataFrame:
    """Convierte los ingredientes de cada receta a nombres canónicos, sin la despensa.

    Las recetas con algún ingrediente desconocido quedan marcadas con None.
    """
    # Hay millones de menciones pero pocos textos distintos: cada uno se normaliza una vez.
    texts = df["ingredients"].explode().dropna().unique()
    mapping = {text: normalize_ingredient(text) for text in texts}

    def convert(texts: list) -> list | None:
        names = [mapping[text] for text in texts]
        if not names or None in names:
            return None
        # dict.fromkeys quita repetidos y conserva el orden original.
        return list(dict.fromkeys(name for name in names if name != PANTRY_MARK))

    return df.assign(ingredients=df["ingredients"].map(convert))


def apply_filters(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, int]]:
    """Aplica los filtros de RN-04 y cuenta cuántas recetas descarta cada uno.

    Los filtros se aplican en orden: cada receta se cuenta en el primero que incumple.
    """
    discarded: dict[str, int] = {}

    def keep(data: pd.DataFrame, mask: pd.Series, reason: str) -> pd.DataFrame:
        discarded[reason] = int((~mask).sum())
        return data[mask]

    df = keep(df, df["ingredients"].notna(), "algún ingrediente fuera del vocabulario")
    df = keep(
        df,
        df["ingredients"].str.len().between(config.MIN_INGREDIENTS, config.MAX_INGREDIENTS),
        f"menos de {config.MIN_INGREDIENTS} o más de {config.MAX_INGREDIENTS} ingredientes",
    )
    # Food.com trae nombres con espacios dobles; se limpian para detectar duplicados.
    df = df.assign(name=df["name"].fillna("").str.split().str.join(" "))
    df = keep(df, df["name"] != "", "sin nombre")
    df = keep(df, df["steps"].str.len() > 0, "sin pasos")
    nutrients = df[list(NUTRITION_COLUMNS)]
    df = keep(df, nutrients.notna().all(axis=1) & (nutrients >= 0).all(axis=1), "nutrición inválida")
    df = keep(
        df,
        df["minutes"].between(config.MIN_MINUTES, config.MAX_MINUTES),
        f"tiempo fuera de {config.MIN_MINUTES}-{config.MAX_MINUTES} minutos",
    )
    df = keep(
        df,
        df["calories"].between(config.MIN_CALORIES, config.MAX_CALORIES),
        f"calorías fuera de {config.MIN_CALORIES}-{config.MAX_CALORIES} kcal",
    )
    df = keep(df, ~df["name"].duplicated(), "nombre duplicado")
    return df.reset_index(drop=True), discarded


def add_vegetarian_flag(df: pd.DataFrame) -> pd.DataFrame:
    """Marca como vegetarianas las recetas sin carnes ni pescados."""
    is_vegetarian = df["ingredients"].map(config.MEAT_INGREDIENTS.isdisjoint)
    return df.assign(is_vegetarian=is_vegetarian.astype(bool))


def compute_profile_scores(df: pd.DataFrame) -> pd.DataFrame:
    """Agrega los puntajes y las etiquetas de perfil."""
    return add_profile_labels(add_profile_scores(df))


def save_processed(df: pd.DataFrame, path: Path = config.PROCESSED_RECIPES_PATH) -> None:
    """Guarda el CSV limpio. Las listas se escriben como texto separado por "|"."""
    columns = [
        "id",
        "name",
        "minutes",
        "ingredients",
        "steps",
        *NUTRITION_COLUMNS,
        "is_vegetarian",
        *SCORE_COLUMNS.values(),
        "profile_labels",
    ]

    def join(items: list) -> str:
        # Un "|" dentro de un texto partiría la lista en dos al volver a leerla.
        return "|".join(str(item).replace("|", " ") for item in items)

    output = df[columns].assign(
        **{column: df[column].map(join) for column in ("ingredients", "steps", "profile_labels")}
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    output.to_csv(path, index=False, encoding="utf-8")


def build_summary(total: int, discarded: dict[str, int], kept: int) -> str:
    """Arma el resumen de recetas leídas, descartadas y conservadas."""
    lines = [f"Recetas leídas: {total}"]
    lines += [f"  Descartadas ({reason}): {count}" for reason, count in discarded.items()]
    lines.append(f"Total descartadas: {sum(discarded.values())}")
    lines.append(f"Recetas conservadas: {kept}")
    return "\n".join(lines)


def main() -> None:
    """Construye el dataset procesado, muestra el resumen y lo guarda como evidencia."""
    try:
        df = parse_nutrition(load_raw())
    except DatasetError as error:
        print(error)
        sys.exit(1)
    total = len(df)
    df, discarded = apply_filters(normalize_recipe_ingredients(df))
    df = compute_profile_scores(add_vegetarian_flag(df))
    save_processed(df)

    summary = build_summary(total, discarded, len(df))
    SUMMARY_PATH.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_PATH.write_text(summary + "\n", encoding="utf-8")
    print(summary)
    print(f"Archivo creado: {config.PROCESSED_RECIPES_PATH}")


if __name__ == "__main__":
    main()

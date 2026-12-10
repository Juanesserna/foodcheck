"""Funciones de dibujo de la interfaz. Solo presentan datos: no calculan nada."""

from html import escape

import streamlit as st

from foodcheck import config
from foodcheck.ingredients import to_spanish
from foodcheck.recommender import Recommendation, RecommendationResult

# (columna del dataset, nombre visible). Salvo las calorías, vienen en % del valor diario.
NUTRIENTS = (
    ("calories", "Calorías"),
    ("protein", "Proteína"),
    ("total_fat", "Grasa total"),
    ("saturated_fat", "Grasa saturada"),
    ("carbohydrates", "Carbohidratos"),
    ("sugar", "Azúcar"),
    ("sodium", "Sodio"),
)


def render_sidebar() -> tuple[str, int]:
    """Dibuja la barra lateral y devuelve el perfil y el número de platos elegidos."""
    with st.sidebar:
        st.title("🥗 FoodCheck")
        profile = st.selectbox("Perfil nutricional", config.PROFILES, key="profile")
        top_n = st.slider(
            "Platos por grupo",
            min_value=config.MIN_TOP_N,
            max_value=config.MAX_TOP_N,
            value=config.DEFAULT_TOP_N,
            key="top_n",
        )
        st.divider()
        st.info(
            "**Despensa básica:** damos por hecho que tienes "
            f"{', '.join(config.PANTRY.values())}.",
            icon="🧂",
        )
        st.warning(
            "**Valores nutricionales aproximados.** Vienen del dataset de Food.com y no "
            "constituyen consejo médico ni nutricional.",
            icon="⚠️",
        )
    return profile, top_n


def render_upload():
    """Dibuja el control de carga y devuelve el archivo elegido (o None)."""
    # No se filtra por tipo aquí para que el mensaje de formato inválido salga en español.
    return st.file_uploader(
        f"Sube una foto de tus alimentos (JPG, JPEG o PNG, máximo {config.MAX_IMAGE_MB} MB)",
        key="photo",
    )


def render_photo(image, boxed) -> None:
    """Muestra la foto original y, si hubo detección, la foto con recuadros."""
    original_column, boxed_column = st.columns(2)
    original_column.image(image, caption="Tu foto", width="stretch")
    if boxed is not None:
        boxed_column.image(boxed, caption="Ingredientes detectados", width="stretch")


def render_ingredient_editor() -> tuple[list[str], bool]:
    """Dibuja el selector de ingredientes. Devuelve la selección y si se pidió buscar."""
    st.subheader("Revisa tus ingredientes")
    selected = st.multiselect(
        "Quita los que estén mal y agrega los que falten",
        options=sorted(config.VOCABULARY.values()),
        key="ingredients",
        placeholder="Elige ingredientes",
    )
    pressed = st.button("Buscar platos", type="primary")
    return selected, pressed


def _ingredient_chips(recipe: dict, missing: list[str]) -> str:
    chips = []
    for name in recipe["ingredients"]:
        label = escape(to_spanish(name))
        if name in missing:
            # El texto "Falta:" acompaña al color para que no dependa solo de él.
            chips.append(f'<span class="fc-chip fc-missing">Falta: {label}</span>')
        else:
            chips.append(f'<span class="fc-chip fc-have">{label}</span>')
    return "".join(chips)


def _nutrient_grid(recipe: dict) -> str:
    cells = []
    for column, label in NUTRIENTS:
        unit = " kcal" if column == "calories" else "% VD"
        value = f"{recipe[column]:.0f}{unit}"
        cells.append(f'<div class="fc-nutrient"><span>{label}</span><strong>{value}</strong></div>')
    return "".join(cells)


def render_recipe_card(item: Recommendation) -> None:
    """Dibuja la tarjeta de un plato. No muestra ningún puntaje de coincidencia."""
    recipe = item.recipe
    name = recipe["name"][:1].upper() + recipe["name"][1:]
    labels = "".join(f'<span class="fc-pill">{escape(l)}</span>' for l in recipe["profile_labels"])
    with st.container(border=True, key=f"card_{item.group}_{recipe['id']}"):
        st.html(
            f'<h4 class="fc-name">{escape(name)}</h4>'
            f"<div>{labels}</div>"
            f'<p class="fc-time">⏱ {int(recipe["minutes"])} min</p>'
            f'<p class="fc-title">Ingredientes</p>'
            f"<div>{_ingredient_chips(recipe, item.missing)}</div>"
            f'<p class="fc-title">Nutrientes aproximados por porción</p>'
            f'<div class="fc-nutrients">{_nutrient_grid(recipe)}</div>'
            '<p class="fc-note">VD: valor diario recomendado.</p>'
        )
        with st.expander("Ver pasos"):
            steps = "".join(f"<li>{escape(step)}</li>" for step in recipe["steps"])
            st.html(f"<ol>{steps}</ol>")


def _render_group(title: str, items: list[Recommendation], empty_message: str) -> None:
    st.subheader(title)
    if not items:
        st.info(empty_message)
        return
    count = len(items)
    st.caption("Se encontró 1 plato" if count == 1 else f"Se encontraron {count} platos")
    columns = st.columns(2)
    for position, item in enumerate(items):
        with columns[position % 2]:
            render_recipe_card(item)


def render_results(result: RecommendationResult) -> None:
    """Dibuja los dos grupos de platos y sus mensajes cuando no hay resultados."""
    if not result.ready and not result.almost:
        st.info(
            "No encontramos platos con estos ingredientes. "
            "Prueba agregando más ingredientes o cambiando el perfil."
        )
        return
    _render_group(
        "✅ Puedes prepararlos ya",
        result.ready,
        "No hay platos con exactamente estos ingredientes. Revisa las opciones adicionales.",
    )
    _render_group(
        "🛒 Te faltan 1 o 2 ingredientes",
        result.almost,
        "No hay platos a los que les falten solo 1 o 2 ingredientes.",
    )

"""Funciones de dibujo de la interfaz. Solo presentan datos: no calculan nada."""

import streamlit as st

from foodcheck import config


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

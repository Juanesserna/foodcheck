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

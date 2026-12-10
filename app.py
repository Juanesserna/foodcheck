"""Punto de entrada de FoodCheck: streamlit run app.py"""

import streamlit as st

from foodcheck import ui_components


def main() -> None:
    """Dibuja la página."""
    st.set_page_config(page_title="FoodCheck", page_icon="🥗", layout="wide")
    ui_components.render_sidebar()
    st.title("¿Qué puedo cocinar hoy?")


main()

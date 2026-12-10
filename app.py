"""Punto de entrada de FoodCheck: streamlit run app.py

Solo conecta la interfaz con los módulos de lógica; no calcula nada por su cuenta.
"""

import logging

import streamlit as st

from foodcheck import ui_components
from foodcheck.detector import IngredientDetector, ModelNotFoundError
from foodcheck.recommender import DatasetNotFoundError, RecipeRecommender, load_recipes

logger = logging.getLogger("foodcheck")

UNEXPECTED_ERROR_MESSAGE = "Ocurrió un error inesperado. Recarga la página e intenta de nuevo."
MODEL_ERROR_MESSAGE = (
    "No se pudo cargar el modelo de detección. Verifica la instalación. "
    "Mientras tanto, puedes agregar los ingredientes a mano."
)


# El caché hace que cada recurso pesado se cargue una sola vez, no en cada clic.
@st.cache_resource(show_spinner="Cargando el modelo de detección…")
def get_detector() -> IngredientDetector:
    """Carga el modelo de visión."""
    return IngredientDetector()


@st.cache_data(show_spinner="Cargando las recetas…")
def get_recipes():
    """Lee el dataset procesado."""
    return load_recipes()


@st.cache_resource(show_spinner="Preparando el recomendador…")
def get_recommender() -> RecipeRecommender:
    """Vectoriza las recetas."""
    return RecipeRecommender().fit(get_recipes())


def load_resources() -> tuple[IngredientDetector | None, RecipeRecommender | None]:
    """Carga los recursos. Si uno falla, muestra el motivo y devuelve None en su lugar."""
    recommender = detector = None
    try:
        recommender = get_recommender()
    except DatasetNotFoundError as error:
        st.error(str(error))
    except Exception:
        logger.exception("No se pudieron cargar las recetas")
        st.error(UNEXPECTED_ERROR_MESSAGE)

    try:
        detector = get_detector()
    except ModelNotFoundError:
        st.error(MODEL_ERROR_MESSAGE)
    except Exception:
        logger.exception("No se pudo cargar el modelo")
        st.error(MODEL_ERROR_MESSAGE)
    return detector, recommender


def main() -> None:
    """Dibuja la página."""
    st.set_page_config(page_title="FoodCheck", page_icon="🥗", layout="wide")
    ui_components.render_sidebar()
    st.title("¿Qué puedo cocinar hoy?")
    load_resources()


main()

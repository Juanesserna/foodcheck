"""Punto de entrada de FoodCheck: streamlit run app.py

Solo conecta la interfaz con los módulos de lógica; no calcula nada por su cuenta.
"""

import logging

import streamlit as st

from foodcheck import ui_components
from foodcheck.detector import (
    IngredientDetector,
    ModelNotFoundError,
    draw_boxes,
    unique_ingredients,
)
from foodcheck.ingredients import to_english, to_spanish
from foodcheck.recommender import DatasetNotFoundError, RecipeRecommender, load_recipes
from foodcheck.validation import (
    ValidationError,
    validate_image,
    validate_ingredients,
    validate_profile,
    validate_top_n,
)

logger = logging.getLogger("foodcheck")

UNEXPECTED_ERROR_MESSAGE = "Ocurrió un error inesperado. Recarga la página e intenta de nuevo."
MODEL_ERROR_MESSAGE = (
    "No se pudo cargar el modelo de detección. Verifica la instalación. "
    "Mientras tanto, puedes agregar los ingredientes a mano."
)
DETECTION_ERROR_MESSAGE = "No se pudo analizar la foto. Agrega los ingredientes a mano."
NOTHING_DETECTED_MESSAGE = (
    "No reconocimos ingredientes en la foto. Agrégalos manualmente en la lista."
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


def analyze_photo(uploaded, detector: IngredientDetector | None) -> dict:
    """Valida la foto y detecta sus ingredientes. Todo queda en memoria."""
    try:
        image = validate_image(uploaded)
    except ValidationError as error:
        return {"error": str(error)}

    analysis = {"image": image, "boxed": None, "found": [], "notice": None}
    if detector is None:
        return analysis
    try:
        with st.spinner("Buscando ingredientes en la foto…"):
            detections = detector.detect(image)
        analysis["boxed"] = draw_boxes(image, detections)
        analysis["found"] = [to_spanish(name) for name in unique_ingredients(detections)]
        if not detections:
            analysis["notice"] = NOTHING_DETECTED_MESSAGE
    except Exception:
        logger.exception("Falló la detección")
        analysis["notice"] = DETECTION_ERROR_MESSAGE
    return analysis


def update_photo_state(uploaded, detector: IngredientDetector | None) -> None:
    """Analiza la foto solo cuando cambia.

    Streamlit vuelve a ejecutar todo el script con cada clic; sin esto, cada clic repetiría
    la detección y borraría las correcciones del usuario.
    """
    file_id = uploaded.file_id if uploaded else None
    if file_id == st.session_state.get("file_id"):
        return
    st.session_state.file_id = file_id
    st.session_state.analysis = analyze_photo(uploaded, detector) if uploaded else None
    analysis = st.session_state.analysis or {}
    st.session_state.ingredients = analysis.get("found", [])
    st.session_state.searched = None


def edit_ingredients() -> None:
    """Deja corregir los ingredientes y registra la búsqueda al presionar el botón."""
    selected, pressed = ui_components.render_ingredient_editor()
    if not pressed:
        return
    try:
        validate_ingredients(selected)
    except ValidationError as error:
        st.session_state.searched = None
        st.error(str(error))
        return
    st.session_state.searched = {to_english(name) for name in selected}


def show_results(recommender: RecipeRecommender | None, profile: str, top_n: int) -> None:
    """Muestra los platos de la última búsqueda con el perfil y la cantidad actuales."""
    ingredients = st.session_state.get("searched")
    if not ingredients or recommender is None:
        return
    try:
        result = recommender.recommend(
            ingredients, validate_profile(profile), validate_top_n(top_n)
        )
        ui_components.render_results(result)
    except ValidationError as error:
        st.error(str(error))
    except Exception:
        logger.exception("Falló la recomendación")
        st.error(UNEXPECTED_ERROR_MESSAGE)


def main() -> None:
    """Dibuja la página."""
    st.set_page_config(page_title="FoodCheck", page_icon="🥗", layout="wide")
    ui_components.inject_styles()
    profile, top_n = ui_components.render_sidebar()
    st.title("¿Qué puedo cocinar hoy?")
    detector, recommender = load_resources()

    uploaded = ui_components.render_upload()
    update_photo_state(uploaded, detector)

    analysis = st.session_state.get("analysis")
    if analysis and "error" in analysis:
        st.error(analysis["error"])
        return
    if analysis:
        ui_components.render_photo(analysis["image"], analysis["boxed"])
        if analysis["notice"]:
            st.warning(analysis["notice"])
    elif detector is not None:
        return  # Aún no hay foto. Sin modelo, en cambio, se permite escribir a mano.

    edit_ingredients()
    show_results(recommender, profile, top_n)


main()

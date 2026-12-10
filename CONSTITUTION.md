# CONSTITUTION.md — FoodCheck

> **Etapa SDD:** 1. Constitución  
> **Propósito:** definir reglas y restricciones para el equipo y los agentes de IA.

| Campo | Valor |
|---|---|
| Proyecto | FoodCheck |
| Versión | 1.1 |
| Responsable | Juan Esteban Serna Grajales (líder) · Andrés Esteban Mesa · David Muñoz García |
| Fecha | 2026-12-09 |
| Estado | Aprobada |

## 1. Propósito

Esta constitución fija las reglas técnicas, las convenciones y las restricciones que se deben respetar durante todo el desarrollo de **FoodCheck**. FoodCheck es una aplicación web local que reconoce los ingredientes presentes en una fotografía y recomienda platos que se pueden preparar con ellos, según un perfil nutricional elegido por el usuario.

Aplica a:

- Los tres integrantes del equipo de desarrollo.
- Cualquier agente de IA (por ejemplo, Claude Code) que genere, modifique o revise código o documentación del proyecto.

Cuando una regla de este documento entre en conflicto con otro documento (`PROJECT_SPEC.md`, `PLAN.md`, `TASKS.md`), **prevalece esta constitución**, salvo que se modifique siguiendo la sección 9.

## 2. Tecnologías obligatorias

| Tecnología | Uso | Justificación |
|---|---|---|
| Python 3.12 o superior | Lenguaje de todo el proyecto | Es el lenguaje que domina el equipo y el ecosistema estándar de ML. El equipo usa 3.14; la compatibilidad de PyTorch y Ultralytics se verifica al instalar y, si falla, se usa 3.12 en un entorno virtual. |
| Entorno virtual (`venv`) + `requirements.txt` | Aislar y fijar las dependencias | Permite que cualquier integrante reproduzca el proyecto con las mismas versiones. |
| Ultralytics **YOLO-World** (modelo preentrenado `yolov8l-worldv2`) | Detección de ingredientes en la foto (Etapa 1) | Es un detector de *vocabulario abierto*: reconoce objetos a partir de una lista de palabras sin necesidad de entrenarlo. Detecta varios ingredientes por foto y funciona en CPU. |
| PyTorch (CPU) | Motor que ejecuta YOLO-World | Ultralytics lo instala como dependencia. No se requiere GPU. |
| pandas | Carga, limpieza y filtrado del dataset de recetas | El equipo ya lo conoce y es el estándar para datos tabulares. |
| scikit-learn | Motor de recomendación (Etapa 2): vectorización de ingredientes (`MultiLabelBinarizer`) y similitud (`cosine_similarity`) | El equipo ya lo conoce y permite un enfoque explicable de *recomendación basada en contenido*. |
| NumPy | Operaciones numéricas | Base de pandas y scikit-learn. |
| Pillow | Abrir y validar imágenes | Librería estándar de imágenes en Python, liviana. |
| Streamlit | Interfaz web local, con tema de colores personalizado | Permite construir la interfaz 100 % en Python, con carga de archivos y temas de color personalizables. |
| Dataset público **Food.com Recipes** (Kaggle) | Fuente de recetas, ingredientes y valores nutricionales | Ofrece miles de recetas reales con ingredientes y nutrientes por porción. Se descarga **una sola vez**. |
| pytest | Pruebas automáticas | Es el estándar de pruebas en Python y es sencillo de usar. |
| Git + GitHub | Control de versiones | El equipo ya usa GitHub. |

**No se permite** agregar dependencias fuera de esta tabla sin aprobación (sección 9).

## 3. Principios de desarrollo

- **Modularidad:** el sistema se divide en módulos independientes: visión (detección), datos (carga y limpieza del dataset), recomendación, nutrición/perfiles e interfaz. Cada módulo se puede probar por separado.
- **Separación de responsabilidades:** la interfaz de Streamlit **no contiene lógica de ML ni de recomendación**. Solo llama funciones de los otros módulos y muestra sus resultados.
- **Pipeline explícito:** el flujo es siempre `foto → detección → corrección del usuario → recomendación → resultados`. Cada paso recibe y devuelve datos con una estructura definida.
- **Humano en el ciclo (*human-in-the-loop*):** las predicciones del modelo de visión **siempre** se muestran al usuario para que las confirme o corrija antes de recomendar.
- **Procesamiento offline:** la limpieza del dataset se ejecuta una vez con un script aparte y genera un archivo procesado. La aplicación solo lee ese archivo; no procesa el dataset crudo en cada ejecución.
- **Manejo de errores:** ninguna excepción debe llegar al usuario como un *traceback*. Los errores se capturan y se muestran como mensajes claros en español.
- **Configuración centralizada:** las rutas, los umbrales (confianza mínima del detector, número de platos, etc.) y la lista de ingredientes detectables viven en un único módulo de configuración, no dispersos por el código.
- **Pruebas y documentación:** toda función pública tiene docstring. La lógica de recomendación, perfiles y validaciones tiene pruebas con pytest.
- **Simplicidad:** se elige la solución más simple que cumpla el requisito. No se entrenan modelos propios.

## 4. Convenciones de programación

- **Idioma:** el código (variables, funciones, clases, módulos) va en **inglés**. La interfaz y los mensajes al usuario van en **español**. Los comentarios y docstrings también van en **español**, para facilitar que todo el equipo entienda y explique el código.
- **Estilo:** PEP 8. Longitud máxima de línea: 100 caracteres.
- **Archivos y módulos:** `snake_case.py` (por ejemplo, `ingredient_detector.py`, `recipe_recommender.py`).
- **Variables y funciones:** `snake_case`, con verbos en las funciones (`detect_ingredients`, `recommend_recipes`, `load_recipes`).
- **Clases:** `PascalCase` (por ejemplo, `IngredientDetector`, `RecipeRecommender`).
- **Constantes:** `UPPER_SNAKE_CASE` (por ejemplo, `DEFAULT_TOP_N = 5`, `CONFIDENCE_THRESHOLD`).
- **Type hints:** obligatorios en las firmas de las funciones públicas.
- **Comentarios:** se explica el **por qué**, no el qué. Cada módulo inicia con un docstring que describe su responsabilidad.
- **Estructura:** un módulo por responsabilidad dentro del paquete `foodcheck/`; el punto de entrada es `app.py` en la raíz; los scripts offline van en `scripts/`, los datos en `data/`, los modelos descargados en `models/` y las pruebas en `tests/`.

## 5. Restricciones no negociables

El proyecto **NO** debe:

- Enviar fotos ni datos del usuario a servicios externos o APIs en la nube. Todo el procesamiento ocurre en el computador local.
- Guardar en disco las fotos que sube el usuario. Se procesan en memoria y se descartan.
- Depender de internet para funcionar. Internet solo se usa **una vez**, durante la instalación, para descargar dependencias, el modelo y el dataset.
- Entrenar ni reentrenar redes neuronales. Se usa exclusivamente el modelo preentrenado.
- Presentarse como consejo médico o nutricional profesional. Los valores nutricionales son **aproximados** y se deben mostrar con esa advertencia.
- Recomendar platos sin que el usuario haya confirmado al menos un ingrediente.
- Incluir cuentas de usuario, inicio de sesión ni bases de datos de usuarios.
- Agregar funcionalidades o dependencias que no estén en `PROJECT_SPEC.md` y en esta constitución.

## 6. Seguridad y privacidad

- **Datos tratados:** la fotografía cargada o tomada con la cámara, la lista de ingredientes detectados/confirmados, el perfil nutricional elegido y el número de platos solicitado.
- **Datos que no se deben guardar:** las fotografías del usuario, los ingredientes que elige y cualquier historial de uso. No se registra (*logging*) contenido de las imágenes.
- **Validaciones obligatorias:**
  - Formato de imagen permitido: JPG, JPEG o PNG.
  - Tamaño máximo del archivo: 10 MB.
  - La imagen debe poder abrirse con Pillow (no puede estar corrupta).
  - Al menos 1 ingrediente confirmado antes de recomendar.
  - Número de platos entre 1 y 10.
  - El perfil nutricional debe ser uno de los perfiles definidos.
- **Servicios externos permitidos:** solo durante la instalación: PyPI (dependencias), GitHub/Ultralytics (pesos del modelo) y Kaggle (dataset, descargado manualmente por un integrante). **En ejecución: ninguno.**
- **Manejo de secretos y credenciales:** el proyecto no usa API keys. Si se usa la API de Kaggle para descargar el dataset, el archivo `kaggle.json` **nunca** se sube al repositorio y se agrega a `.gitignore`.
- **Licencias:** se debe citar el origen del dataset (Food.com / Kaggle) y del modelo (Ultralytics, licencia AGPL-3.0) en el `README.md`. El dataset crudo no se sube a GitHub.

## 7. Reglas para el uso de IA

1. Leer `CONSTITUTION.md` y `PROJECT_SPEC.md` antes de implementar.
2. Respetar las tecnologías y restricciones aprobadas.
3. No agregar funcionalidades por iniciativa propia.
4. Solicitar aclaraciones ante contradicciones o decisiones importantes sin resolver.
5. Trabajar en una tarea verificable a la vez.
6. Explicar los archivos creados o modificados.
7. No declarar pruebas exitosas sin evidencia de ejecución.
8. Informar riesgos, limitaciones y decisiones técnicas.
9. Explicar en lenguaje sencillo los conceptos de ML que use el código (por ejemplo, qué es la similitud coseno o la confianza de una detección), porque el equipo debe poder explicar el funcionamiento del sistema.
10. No inventar datos nutricionales ni recetas. Todo dato mostrado debe provenir del dataset.

## 8. Control de versiones

- **Repositorio:** GitHub, repositorio `FoodCheck`. Se crea y se sube cuando el desarrollo esté listo. Mientras tanto, se recomienda usar Git **local** desde el inicio (`git init`) para no perder cambios.
- **Ramas:** `main` contiene la versión estable. Si se trabaja en paralelo, se usan ramas `feature/<descripcion-corta>` (por ejemplo, `feature/detector`).
- **Commits:** formato *Conventional Commits* con descripción en español. Por ejemplo: `feat: agrega detector de ingredientes`, `fix: corrige validación de imagen`, `docs: actualiza README`, `test: agrega pruebas del recomendador`.
- **Archivos excluidos (`.gitignore`):** `venv/`, `__pycache__/`, `data/raw/`, `models/*.pt`, `kaggle.json`, `.env`.
- **Revisiones:** Juan Esteban Serna Grajales aprueba la integración a `main`. Los cambios a esta constitución requieren el acuerdo de los tres integrantes.

## 9. Gestión de cambios

1. Registrar la modificación propuesta.
2. Justificarla.
3. Evaluar su impacto en especificación, plan y pruebas.
4. Obtener aprobación.
5. Actualizar los archivos afectados.

| Fecha | Regla modificada | Justificación | Aprobó |
|---|---|---|---|
| 2026-12-09 | Versión inicial | Creación de la constitución | Juan Esteban Serna Grajales |
| 2026-12-09 | §2: el modelo pasa de `yolov8s-worldv2` a `yolov8l-worldv2` (versión 1.1) | En las fotos de prueba reconoce 20 de 29 ingredientes frente a 9 del pequeño, y sigue muy por debajo del límite de 15 s | Los tres integrantes |

## 10. Checklist de aprobación

- [x] Tecnologías definidas.
- [x] Principios y convenciones documentados.
- [x] Restricciones explícitas.
- [x] Seguridad y privacidad consideradas.
- [x] Reglas para la IA aprobadas.
- [x] Constitución revisada por el equipo.

**Estado final:** Aprobada

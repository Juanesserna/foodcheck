# TASKS.md — FoodCheck

> **Etapa SDD:** 5. Tareas  
> **Propósito:** dividir la implementación en tareas pequeñas, ordenadas y verificables.

| Campo | Valor |
|---|---|
| Proyecto | FoodCheck |
| Versión | 1.0 |
| Responsable | Juan Esteban Serna Grajales (líder) · Andrés Esteban Mesa · David Muñoz García |
| Fecha | 2026-12-09 |
| Estado | Aprobado para ejecución |

## Cómo usar este documento

1. Las tareas se ejecutan **en orden**, **una a la vez**. Una tarea empieza solo cuando las tareas de las que depende están terminadas.
2. Una tarea está **terminada** cuando su *Resultado esperado* se puede comprobar con evidencia: salida de consola, `pytest`, una captura o un archivo generado. Sin evidencia, la tarea no se marca.
3. Al terminar cada tarea: se marca `[x]`, se anota la evidencia y se hace **un commit** con el formato de la constitución. Por ejemplo, `feat: T-11 normalización de ingredientes`.
4. Las tareas marcadas con **(manual)** requieren una acción manual del equipo, como descargar el dataset, tomar fotos o publicar en GitHub.
5. Si una tarea revela una contradicción con la especificación (por ejemplo, el formato del dataset), se detiene y se aplica la gestión de cambios de la constitución (sección 9).

**Documentos de referencia:** `CONSTITUTION.md` v1.0 · `PROJECT_SPEC.md` v1.0 · `PLAN.md` v1.0.

---

## Fase 1 — Preparación

### T-01 — Crear la estructura del proyecto

- [x] **Objetivo:** crear las carpetas y los archivos vacíos definidos en `PLAN.md` §5.
- **Evidencia:** listado de la carpeta con todos los directorios y archivos de `PLAN.md` §5, y `.gitignore` con las 6 exclusiones. Se agregó `.gitkeep` en las carpetas vacías para que Git las conserve.
- **Resultado esperado:**
  - Existen `foodcheck/` (con `__init__.py`), `scripts/`, `data/raw/`, `data/processed/`, `models/`, `samples/`, `docs/evidencias/`, `tests/` y `.streamlit/`.
  - Existe un `.gitignore` que excluye `venv/`, `__pycache__/`, `data/raw/`, `models/*.pt`, `kaggle.json` y `.env`.
- **Requisito relacionado:** RNF-04 · CONSTITUTION §4, §8.
- **Depende de:** —

### T-02 — Inicializar Git local

- [x] **Objetivo:** tener control de versiones desde el inicio.
- **Evidencia:** commit inicial `docs: documentos SDD iniciales`; `git status` limpio, sin archivos de `data/raw/`.
- **Resultado esperado:**
  - `git status` funciona en la carpeta.
  - Existe un primer commit `docs: documentos SDD iniciales` con los 4 `.md` y la estructura.
  - `git status` no muestra archivos de `data/raw/` ni `models/`.
- **Requisito relacionado:** CONSTITUTION §8.
- **Depende de:** T-01

### T-03 — Crear el entorno virtual e instalar dependencias

- [x] **Objetivo:** instalar las librerías aprobadas y confirmar que funcionan en Python 3.14.
- **Evidencia (Python 3.14.8):** los imports se ejecutan sin errores y `pip check` responde "No broken requirements found". Versiones: torch 2.15.0+cpu, ultralytics 8.4.231, streamlit 1.68.0, pandas 3.1.2, numpy 2.5.5, scikit-learn 1.10.0, pillow 13.0.0, pytest 9.2.0. No fue necesario usar 3.12.
- **Resultado esperado:**
  - Existe `venv/`.
  - `python -c "import torch, ultralytics, streamlit, pandas, sklearn, PIL, pytest"` se ejecuta sin errores.
  - **Si falla en 3.14:** se recrea el entorno con Python 3.12 y se registra la decisión en `PLAN.md` §16.
- **Requisito relacionado:** RNF-05 · PLAN §3 · Riesgo "torch/ultralytics en 3.14".
- **Depende de:** T-01

### T-04 — Fijar versiones en `requirements.txt`

- [x] **Objetivo:** que cualquier integrante pueda reproducir el entorno.
- **Evidencia:** `pip install -r requirements.txt` en un entorno limpio termina sin errores; `pip check` correcto y los imports funcionan.
- **Resultado esperado:**
  - `requirements.txt` lista las dependencias directas con versión fija.
  - Instalar con `pip install -r requirements.txt` en un entorno limpio no da errores.
- **Requisito relacionado:** RNF-04 · CONSTITUTION §2.
- **Depende de:** T-03

### T-05 — Configuración general (`config.py`, parte 1)

- [x] **Objetivo:** centralizar rutas, límites, umbrales y perfiles.
- **Evidencia:** `from foodcheck import config` funciona; `config.PROFILES` tiene los 6 nombres.
- **Resultado esperado:** `foodcheck/config.py` define:
  - Rutas al CSV procesado y al modelo.
  - `MAX_IMAGE_MB = 10` y `ALLOWED_EXTENSIONS`.
  - `DEFAULT_TOP_N = 5`, `MIN_TOP_N = 1` y `MAX_TOP_N = 10`.
  - `MAX_MISSING = 2`.
  - `CONFIDENCE_THRESHOLD = 0.15`.
  - `LABEL_THRESHOLD = 0.7`.
  - Pesos `0.7 / 0.3`.
  - Filtros del dataset (2–12 ingredientes, 1–180 min, 1–3000 kcal).
  - `PROFILES` con los 6 nombres.
- **Comprobación:** `python -c "from foodcheck import config"` funciona.
- **Requisito relacionado:** RNF-04 · RN-04, RN-05, RN-07, RN-08.
- **Depende de:** T-01

### T-06 — Vocabulario y listas de ingredientes (`config.py`, parte 2)

- [x] **Objetivo:** definir los ingredientes que el sistema reconoce.
- **Evidencia:** `len(VOCABULARY) == 71` con 71 traducciones distintas; los 11 `MEAT_INGREDIENTS` están en `VOCABULARY`; `PANTRY` tiene 19 términos.
- **Resultado esperado:** `config.py` define:
  - `VOCABULARY`: 71 entradas inglés → español, según el Anexo A de la especificación.
  - `PANTRY`: la despensa básica.
  - `MEAT_INGREDIENTS`: carnes y pescados.
- **Comprobación:** `len(VOCABULARY) == 71`, no hay traducciones repetidas y todo `MEAT_INGREDIENTS` está dentro de `VOCABULARY`.
- **Requisito relacionado:** RN-02, RN-03 · PROJECT_SPEC Anexo A.
- **Depende de:** T-05

### T-07 (manual) — Descargar el dataset de Food.com

- [x] **Objetivo:** tener el dataset crudo en el equipo.
- **Evidencia:** existe `data/raw/RAW_recipes.csv` (294 520 189 bytes) y `git check-ignore` confirma que Git lo ignora.
- **Resultado esperado:** existe `data/raw/RAW_recipes.csv`, descargado de Kaggle ("Food.com Recipes and User Interactions"), y Git lo ignora.
- **Requisito relacionado:** RF-10.
- **Depende de:** T-01

### T-08 — Inspeccionar el formato real del dataset

- [x] **Objetivo:** confirmar las columnas y el formato de `nutrition` antes de programar la limpieza.
- **Evidencia:** `docs/evidencias/T-08_inspeccion_dataset.md`. 231 637 filas; `nutrition` tiene 7 valores (kcal y % del valor diario), como se suponía.
- **Resultado esperado:** `docs/evidencias/T-08_inspeccion_dataset.md` contiene:
  - El número de filas.
  - Los nombres de las columnas.
  - 3 ejemplos de `ingredients` y de `nutrition`.
  - La confirmación (o corrección) de las unidades de los nutrientes: kcal y % del valor diario.
- **Si algo difiere de lo supuesto:** se actualiza `PROJECT_SPEC.md` (§11 y RN-06) y se registra en su historial de cambios.
- **Requisito relacionado:** RF-10 · PROJECT_SPEC §21.8.
- **Depende de:** T-03, T-07

### T-09 — Preparar el modelo YOLO-World (`scripts/prepare_model.py`)

- [x] **Objetivo:** generar un modelo que ya conoce los 71 ingredientes y no necesita internet.
- **Evidencia:** `python scripts/prepare_model.py` creó `models/foodcheck_world.pt` (≈ 90 MB, repetido con `yolov8l-worldv2`). Con la red bloqueada, sus 71 clases son idénticas al vocabulario y una predicción de prueba funciona sin cargar CLIP.
- **Nota para T-29:** al importarse, `ultralytics` intenta comprobar si hay conexión (`one.one.one.one`, `dns.google`). El detector debe definir `YOLO_OFFLINE=True` antes de importarlo (RNF-02).
- **Resultado esperado:**
  - Ejecutar `python scripts/prepare_model.py` crea `models/foodcheck_world.pt`.
  - Al cargar ese archivo **sin internet**, sus clases son exactamente las 71 del vocabulario.
- **Requisito relacionado:** RF-03 · RNF-02 · PLAN §6 Módulo 7.
- **Depende de:** T-03, T-06

---

## Fase 2 — Núcleo funcional

### Bloque A · Ingredientes

### T-10 — Traducción de ingredientes (`ingredients.py`)

- [x] **Objetivo:** convertir nombres canónicos entre inglés y español.
- **Evidencia:** `to_spanish("egg")` y `to_english("huevo")` correctos; ida y vuelta en los 71; un nombre desconocido lanza `ValueError` con mensaje en español.
- **Resultado esperado:**
  - `to_spanish("egg") == "huevo"` y `to_english("huevo") == "egg"`.
  - Un nombre desconocido produce un error claro.
- **Requisito relacionado:** RF-04, RF-09.
- **Depende de:** T-06

### T-11 — Normalización de ingredientes (`ingredients.py` + `SYNONYMS`)

- [x] **Objetivo:** convertir textos libres de Food.com a un término del vocabulario, a `PANTRY` o a `None`.
- **Evidencia:** los 6 ejemplos dan el resultado esperado. Se revisó sobre los textos reales del dataset y se agregó `EXCLUDED_TERMS` para los falsos positivos (`PLAN.md` §16). Estimado preliminar: más de 18 000 recetas pasarían los filtros de RN-04.
- **Resultado esperado:**
  - `config.py` define `SYNONYMS` (plurales y variantes frecuentes).
  - `normalize_ingredient` aplica las reglas de la frase más larga a la más corta (PLAN §6 Módulo 3). Por ejemplo:
    - `"eggs"` → `egg`
    - `"ground beef"` → `ground beef`
    - `"bell pepper"` → `bell pepper`
    - `"black pepper"` → `PANTRY`
    - `"garlic powder"` → `PANTRY`
    - `"saffron"` → `None`
- **Requisito relacionado:** RN-02, RN-03.
- **Depende de:** T-06

### T-12 — Pruebas de ingredientes (`tests/test_ingredients.py`)

- [x] **Objetivo:** comprobar la traducción y la normalización.
- **Evidencia:** `pytest tests/test_ingredients.py` → 28 passed. Se agregó `pytest.ini` para que las pruebas encuentren el paquete `foodcheck`.
- **Resultado esperado:** `pytest tests/test_ingredients.py` pasa con al menos 10 casos, incluidos todos los ejemplos de T-10 y T-11.
- **Requisito relacionado:** RN-02, RN-03 · PLAN §11.
- **Depende de:** T-10, T-11

### Bloque B · Dataset y perfiles

### T-13 — Carga y parseo del dataset (`build_dataset.py`, parte 1)

- [x] **Objetivo:** leer el CSV crudo y convertir sus columnas a tipos utilizables.
- **Evidencia:** el script lee 231 637 filas; `ingredients`, `steps` y `tags` quedan como listas y `nutrition` como 7 columnas numéricas sin nulos. Un CSV sin las columnas esperadas se rechaza con un mensaje que las nombra.
- **Resultado esperado:**
  - El script valida que existan las columnas esperadas. Si falta alguna, se detiene con un mensaje claro.
  - Convierte `ingredients`, `steps` y `tags` en listas.
  - Separa `nutrition` en 7 columnas numéricas.
  - Imprime cuántas filas se leyeron.
- **Requisito relacionado:** RF-10.
- **Depende de:** T-08

### T-14 — Normalización y filtros (`build_dataset.py`, parte 2)

- [x] **Objetivo:** dejar solo las recetas que usan el vocabulario y cumplen RN-04.
- **Evidencia:** con el dataset real quedan 17 889 recetas (11 614 vegetarianas); descartes por motivo más conservadas suman 231 637. Todas cumplen los filtros de RN-04. La revisión destapó carnes ocultas por la normalización (p. ej. `tuna in olive oil` → despensa), ya corregidas con pruebas.
- **Resultado esperado:**
  - Cada receta tiene su lista de ingredientes canónicos, sin la despensa.
  - Se descartan las recetas con algún ingrediente desconocido o que no cumplen los filtros de RN-04 (2–12 ingredientes, 1–180 min, 1–3000 kcal, datos completos y sin nombres duplicados).
  - Se calcula `is_vegetarian`.
  - Se cuentan los descartes por motivo.
- **Requisito relacionado:** RF-10 · RN-03, RN-04.
- **Depende de:** T-11, T-13

### T-15 — Puntajes de perfil (`profiles.py`, parte 1)

- [x] **Objetivo:** calcular los puntajes de cada perfil con percentiles.
- **Evidencia:** con 4 recetas de ejemplo, las 4 columnas `score_*` dan los valores calculados a mano según RN-06 y quedan entre 0 y 1.
- **Resultado esperado:** una función agrega al DataFrame las columnas `score_healthy`, `score_high_protein`, `score_low_calorie` y `score_indulgent`. Cada puntaje está entre 0 y 1 y sigue las fórmulas de RN-06.
- **Requisito relacionado:** RN-05, RN-06.
- **Depende de:** T-05

### T-16 — Etiquetas de "tipo de perfil" (`profiles.py`, parte 2)

- [x] **Objetivo:** asignar a cada receta las etiquetas que se muestran en la tarjeta.
- **Evidencia:** etiquetas por puntaje ≥ 0.7, "Vegetariano" y "Balanceado" por defecto, verificadas con datos de ejemplo. `get_profile_score` devuelve `None` en Balanceado y Vegetariano, que no tienen puntaje propio.
- **Resultado esperado:**
  - Cada receta recibe una etiqueta por cada puntaje ≥ 0.7.
  - Recibe "Vegetariano" si `is_vegetarian` es verdadero.
  - Si no recibe ninguna, queda como "Balanceado".
  - Existe `get_profile_score(df, profile)`.
- **Requisito relacionado:** RF-09 · RN-06.
- **Depende de:** T-15

### T-17 — Pruebas de perfiles (`tests/test_profiles.py`)

- [x] **Objetivo:** comprobar los puntajes y las etiquetas.
- **Evidencia:** `pytest tests/test_profiles.py` → 7 passed, incluidos CP-15, receta con pollo no vegetariana y receta sin puntajes altos como "Balanceado".
- **Resultado esperado:** `pytest tests/test_profiles.py` pasa. Incluye estos casos:
  - La receta con más proteína tiene la etiqueta "Alto en proteína" (CP-15).
  - Una receta con pollo no es vegetariana.
  - Una receta sin puntajes altos queda como "Balanceado".
- **Requisito relacionado:** RN-06 · CP-15.
- **Depende de:** T-16

### T-18 — Generar el dataset procesado (`build_dataset.py`, parte 3)

- [x] **Objetivo:** integrar los perfiles, guardar el CSV limpio y mostrar el resumen.
- **Evidencia:** `python scripts/build_dataset.py` crea `data/processed/recipes_clean.csv` (≈ 12 MB, sin nulos) en unos 35 s. Resumen en `docs/evidencias/T-18_resumen_dataset.txt`.
- **Resultado esperado:**
  - Ejecutar `python scripts/build_dataset.py` crea `data/processed/recipes_clean.csv`, con las listas guardadas como texto separado por `|`.
  - La consola muestra cuántas recetas se leyeron, cuántas se descartaron por cada motivo y cuántas se conservaron.
  - El resumen se guarda en `docs/evidencias/T-18_resumen_dataset.txt`.
- **Requisito relacionado:** RF-10 · CP-16.
- **Depende de:** T-14, T-16

### T-19 — Revisar el tamaño del catálogo

- [x] **Objetivo:** asegurar que haya suficientes recetas para recomendar.
- **Evidencia:** el CSV tiene **17 889 recetas** (mínimo: 1 000). No hizo falta ampliar `SYNONYMS` ni la despensa.
- **Resultado esperado:**
  - El CSV tiene **al menos 1 000 recetas**.
  - Si tiene menos, se amplía `SYNONYMS` (y se repiten T-12 y T-18) y el cambio se registra en `PLAN.md` §16.
  - Se anota el número final en la evidencia.
- **Requisito relacionado:** RN-04 · PLAN §13 (riesgo de pocas recetas).
- **Depende de:** T-18

### Bloque C · Recomendación

### T-20 — Mini-dataset de prueba (`tests/conftest.py`)

- [x] **Objetivo:** tener datos pequeños y controlados para las pruebas del recomendador.
- **Evidencia:** el fixture `recipes` de `tests/conftest.py` devuelve 7 recetas ficticias con las mismas columnas que `recipes_clean.csv` y cubre los 6 casos.
- **Resultado esperado:**
  - Un *fixture* de pytest devuelve un DataFrame de 6 a 8 recetas ficticias con el mismo formato que `recipes_clean.csv`.
  - Esas recetas cubren estos casos: preparable ya, 1 faltante, 2 faltantes, 3 faltantes, con carne y con despensa.
- **Requisito relacionado:** PLAN §11, §16.
- **Depende de:** T-16

### T-21 — Carga del CSV procesado (`recommender.py`, `load_recipes`)

- [x] **Objetivo:** leer `recipes_clean.csv` y dejar las columnas en sus tipos correctos.
- **Evidencia:** `load_recipes()` carga 17 889 recetas con `ingredients`, `steps` y `profile_labels` como listas; con un archivo inexistente lanza el mensaje de §18.
- **Resultado esperado:**
  - `load_recipes()` devuelve un DataFrame cuyas columnas `ingredients`, `steps` y `profile_labels` son listas.
  - Si el archivo no existe, lanza un error con el mensaje "Falta el dataset procesado. Ejecuta `python scripts/build_dataset.py`."
- **Requisito relacionado:** RF-07 · PROJECT_SPEC §18 · CP-19.
- **Depende de:** T-18

### T-22 — Vectorización de recetas (`RecipeRecommender.fit`)

- [x] **Objetivo:** convertir cada receta en un vector de 0 y 1.
- **Evidencia:** con el dataset real, R tiene forma (17889 × 71) y cada fila suma el número de ingredientes de su receta.
- **Resultado esperado:** después de `fit(df)`, la matriz R tiene forma (número de recetas × 71) y cada fila suma el número de ingredientes de su receta.
- **Requisito relacionado:** RF-07, RF-08 · PLAN §6 Módulo 6.
- **Depende de:** T-20

### T-23 — Faltantes y grupos (`recommend`, parte 1)

- [x] **Objetivo:** separar las recetas en `ready` (0 faltantes) y `almost` (1–2 faltantes), y excluir las que tienen 3 o más.
- **Evidencia:** con el mini-dataset y {egg, tomato, onion}: 3 recetas en `ready` (incluida la que usa sal y aceite), 3 en `almost` con sus faltantes, y la de 3 faltantes excluida.
- **Resultado esperado:**
  - `recommend()` devuelve un `RecommendationResult`.
  - Cada `Recommendation` trae la lista de ingredientes faltantes.
  - Los ingredientes de la despensa nunca cuentan como faltantes.
- **Requisito relacionado:** RF-07, RF-08 · RN-01, RN-02.
- **Depende de:** T-22

### T-24 — Orden por similitud y perfil (`recommend`, parte 2)

- [x] **Objetivo:** ordenar cada grupo y limitarlo a N platos.
- **Evidencia:** con el mini-dataset en los 6 perfiles, `ready` sale ordenado por puntaje y `almost` primero por faltantes; Vegetariano excluye jamón y pollo; con N = 1 sale 1 plato por grupo. Se agregó `rank_score` a `Recommendation`.
- **Resultado esperado:**
  - `rank_score = 0.7 × similitud coseno + 0.3 × puntaje del perfil`. En Balanceado se usa solo la similitud.
  - El perfil Vegetariano excluye las recetas con carne.
  - El grupo `almost` se ordena primero por número de faltantes.
  - Cada grupo tiene como máximo N platos.
- **Requisito relacionado:** RF-05, RF-06 · RN-05, RN-09.
- **Depende de:** T-23, T-16

### T-25 — Pruebas del recomendador (`tests/test_recommender.py`)

- [x] **Objetivo:** comprobar la lógica de recomendación con el mini-dataset.
- **Evidencia:** `pytest tests/test_recommender.py` → 20 passed, con CP-09 a CP-14.
- **Resultado esperado:** `pytest tests/test_recommender.py` pasa con los casos CP-09 a CP-14:
  - El grupo `ready` es correcto.
  - Los faltantes son correctos.
  - Las recetas con 3 faltantes quedan excluidas.
  - La despensa no cuenta como faltante.
  - Se respeta N.
  - El perfil Vegetariano filtra.
- **Requisito relacionado:** RF-05 a RF-08 · CA-04 a CA-08.
- **Depende de:** T-24

### T-26 — Prueba de integración con el dataset real

- [x] **Objetivo:** confirmar que el recomendador funciona con el CSV real.
- **Evidencia:** `docs/evidencias/T-26_integracion_recomendador.txt`. Los 6 perfiles devuelven 5 + 5 platos; la búsqueda más lenta tardó 0.067 s. CA-08 se cumple en 991 comparaciones.
- **Resultado esperado:**
  - Una búsqueda con `{egg, tomato, onion, cheese}` en cada uno de los 6 perfiles devuelve resultados sin errores.
  - Cada búsqueda tarda 2 s o menos.
  - La salida se guarda en `docs/evidencias/T-26_integracion_recomendador.txt`.
- **Requisito relacionado:** RF-07, RF-08 · RNF-01.
- **Depende de:** T-21, T-25

### Bloque D · Validación

### T-27 — Validación de entradas (`validation.py`)

- [x] **Objetivo:** rechazar entradas inválidas con mensajes en español.
- **Evidencia:** `validate_image` devuelve en RGB las 8 fotos de `samples/`; los rechazos y mensajes de §18 se prueban en T-28.
- **Resultado esperado:**
  - Existe `ValidationError`.
  - `validate_image` acepta JPG y PNG válidos de 10 MB o menos, los devuelve como `PIL.Image` en RGB y rechaza otro formato, más de 10 MB o archivos dañados, con los mensajes de §18.
  - `validate_top_n`, `validate_profile` y `validate_ingredients` cumplen RN-07.
- **Requisito relacionado:** RF-02 · RN-07 · PROJECT_SPEC §18.
- **Depende de:** T-05

### T-28 — Pruebas de validación (`tests/test_validation.py`)

- [x] **Objetivo:** comprobar todas las validaciones.
- **Evidencia:** `pytest tests/test_validation.py` → 19 passed, con CP-01 a CP-04 y CP-08.
- **Resultado esperado:** `pytest tests/test_validation.py` pasa. Incluye estos casos:
  - JPG válido, PNG válido, `.gif`, más de 10 MB y bytes corruptos (CP-01 a CP-04).
  - N = 0, N = 11, perfil inexistente y lista vacía.
- **Requisito relacionado:** RF-02 · RN-07 · CP-02 a CP-04, CP-08.
- **Depende de:** T-27

### Bloque E · Visión

### T-29 — Detección de ingredientes (`detector.py`)

- [x] **Objetivo:** detectar ingredientes en una imagen con el modelo preparado.
- **Evidencia:** sobre las 8 fotos de `samples/` con la red bloqueada: devuelve `Detection` con confianza ≥ el umbral, `unique_ingredients` no repite, la foto sin alimentos da lista vacía y hubo 0 intentos de conexión. La calidad de la detección se evalúa en T-32.
- **Resultado esperado:**
  - Existe la dataclass `Detection`.
  - `IngredientDetector` carga `foodcheck_world.pt` en CPU.
  - `detect(image)` devuelve una lista de `Detection` con confianza ≥ 0.15.
  - `unique_ingredients()` elimina los repetidos.
- **Requisito relacionado:** RF-03 · RN-08 · CA-02.
- **Depende de:** T-09

### T-30 — Dibujo de recuadros (`draw_boxes`)

- [x] **Objetivo:** mostrar dónde está cada ingrediente detectado.
- **Evidencia:** `draw_boxes` devuelve una imagen nueva (la original no cambia) con un recuadro y nombre en español por detección; con 4 detecciones dibuja 4, y las tildes y la ñ se ven bien.
- **Resultado esperado:** `draw_boxes(image, detections)` devuelve una imagen nueva con un rectángulo y el nombre **en español** por cada detección. Si hay 4 detecciones, se dibujan 4 recuadros.
- **Requisito relacionado:** RF-03 · CA-02.
- **Depende de:** T-29

### T-31 (manual) — Fotos de prueba

- [x] **Objetivo:** tener imágenes reales para ajustar y demostrar el detector.
- **Evidencia:** `samples/` tiene 8 fotos: 7 con alimentos separados y 1 sin alimentos (`08_sin_alimentos.jpeg`).
- **Resultado esperado:** `samples/` contiene entre 5 y 10 fotos propias (JPG o PNG) con buena luz y entre 3 y 6 alimentos enteros y separados. Incluye una foto sin alimentos para CP-06.
- **Requisito relacionado:** RN-08 · CP-05, CP-06, CP-18.
- **Depende de:** —

### T-32 — Ajuste del umbral y medición de tiempos

- [x] **Objetivo:** elegir el umbral de confianza y comprobar el rendimiento.
- **Evidencia:** `docs/evidencias/T-32_umbral_y_tiempos.md` (repetida con `yolov8l-worldv2`). Umbral elegido: **0.30**; 20 de 29 ingredientes detectados; la detección más lenta tardó 1.29 s.
- **Resultado esperado:**
  - `docs/evidencias/T-32_umbral_y_tiempos.md` registra, por cada foto, los ingredientes reales, los detectados y el tiempo de detección.
  - Se elige un umbral (inicial 0.15) y queda actualizado en `config.py`.
  - Todas las detecciones tardan 15 s o menos (CP-18). Si alguna tarda más, se aplica la mitigación de `PLAN.md` §13 (`imgsz` 480).
- **Requisito relacionado:** RN-08 · RNF-01 · CP-05, CP-18.
- **Depende de:** T-30, T-31

### T-33 — Prueba de integración del detector (`tests/test_detector.py`)

- [x] **Objetivo:** comprobar automáticamente que el detector funciona con el modelo real.
- **Evidencia:** `pytest -m slow tests/test_detector.py` → 4 passed. `pytest` (sin las lentas) → 83 passed.
- **Resultado esperado:** `pytest -m slow tests/test_detector.py` pasa: con una foto de `samples/`, la detección devuelve `Detection` con tipos válidos y confianza ≥ umbral.
- **Requisito relacionado:** RF-03.
- **Depende de:** T-32

---

## Fase 3 — Interfaz e integración

### T-34 — Tema visual (`.streamlit/config.toml`)

- [x] **Objetivo:** aplicar la paleta y el límite de subida.
- **Evidencia:** en el navegador, fondo `rgb(255,251,242)` y texto `rgb(31,42,31)`; `maxUploadSize` configurado. Se desactivó `gatherUsageStats` (RNF-02) y la app solo escucha en `localhost`.
- **Resultado esperado:**
  - Con `streamlit run app.py` (con un `app.py` mínimo), la app se ve con verde `#2E7D32`, fondo crema `#FFFBF2`, fondo secundario `#EAF4E4` y texto `#1F2A1F`.
  - `server.maxUploadSize = 20` (cambio registrado en `PLAN.md` §16).
- **Requisito relacionado:** PROJECT_SPEC §13.
- **Depende de:** T-03

### T-35 — Barra lateral (`render_sidebar`)

- [x] **Objetivo:** mostrar los controles y avisos de la barra lateral.
- **Evidencia:** verificado con `AppTest` y en el navegador: título, 6 perfiles (Balanceado por defecto), deslizador 1–10 (5 por defecto), aviso de despensa y aviso nutricional. `render_sidebar` devuelve perfil y N.
- **Resultado esperado:**
  - La barra lateral muestra el título "FoodCheck".
  - Tiene un selector con los 6 perfiles (Balanceado por defecto) y un deslizador de 1 a 10 (5 por defecto).
  - Muestra el aviso de la despensa básica y el aviso nutricional.
  - La función devuelve el perfil y N elegidos.
- **Requisito relacionado:** RF-05, RF-06, RF-11 · CA-11.
- **Depende de:** T-34

### T-36 — Carga de recursos y errores de arranque (`app.py`)

- [x] **Objetivo:** cargar el modelo y las recetas una sola vez y manejar los archivos faltantes.
- **Evidencia:** recursos con `st.cache_resource` y `st.cache_data`. Quitando temporalmente el CSV o el modelo, la app muestra el mensaje en español sin excepciones (CP-19). El ingreso manual se verifica en T-38.
- **Resultado esperado:**
  - `IngredientDetector` y `RecipeRecommender` se cargan con caché.
  - Si falta el CSV, la app muestra la instrucción de §18 sin *traceback* (CP-19).
  - Si falta el modelo, muestra el mensaje y permite el ingreso manual de ingredientes.
- **Requisito relacionado:** RNF-01 · PROJECT_SPEC §18 · CP-19.
- **Depende de:** T-21, T-29, T-35

### T-37 — Subir foto, validar y detectar (`app.py`)

- [x] **Objetivo:** implementar los pasos 1 a 3 del flujo.
- **Evidencia:** en un navegador real: foto válida muestra original y recuadros; GIF y archivo dañado muestran su mensaje sin detección; la foto sin alimentos muestra "No reconocimos ingredientes…". La detección se guarda en `session_state` por archivo.
- **CP-03:** un archivo de 12 MB muestra "La imagen supera los 10 MB. Usa una imagen más liviana." (con más de 20 MB el aviso es el de Streamlit, en inglés).
- **Resultado esperado:**
  - Al subir una imagen válida, se ven la foto original y la foto con recuadros.
  - La detección se ejecuta **solo una vez por archivo**, porque se guarda en `session_state`.
  - Una imagen inválida muestra su mensaje de error.
  - Si no se detecta nada, aparece el mensaje "No reconocimos ingredientes…".
- **Requisito relacionado:** RF-01, RF-02, RF-03 · CA-01, CA-02 · CP-01 a CP-06.
- **Depende de:** T-27, T-30, T-36

### T-38 — Editor de ingredientes y botón de búsqueda (`app.py`)

- [x] **Objetivo:** permitir confirmar y corregir los ingredientes.
- **Evidencia:** con `AppTest`: 71 opciones con los detectados preseleccionados; quitando "cebolla" y agregando "arroz" se envía {egg, tomato, rice} (CP-07); con la lista vacía sale el mensaje de RN-07 (CP-08). Sin modelo, el selector se muestra sin necesidad de foto.
- **Resultado esperado:**
  - Un selector múltiple muestra los 71 ingredientes en español, con los detectados preseleccionados.
  - El botón "Buscar platos" envía la lista final, convertida a inglés, al recomendador.
  - Con la lista vacía aparece el mensaje de RN-07.
- **Requisito relacionado:** RF-04 · RN-07 · CA-03 · CP-07, CP-08.
- **Depende de:** T-37

### T-39 — Tarjeta de plato (`render_recipe_card`)

- [x] **Objetivo:** mostrar el detalle de cada plato.
- **Evidencia:** la tarjeta incluye nombre, etiquetas, ingredientes en español con "Falta: …", 7 nutrientes con unidades, "Tiempo: X min" y pasos numerados desplegables; no muestra puntaje. Los únicos porcentajes son los de valor diario de los nutrientes (`PLAN.md` §9).
- **Resultado esperado:** la tarjeta muestra:
  - Nombre.
  - Etiquetas de perfil.
  - Ingredientes en español; en el grupo `almost`, los faltantes aparecen resaltados con el texto "Falta: …".
  - Los 7 nutrientes con sus unidades.
  - Tiempo, con el formato "Tiempo: X min".
  - Pasos numerados dentro de un desplegable.
  - **Ningún porcentaje de coincidencia** (CA-09).
- **Requisito relacionado:** RF-09 · RN-09 · CA-05, CA-09.
- **Depende de:** T-24, T-35

### T-40 — Sección de resultados (`render_results`)

- [x] **Objetivo:** mostrar los dos grupos y los mensajes de grupo vacío.
- **Evidencia:** con `AppTest`: dos secciones con "Se encontraron X platos"; N = 3 limita cada grupo a 3; cambiar perfil o N recalcula sin nueva búsqueda ni detección; aparecen el mensaje de grupo vacío y el general cuando ambos lo están.
- **Resultado esperado:**
  - Aparecen las secciones "Puedes prepararlos ya" y "Te faltan 1 o 2 ingredientes".
  - Cada sección indica "Se encontraron X platos".
  - Cada sección tiene su mensaje cuando está vacía, y hay un mensaje general cuando ambas lo están (§18).
  - Cambiar el perfil o N recalcula los resultados sin volver a detectar.
- **Requisito relacionado:** RF-07, RF-08 · CA-06 · PROJECT_SPEC §14, §18.
- **Depende de:** T-38, T-39

### T-41 — Estilos de tarjetas (CSS)

- [x] **Objetivo:** darle identidad visual a las tarjetas.
- **Evidencia:** captura en navegador: tarjetas redondeadas con acento naranja, etiquetas en píldora, ingredientes en verde y faltantes en naranja `#F57C00` con el texto "Falta: …" (texto oscuro para mantener el contraste).
- **Resultado esperado:**
  - Las tarjetas tienen borde redondeado, etiquetas en forma de "píldora", ingredientes disponibles en verde y faltantes en naranja `#F57C00` (con texto, no solo color).
  - El texto se lee bien sobre el fondo crema.
- **Requisito relacionado:** PROJECT_SPEC §13 (tema y accesibilidad).
- **Depende de:** T-40

### T-42 — Flujo completo de punta a punta

- [x] **Objetivo:** verificar que todo funciona junto.
- **Evidencia:** en un navegador real, las fotos 01, 06 y 07 con los 6 perfiles (18 combinaciones) muestran resultados sin excepciones. El flujo requiere 2 acciones: subir la foto y buscar. Capturas en `docs/evidencias/T-42_*.png`.
- **Resultado esperado:**
  - Con 3 fotos de `samples/` y los 6 perfiles, el flujo subir → corregir → buscar funciona sin errores ni *tracebacks*.
  - No hay más de 3 acciones obligatorias (RNF-03).
  - Las capturas se guardan en `docs/evidencias/T-42_*.png`.
- **Requisito relacionado:** CA-01 a CA-11 · RNF-03.
- **Depende de:** T-41, T-32

---

## Fase 4 — Validación y entrega

### T-43 — Ejecutar toda la suite de pruebas

- [x] **Objetivo:** confirmar que todas las pruebas automáticas pasan.
- **Evidencia:** `docs/evidencias/T-43_pytest.txt`: 83 unitarias y 4 de integración pasan (87 de 87).
- **Resultado esperado:**
  - `pytest` (unitarias) y `pytest -m slow` (integración) pasan al 100 %.
  - La salida se guarda en `docs/evidencias/T-43_pytest.txt`.
- **Requisito relacionado:** RNF-04 · PLAN §11.
- **Depende de:** T-42

### T-44 — Casos de prueba manuales

- [x] **Objetivo:** ejecutar los casos manuales de la especificación.
- **Evidencia:** `docs/evidencias/T-44_casos_manuales.md`: CP-01 a CP-08 pasan, cada uno con su captura `CP-0X_*.png`.
- **Resultado esperado:**
  - CP-01 a CP-08 tienen captura en `docs/evidencias/`.
  - `docs/evidencias/T-44_casos_manuales.md` registra, por cada caso, el resultado (pasa / no pasa) y una observación.
- **Requisito relacionado:** PROJECT_SPEC §20 · CP-01 a CP-08.
- **Depende de:** T-42

### T-45 — Pruebas de privacidad, rendimiento y robustez

- [x] **Objetivo:** comprobar los requisitos no funcionales.
- **Avance:** `docs/evidencias/T-45_privacidad_rendimiento.md`: pasan CP-18, CP-19 y la prueba de que las fotos no se guardan; el flujo funciona con la red bloqueada por software.
- **CP-17:** pasa con el Wi-Fi apagado, según la prueba de Juan Esteban Serna Grajales (2026-12-09). Falta la captura.
- **Resultado esperado:**
  - **CP-17:** con el Wi-Fi apagado, el flujo completo funciona (captura).
  - **Fotos:** no se crean archivos nuevos en el proyecto después de usar la app.
  - **CP-18:** tabla de tiempos de detección de 15 s o menos.
  - **CP-19:** el mensaje por CSV faltante aparece sin *traceback*.
- **Requisito relacionado:** RNF-01, RNF-02 · CA-10 · CP-17 a CP-19.
- **Depende de:** T-42

### T-46 — README del proyecto

- [x] **Objetivo:** documentar cómo instalar, preparar y usar FoodCheck.
- **Evidencia:** `README.md` incluye descripción y pipeline, instalación, preparación, ejecución y pruebas, créditos (Food.com/Kaggle y Ultralytics AGPL-3.0), limitaciones e integrantes. No se probó la instalación en un computador limpio.
- **Resultado esperado:** `README.md` contiene:
  - Descripción y funcionamiento del pipeline.
  - Requisitos e instalación (`venv` + `requirements.txt`).
  - Pasos de preparación offline (dataset de Kaggle, `build_dataset.py`, `prepare_model.py`).
  - Ejecución (`streamlit run app.py`) y cómo correr las pruebas.
  - Créditos: dataset Food.com/Kaggle y Ultralytics YOLO-World (AGPL-3.0).
  - Limitaciones conocidas.
  - Integrantes.
- **Requisito relacionado:** CONSTITUTION §6 (licencias) · PROJECT_SPEC §24.
- **Depende de:** T-43

### T-47 — Registro de limitaciones y definición de terminado

- [x] **Objetivo:** cerrar la especificación con lo realmente logrado.
- **Avance:** en `PROJECT_SPEC.md` §24 quedan marcados los 6 puntos; las limitaciones están en el README y los cambios en `PLAN.md` §16 y `PROJECT_SPEC.md` §25.
- **CA-09:** el equipo aclaró su redacción (`PROJECT_SPEC.md` 1.3) y se marcaron los criterios de aceptación.
- **Resultado esperado:**
  - Se marcan las casillas de `PROJECT_SPEC.md` §24 que tienen evidencia.
  - Las limitaciones conocidas quedan en el README (por ejemplo, detección de granos y alimentos picados, o recetas en inglés).
  - Los cambios hechos durante la implementación quedan registrados en las tablas de cambios de los documentos.
- **Requisito relacionado:** PROJECT_SPEC §24, §25 · CONSTITUTION §9.
- **Depende de:** T-44, T-45, T-46

### T-48 (manual) — Publicar en GitHub

- [x] **Objetivo:** subir el proyecto terminado al repositorio del equipo.
- **Evidencia:** https://github.com/Juanesserna/foodcheck, fusionado en `main` con el PR #1. No contiene `data/raw/`, `models/*.pt`, `venv/` ni credenciales. La URL está en `PLAN.md` §14.
- **Resultado esperado:**
  - El repositorio `FoodCheck` en GitHub contiene el código, los documentos, las pruebas y las evidencias.
  - **No** contiene `data/raw/`, `models/*.pt`, `venv/` ni credenciales.
  - Se registra la URL en `PLAN.md` §14.
- **Requisito relacionado:** CONSTITUTION §8.
- **Depende de:** T-47

---

## Resumen y trazabilidad

| Fase | Tareas | Tiempo estimado |
|---|---|---|
| 1 — Preparación | T-01 a T-09 | ≈ 1.5 h |
| 2 — Núcleo funcional | T-10 a T-33 | ≈ 3 h |
| 3 — Interfaz e integración | T-34 a T-42 | ≈ 2 h |
| 4 — Validación y entrega | T-43 a T-48 | ≈ 1.5 h |

| Requisito | Tareas |
|---|---|
| RF-01 Cargar imagen | T-37 |
| RF-02 Validar imagen | T-27, T-28, T-37 |
| RF-03 Detectar ingredientes | T-09, T-29, T-30, T-32, T-33, T-37 |
| RF-04 Confirmar/corregir ingredientes | T-10, T-38 |
| RF-05 Seleccionar perfil | T-24, T-35 |
| RF-06 Seleccionar número de platos | T-24, T-35 |
| RF-07 Platos preparables ya | T-21 a T-26, T-40 |
| RF-08 Platos con 1–2 faltantes | T-22 a T-26, T-40 |
| RF-09 Detalle de plato | T-16, T-39 |
| RF-10 Construir dataset | T-07, T-08, T-13, T-14, T-18, T-19 |
| RF-11 Avisos informativos | T-35 |
| RNF-01 Rendimiento | T-09, T-26, T-32, T-36, T-45 |
| RNF-02 Privacidad / sin internet | T-09, T-45 |
| RNF-03 Usabilidad | T-42 |
| RNF-04 Mantenibilidad | T-01, T-04, T-05, T-43 |
| RNF-05 Compatibilidad | T-03 |
| RN-01 / RN-02 Grupos y despensa | T-06, T-11, T-23 |
| RN-03 / RN-04 Vocabulario y filtros | T-06, T-11, T-14, T-19 |
| RN-05 / RN-06 Perfiles | T-15, T-16, T-17, T-24 |
| RN-07 Entradas válidas | T-27, T-28, T-38 |
| RN-08 Umbral de detección | T-29, T-32 |
| RN-09 Sin porcentajes | T-24, T-39 |

**Tareas que requieren acción del equipo (manual):**
- T-07: descargar el dataset.
- T-31: tomar las fotos de prueba. Se puede hacer desde ya, en paralelo.
- T-48: publicar en GitHub.

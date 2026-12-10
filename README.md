# 🥗 FoodCheck

Aplicación web local que mira una foto de tus alimentos, reconoce los ingredientes y te recomienda recetas según el perfil nutricional que elijas. Todo ocurre en tu computador: no usa internet ni guarda tus fotos.

> Los valores nutricionales son aproximados, vienen del dataset de Food.com y **no constituyen consejo médico ni nutricional**.

## Cómo funciona

1. **Subes una foto** (JPG o PNG, máximo 10 MB).
2. **El modelo detecta los ingredientes.** Usamos YOLO-World, un detector de objetos al que se le puede decir con palabras qué buscar; le pedimos 71 alimentos. No entrenamos ningún modelo.
3. **Corriges la lista:** quitas lo que esté mal y agregas lo que falte.
4. **El recomendador compara** tus ingredientes con 17 889 recetas. Cada receta es una lista de 0 y 1 (qué ingredientes usa); así se cuenta cuántos te faltan y qué tan parecida es a lo que tienes (similitud coseno).
5. **Ves dos grupos:** platos que puedes preparar ya y platos a los que les faltan 1 o 2 ingredientes, ordenados según tu perfil: Balanceado, Saludable, Alto en proteína, Bajo en calorías, Vegetariano o Antojo/Indulgente.

Se da por hecho que tienes la despensa básica (sal, pimienta, agua, aceite, azúcar, vinagre y especias secas comunes).

## Requisitos

- Windows con Python 3.14 y Git.
- Internet solo durante la instalación y la preparación.

## Instalación

Desde la carpeta del proyecto:

```powershell
python -m venv venv
```

```powershell
venv\Scripts\activate
```

```powershell
pip install -r requirements.txt
```

## Preparación (una sola vez)

**1. Recetas.** El archivo `data/processed/recipes_clean.csv` ya viene en el repositorio. Solo si quieres regenerarlo, descarga `RAW_recipes.csv` del dataset [Food.com Recipes and User Interactions](https://www.kaggle.com/datasets/shuyangli94/food-com-recipes-and-user-interactions) de Kaggle, ponlo en `data/raw/` y ejecuta:

```powershell
python scripts/build_dataset.py
```

**2. Modelo.** Los pesos no están en el repositorio. Este comando los descarga y les graba el vocabulario de ingredientes (crea `models/foodcheck_world.pt`):

```powershell
python scripts/prepare_model.py
```

## Uso

```powershell
streamlit run app.py
```

La app se abre en `http://localhost:8501`. Para probarla hay fotos de ejemplo en `samples/`.

## Pruebas

Pruebas rápidas:

```powershell
pytest
```

Pruebas con el modelo real (necesitan haberlo preparado):

```powershell
pytest -m slow
```

La evidencia de las pruebas está en [`docs/evidencias/`](docs/evidencias/).

## Estructura

| Ruta | Contenido |
|---|---|
| `app.py` | Punto de entrada: conecta la interfaz con la lógica |
| `foodcheck/` | Detección, recomendación, perfiles, validación e interfaz |
| `scripts/` | Preparación del dataset y del modelo |
| `tests/` | Pruebas automáticas |
| `samples/` | Fotos de prueba |
| `CONSTITUTION.md`, `PROJECT_SPEC.md`, `PLAN.md`, `TASKS.md` | Documentos del proyecto |

## Limitaciones conocidas

- **La detección se equivoca.** En nuestras 8 fotos de prueba, con el umbral elegido, reconoció 20 de 29 ingredientes y marcó 16 que no estaban (por ejemplo, tomates como "manzana" o queso como "mantequilla"). Por eso la lista siempre se puede corregir.
- **Casi no reconoce** queso, leche, pollo, jamón ni pasta.
- **Granos, harinas y alimentos picados o empacados** casi nunca se detectan; hay que agregarlos a mano.
- **Funciona mejor** con buena luz y alimentos enteros y separados.
- **Solo reconoce 71 ingredientes** y solo recomienda recetas que se puedan expresar con ellos y la despensa básica.
- **Las recetas están en inglés** (nombre y pasos).
- **Los nutrientes** son por porción; salvo las calorías, vienen como porcentaje del valor diario (% VD).
- **Algunos textos del control de carga** (como "Upload" o "20MB per file") son de Streamlit y salen en inglés. El límite real es 10 MB; con archivos de más de 20 MB el mensaje de error también sale en inglés.

## Créditos y licencias

- **Recetas:** [Food.com Recipes and User Interactions](https://www.kaggle.com/datasets/shuyangli94/food-com-recipes-and-user-interactions) (Kaggle), con datos de Food.com.
- **Modelo:** YOLO-World (`yolov8l-worldv2`) de [Ultralytics](https://github.com/ultralytics/ultralytics), licencia **AGPL-3.0**.

## Integrantes

- Juan Esteban Serna Grajales (líder)
- Andrés Esteban Mesa
- David Muñoz García

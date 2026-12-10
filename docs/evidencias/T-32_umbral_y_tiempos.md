# T-32 — Umbral de confianza y tiempos de detección

Modelo `yolov8l-worldv2` con las 71 palabras del vocabulario, en CPU, imagen a 640 px.

## Elección del umbral

| Umbral | Aciertos (de 29) | Detecciones falsas |
|---|---|---|
| 0.15 | 20 | 18 |
| 0.20 | 20 | 18 |
| 0.25 | 20 | 17 |
| **0.30** | **20** | **16** |
| 0.35 | 20 | 16 |
| 0.40 | 20 | 14 |
| 0.45 | 17 | 13 |
| 0.50 | 16 | 12 |

Se elige **0.30**. 0.40 tiene menos falsos, pero está al borde de la caída de aciertos y se
ajustaría demasiado a estas pocas fotos. Para el usuario es más fácil quitar un ingrediente
de más que notar uno que falta.

## Resultado por foto (umbral 0.30)

| Foto | Ingredientes reales | Detectados bien | Detectados de más | Tiempo |
|---|---|---|---|---|
| `01_huevo_tomate_cebolla_queso` | cebolla, huevo, queso, tomate | cebolla, huevo, tomate | mantequilla, manzana | 0.87 s |
| `02_pollo_papa_zanahoria_cebolla` | cebolla, papa, pollo, zanahoria | cebolla, papa, zanahoria | ahuyama, batata | 0.97 s |
| `03_banano_fresa_manzana_leche` | banano, fresa, leche, manzana | banano, fresa, manzana | pimentón, tomate | 1.29 s |
| `04_pasta_tomate_ajo_queso` | ajo, pasta, queso, tomate | tomate | cebolla, mantequilla, manzana | 1.20 s |
| `05_pan_jamon_queso_lechuga_tomate` | jamón, lechuga, pan, queso, tomate | pan, tomate | batata, brócoli, mantequilla, manzana | 1.00 s |
| `06_brocoli_zanahoria_pimenton_champinon` | brócoli, champiñón, pimentón, zanahoria | brócoli, champiñón, pimentón, zanahoria | ajo, tomate | 0.80 s |
| `07_aguacate_tomate_cebolla_limon` | aguacate, cebolla, limón, tomate | aguacate, cebolla, limón, tomate | manzana | 1.11 s |
| `08_sin_alimentos` | — | — | — | 1.07 s |

**Total:** 20 de 29 ingredientes detectados y 16 detecciones falsas.
**Tiempos (CP-18):** la detección más lenta tardó 1.29 s (límite: 15 s). Cargar el
modelo y hacer la primera detección tomó 4.2 s (límite: 60 s).

## Comparación de modelos

| Modelo | Umbral | Aciertos (de 29) | Falsos | Tiempo por foto |
|---|---|---|---|---|
| `yolov8s-worldv2` (anterior) | 0.20 | 9 | 17 | ~0.2 s |
| `yolov8l-worldv2` (actual) | 0.30 | 20 | 16 | ~1 s |

## Limitaciones

- Casi no reconoce queso, leche, pollo, jamón ni pasta.
- Todavía agrega ingredientes que no están, sobre todo manzana y mantequilla.
- Son solo 7 fotos con alimentos: es una indicación, no una medida de precisión.

Por eso la corrección manual del usuario (RF-04) sigue siendo necesaria.

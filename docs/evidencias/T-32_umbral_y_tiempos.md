# T-32 — Umbral de confianza y tiempos de detección

Modelo `yolov8s-worldv2` con las 71 palabras del vocabulario, en CPU.

## Elección del umbral

| Umbral | Aciertos (de 29) | Detecciones falsas |
|---|---|---|
| 0.05 | 10 | 29 |
| 0.10 | 9 | 25 |
| 0.15 | 9 | 20 |
| **0.20** | **9** | **17** |
| 0.25 | 8 | 13 |

Se elige **0.20**: conserva los aciertos de 0.15 y elimina 3 falsos.

## Resultado por foto (umbral 0.2)

| Foto | Ingredientes reales | Detectados bien | Detectados de más | Tiempo |
|---|---|---|---|---|
| `01_huevo_tomate_cebolla_queso` | cebolla, huevo, queso, tomate | — | manzana, pera | 0.24 s |
| `02_pollo_papa_zanahoria_cebolla` | cebolla, papa, pollo, zanahoria | papa, zanahoria | batata, fresa, limón, manzana, pan | 0.22 s |
| `03_banano_fresa_manzana_leche` | banano, fresa, leche, manzana | banano, fresa, manzana | pimentón | 0.22 s |
| `04_pasta_tomate_ajo_queso` | ajo, pasta, queso, tomate | — | manzana, pan | 0.21 s |
| `05_pan_jamon_queso_lechuga_tomate` | jamón, lechuga, pan, queso, tomate | pan | banano, brócoli, manzana | 0.20 s |
| `06_brocoli_zanahoria_pimenton_champinon` | brócoli, champiñón, pimentón, zanahoria | brócoli, pimentón, zanahoria | ajo, arándanos, manzana | 0.22 s |
| `07_aguacate_tomate_cebolla_limon` | aguacate, cebolla, limón, tomate | — | manzana | 0.24 s |
| `08_sin_alimentos` | — | — | — | 0.21 s |

**Total:** 9 de 29 ingredientes detectados y 17 detecciones falsas.
**Tiempos (CP-18):** la detección más lenta tardó 0.24 s (límite: 15 s).

## Limitación principal

El modelo pequeño confunde muchos alimentos redondos con manzana (huevos, tomates, limones,
aguacates). Al quitar la palabra "apple", los tomates se reconocen bien, y el modelo guardado
da lo mismo que uno preparado en memoria: es una limitación del modelo, no de la preparación.
La corrección manual del usuario (RF-04) es indispensable.

## Experimentos (no aplicados)

| Configuración | Umbral | Aciertos (de 29) | Falsos |
|---|---|---|---|
| Actual | 0.15 | 9 | 20 |
| Palabras descriptivas ("red tomato", "garlic bulb"…) | 0.10 | 11 | 19 |
| Descriptivas + 960 px | 0.20 | 12 | 14 |
| Descriptivas + 960 px + sin recuadros duplicados, otra descripción de manzana | 0.20 | 11 | 10 |

Usar palabras distintas a las del vocabulario cambia las clases del modelo (criterio de T-09),
así que requiere aprobación (CONSTITUTION §9). Además se ajustaron con solo 7 fotos, por lo que
con fotos nuevas la mejora puede ser menor.

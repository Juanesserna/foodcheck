# T-45 — Privacidad, rendimiento y robustez

Fecha: 2026-12-09.

## CP-17 — Funcionamiento sin internet

**Prueba hecha (simulada):** la app se arrancó bloqueando desde Python toda conexión que no fuera al mismo computador. Se ejecutó el flujo completo (subir foto y buscar) con las fotos 01, 06 y 07:

- 10 tarjetas en cada foto y ninguna excepción.
- 0 intentos de conexión externa desde Python.
- 0 recursos externos pedidos por la página.

**Prueba real (pasa):** el 2026-12-09 Juan Esteban Serna Grajales ejecutó la app con el Wi-Fi apagado y confirmó que funcionó. No se guardó captura.

## Las fotos no se guardan

Se comparó la lista de archivos del proyecto antes y después de subir las 3 fotos (sin contar `venv/`, `.git/` ni cachés de Python): **ningún archivo nuevo**.

## CP-18 — Tiempos de detección (límite: 15 s)

| Foto | Tiempo | Recuadros |
|---|---|---|
| `01_huevo_tomate_cebolla_queso` (primera detección) | 2.42 s | 12 |
| `06_brocoli_zanahoria_pimenton_champinon` | 0.59 s | 15 |
| `07_aguacate_tomate_cebolla_limon` | 0.60 s | 12 |

**Pasa.** Las 8 fotos de `samples/` están medidas en `T-32_umbral_y_tiempos.md`.

## CP-19 — Falta el dataset procesado

Con `recipes_clean.csv` renombrado temporalmente, la app muestra "Falta el dataset procesado…" sin *traceback* ni excepciones. Captura: `CP-19_csv_faltante.png`. El archivo se restauró después.

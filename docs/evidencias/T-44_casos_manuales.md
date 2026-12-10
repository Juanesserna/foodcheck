# T-44 — Casos de prueba manuales (CP-01 a CP-08)

Fecha: 2026-12-09. Ejecutados en la app real con Microsoft Edge sin ventana, controlado por un script (subida de archivos y clics reales).

| Caso | Qué se hizo | Resultado | Observación | Captura |
|---|---|---|---|---|
| CP-01 | Subir `samples/01_huevo_tomate_cebolla_queso.jpeg` | Pasa | Se ven la foto original y la foto con recuadros. | `CP-01_foto_valida.png` |
| CP-02 | Subir un archivo `.gif` | Pasa | "Formato no válido. Sube una imagen JPG o PNG." Sin detección. | `CP-02_gif.png` |
| CP-03 | Subir un PNG de 12 MB | Pasa | "La imagen supera los 10 MB. Usa una imagen más liviana." Con más de 20 MB el aviso es el de Streamlit, en inglés. | `CP-03_mayor_10MB.png` |
| CP-04 | Subir un `.jpg` con bytes que no son una imagen | Pasa | "No se pudo leer la imagen. Intenta con otro archivo." | `CP-04_danada.png` |
| CP-05 | Foto con huevos, tomates, cebolla y queso | Pasa, con errores del modelo | Detecta huevo, cebolla y tomate sin duplicados en la lista. Dos de los tres tomates salen como "manzana" y el queso como "mantequilla". Se corrige a mano. | `CP-05_deteccion.png` |
| CP-06 | Foto sin alimentos | Pasa | "No reconocimos ingredientes en la foto. Agrégalos manualmente en la lista." La lista sigue disponible. | `CP-06_sin_alimentos.png` |
| CP-07 | Quitar "cebolla" y agregar "arroz" | Pasa | Lista final: huevo, tomate, manzana, mantequilla, arroz. La búsqueda devuelve platos. | `CP-07_correccion.png` |
| CP-08 | Vaciar la lista y presionar "Buscar platos" | Pasa | "Selecciona al menos un ingrediente para buscar platos." No se muestran platos. | `CP-08_lista_vacia.png` |

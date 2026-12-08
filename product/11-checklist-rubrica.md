# Checklist de cumplimiento de la rúbrica (estado al 7 dic 2026, 17:30 Lima)

Fecha límite del formulario: martes 8 dic, 23:59. Jorge lo envía en la mañana. No se hizo commit ni push.

## 1. Filtros eliminatorios

| Filtro | Estado | Responsable | Brecha / acción |
|---|---|---|---|
| Nombre de equipo idéntico en Kaggle y formulario | Por verificar | Jorge | Copiar literal "Debí Tirar Más Prompts" (tildes incluidas) de la tabla de Kaggle al formulario |
| 4 entregables a tiempo | En curso | Jorge | Falta video (grabar hoy), enlaces del repo y del video |
| Puntaje privado > 0 | Cumple (LB público 0,49761, puesto 49/78) | A | Elegir las 2 submissions finales antes del cierre |
| Producto usa el modelo de Kaggle (bases 7d) | **NO cumple aún** | A + B | `app/inferencia.py` usa `_StarterNet`; integrar el ensemble y `models/norm_stats.npz` |
| Repo y video públicos | Pendiente | Jorge | Abrir en ventana de incógnito antes de enviar |

## 2. Criterios de la rúbrica

| Criterio (puntos) | Rol | Estado | Brecha |
|---|---|---|---|
| Modelo (35) | A | Sólido en lo técnico | Declarar qué entra en la submission final; entregar tiempo de inferencia, tamaño y minutos de entrenamiento |
| Valor para el usuario (20) | D | Borrador completo | `[COMPLETAR]` POD del modelo (requiere `val_pred.npy` de A); apellidos; margen 85 % sigue provisional |
| Uso del modelo / punta a punta (15) | B | Pipeline y API existen | Mismo bloqueo que 7d; `requirements.txt` ya incluye `fastapi`/`uvicorn`; falta enlace a pesos (~2 GB) |
| Originalidad (10) | D + C | Cumple | Mostrar en el video la vista por zona (altitud) y la medición POD/FAR |
| Reproducibilidad (10) | B | **Incompleta** | Notebook creado (8 dic) pero en modo `prueba`; ejecutarlo en modo final con salidas guardadas |
| Video ≤ 5 min (10) | D | Guion listo | Grabar; no decir "mismo modelo" hasta integrar; usar puntaje final de Kaggle |

## 3. Orden de prioridad para hoy

1. A + B: integrar el ensemble en `app/inferencia.py` (sin esto, descalificación por 7d).
2. A: entregar `val_pred.npy` y cifras de tiempo/tamaño.
3. B: notebook en modo final, enlace a pesos, `norm_stats.npz`.
4. D: correr `product/verificacion_carah.py` con `val_pred.npy`, completar `[COMPLETAR]`, grabar video.
5. Jorge: verificar nombre de equipo, enlaces públicos y enviar el formulario.

## 4. Lo que no depende de nadie más y ya está hecho

- Línea base en términos de decisión (POD/FAR/CSI): `07-resultados-verificacion-carah.json`.
- Reporte, README, guion, matriz de afirmaciones y documento central actualizados.

## 5. Versiones limpias para el jurado (generadas el 7 dic)

- `entregable-REPORTE_PRODUCTO.md`: sin notas internas, con lista APA 7 (16 fuentes del árbol del problema + Doury et al., 2023, autores y datos verificados en Springer/HAL + SENAMHI, 2024). Quedan 3 `[COMPLETAR]`.
- `entregable-README.md`: sin notas internas. Quedan 8 `[COMPLETAR]`.
- Antes de copiarlos a la raíz como `REPORTE_PRODUCTO.md` y `README.md`: resolver los `[COMPLETAR]` y confirmar que la afirmación "mismo modelo" sea cierta tras la integración.

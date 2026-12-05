# Recomendaciones del Rol D para los demás roles

Cada recomendación indica de dónde sale. Fuentes en `paper/INDICE.md`; datos propios en `07-analisis-datos-competencia.md`. Lo que no tiene fuente va marcado como [S] (supuesto de diseño).

## Rol A - Modelo (Álvaro)
1. **Línea base que hay que superar.** Al interpolar GFS a la malla del WRF salen aprox. 16 veces menos inicios CARAH que en el WRF bajo 3 500 m (`analisis_datos_carah.py`). Si el modelo no mejora ese número, el producto no aporta frente a GFS interpolado.
2. **Medir por la decisión, no solo por RMSE.** Reporta aciertos, fallos y falsas alarmas de los inicios CARAH, con POD, FAR y CSI (Nitha et al., 2025, p. 7).
3. **Reportar por rango de altitud.** El error suele crecer en la montaña central (Carhuancho Rodriguez, 2026, pp. 74, 77) y los reanálisis fallan en procesos locales en terreno complejo (Khadka et al., 2022, p. 931). Separa errores bajo 3 500 m, entre 3 500 y 4 000 m y sobre 4 000 m; el riesgo de rancha se concentra bajo 4 000 m.
4. **Cuidar la HR alta.** CARAH usa HR > 90 %; Khadka et al. (2022, p. 940) reportan sobreestimación leve de la HR en reanálisis (Himalaya, otra cordillera). En los datos del reto, el sesgo medio del GFS interpolado respecto del WRF cambia de signo con la altitud (cálculo propio sobre `train.npz`: +3,0 puntos bajo 3 500 m; −1,6 entre 4 000 y 4 500 m; −4,4 sobre 4 500 m). Revisa el sesgo del modelo por rango de altitud cerca de 90 %.
5. **Declarar los límites del entrenamiento.** Solo cubre del 18 feb al 30 jun 2024 y tiene 13 vacíos; no incluye otros años ni anomalías de El Niño/La Niña (Carhuancho Rodriguez, 2026, p. 79). La demo de diciembre extrapola.
6. **Medir tamaño y tiempo de inferencia de su propio modelo.** No se citan las cifras de la tesis (13 MB; 0,08 s por día): su Tabla 16 y su texto no coinciden (2.306 GB frente a 31.306 GB, pp. 75–76). Reporta tus mediciones y el hardware.
7. **Reportar el error por plazo.** La habilidad cae del día 1 al día 3 (Nitha et al., 2025, p. 10).

## Rol B - Puente de datos (Giovanni)
1. Entrega HR y T horarias continuas: CARAH tolera interrupciones de hasta 3 h y termina con más de 4 h (Wu et al., 2023, p. 1477); un vacío en la serie cambia el resultado.
2. Convierte T de K a °C y recorta HR a 0–100 % antes de aplicar la regla (CARAH trabaja en °C).
3. Usa la misma malla y orden de filas que el reto (X con fila 0 al norte; Y y DEM con fila 0 al sur).
4. Usa el mismo modelo de Kaggle en el producto (Bases 7d).

## Rol C - Producto (Santiago)
1. **La salida es una decisión.** "¿Aplicar fungicida en los próximos días?" con semáforo, no mapas de HR. Los agricultores deciden por experiencia y aplican de menos o de más (Pérez Barrera et al., 2024, p. 22).
2. **Diseñar para baja alfabetización.** El analfabetismo, sobre todo en mayores de 50, limita las herramientas (Pérez Barrera et al., 2024, p. 18); usa íconos, colores y mensajes muy cortos.
3. **No asumir uso avanzado del celular.** Lo usan sobre todo para llamadas (Pérez Barrera et al., 2024, p. 19); la versión digital se entendió mejor que la de tarjeta. Diseña una pantalla simple y un mensaje corto.
4. **Variables de usuario.** La herramienta evaluada combina resistencia del cultivar, días de lluvia y fecha de la última aplicación (Pérez Barrera et al., 2024, p. 18). Para tu pantalla, pedir variedad y fecha de la última aplicación es [S]; es difícil de combinar para algunos usuarios, así que pruébalo con pocas opciones.
5. **Mostrar la limitación.** El modelo no predice lluvia y CARAH no está validada en Áncash; dilo en la pantalla. Una regla fija mejora con ajuste local (Hazra y Padmanaban, 2023, p. 315).
6. **Zona de uso.** El riesgo se concentra bajo 4 000 m; sobre ese nivel no hay riesgo CARAH por frío (T media < 7 °C).
7. **Época de la demo.** En diciembre ya es época de lluvias (Klein et al., 2023, p. 2; Hänchen et al., 2025, p. 2728).

## Todos - Qué no afirmar
- No digas que hay estudios de rancha en la Cordillera Blanca: no los encontré en Scopus ni IEEE.
- No presentes el WRF como observación ni el error medido contra WRF como error real.
- No uses cifras de pérdidas de cultivo sin fuente verificada.
- No cites la tesis como evidencia indexada; es una tesis de pregrado PUCP.
- Kaggle pide citar el artículo de datos publicado si se usan los datos fuera de la competencia.

# 01 - Evidencia académica para el usuario y la decisión (borrador v0.1)

Estado: HISTÓRICO (4 dic). Superado por `02`, `06` y `paper/fichas/`; no se cita nada de este archivo. Las búsquedas IEEE (I1, I2) se ejecutaron el 5 dic: ver SDD secciones 22 y 23.
Estado original: BORRADOR. Base: Scopus (PUCP), 2022–2027, consulta del 4 dic 2026.
Alcance de lo verificado: solo título, metadatos y resumen (abstract) en Scopus. NO se leyó texto completo. DOI y páginas por completar al descargar cada paper.
Regla: no citar nada de esta tabla en el REPORTE sin verificar DOI y página.

## 1. Búsquedas ejecutadas (Scopus, TITLE-ABS-KEY, PUBYEAR > 2021)
| Cadena | Tema | Resultados |
|---|---|---|
| C1 | rancha + pronóstico/riesgo + T/HR + papa | 26 |
| C2 | agricultores + información meteorológica + adopción + Andes/Perú | 5 |
| C2b | papa/pequeños agricultores + pronóstico/servicios climáticos/conocimiento local + Andes | 13 (mayoría fuera de tema) |
| C3 | downscaling + agricultura + Andes/Perú | 9 |
| I1, I2 (IEEE) | sustituidas el 5 dic por la consulta late blight AND weather (SDD sección 23) | 44 |

## 2. Hallazgos por pregunta de investigación

### RQ1/RQ4 - ¿Bastan temperatura y humedad relativa para alertar rancha?
- Wu et al. 2023, *Fungal Biology* 127(12):1475–1483. Resumen: estima T y HR en terreno montañoso con monitoreo limitado y evalúa el pronóstico de ciclos de infección con reglas CARAH; falsas alarmas 8.8 % y omisiones 4.6 %; error medio de HR estimada 8.0 % (MAE); más falsas alarmas en aire seco y omisiones en condiciones húmedas.
- Luo et al. 2024, *Chinese J. Agrometeorology* 45(9):984–997. Resumen: simula riesgo de infección con CARAH usando T y HR horarias; FP 12.5 %, FN 18.5 %, TS 0.73.
- Chen y Luo 2025, *Meteorological Applications* 32:e70141. Resumen: sistema de pronóstico a 1–10 días basado en CARAH y en pronóstico en rejilla de T y HR; los errores crecen con el plazo; propone conjuntos (ensemble) para cuantificar incertidumbre.
- Lectura: el esquema CARAH opera con T y HR horarias. Esto respalda que un modelo que solo estima T y HR (el nuestro) puede alimentar una alerta de infección. Corrige mi duda anterior de que faltaba precipitación. Pendiente: confirmar en texto completo que CARAH no requiere precipitación.
- Contraejemplos (usan precipitación/otros): Biri et al. 2026 (Etiopía; días de lluvia y T mínima), Zhong et al. 2026 (Chongqing; precipitación con mayor relación gris), Joshi et al. 2026 (viento, radiación, precipitación). Son modelos estadísticos/ML, no reglas tipo CARAH.

### RQ2 - ¿Aporta valor una rejilla más fina frente a estaciones?
- Wu 2023 plantea el problema de montaña con pocas estaciones; Chen y Luo 2025 usan rejillas de pronóstico. Evidencia indirecta a favor de la rejilla; no hay en C1 una comparación directa estación vs. rejilla de 3 km en los Andes. Vacío a declarar.

### RQ3 - Adopción de pronósticos por agricultores de montaña
- Gilles et al. 2023, *Climate and Development* 15(4):280–291 (Altiplano boliviano, coproducción de pronósticos locales): el más cercano. Título/metadatos solamente; leer resumen.
- C2 y C2b: poca evidencia andina directa sobre alertas de enfermedad. Vacío a declarar; no sustituir con fuentes no académicas sin marcarlo.

### Contexto climático (Rol A/contexto, no usuario)
- De la Cruz et al. 2025, *Int. J. Climatology* 45(1):e8700 (inicio y fin de lluvias en Perú).
- Fernandez-Palomino et al. 2024, *Scientific Data* 11(1):34 (BASD-CMIP6-PE): proyecciones, poco relevante al caso.

## 3. Riesgos para el argumento
1. Originalidad: SENAMHI ya emite alertas de rancha; diferenciar por resolución de 3 km y uso de rejilla (por validar con fuentes).
2. HR es la variable más débil en la estimación (MAE 8 % en Wu 2023); el modelo ConvLSTM/Encoder-Decoder debe revisarse en HR antes de prometer alertas.
3. Los umbrales T 15–21 °C y HR>90 % vienen de INIA (no académica); falta fuente Scopus/IEEE que los fije para los Andes.

## 4. Candidatos para descarga (pendiente de aprobación de Jorge)
A. Wu 2023 (Fungal Biology) - B. Chen y Luo 2025 (Met. Appl.) - C. Luo 2024 (Chin. J. Agromet.) - D. Gilles 2023 (Clim. Dev.) - E. Mitra 2026 o Biri 2026 (modelos con lluvia, contraste) - F. Meno 2023 (Sensors) como contraste de inóculo.

## 5. Encaje con `D:\hack-ai\organizacion` (reglas del reto)
Fuentes: *Hackathon IA PUCP - El reto* (diap. 6–11) y *Bases v1.2* (regla 7d, uso de datos; definición de producto).
- El producto debe usar el MISMO modelo de Kaggle, alimentado con GFS actual vía Open-Meteo, y entregar valor a "un usuario concreto" con "una decisión real" (20 pts). Un demo sobre datos de prueba no cuenta como producto.
- El modelo solo genera mapas de 3 km de las variables de la data oficial (HR, T, U, V según el contexto del repo). Una alerta de rancha basada en T y HR (reglas tipo CARAH) calza con lo que el modelo produce; precipitación NO está en el modelo, por lo que no puede ser parte de la alerta.
- Los ejemplos que da la organización son heladas, viento/frío en ruta, reporte por distrito y turismo. La rancha no figura entre ellos: ayuda a Originalidad (10 pts), pero obliga a justificar el usuario con fuentes propias (este documento).
- Datos externos: prohibidos para entrenar/predecir en Kaggle; en el producto se permite "lo que agregue valor", siempre que el núcleo sea el modelo. Las fuentes académicas solo fundamentan el diseño (umbrales, reglas), no reentrenan el modelo.
- Entregables que dependen del Rol D: reporte (preguntas 2, 3, 4, 6), README para correr en local en pocos pasos, video ≤5 min con más demo que diapositivas. Todo a más tardar el 8 dic 23:59.
- Mentorías de producto/pitch (opcionales, hasta el 8 dic) existen, pero no se usan en este plan por la restricción de contacto.

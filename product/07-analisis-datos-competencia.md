# 07 - Coherencia con los datos de la competencia (cálculo propio, 5 dic 2026)

**Fuentes:** `D:\hack-ai\Data\{train,test,static}.npz` y Kaggle (Overview y Data, leídas el 5 dic 2026). **Regla:** CARAH, Tabla 2 de Wu et al. (2023, p. 1477). **Código:** `analisis_datos_carah.py` (solo numpy; resultados en `07-resultados-analisis-datos.json`).

## 1. Qué contienen los datos (Kaggle Data; verificado en los archivos)
| Elemento | Valor |
|---|---|
| Entrada X | GFS, (2935, 17, 13, 4) = RH, T(K), U, V; 0,25° (~27 km) |
| Objetivo Y | WRF v4.5 (AIRE-ANDINO), (2935, 70, 35, 4); 3 km; fila 0 = sur |
| Dominio WRF | lat -10,264 a -8,403; lon -78,033 a -77,104 (Cordillera Blanca, Áncash) |
| Periodo de entrenamiento | 18 feb a 30 jun 2024 (2 935 h; 14 bloques de horas consecutivas por 13 huecos) |
| Test | 2 jul a 4 ago 2024 (792 h; se evalúan 264) |
| DEM | 115 a 5 782 m; mediana 3 756 m; 75 % de píxeles por encima de 2 900 m |
| HR del objetivo | percentiles 1–99: 22 a 100 %; mediana 77 %; 23 % de las horas-píxel con HR > 90 % |

## 2. Prueba de coherencia: ¿la regla CARAH tiene señal en estos datos?
Se aplicó la regla CARAH al objetivo WRF (periodo húmedo con HR > 90 %, interrupciones ≤ 3 h, T media del periodo, duración mínima de la Tabla 2 para infección leve) y al GFS interpolado bilinealmente a la grilla de 3 km (la alternativa sin modelo). Solo bloques de ≥ 24 h consecutivas (120,8 días).

| Banda de altitud | Píxeles | Inicios de infección leve por píxel-día, WRF | Ídem, GFS interpolado | Horas en episodio por píxel-día, WRF | Ídem, GFS |
|---|---|---|---|---|---|
| < 3 500 m | 1 011 | 0,082 | 0,005 | 1,45 | 0,08 |
| 3 500–4 000 m | 436 | 0,034 | 0,006 | 0,77 | 0,10 |
| 4 000–4 500 m | 669 | 0,015 | 0,004 | 0,37 | 0,07 |
| > 4 500 m | 334 | 0,005 | 0,002 | 0,12 | 0,03 |

Otras medidas (todo el dominio): error medio absoluto del GFS interpolado frente al WRF de 11,1 % en HR y 2,76 °C en T; correlación espacial de las horas en episodio WRF vs GFS = 0,22.

## 3. Lectura (qué sí y qué no se puede afirmar)
- **Sí:** con la data del reto, el GFS interpolado casi no ve los periodos húmedos favorables que contiene el WRF (aprox. 16 veces menos inicios y aprox. 18 veces menos horas bajo 3 500 m). Eso motiva convertir el GFS en mapas de 3 km para esta decisión; no prueba que el modelo del equipo cierre esa brecha (hay que medirlo con la línea base).
- **Sí:** el riesgo se concentra en zonas bajas y medias. Sobre 4 000 m la T media del periodo suele ser < 7 °C y la regla no marca infección (T media del WRF: 6,4 °C entre 4 000 y 4 500 m y 3,7 °C sobre 4 500 m; en esas bandas 61 % y 84 % de las horas-píxel están bajo 7 °C). El producto debe decir "sin riesgo CARAH por frío" y no "sin humedad".
- **Sí:** el ciclo diario es marcado (hora de Lima): la fracción de horas con HR > 90 % es ~34 % a medianoche y ~9 % a mediodía; baja de 35 % en marzo a 11 % en junio.
- **No:** esto no valida el modelo del equipo ni la regla en campo. El WRF no es una observación; los valores son la señal que el modelo debe reproducir, no el riesgo real.
- **No:** el periodo es feb–jun (fin de lluvias y secas). Septiembre–enero no está en los datos.
- **No:** los inicios son raros (1 por cada 12 píxeles-día bajo 3 500 m); la alerta será de baja frecuencia y conviene reportar recall de episodios y no solo error medio.
- **Tarea para Rol A/B (métrica propuesta):** sobre las últimas dos semanas de junio (corte temporal sugerido por Kaggle), calcular con `analisis_datos_carah.py` los inicios y horas en episodio del modelo contra el WRF y contra el GFS interpolado; reportar el cociente.

## 4. Decisiones de diseño derivadas
1. El producto muestra por píxel las horas en periodo húmedo favorable en 24 y 48 h y distingue "bajo por frío" de "bajo por sequedad".
2. Nivel estricto (HR > 90 %) y nivel con margen: el margen se calibra con el error de HR del modelo contra el WRF por hora del día y altitud (tarea de Rol A).
3. El texto del video no promete ahorro de fungicida ni exactitud en campo; la cifra del demo es la comparación modelo vs GFS interpolado, rotulada como análisis propio con datos de entrenamiento.

## 5. Línea base en términos de decisión: POD, FAR y CSI (cálculo propio, 7 dic 2026)
**Qué se midió.** Para cada píxel y cada ventana de 24 h consecutivas (sin solapar), "evento" = la regla CARAH (nivel leve) marca al menos un periodo con infección. La verdad es el WRF con HR > 90 %; la predicción es el GFS interpolado con distintos umbrales de HR. Código: `verificacion_carah.py` (solo numpy; usa la misma lógica que `app/scripts/rancha.py`, con 0 diferencias en 6 000 comparaciones (3 000 series aleatorias × 2 umbrales)); resultados: `07-resultados-verificacion-carah.json`. Método de contingencia: Nitha et al. (2025, p. 7). Muestra: 116 días de `train.npz` en bloques de 24 h o más (5 094 ventanas-píxel con evento WRF) y, aparte, la validación local (16–30 jun 2024: 14 ventanas, 648 eventos, todos bajo 3 500 m).

| Predicción (GFS interpolado) | POD (todo el dominio) | FAR | CSI | POD bajo 3 500 m |
|---|---|---|---|---|
| HR > 90 % | 0,005 | 0,73 | 0,005 | 0,004 |
| HR > 85 % | 0,15 | 0,72 | 0,11 | 0,16 |
| HR > 80 % | 0,53 | 0,83 | 0,15 | 0,57 |

Tasa de ventanas-píxel con evento WRF por banda: 3,5 % bajo 3 500 m; 1,0 % entre 3 500 y 4 000 m; 0,5 % entre 4 000 y 4 500 m; 0,2 % sobre 4 500 m. En la validación local (solo 14 días, eventos muy correlacionados entre sí): con HR > 90 % no hay aciertos; con 85 %, POD 0,23, FAR 0,26 y CSI 0,21; con 80 %, POD 0,71, FAR 0,50 y CSI 0,42.

**Lectura.**
- **Sí:** con el umbral de 90 %, el GFS interpolado casi no ve los episodios que sí contiene el WRF (POD de 0,5 %). Es la línea base que el modelo debe superar en POD y CSI.
- **Sí:** bajar el umbral recupera aciertos pero con muchas falsas alarmas (FAR de 0,72 a 0,83 en el conjunto largo). El margen de 85 % del producto no es gratuito; su valor debe calibrarse con el error de HR del modelo, no del GFS.
- **No:** la validación de 14 días no sirve para estimar tasas; se usa solo para comprobar que el cálculo corre sobre el mismo corte del equipo.
- **No:** esto no mide el modelo del equipo. Para medirlo (tarea de Rol A, 1 minuto): `python verificacion_carah.py ..\..\Data ..\runs\<ensemble>\val_pred.npy`; el archivo debe traer las horas de validación en unidades físicas (HR %, T K), como lo guarda `train/experimentos.py`.


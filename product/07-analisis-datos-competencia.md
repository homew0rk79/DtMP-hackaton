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

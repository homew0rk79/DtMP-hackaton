# 06 · Matriz afirmación → ficha → página (criterio de aceptación 1 del SDD)

| # | Afirmación del reporte/video | Ficha | Pág. revista |
|---|---|---|---|
| 1 | Manejo convencional: fungicida profiláctico semanal | Meno-2023 | 1 |
| 2 | Sistemas por imagen son reactivos | Touati-2026 | 1 |
| 3 | Regla CARAH: HR > 90 %, T media 7–27 °C, interrupción ≤ 3 h | Wu-2023 | 1477 |
| 4 | HR estimada lejos de la estación causa omisiones/falsas alarmas | Wu-2023 | 1479 |
| 5 | Heladas/granizo menos accionables; fecha de siembra sí | Gilles-2023 | 285 |
| 6 | Servicios climáticos sin pronósticos útiles por pocas estaciones (Bolivia) | Gilles-2023 | 280 |
| 7 | Error de HR operativo a 2.5 km: MAE 10.6–21.7 % | ChenLuo-2025 | 7 |
| 8 | Umbral de 90 % sensible (ejemplo 91 % vs 89 %) | ChenLuo-2025 | 7 |
| 9 | Conjuntos mejoran TS 92.7 % (1–3 d) y 34.6 % (4–10 d) | ChenLuo-2025 | 1 |
| 10 | CARAH evaluada en Wuxi (139–2797 m), no en Andes | Wu-2023 | 1476 |
| 11 | CARAH usa umbrales fijos y se generaliza mal entre zonas | Yuan-2026 | 3 |
| 12 | Pronósticos suponen inóculo constante | Meno-2023 | 1 |
| 13 | Aplicación de fungicida sin sistema de apoyo a la decisión (Etiopía) | Biri-2026 | 1 |
| 14 | Duración mínima de periodo húmedo para infección leve según T media (16,5 h a 7 °C; 10,75 h desde 15 °C) | Wu-2023 (Tabla 2) | 1477 |

## Afirmaciones que se apoyan en los datos de la competencia (no en papers)
| # | Afirmación | Fuente | Dónde |
|---|---|---|---|
| D1 | Zona del modelo: Cordillera Blanca, Áncash; hasta 20 °C de diferencia entre valle y nevado | Kaggle Overview | pestaña Overview |
| D2 | Objetivo = WRF v4.5 (AIRE-ANDINO); entrenamiento 18 feb–30 jun 2024; prueba 2 jul–4 ago 2024 | Kaggle Data | pestaña Data |
| D3 | DEM 115–5 782 m; T 272–296 K, HR 17–100 % (percentiles 1–99) | Kaggle Data; `static.npz` | verificado en los archivos |
| D4 | GFS interpolado: ≈ 16 veces menos inicios CARAH que el WRF bajo 3 500 m | `analisis_datos_carah.py` | `07-resultados-analisis-datos.json` |
| D5 | Riesgo CARAH casi nulo sobre 4 000 m por frío (T media < 7 °C) | `analisis_datos_carah.py`; `train.npz` | `07-analisis-datos-competencia.md` §3 |

Sin respaldo académico (marcadas en los borradores): alertas de rancha de SENAMHI (fuente no académica, `equipo/borradores-D/01-usuarios-candidatos.md`); ventana fenológica de la papa en Áncash; cifra de pérdidas del proyecto (Biri 2026 solo cita una cifra secundaria de Etiopía); que el productor viva en la cuenca del Río Santa (la Cordillera Blanca sí viene de Kaggle). Los datos del reto (dominio, periodo, rangos) se citan de Kaggle Overview/Data, no de papers.
Estado: verificado contra el texto completo el 4–5 dic 2026 (auditoría en SDD §18), salvo las líneas sin respaldo académico. Conversión página: Gilles = página del PDF + 278.

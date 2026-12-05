# 06 - Matriz afirmación -> ficha -> página (criterio de aceptación 1 del SDD)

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

| 15 | Agricultores peruanos (Pasco, Junín): 11–20 aplicaciones, intervalo aprox. 1 semana (Paucartambo) | Perez-2022 | PDF 9 |
| 16 | Información de vendedores o experiencia; primera aplicación por calendario | Perez-2022 | PDF 1 y 9 |
| 17 | Pérdida potencial > 50 % si no usaran fungicidas (percepción) | Perez-2022 | PDF 9 |
| 18 | SAD tradicionales no apropiados para agricultores de pocos recursos | Perez-2022 | PDF 2 |
| 19 | Precipitación concentrada de septiembre a abril en la cuenca del Río Santa | Hanchen-2025 | 2728 |
| 20 | En el Río Santa la agricultura es predominantemente de secano; la estación lluviosa va de mediados de sep.–oct. a mayo–junio y las lluvias de fin de seca marcan el inicio de siembra | Klein-2023 | 2 |
| 21 | Los agricultores peruanos aplican en promedio 15 veces por campaña (3–20) y deciden por experiencia, con sobre o sub-aplicación | PerezBarrera-2024 | 12, 22 |
| 22 | El analfabetismo (sobre todo > 50 años) limita el uso de herramientas; el celular se usa sobre todo para llamadas | PerezBarrera-2024 | 18–19 |
| 23 | Los reanálisis sobreestiman levemente la HR y no reproducen procesos locales en terreno complejo; se recomienda downscaling | Khadka-2022 | 931, 940 |
| 24 | Una regla fija de rancha mejoró de 55 % a 77 % de exactitud con ajuste local (India) | Hazra-2023 | 315 |
| 25 | Verificación de eventos con tabla de contingencia (POD, FAR, CSI); la habilidad cae del día 1 al día 3 | Nitha-2025 | 7, 10 |
| T1 | Error mayor en la región montañosa central que en costa y Amazonía | Carhuancho Rodriguez (2026), tesis PUCP | 74, 77 |
| T2 | **No se usa.** La tesis reporta 13 MB y 0,08 s por día simulado frente a 2.306 GB y 386 s del WRF (Tabla 16), pero su texto cita 31.306 GB y una "Tabla 8" que no existe, y la Tabla 15 lista un solo entorno de cómputo sin precisar el hardware del WRF. El equipo medirá su propio tiempo de inferencia | Carhuancho Rodriguez (2026), tesis PUCP | 75, 76, 77 |
| T3 | Falta corrección de sesgo con estaciones y casos de El Niño/La Niña | Carhuancho Rodriguez (2026) | 78, 79 |

## Afirmaciones que se apoyan en los datos de la competencia (no en papers)
| # | Afirmación | Fuente | Dónde |
|---|---|---|---|
| D1 | Zona del modelo: Cordillera Blanca, Áncash; hasta 20 °C de diferencia entre valle y nevado | Kaggle Overview | pestaña Overview |
| D2 | Objetivo = WRF v4.5 (AIRE-ANDINO); entrenamiento 18 feb–30 jun 2024; prueba 2 jul–4 ago 2024 | Kaggle Data | pestaña Data |
| D3 | DEM 115–5 782 m; T 272–296 K, HR 17–100 % según Kaggle (medido en `train.npz`: p1–p99 = 21,8–100 %) | Kaggle Data; `static.npz` | verificado en los archivos |
| D4 | GFS interpolado: aprox. 16 veces menos inicios CARAH que el WRF bajo 3 500 m | `analisis_datos_carah.py` | `07-resultados-analisis-datos.json` |
| D5 | Riesgo CARAH casi nulo sobre 4 500 m por frío (T media < 7 °C) | `analisis_datos_carah.py`; `train.npz` | `07-analisis-datos-competencia.md` sección 3 |

Sin respaldo académico (marcadas en los borradores): producto experimental de rancha de SENAMHI (Blitecast con GFS de 27 km; Boletín Agrometeorológico N.° 85, 25–28 mar 2024; fuente institucional no académica, verificada en el PDF); ventana fenológica de la papa en Áncash; cifra de pérdidas del proyecto (Biri 2026 solo cita una cifra secundaria de Etiopía); que el productor viva en la cuenca del Río Santa (la Cordillera Blanca sí viene de Kaggle). Los datos del reto (dominio, periodo, rangos) se citan de Kaggle Overview/Data, no de papers.
Estado: verificado contra el texto completo el 4–5 dic 2026 (auditoría en SDD sección 18), salvo las líneas sin respaldo académico. Conversión página: Gilles = página del PDF + 278.

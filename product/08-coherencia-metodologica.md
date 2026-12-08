# Coherencia metodológica: de la decisión del usuario a la evaluación

Etiquetas: **[V]** verificado en texto completo o en los datos; **[T]** tesis de pregrado PUCP (documento académico, no indexado en Scopus/IEEE; se usa solo donde concuerda con los datos y con fuentes indexadas); **[A]** solo resumen leído (no se usa en entregables); **[S]** supuesto de diseño declarado.

## 1. Cadena de decisiones

| Eslabón | Afirmación | Respaldo | Estado |
|---|---|---|---|
| 1. Usuario y decisión | Productores de papa de los Andes peruanos aplican fungicida con calendario fijo (11–20 aplicaciones, intervalo semanal) y con información de vendedores; los sistemas de apoyo clásicos no se ajustan a su realidad | Perez et al., 2022 (PDF 2 y 9); Pérez Barrera et al., 2024 (pp. 12, 18–19, 22) | [V] (sierra central y La Libertad, no Áncash) |
| 2. Contexto geográfico | La Cordillera Blanca y el Río Santa tienen agricultura de secano; la estación lluviosa va de mediados de sep.–oct. a mayo–junio | Klein et al., 2023 (p. 2); Hänchen et al., 2025 (p. 2728) | [V] |
| 3. Peligro biológico | La rancha se modela con humedad prolongada (HR > 90 %) y temperatura; CARAH usa solo T y HR horarias, con exclusión por T media < 7 °C o > 27 °C | Wu et al., 2023 (p. 1477); Meno et al., 2023; Yuan et al., 2026 | [V] |
| 4. Variable de salida | HR y T horarias a 3 km son las variables que exige la regla; viento y precipitación quedan fuera de la regla | Wu et al., 2023; Kaggle (Data) | [V] |
| 5. Por qué hace falta alta resolución | Al interpolar GFS a la malla del WRF aparecen aprox. 16 veces menos inicios CARAH bajo 3 500 m que en el WRF; el riesgo se concentra bajo 4 000 m | `analisis_datos_carah.py`, `07-resultados-analisis-datos.json`; Khadka et al., 2022 (pp. 931, 940) | [V] propio; el WRF no son observaciones |
| 6. Dificultad esperable en montaña | El error del modelo es mayor en la región montañosa central que en costa y Amazonía, con más error en los componentes del viento | Tesis de Carhuancho Rodriguez (2026), pp. 74 y 77 | [T] coherente con 5 |
| 7. Eficiencia para uso en tiempo real | La tesis reporta 13 MB y 0,08 s por día simulado frente al WRF (2.306 GB; 386 s), pero es inconsistente con su propio texto (p. 76: 31.306 GB) | Tesis (2026), pp. 75–77 | [T] **no se usa**; el equipo mide su propio modelo |
| 8. Limitaciones a declarar | Falta corrección de sesgo con estaciones; el entrenamiento no cubre otros años ni anomalías de El Niño/La Niña | Tesis (2026), p. 79; entrenamiento 18 feb–30 jun 2024 (Kaggle Data) | [T] coherente con los datos |
| 9. Evaluación | Se mide por el desempeño en la decisión (inicios CARAH detectados, falsas alarmas, aciertos) además del error de HR/T | `analisis_datos_carah.py`; Nitha et al., 2025 (pp. 7, 10) para POD, FAR y CSI; Hazra y Padmanaban, 2023 (p. 315): una regla fija mejora con ajuste local | [V] método; el ajuste local de CARAH no es posible sin observaciones |
| 10. Modelo y su evaluación (7 dic) | El modelo de Kaggle es un ensemble de U-Net y ConvLSTM que predice el residuo sobre el GFS interpolado; la U-Net con predictores no espaciales en el cuello de botella viene de Doury et al. (2023). Los puntajes de Kaggle subieron al sumar configuraciones distintas (0,49430 a 0,49761). La métrica de Kaggle (RMSE normalizado) no mide la decisión: la línea base de decisión es POD 0,005 con HR > 90 % | `train/experimentos.py`; Kaggle (leaderboard); Doury et al., 2023; `verificacion_carah.py` | [V] código y datos; el modelo aún no se mide por decisión |

## 2. Vacíos declarados
- La regla CARAH no está validada para Áncash (Wu et al. 2023 es de China). Se presenta como regla externa y se declara.
- No hay estudio de rancha en la Cordillera Blanca en Scopus ni IEEE (búsquedas del 5 dic 2026).
- El WRF es la referencia del reto, no una observación; sin estaciones no se puede medir el error real.
- Los datos de entrenamiento cubren febrero–junio; la demo de diciembre extrapola.
- El producto del repo aún no ejecuta el modelo de Kaggle (al 8 dic usa la CNN del starter y falta `norm_stats.npz`); hasta integrarlo, el eslabón 10 no llega al usuario y la regla 7d de las Bases no se cumple.
- El margen de HR del semáforo (85 %) es provisional; sobre el GFS interpolado produce 72 % de falsas alarmas (`07`, sección 5) y no se ha calibrado con el error del modelo.
- La validación local son 15 días de junio; la tabla pública de Kaggle usa ~30 % del test de julio–agosto. Ninguna de las dos mide el desempeño en diciembre.

## 3. Fuentes incorporadas el 5 dic 2026 (leídas en texto completo; indexación a nivel de revista en Scopus o IEEE Xplore, 2022–2026)
| Eslabón | Fuente | DOI | Archivo en `paper/` |
|---|---|---|---|
| 1 (usuario y decisión) | Pérez Barrera et al. (2024) | 10.1080/27685241.2024.2385564 | `PerezBarrera_2024_NJAS_DSS-usability-Peru.pdf` |
| 5 (por qué alta resolución) | Khadka et al. (2022) | 10.1175/JAMC-D-21-0091.1 | `Khadka_2022_JAMC_ERA5Land-HARv2-high-elevation.pdf` |
| 3 y 9 (regla sin validar localmente) | Hazra y Padmanaban (2023) | 10.1109/IGARSS52108.2023.10282280 | `Hazra_2023_IGARSS_late-blight-spatiotemporal.pdf` |
| 9 (evaluación) | Nitha et al. (2025) | 10.3390/atmos16040372 | `Nitha_2025_Atmosphere_NWP-rainfall-verification-Kerala.pdf` |

Contexto: Perez et al. (2022) y Pérez Barrera et al. (2024) son de Andes peruanos fuera de Áncash; Klein et al. (2023) y Hänchen et al. (2025) son del Río Santa pero tratan clima, no rancha. Esa brecha sigue declarada.

## 4. Regla de uso de la tesis
La tesis se cita como Carhuancho Rodriguez (2026). Solo se usan afirmaciones [T] que (a) concuerdan con los datos de la competencia o con una fuente indexada y (b) llevan página. Se citan como tesis de pregrado, no como evidencia indexada.

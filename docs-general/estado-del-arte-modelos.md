# Estado del arte · Modelos candidatos para downscaling GFS → WRF 3 km

30 nov 2026 · Rol A (Modelo)

Revisión rápida y dirigida, no sistemática. La pregunta es una sola: **¿qué arquitecturas funcionan para pasar de un pronóstico global (~27 km) a una grilla de 3 km en terreno montañoso, para temperatura, humedad y viento?**

## Cómo leer la tabla

- **Respaldo**: `Scopus` = revista indexada en Scopus. `Repo inst.` = repositorio institucional (HAL, OSTI, PUCP, TUM, UCAR). `Preprint` = solo arXiv, sin revisión por pares confirmada.
- **Regla 7d**: solo se puede entrenar con la data oficial de Kaggle. De estos trabajos tomamos **la arquitectura y las ideas**. Ningún peso preentrenado se usa, ni para inicializar.
- **Verificado**: `Sí` = DOI o registro confirmado en la búsqueda. `Parcial` = el paper existe, pero algún dato (DOI, código o detalle) no se pudo confirmar.

## Tabla de candidatos

| # | Modelo | Paper (respaldo) | Problema original | Por qué probarlo aquí | Código | Pesos externos | Esfuerzo | Verificado |
|---|---|---|---|---|---|---|---|---|
| 1 | **ConvLSTM (Andes, PUCP)** | Carhuancho, Villanueva, Yarleque, Principe y Castromonte (2025). *Generating high-resolution climate data in the Andes using AI: a lightweight alternative to WRF*. [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S2666544125000395) · [PUCP CRIS](https://cris.pucp.edu.pe/es/publications/generating-high-resolution-climate-data-in-the-andes-using-artifi/) · Scopus ID 105010678440 | Temperatura, humedad y viento sobre los Andes, con WRF como referencia | **El más cercano a nuestro reto**: misma región, mismas variables, mismo objetivo (emular WRF) y autores PUCP. ConvLSTM aprovecha la ventana `[t-2, t-1, t]` | No encontrado | — | Media | Parcial: falta DOI, arquitectura exacta y datos de entrada (ScienceDirect y CRIS bloquearon el acceso automático) |
| 2 | **U-Net emulador de RCM** | Doury et al. (2023). *Regional climate model emulator based on deep learning*. Climate Dynamics. [DOI 10.1007/s00382-022-06343-9](https://link.springer.com/10.1007/s00382-022-06343-9) · [Repo inst. UT Capitole](https://publications.ut-capitole.fr/45034/1/10.1007/s00382-022-06343-9) · Scopus | Temperatura diaria a 12 km sobre Europa, emulando un modelo regional | **Baseline fuerte y simple.** Una U-Net con un MLP en el cuello de botella para predictores no espaciales: ahí entran la hora del día y el día del año | No encontrado | — | Baja | Sí |
| 3 | **UNet-AE (U-Net + rama de elevación)** | Sha, Gagne, West y Stull (2020). *Deep-learning-based gridded downscaling… in complex terrain. Part I*. JAMC 59(12). [DOI 10.1175/JAMC-D-20-0057.1](https://impacts.ucar.edu/en/publications/deep-learning-based-gridded-downscaling-of-surface-meteorological-4/) · Repo inst. UCAR · Scopus | Tmax y Tmin de 0.25° a 4 km en el oeste de EE. UU. (montañas) | Una salida auxiliar que reconstruye la elevación obliga a la red a "entender" el relieve. Reportan **>10 % menos MAE** que la U-Net simple. Encaja directo con el DEM del reto | No encontrado | — | Baja | Sí |
| 4 | **DeepRU** | Höhlein, Kern, Hewson y Westermann (2020). *A comparative study of CNN models for wind field downscaling*. Meteorological Applications 27(6). [DOI 10.1002/met.1961](https://www.cs.cit.tum.de/fileadmin/w00cfj/cg/Research/Publications/2020/Winds_Downscaling/hoehlein_downscaling_rms_2020.pdf) · Repo inst. TUM · Scopus | Viento de 31 km a 9 km (ECMWF) | Compara 4 CNN contra regresión lineal: **es el protocolo de comparación que nos conviene copiar**. DeepRU fue el mejor y aprovecha bien los predictores extra | No encontrado | — | Media | Sí |
| 5 | **DEVINE** | Le Toumelin et al. (2023), AIES · [HAL](https://hal-emse.ccsd.cnrs.fr/LJK-PS-SVH/hal-03930087v1). Extensión: [NPG 31, 75 (2024)](https://npg.copernicus.org/articles/31/75/2024/) · Scopus | Viento de 1.3 km a 30 m en los Alpes | Idea clave para U y V: el viento se acelera en crestas y se frena a sotavento según la topografía. Sirve de inspiración para la cabeza de viento, no como modelo completo | No encontrado | Entrenado con simulaciones externas: **no usar** | Alta | Sí |
| 6 | **DeepESD / CNN de Santander** | Baño-Medina, Manzanas y Gutiérrez (2020). *Configuration and intercomparison of deep learning neural models for statistical downscaling*. [GMD 13, 2109](https://gmd.copernicus.org/articles/13/2109/2020/) · DeepESD: [GMD 15, 6747 (2022)](https://gmd.copernicus.org/articles/15/6747/2022/gmd-15-6747-2022.pdf) · Scopus | Temperatura y precipitación sobre Europa | Muestra que **CNN simples ya superan a los métodos clásicos**. Buen punto de partida para el baseline y para el diseño de la validación | [SantanderMetGroup/DeepDownscaling](https://github.com/SantanderMetGroup/DeepDownscaling) (Keras/R) | — | Baja | Sí |
| 7 | **ESRGAN / PhIRE (super-resolución adversaria)** | Stengel, Glaws, Hettinger y King (2020). *Adversarial super-resolution of climatological wind and solar data*. PNAS 117(29). DOI 10.1073/pnas.1918964117 · [OSTI](https://www.osti.gov/pages/biblio/1660090-adversarial-super-resolution-climatological-wind-solar-data) · [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC7382270) · Scopus | Viento y radiación solar, aumento de resolución de hasta 50× | Las U-Net tienden a dar mapas borrosos; una GAN recupera el detalle fino. **Ojo:** puede empeorar el MSE aunque los mapas se vean mejor. Probarla solo si la métrica de Kaggle premia el detalle | [bedassa/PhIRE](https://github.com/bedassa/PhIRE) (TF 1.12) | Incluye pesos de NREL: **no usar** | Alta | Sí |
| 8 | **CorrDiff (U-Net + corrección por difusión)** | Mardani et al. *Residual corrective diffusion modeling for km-scale atmospheric downscaling*. [arXiv 2309.15214](https://arxiv.org/abs/2309.15214v4) | De 25 km (ERA5) a 2 km (WRF) en Taiwán | Es el problema **más parecido en estructura**: global → WRF de pocos km. Su primera etapa (una U-Net que predice la media) es exactamente nuestro baseline. La difusión es un extra | NVIDIA PhysicsNeMo (sin verificar en esta búsqueda) | Pesos de NVIDIA para Taiwán: **no usar** | Muy alta | Parcial: la publicación en revista no está confirmada; tratarlo como preprint |
| 9 | **TAUT (U-Net + Swin Transformer con módulo de terreno)** | *TAUT: A terrain-adaptive U-Net Transformer…* (2026). [Remote Sensing 18(3), 416](https://www.mdpi.com/2072-4292/18/3/416) · Scopus | Temperatura a 2 m de 0.1° a 0.01° en el suroeste de China | Muestra cómo inyectar el DEM mejor que solo concatenándolo como un canal más. Probarlo solo si la U-Net se estanca | No encontrado | — | Alta | Parcial: faltan autores |
| 10 | **MambaDS** | *MambaDS: near-surface meteorological field downscaling with topography constrained selective state space modeling*. [arXiv 2408.10854](https://arxiv.org/pdf/2408.10854) | Temperatura y viento cerca de la superficie, con restricción topográfica | Usa la topografía como restricción sobre la salida **sin agregar parámetros**: un truco barato que se puede trasplantar a la U-Net | No encontrado | — | Media (solo el truco) | Parcial: preprint |

## Recursos de apoyo

| Recurso | Para qué sirve |
|---|---|
| [paulaharder/deep-downscaling-overview](https://github.com/paulaharder/deep-downscaling-overview) | Lista curada de papers de super-resolución climática. Para buscar más si hace falta |
| DL4DS · [carlos-gg/dl4ds](https://github.com/carlos-gg/dl4ds) · [paper en Environmental Data Science (Cambridge)](https://www.cambridge.org/core/product/5D0623A860C6082FD650D704A50BEF3D) | Librería de downscaling con varias arquitecturas listas. Útil como referencia de implementación (Keras/TensorFlow) |
| Protocolo de revisión sistemática: *Downscaling precipitation and temperature in the Andes* ([ResearchGate](https://www.researchgate.net/publication/376479114_Downscaling_precipitation_and_temperature_in_the_Andes_applied_methods_and_performance-a_systematic_review_protocol)) | Contexto andino para el reporte y el pitch |

## Orden de prueba recomendado

Pensado para 8 días y 5 envíos por día. Cada paso solo se queda si mejora la **validación temporal local**, no el leaderboard público.

1. **U-Net base (#2):** interpolar el GFS a 70×35, concatenar las 3 horas como canales y usar una U-Net. Es el baseline que hay que superar.
2. **+ DEM y tiempo (#2, #3):** sumar el DEM como canal, la hora y el día del año en el cuello de botella, y la rama auxiliar de elevación de UNet-AE.
3. **ConvLSTM (#1):** para ver si modelar la secuencia `[t-2, t-1, t]` le gana a apilar las horas como canales.
4. **Ensemble** de los 2–3 mejores: suele ser la mejora más barata en Kaggle.
5. **Solo si sobra tiempo:** GAN (#7) o Swin/TAUT (#9).

## Pendientes de verificación

- [ ] #1: conseguir el PDF por la biblioteca PUCP (DOI, arquitectura, entradas, métricas). **Es la prioridad**: puede que los autores estén ligados a los organizadores o a la data del reto.
- [ ] #8: confirmar si CorrDiff salió publicado en revista y dónde está el código.
- [ ] #9: autores de TAUT.
- [ ] Revisar la sección de disponibilidad de código de #2, #3 y #4.

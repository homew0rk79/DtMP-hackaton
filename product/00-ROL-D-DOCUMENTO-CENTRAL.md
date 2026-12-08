# Documento central - Rol D (Usuario y narrativa) - Debí Tirar Más Prompts

Dueño: Jorge Chamorro - Generado a partir de los archivos de `product/` (regenerar con `python build_documento_central.py`) - Reglas: sin commit ni push; cada afirmación con fuente (PDF de `paper/`, Kaggle/`Data`, o cálculo reproducible); lo no respaldado va como [S].

## Qué debe leer cada compañero (actualizado 7 dic 2026)
| Rol | Lea primero | Para qué |
|---|---|---|
| A - Modelo | Sección D3 (recomendaciones para Rol A), sección F (incluye la 5, POD/FAR/CSI) | Línea base que hay que superar (GFS interpolado: POD 0,005 con HR > 90 %; aprox. 16 veces menos inicios de infección que el WRF bajo 3 500 m), correr `verificacion_carah.py` sobre `val_pred.npy`, límites del entrenamiento |
| B - Puente de datos | Sección D3 (Rol B), sección G (aviso inicial) | **Bloqueante:** el producto carga la CNN del starter y no el ensemble de Kaggle; falta `norm_stats.npz`; el notebook de envío existe pero está en modo `prueba`; las dependencias de la API ya están en `requirements.txt` (8 dic, commit 89635de) |
| C - Producto | Sección C, sección D3 (Rol C) | Usuario, decisión, restricciones de diseño con fuente, margen de HR provisional, pueblos de 3 600 a 4 000 m con alertas casi siempre verdes |
| Todos | Sección E y "Qué no afirmar" en sección D3 | Límites declarados y afirmaciones prohibidas |

Para escribir el reporte, README o guion: usar sección G, sección H y sección I, y citar solo lo que figure en la matriz de sección D (cada fila tiene fuente y página).

## A. Qué te pidió el equipo y en qué estado está
Fuente: `docs-general/plan-equipo-y-roles.md` (rol D) y `REPORTE_PRODUCTO.md`.

| Tarea del Rol D (plan del equipo) | Estado | Dónde está |
|---|---|---|
| Lista de usuarios candidatos | Hecho | `equipo/borradores-D/01-usuarios-candidatos.md` (primera pasada) y sección C de este documento |
| Hablar con 1–2 usuarios reales o expertos; reservar mentoría | **No se pudo hacer** (requiere contactar personas). Se reemplazó por evidencia documental y se declara en la pregunta 6 | Sección E |
| Decidir usuario y decisión | Hecho | Sección C |
| Evidencia académica del usuario (árbol de causas y efectos) | Hecho | Sección C y sección D |
| Coherencia con la data de la competencia | Hecho (con cálculo reproducible) | Sección F |
| `REPORTE_PRODUCTO.md` (6 preguntas) | Las 6 redactadas con datos del repo y de Kaggle al 7 dic. Faltan tiempo de inferencia, POD del modelo y confirmar la submission final (Rol A/B) | Sección G |
| README | Borrador con pasos tomados del repo; faltan link del video, apellidos, URL final, versión de Python y el notebook de envío | Sección H |
| Guion del video (≤ 5 min) | Borrador con tiempos y citas | Sección I |
| Probar la app como usuario | **Pendiente**: depende de la app del Rol C | Aún no hay archivo |
| Grabar y editar el video (lun 7 dic) | Pendiente (Jorge) | Sección I |
| Enviar el formulario (mar 8 dic) | Pendiente (Jorge) | Aún no hay archivo |

Pendientes que no son del Rol D (cada uno con su dueño): Rol A, tiempo de inferencia, POD del modelo y submission final; Rol B, integrar el ensemble en `app/inferencia.py`, `norm_stats.npz` y el modo final de `submission_notebook.ipynb`; Rol C, margen de HR y herramientas alrededor; equipo, apellidos y link del video. Detalle en el SDD secciones 0.7 y 27.

## Índice
Qué debe leer cada compañero - B. Resumen en una página - C. Usuario, decisión y árbol de problemas - D. Fuentes y matriz de afirmaciones - D2. Coherencia metodológica - D3. Recomendaciones para los demás roles - E. Límites y lo que no se pudo hacer - F. Coherencia con los datos de la competencia - G. Reporte del producto (borrador) - H. README (borrador) - I. Guion del video (borrador)

## B. Resumen en una página
- **Usuario:** productor de papa de la Cordillera Blanca (Áncash), zona del modelo del reto (Kaggle).
- **Decisión:** cada mañana, a 24–48 h, ¿hay horas favorables a la infección por rancha (*Phytophthora infestans*) en mi zona, y debo revisar el cultivo o programar un fungicida preventivo?
- **Problema (con fuentes):** hoy se aplica por calendario o se reacciona al síntoma (Meno 2023 p. 1; Touati 2026 p. 1; Biri 2026 p. 1); en Perú se aplica en promedio 15 veces por campaña y se decide por experiencia (Pérez Barrera 2024 pp. 12, 22); el pronóstico global da una cifra por celda de ~27 km y en montaña la humedad estimada desde una estación base se subestima (Wu 2023 p. 1479).
- **Regla de riesgo:** CARAH, con HR y T horarias, las mismas variables que entrega el modelo (Wu 2023 p. 1477).
- **Dato propio de coherencia:** en los datos de entrenamiento, el GFS interpolado detecta unas 16 veces menos inicios de infección que el WRF bajo 3 500 m (5,7 veces entre 3 500 y 4 000 m); sobre 4 500 m domina el frío (sección F).
- **Diseño del producto:** salida simple (semáforo e íconos) por baja alfabetización y uso del celular casi solo para llamadas (Pérez Barrera 2024 pp. 18–19).
- **Evaluación:** aciertos, fallos y falsas alarmas de los inicios de infección (POD, FAR, CSI; Nitha 2025 p. 7), además del error de HR.
- **Estado del modelo (7 dic):** ensemble de 36 U-Net/ConvLSTM, 0,49761 en el leaderboard público (puesto 49 de 78); como decisión, el GFS interpolado con HR > 90 % tiene POD 0,005 y el POD del modelo está por medir (sección F.5).
- **Límites:** una regla fija de rancha mejora con ajuste local (Hazra y Padmanaban 2023 p. 315) y no hay observaciones para ajustarla; sin precipitación ni mojado de hoja; HR muy incierta (Chen y Luo 2025 p. 7); el modelo imita al WRF, no a estaciones; entrenado feb–jun 2024; regla no validada en los Andes; sin entrevistas a usuarios.

---

## C. Usuario, decisión y árbol de problemas

Convención de evidencia: [V] = verificado en texto completo (PDF en `paper/`); [S] = supuesto de diseño sin fuente académica aún. Ventana de fuentes: 2022–2027.

### 1. Decisión de diseño
- **Usuario concreto:** productor/a de papa de la Cordillera Blanca, Áncash [V: la zona del modelo es la Cordillera Blanca, dominio WRF lat -10,26 a -8,40 y lon -78,03 a -77,10 (Kaggle, Overview y Data)]. Que cultive papa en esa zona es [S]: las fuentes peruanas verificadas sobre el manejo de la rancha son de la sierra central (Pasco y Junín; Perez et al., 2022), no de Áncash. La Cordillera Blanca drena al Río Santa, cuenca de la que sí hay estudio de lluvias (Hänchen et al., 2025).
- **Decisión real (cada mañana, horizonte 24–48 h):** ¿hay horas con condiciones favorables a la infección por *Phytophthora infestans* en mi zona y debo programar o adelantar una aplicación preventiva de fungicida / revisar el cultivo?
- **Por qué rancha y no heladas:** el repo oficial ya trae un ejemplo de alerta de heladas (`app/ejemplo_producto.py`) y *El reto* lista heladas como idea (diap. 8); rancha usa las mismas variables del modelo (HR y T horarias) y diferencia el producto (Originalidad, 10 pts). El demo en diciembre cae dentro de la estación lluviosa de la cuenca del Río Santa, que concentra la precipitación entre septiembre y abril [V: Hänchen et al., 2025, p. 2728]; la ventana fenológica de la papa en Áncash sigue siendo [S].

### 2. Coherencia con los datos de la competencia
| Elemento del reto | Evidencia | Uso en el producto |
|---|---|---|
| Entrada GFS 17×13 (~27 km), horaria, vía Open-Meteo | `app/gfs_forecast.py` (HOURLY = T, HR, viento) | pronóstico actual 48 h |
| Salida del modelo: mapas 70×35 (3 km) de `RH, T, U, V` | `README.md` | HR y T horarias por píxel |
| Dominio y periodo de datos | Kaggle Data: entrenamiento 18 feb–30 jun 2024 (2,935 h, con huecos); prueba 2 jul–4 ago 2024; WRF v4.5 de AIRE-ANDINO como objetivo | el modelo no vio sep–ene; el demo en diciembre extrapola de estación |
| Rangos del objetivo | Kaggle Data: HR 17–100 %, T 272–296 K (-1 a 23 °C), percentiles 1–99 | el límite superior de 27 °C de CARAH casi no se activa; el inferior de 7 °C sí excluye las zonas altas y frías |
| Sin precipitación en el modelo | `El reto`; README | la alerta NO usa lluvia; se declara como límite |
| Producto debe usar el modelo de Kaggle tal cual | Bases v1.2, regla 7d | conteo de horas favorables sobre la salida del modelo |

Resultado de la prueba de coherencia con los datos: ver `07-analisis-datos-competencia.md` (GFS interpolado vs WRF con la regla CARAH; aprox. 16 veces menos inicios bajo 3 500 m, 5,7 veces entre 3 500 y 4 000 m y 3,8 veces entre 4 000 y 4 500 m; el riesgo se concentra bajo 4 000 m).

### 3. Árbol de problemas
**Problema central:** el productor de papa de montaña decide cuándo proteger el cultivo sin información de humedad y temperatura a escala de su valle, por lo que aplica por calendario o reacciona cuando la enfermedad ya es visible.

**Efectos**
1. Aplicación de fungicida profiláctica frecuente, con costo y contaminación: el manejo convencional suele ser por aplicación semanal profiláctica [V: Meno et al., 2023]; los productores aplican sin un sistema de apoyo a la decisión confiable [V: Biri et al., 2026, p. 1]. **En el Perú (Pasco y Junín, 2 422–4 209 m):** los agricultores encuestados aplican cerca de una vez por semana, con 11–20 aplicaciones por temporada en Paucartambo [V: Perez et al., 2022, p. 9]; se informan sobre todo con vendedores de agroquímicos o por experiencia [V: p. 1]; la correspondencia entre factores asocia a los hombres con basar la primera aplicación en un calendario [V: p. 9]; y la falta de conocimiento o de equipo para usar indicadores climáticos podría explicarlo [V: p. 12]. Los sistemas de apoyo tradicionales exigen datos precisos y computadoras, y no sirven a agricultores de pocos recursos [V: p. 2].
2. Detección tardía: los sistemas basados en imágenes necesitan síntomas visibles y por eso son reactivos [V: Touati et al., 2026].
3. Pérdidas de rendimiento por rancha [V: Perez et al., 2022, p. 9]: en Pasco y Junín los agricultores estimaron una pérdida potencial superior al 50 % si no usaran fungicidas (percepción declarada, no medición). La cifra de Biri (30–100 %, Etiopía, fuente secundaria) no se usa.

**Causas**
1. *Información meteorológica gruesa para terreno complejo.* El pronóstico global da una cifra por celda de ~27 km [V: *El reto*, diap. 3]. En montaña la topografía es compleja y el clima es vertical, lo que dificulta monitorear y pronosticar la rancha [V: Wu et al., 2023, p. 1476]; la HR estimada desde una estación base se subestima en condiciones húmedas por las diferencias de temperatura y de condiciones geográficas entre la estación y el campo [V: Wu et al., 2023, p. 1479]; el error medio de la HR estimada fue 8.0 % y el de la T, 1.17 °C [V: Wu et al., 2023]. Los autores piden mejorar la resolución de los productos de pronóstico de superficie [V: Wu et al., 2023]. En Bolivia, los servicios climáticos no dan pronósticos útiles por la baja densidad de estaciones [V: Gilles et al., 2023].
2. *Reglas fijas que no se adaptan a la zona.* CARAH opera con umbrales fijos y se generaliza mal entre zonas agroclimáticas [V: Yuan et al., 2026]. Regla CARAH [V: Wu et al., 2023]: periodo húmedo = HR > 90 %; inicio y grado de infección según duración del periodo húmedo y temperatura media durante él; sin infección si la media es < 7 °C o > 27 °C, infección leve entre 23 y 26 °C; una interrupción de hasta 3 h sigue contando como periodo continuo y una de más de 4 h lo termina. Yuan et al. (2026) citan HR > 90 % y 3–26 °C para la formación de esporangios (fuente secundaria).
3. *El inóculo y la humedad foliar no se miden.* Los sistemas de pronóstico suponen presencia constante del inóculo [V: Meno et al., 2023]; el modelo del reto no estima mojado de hoja ni lluvia (límite propio).
4. *Escasa evidencia andina de adopción de pronósticos.* No hay en Scopus (C2, C2b) estudios de adopción de alertas de rancha en Perú. Lo más cercano es Gilles et al. (2023) [V], sobre el Altiplano boliviano: los pronósticos de eventos severos (heladas, granizo) son menos accionables con el cultivo ya sembrado porque hay pocas formas de mitigarlos, y el pronóstico accionable es el de la fecha de siembra; los agricultores sí quieren pronósticos precisos. Se declara el vacío para Perú.

### 4. Cómo responde el producto (hipótesis a validar con métricas del propio modelo)
1. Entrada: GFS actual -> modelo de Kaggle -> HR y T horarias a 3 km.
2. Regla transparente por píxel, basada en CARAH [V: Wu et al., 2023]: periodos húmedos continuos con HR > 90 %, tolerando interrupciones de hasta 3 h, y temperatura media del periodo entre 7 y 27 °C. Salida: número de horas en periodo húmedo favorable en 24/48 h y nivel (bajo/medio/alto). Por la incertidumbre de la HR (ver sección 5) se muestra un nivel estricto (HR > 90 %) y uno con margen (umbral más bajo, a calibrar con el error propio del modelo) [S: diseño propio].
3. Mensaje por zona: "reforzar revisión del cultivo / considerar aplicación preventiva en las próximas 24 h". No se prometen dosis ni diagnóstico.
4. Límites visibles: sin lluvia, sin mojado de hoja, sin datos de campo.

### 5. Riesgos y cómo se tratan en el reporte
- La HR es la variable más difícil. En un pronóstico operativo en rejilla de 2.5 km, el error medio absoluto de HR fue 10.6–21.7 % y el RMSE 16.6–27.2 % según el plazo, con errores sobre todo aleatorios, y la proporción de pronósticos con HR ≥ 90 % cuando la observada era ≥ 90 % osciló entre 30.8 % y 74.1 %, decreciente con el plazo [V: Chen y Luo, 2025]. Con un umbral de 90 %, una HR pronosticada de 89 % frente a una observada de 91 % ya cambia la alerta [V: Chen y Luo, 2025, ejemplo]. Por eso el producto debe comunicar riesgo con margen, no una certeza. Tarea para Rol A/B: reportar el error del modelo en HR (y T) por hora.
- Transferencia: Wu et al. (2023) estudian Wuxi (Chongqing, China), altitudes de 139 a 2797 m; la Cordillera Blanca supera esos valores (el DEM llega a ~5 782 m, Kaggle Data). La regla es biológica, pero su validación local falta; se declara como límite.
- Los modelos de ML de la literatura usan más variables (presión, lluvia, radiación) y evalúan otras regiones [V: Yuan 2026; Touati 2026]; no se compara el accuracy propio con ellos.
- Touati et al. (2026) usa un conjunto de datos meteorológicos público, no andino; sirve solo como argumento de que la predicción desde clima evita la reactividad de las imágenes.

### 6. Referencias verificadas (APA 7, texto completo en `paper/`)

- Biri, B., Fininsa, C., Terefe, H., Bekeko, Z., Mohammed, A., Takele, K., & Teshome, G. (2026). Forecasting potato late blight (*Phytophthora infestans*) using weather-based models in major potato-growing regions of Ethiopia. *Journal of Phytopathology, 174*, e70257. https://doi.org/10.1111/jph.70257; usado para los efectos 1 y 3.
- Carhuancho Rodriguez, C. A. (2026). *Desarrollo de un modelo de predicción espaciotemporal de variables atmosféricas en zonas de glaciares usando redes neuronales artificiales* [Tesis de licenciatura, Pontificia Universidad Católica del Perú].
- Chen, L., & Luo, Z. (2025). Study on the ensemble forecast method for potato late blight based on the CARAH model. *Meteorological Applications, 32*, e70141. https://doi.org/10.1002/met.70141
- Gilles, J. L., García, M., Yucra, E. S., Quispe, R., Poma, A., Quispe, J. M., Rojas, K., & Cabrera, P. (2023). Validating local meteorological forecast knowledge in the Bolivian Altiplano: Moving toward the co-production of agricultural forecasts. *Climate and Development, 15*(4), 280–291. https://doi.org/10.1080/17565529.2022.2077692
- Hänchen, L., Potter, E., Klein, C., Calanca, P., Maussion, F., Gurgiser, W., & Wohlfahrt, G. (2025). A novel framework for analyzing rainy season dynamics in semi-arid environments: A case study in the Peruvian Rio Santa basin. *Hydrology and Earth System Sciences, 29*(12), 2727–2747. https://doi.org/10.5194/hess-29-2727-2025
- Hazra, J., & Padmanaban, M. (2023). Sustainable farming – A spatio-temporal adaptation of late blight disease prediction using multi-modal data. En *IGARSS 2023 – 2023 IEEE International Geoscience and Remote Sensing Symposium* (pp. 313–316). IEEE. https://doi.org/10.1109/IGARSS52108.2023.10282280
- Khadka, A., Wagnon, P., Brun, F., Shrestha, D., Lejeune, Y., & Arnaud, Y. (2022). Evaluation of ERA5-Land and HARv2 reanalysis data at high elevation in the Upper Dudh Koshi Basin (Everest Region, Nepal). *Journal of Applied Meteorology and Climatology, 61*(8), 931–954. https://doi.org/10.1175/JAMC-D-21-0091.1
- Klein, C., Potter, E. R., Zauner, C., Gurgiser, W., Cruz Encarnación, R., Cochachín Rapre, A., & Maussion, F. (2023). Farmers' first rain: Investigating dry season rainfall characteristics in the Peruvian Andes. *Environmental Research Communications, 5*(7), Article 071004. https://doi.org/10.1088/2515-7620/ace516
- Meno, L., Escuredo, O., Abuley, I. K., & Seijo, M. C. (2023). Predicting daily aerobiological risk level of potato late blight using C5.0 and random forest algorithms under field conditions. *Sensors, 23*(8), 3818. https://doi.org/10.3390/s23083818
- Nitha, V., Pramada, S. K., Praseed, N. S., & Sridhar, V. (2025). Performance evaluation of numerical weather prediction models in forecasting rainfall events in Kerala, India. *Atmosphere, 16*(4), Article 372. https://doi.org/10.3390/atmos16040372
- Pérez Barrera, W., Kawarazuka, N., Fonseca Martel, C., & Andrade-Piedra Naranjo, J. (2024). A decision support tool for potato late blight management: Assessing its usability for women farmers to achieve equitable impacts in the highlands of Peru. *NJAS: Impact in Agricultural and Life Sciences, 96*(1), Article 2385564. https://doi.org/10.1080/27685241.2024.2385564
- Perez, W., Forbes, G. A., Arias, R., Pradel, W., Kawarazuka, N., & Andrade-Piedra, J. (2022). Farmer perceptions related to potato production and late blight management in two communities in the Peruvian Andes. *Frontiers in Sustainable Food Systems, 6*, Article 873490. https://doi.org/10.3389/fsufs.2022.873490
- Touati, F. Z., Loukil, L., & Bekkouche, K. (2026). Early warning system for potato early and late blight prediction: A multi-model approach for weather data. *2026 International Conference on Cyber Management and Engineering (CyMaEn)*. https://doi.org/10.1109/CYMAEN69506.2026.11798468
- Wu, Q., Yang, Y.-Y., Andom, O., Li, Y.-L., Luo, Z.-Z., & Guo, A.-H. (2023). Effectiveness of potato late blight (Phytophthora infestans) forecast by meteorological estimation in mountainous terrain based on CARAH rules. *Fungal Biology, 127*(12), 1475–1483. https://doi.org/10.1016/j.funbio.2023.11.002
- Yuan, P., Xia, Y., Dong, M., He, C., Liu, D., Tan, Y., & Dong, S. (2026). PLB-GPT: Potato late blight prediction with generative pretrained transformer and optimizing. *Mathematics, 14*(2), 225. https://doi.org/10.3390/math14020225

### 6b. Origen geográfico de las fuentes (qué es del lugar de los datos y qué no)
| Fuente | Lugar del estudio | Cercanía a la Cordillera Blanca |
|---|---|---|
| Hänchen et al., 2025 | Cuenca del Río Santa, Perú | **Misma cuenca**; solo clima (estación lluviosa) |
| Klein et al., 2023 | Valle del Río Santa (Huaraz), Perú | **Misma cuenca y entre las dos cordilleras**; solo clima y calendario de siembra de agricultores de secano; no trata rancha |
| Pérez Barrera et al., 2024 | La Libertad y Pasco, Perú (2 925–3 371 m) | Andes peruanos; **no Áncash**; usabilidad de una herramienta de apoyo para rancha |
| Khadka et al., 2022 | Himalaya (Nepal) | Otra cordillera; solo respalda la necesidad de downscaling |
| Perez et al., 2022 | Pasco y Junín, Perú (2 422–4 209 m) | Mismos Andes peruanos; **sierra central, no Áncash**; manejo de la rancha por agricultores |
| Gilles et al., 2023 | Altiplano boliviano | Andes, otro país |
| Wu et al., 2023; Chen y Luo, 2025; Yuan et al., 2026 | China (Wu y Chen y Luo: Chongqing) | Otra región; aportan la regla CARAH y el error de HR |
| Meno et al., 2023 | A Limia, España | Otra región; manejo profiláctico semanal |
| Biri et al., 2026 | Etiopía | Otra región; contraste con modelos que usan lluvia |
| Touati et al., 2026 | Argelia (datos públicos) | Otra región; contraste con detección por imágenes |

Conclusión: la evidencia sobre la **decisión del agricultor** ya incluye Perú (Perez 2022) y el clima de la cuenca (Hänchen 2025); la validez de la **regla CARAH** en la Cordillera Blanca no tiene fuente local y queda declarada como límite. No se encontró en la búsqueda web ningún estudio sobre rancha en Áncash; falta confirmarlo en Scopus.

### 8. Veredicto de coherencia con el proyecto (tras leer los 14 PDF)
Coherente en lo esencial y con tres límites que se declaran:
1. **Variables:** la regla CARAH usa solo T y HR horarias [V: Wu 2023; Chen y Luo 2025], que son 2 de las 4 salidas del modelo. No requiere precipitación. Coherencia total con los datos del reto.
2. **Acción posible:** el cultivo ya sembrado se protege con fungicida [V: Meno 2023; Chen y Luo 2025], mientras que los pronósticos de helada/granizo son menos accionables con el cultivo creciendo [V: Gilles 2023]. Esto respalda elegir rancha sobre heladas, pero NO prueba que el productor peruano vaya a usar la alerta.
3. **Precisión:** la HR a 2.5 km operativa tiene error grande [V: Chen y Luo 2025]; no se puede prometer exactitud, solo riesgo con incertidumbre.
4. **Geografía:** ningún estudio verificado valida CARAH en los Andes peruanos. Wu (2023) y Chen y Luo (2025) son de Chongqing; Gilles (2023) es de Bolivia. Ningún estudio verificado cubre la Cordillera Blanca; vacío declarado.
5. **Fuera de lo respaldado:** Yuan (2026) y Touati (2026) son de apoyo contextual, no prueban eficacia en nuestro caso.

---

## D. Fuentes y matriz de afirmaciones

Las fichas completas están en `paper/fichas/` y el índice en `paper/INDICE.md`.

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
| 16 | Información de vendedores o experiencia propia; los hombres tienden a basar la primera aplicación en un calendario | Perez-2022 | PDF 1 y 9 |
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

### Afirmaciones que se apoyan en los datos de la competencia (no en papers)
| # | Afirmación | Fuente | Dónde |
|---|---|---|---|
| D1 | Zona del modelo: Cordillera Blanca, Áncash; hasta 20 °C de diferencia entre valle y nevado | Kaggle Overview | pestaña Overview |
| D2 | Objetivo = WRF v4.5 (AIRE-ANDINO); entrenamiento 18 feb–30 jun 2024; prueba 2 jul–4 ago 2024 | Kaggle Data | pestaña Data |
| D3 | DEM 115–5 782 m; T 272–296 K, HR 17–100 % según Kaggle (medido en `train.npz`: p1–p99 = 21,8–100 %) | Kaggle Data; `static.npz` | verificado en los archivos |
| D4 | GFS interpolado: aprox. 16 veces menos inicios CARAH que el WRF bajo 3 500 m | `analisis_datos_carah.py` | `07-resultados-analisis-datos.json` |
| D5 | Riesgo CARAH casi nulo sobre 4 500 m por frío (T media < 7 °C) | `analisis_datos_carah.py`; `train.npz` | `07-analisis-datos-competencia.md` sección 3 |

Sin respaldo académico (marcadas en los borradores): producto experimental de rancha de SENAMHI (Blitecast con GFS de 27 km; Boletín Agrometeorológico N.° 85, 25–28 mar 2024; fuente institucional no académica, verificada en el PDF); ventana fenológica de la papa en Áncash; cifra de pérdidas del proyecto (Biri 2026 solo cita una cifra secundaria de Etiopía); que el productor viva en la cuenca del Río Santa (la Cordillera Blanca sí viene de Kaggle). Los datos del reto (dominio, periodo, rangos) se citan de Kaggle Overview/Data, no de papers.


### Afirmaciones que se apoyan en el código y los resultados del equipo (7 dic 2026; no son papers)
| # | Afirmación | Fuente | Dónde |
|---|---|---|---|
| R1 | Modelo de Kaggle = ensemble de 36 U-Net y ConvLSTM, residuo sobre GFS interpolado, EMA 0,998, pérdida ponderada como la métrica | `train/experimentos.py`; `ronda13.sh`, `ronda14.sh`, `ronda16.sh` | código y comentarios |
| R2 | Leaderboard público: equipo en el puesto 49 de 78 con 0,49761; líder 0,53397; ~30 % del test | Kaggle, pestaña Leaderboard | consultado el 7 dic 2026, 17:10 (Lima) |
| R3 | Validación local: U-Net w96 media 0,3894 y ensemble 0,3973; 24 modelos 0,4010; con contexto 0,4027; starter 0,3377 | comentarios de `ronda6.sh`, `ronda12.sh`, `ronda17.sh`; salida de `starter_notebook.ipynb` | no recalculadas (`runs/` no está en el repo) |
| R4 | Puntajes de Kaggle: 0,49430 (12 modelos), 0,49574 (18), 0,49662 (27), 0,49700 (30), 0,49761 (36 con contexto) | comentarios de `ronda12.sh` a `ronda17.sh`; el último coincide con el leaderboard | R2 |
| R5 | Parámetros: starter 143 956 (0,58 MB, coincide con `models/modelo.pt` = 579 697 bytes); U-Net 4,4 / 7,8 / 17,5 / 31,0 M según ancho | conteo propio desde el código | el de los ensembles es estimación |
| R6 | El producto del repo carga la CNN del starter y falta `norm_stats.npz`; `ejemplo_producto.py` usa el modelo de relleno | `app/inferencia.py`, `app/ejemplo_producto.py`, `.gitignore` | leído el 7 dic |
| R7 | Altitud del píxel de cada pueblo (12 en `zonas.json`): Caraz 2 293, Yungay 2 952, Carhuaz 2 871, Marcará 2 882, Huari 3 095, Pomabamba 3 116, Huaraz 3 187, Chacas 3 347, Recuay 3 533, Catac 3 644, Chavín de Huántar 3 703 y Conococha 4 033 m | `app/zonas.json` y `static.npz` | cálculo propio |
| R8 | Línea base de decisión: POD 0,005 / 0,15 / 0,53 con HR > 90 / 85 / 80 % (FAR 0,73 / 0,72 / 0,83) | `verificacion_carah.py` | `07-resultados-verificacion-carah.json`, `07` sección 5 |
| R9 | `app/scripts/rancha.py` y `verificacion_carah.py` coinciden en 6 000 comparaciones (3 000 series aleatorias × 2 umbrales) | prueba propia | 7 dic |
| R10 | Doury et al. (2023): U-Net con predictores no espaciales en el cuello de botella; Climate Dynamics 60, 1751–1779 | artículo (springer.com, DOI 10.1007/s00382-022-06343-9) | consultado en línea el 7 dic; sin PDF en `paper/` |

Estado: las filas 1–25 y T1–T3 se verificaron contra el texto completo el 4–5 dic 2026 (auditoría en SDD sección 18), salvo las líneas sin respaldo académico. Conversión de página: Gilles = página del PDF + 278. Las filas R1–R10 se verificaron el 7 dic contra el repo y Kaggle; R10 no tiene PDF local.

---

## D2. Coherencia metodológica

Etiquetas: **[V]** verificado en texto completo o en los datos; **[T]** tesis de pregrado PUCP (documento académico, no indexado en Scopus/IEEE; se usa solo donde concuerda con los datos y con fuentes indexadas); **[A]** solo resumen leído (no se usa en entregables); **[S]** supuesto de diseño declarado.

### 1. Cadena de decisiones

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

### 2. Vacíos declarados
- La regla CARAH no está validada para Áncash (Wu et al. 2023 es de China). Se presenta como regla externa y se declara.
- No hay estudio de rancha en la Cordillera Blanca en Scopus ni IEEE (búsquedas del 5 dic 2026).
- El WRF es la referencia del reto, no una observación; sin estaciones no se puede medir el error real.
- Los datos de entrenamiento cubren febrero–junio; la demo de diciembre extrapola.
- El producto del repo aún no ejecuta el modelo de Kaggle (al 8 dic usa la CNN del starter y falta `norm_stats.npz`); hasta integrarlo, el eslabón 10 no llega al usuario y la regla 7d de las Bases no se cumple.
- El margen de HR del semáforo (85 %) es provisional; sobre el GFS interpolado produce 72 % de falsas alarmas (`07`, sección 5) y no se ha calibrado con el error del modelo.
- La validación local son 15 días de junio; la tabla pública de Kaggle usa ~30 % del test de julio–agosto. Ninguna de las dos mide el desempeño en diciembre.

### 3. Fuentes incorporadas el 5 dic 2026 (leídas en texto completo; indexación a nivel de revista en Scopus o IEEE Xplore, 2022–2026)
| Eslabón | Fuente | DOI | Archivo en `paper/` |
|---|---|---|---|
| 1 (usuario y decisión) | Pérez Barrera et al. (2024) | 10.1080/27685241.2024.2385564 | `PerezBarrera_2024_NJAS_DSS-usability-Peru.pdf` |
| 5 (por qué alta resolución) | Khadka et al. (2022) | 10.1175/JAMC-D-21-0091.1 | `Khadka_2022_JAMC_ERA5Land-HARv2-high-elevation.pdf` |
| 3 y 9 (regla sin validar localmente) | Hazra y Padmanaban (2023) | 10.1109/IGARSS52108.2023.10282280 | `Hazra_2023_IGARSS_late-blight-spatiotemporal.pdf` |
| 9 (evaluación) | Nitha et al. (2025) | 10.3390/atmos16040372 | `Nitha_2025_Atmosphere_NWP-rainfall-verification-Kerala.pdf` |

Contexto: Perez et al. (2022) y Pérez Barrera et al. (2024) son de Andes peruanos fuera de Áncash; Klein et al. (2023) y Hänchen et al. (2025) son del Río Santa pero tratan clima, no rancha. Esa brecha sigue declarada.

### 4. Regla de uso de la tesis
La tesis se cita como Carhuancho Rodriguez (2026). Solo se usan afirmaciones [T] que (a) concuerdan con los datos de la competencia o con una fuente indexada y (b) llevan página. Se citan como tesis de pregrado, no como evidencia indexada.

---

## D3. Recomendaciones para los demás roles

Cada recomendación indica de dónde sale. Fuentes en `paper/INDICE.md`; datos propios en `07-analisis-datos-competencia.md`. Lo que no tiene fuente va marcado como [S] (supuesto de diseño).

### Rol A - Modelo (Álvaro)
1. **Línea base que hay que superar.** Al interpolar GFS a la malla del WRF salen aprox. 16 veces menos inicios CARAH que en el WRF bajo 3 500 m (`analisis_datos_carah.py`). Si el modelo no mejora ese número, el producto no aporta frente a GFS interpolado.
2. **Medir por la decisión, no solo por RMSE.** Reporta aciertos, fallos y falsas alarmas de los inicios CARAH, con POD, FAR y CSI (Nitha et al., 2025, p. 7).
3. **Reportar por rango de altitud.** El error suele crecer en la montaña central (Carhuancho Rodriguez, 2026, pp. 74, 77) y los reanálisis fallan en procesos locales en terreno complejo (Khadka et al., 2022, p. 931). Separa errores bajo 3 500 m, entre 3 500 y 4 000 m y sobre 4 000 m; el riesgo de rancha se concentra bajo 4 000 m.
4. **Cuidar la HR alta.** CARAH usa HR > 90 %; Khadka et al. (2022, p. 940) reportan sobreestimación leve de la HR en reanálisis (Himalaya, otra cordillera). En los datos del reto, el sesgo medio del GFS interpolado respecto del WRF cambia de signo con la altitud (cálculo propio sobre `train.npz`: +3,0 puntos bajo 3 500 m; −1,6 entre 4 000 y 4 500 m; −4,4 sobre 4 500 m). Revisa el sesgo del modelo por rango de altitud cerca de 90 %.
5. **Declarar los límites del entrenamiento.** Solo cubre del 18 feb al 30 jun 2024 y tiene 13 vacíos; no incluye otros años ni anomalías de El Niño/La Niña (Carhuancho Rodriguez, 2026, p. 79). La demo de diciembre extrapola.
6. **Medir tamaño y tiempo de inferencia de su propio modelo.** No se citan las cifras de la tesis (13 MB; 0,08 s por día): su Tabla 16 y su texto no coinciden (2.306 GB frente a 31.306 GB, pp. 75–76). Reporta tus mediciones y el hardware.
7. **Reportar el error por plazo.** La habilidad cae del día 1 al día 3 (Nitha et al., 2025, p. 10).

8. **Medir el ensemble por la decisión (7 dic).** `python verificacion_carah.py ..\..\Data ..\runs\<ensemble>\val_pred.npy` entrega POD, FAR y CSI por banda y por umbral de HR (90, 85, 80 %). La línea base GFS interpolado es POD 0,005, FAR 0,73 y CSI 0,005 con HR > 90 % (`07`, sección 5). Si el modelo no sube el POD de forma clara, el producto no mejora la alerta aunque suba el puntaje de Kaggle.
9. **Declarar qué entra en la submission final.** El repo no registra el resultado de pseudo-etiquetado (`ronda15.sh`) ni del contexto espacial (`ronda17.sh`). Si la submission usa pseudo-etiquetas de las entradas del test, la regla 7d solo permite la data oficial (esas entradas lo son) pero conviene dejarlo escrito en el reporte y en el notebook, por si la organización pide reproducirla (Bases 7e).
10. **Entregar números para el reporte:** tiempo de inferencia de 24 h con el ensemble y hardware, tamaño total de pesos y suma de `minutes` del entrenamiento (`runs/*/metrics.json`).

### Rol B - Puente de datos (Giovanni)
1. Entrega HR y T horarias continuas: CARAH tolera interrupciones de hasta 3 h y termina con más de 4 h (Wu et al., 2023, p. 1477); un vacío en la serie cambia el resultado.
2. Convierte T de K a °C y recorta HR a 0–100 % antes de aplicar la regla (CARAH trabaja en °C).
3. Usa la misma malla y orden de filas que el reto (X con fila 0 al norte; Y y DEM con fila 0 al sur).
4. Usa el mismo modelo de Kaggle en el producto (Bases 7d). **Bloqueante al 8 dic (sigue abierto tras el commit 89635de):** `app/inferencia.py` carga la CNN del starter (`models/modelo.pt`, 0,58 MB); el ensemble de Kaggle (36 redes, `train/experimentos.py`) tiene otra arquitectura, otro preprocesamiento (ventanas con horas futuras, residuo sobre el GFS interpolado) y exporta `model.pt`, `stats.npz` y `config.json` por corrida. `app/ejemplo_producto.py` ya llama a `predict_pronostico`, pero este usa `_StarterNet`.
5. Falta `models/norm_stats.npz` (el patrón `*.npz` de `.gitignore` lo excluye) y los pesos del ensemble pesan del orden de 2 GB (estimación): enlace de Drive o Hugging Face y nota en `models/README.md`. Si el tiempo no alcanza, evaluar un subconjunto pequeño del ensemble, pero entonces ese subconjunto debe ser también el de una submission de Kaggle.
6. `app/gfs_forecast.py` pide solo 2 horas pasadas por defecto; los modelos con ventana de 7 horas (t-3 a t+3) necesitan 3 pasadas y 3 futuras, y donde falta una hora `windows()` repite la hora t. Ajusta `past_hours` y reproduce `windows()` con el mismo criterio.
7. `submission_notebook.ipynb` ya existe pero está en modo `prueba`; falta correrlo en modo final con los `config.json` de Álvaro y el CSV de referencia. `requirements.txt` ya incluye `fastapi`, `uvicorn` y `httpx2` (confirmar que este último instala y se usa). Pendientes: enlace a los pesos y `norm_stats.npz`.

### Rol C - Producto (Santiago)
1. **La salida es una decisión.** "¿Aplicar fungicida en los próximos días?" con semáforo, no mapas de HR. Los agricultores deciden por experiencia y aplican de menos o de más (Pérez Barrera et al., 2024, p. 22).
2. **Diseñar para baja alfabetización.** El analfabetismo, sobre todo en mayores de 50, limita las herramientas (Pérez Barrera et al., 2024, p. 18); usa íconos, colores y mensajes muy cortos.
3. **No asumir uso avanzado del celular.** Lo usan sobre todo para llamadas (Pérez Barrera et al., 2024, p. 19); la versión digital se entendió mejor que la de tarjeta. Diseña una pantalla simple y un mensaje corto.
4. **Variables de usuario.** La herramienta evaluada combina resistencia del cultivar, días de lluvia y fecha de la última aplicación (Pérez Barrera et al., 2024, p. 18). Para tu pantalla, pedir variedad y fecha de la última aplicación es [S]; es difícil de combinar para algunos usuarios, así que pruébalo con pocas opciones.
5. **Mostrar la limitación.** El modelo no predice lluvia y CARAH no está validada en Áncash; dilo en la pantalla. Una regla fija mejora con ajuste local (Hazra y Padmanaban, 2023, p. 315).
6. **Zona de uso.** El riesgo se concentra bajo 4 000 m; sobre ese nivel la T media suele ser < 7 °C y la regla casi no marca infección. Los pueblos de `app/zonas.json` caen a 2 293 m (Caraz), 2 871 m (Carhuaz), 3 644 m (Catac) y 4 033 m (Conococha): los dos últimos tienen entre 2,4 y 5,5 veces menos inicios CARAH que las zonas bajas, y el texto verde debe decir "frío", no "sin humedad" (ya lo hace `MOTIVOS` en la API).
8. **Margen de HR.** El 85 % de `app/scripts/rancha.py` es provisional (el propio código lo dice). Sobre el GFS interpolado da 72 % de falsas alarmas; recalíbralo con `verificacion_carah.py` sobre `val_pred.npy` y no lo presentes como calibrado.
9. **Ventana desde "ahora".** `evaluar()` corta el periodo húmedo en el borde de la ventana de 24/48 h; un episodio que empieza a las 22 h se cuenta incompleto. Considera mostrar "episodio en curso" o extender la ventana 6 h como solo cálculo.
7. **Época de la demo.** En diciembre ya es época de lluvias (Klein et al., 2023, p. 2; Hänchen et al., 2025, p. 2728).

### Todos - Qué no afirmar
- No digas que hay estudios de rancha en la Cordillera Blanca: no los encontré en Scopus ni IEEE.
- No presentes el WRF como observación ni el error medido contra WRF como error real.
- No uses cifras de pérdidas de cultivo sin fuente verificada.
- No cites la tesis como evidencia indexada; es una tesis de pregrado PUCP.
- Kaggle pide citar el artículo de datos publicado si se usan los datos fuera de la competencia.

---

## E. Límites y lo que no se pudo hacer

- No se contactó a productores ni expertos: no hay entrevistas; la decisión se fundamenta en literatura (2022–2027, Scopus/IEEE) y en los datos del reto.
- Ninguna fuente verificada valida CARAH en los Andes peruanos ni mide ahorro de fungicida en la zona; por eso el producto no promete ahorro, dosis ni diagnóstico.
- Que el productor viva en la cuenca del Río Santa es un supuesto [S]; la Cordillera Blanca viene de Kaggle.
- SENAMHI ya publica un producto experimental de rancha (Blitecast, GFS de 27 km; boletín N.° 85, 2024): fuente institucional, se cita solo como antecedente. Umbrales de INIA: sin fuente; no se usan.
- El producto del repo aún no ejecuta el modelo de Kaggle (ver aviso en sección G). El margen de HR de 85 % es provisional.
- Eficiencia computacional: la tesis de Carhuancho (2026) reporta 13 MB y 0,08 s frente al WRF (Tabla 16, p. 75), pero su texto difiere (p. 76: 31.306 GB); no se usa. El tiempo de inferencia es el que mida el equipo con su propio modelo.

---

## F. Coherencia con los datos de la competencia

**Fuentes:** `D:\hack-ai\Data\{train,test,static}.npz` y Kaggle (Overview y Data, leídas el 5 dic 2026). **Regla:** CARAH, Tabla 2 de Wu et al. (2023, p. 1477). **Código:** `analisis_datos_carah.py` (solo numpy; resultados en `07-resultados-analisis-datos.json`).

### 1. Qué contienen los datos (Kaggle Data; verificado en los archivos)
| Elemento | Valor |
|---|---|
| Entrada X | GFS, (2935, 17, 13, 4) = RH, T(K), U, V; 0,25° (~27 km) |
| Objetivo Y | WRF v4.5 (AIRE-ANDINO), (2935, 70, 35, 4); 3 km; fila 0 = sur |
| Dominio WRF | lat -10,264 a -8,403; lon -78,033 a -77,104 (Cordillera Blanca, Áncash) |
| Periodo de entrenamiento | 18 feb a 30 jun 2024 (2 935 h; 14 bloques de horas consecutivas por 13 huecos) |
| Test | 2 jul a 4 ago 2024 (792 h; se evalúan 264) |
| DEM | 115 a 5 782 m; mediana 3 756 m; 75 % de píxeles por encima de 2 900 m |
| HR del objetivo | percentiles 1–99: 22 a 100 %; mediana 77 %; 23 % de las horas-píxel con HR > 90 % |

### 2. Prueba de coherencia: ¿la regla CARAH tiene señal en estos datos?
Se aplicó la regla CARAH al objetivo WRF (periodo húmedo con HR > 90 %, interrupciones ≤ 3 h, T media del periodo, duración mínima de la Tabla 2 para infección leve) y al GFS interpolado bilinealmente a la grilla de 3 km (la alternativa sin modelo). Solo bloques de ≥ 24 h consecutivas (120,8 días).

| Banda de altitud | Píxeles | Inicios de infección leve por píxel-día, WRF | Ídem, GFS interpolado | Horas en episodio por píxel-día, WRF | Ídem, GFS |
|---|---|---|---|---|---|
| < 3 500 m | 1 011 | 0,082 | 0,005 | 1,45 | 0,08 |
| 3 500–4 000 m | 436 | 0,034 | 0,006 | 0,77 | 0,10 |
| 4 000–4 500 m | 669 | 0,015 | 0,004 | 0,37 | 0,07 |
| > 4 500 m | 334 | 0,005 | 0,002 | 0,12 | 0,03 |

Otras medidas (todo el dominio): error medio absoluto del GFS interpolado frente al WRF de 11,1 % en HR y 2,76 °C en T; correlación espacial de las horas en episodio WRF vs GFS = 0,22.

### 3. Lectura (qué sí y qué no se puede afirmar)
- **Sí:** con la data del reto, el GFS interpolado casi no ve los periodos húmedos favorables que contiene el WRF (aprox. 16 veces menos inicios y aprox. 18 veces menos horas bajo 3 500 m). Eso motiva convertir el GFS en mapas de 3 km para esta decisión; no prueba que el modelo del equipo cierre esa brecha (hay que medirlo con la línea base).
- **Sí:** el riesgo se concentra en zonas bajas y medias. Sobre 4 000 m la T media del periodo suele ser < 7 °C y la regla no marca infección (T media del WRF: 6,4 °C entre 4 000 y 4 500 m y 3,7 °C sobre 4 500 m; en esas bandas 61 % y 84 % de las horas-píxel están bajo 7 °C). El producto debe decir "sin riesgo CARAH por frío" y no "sin humedad".
- **Sí:** el ciclo diario es marcado (hora de Lima): la fracción de horas con HR > 90 % es ~34 % a medianoche y ~9 % a mediodía; baja de 35 % en marzo a 11 % en junio.
- **No:** esto no valida el modelo del equipo ni la regla en campo. El WRF no es una observación; los valores son la señal que el modelo debe reproducir, no el riesgo real.
- **No:** el periodo es feb–jun (fin de lluvias y secas). Septiembre–enero no está en los datos.
- **No:** los inicios son raros (1 por cada 12 píxeles-día bajo 3 500 m); la alerta será de baja frecuencia y conviene reportar recall de episodios y no solo error medio.
- **Tarea para Rol A/B (métrica propuesta):** sobre las últimas dos semanas de junio (corte temporal sugerido por Kaggle), calcular con `analisis_datos_carah.py` los inicios y horas en episodio del modelo contra el WRF y contra el GFS interpolado; reportar el cociente.

### 4. Decisiones de diseño derivadas
1. El producto muestra por píxel las horas en periodo húmedo favorable en 24 y 48 h y distingue "bajo por frío" de "bajo por sequedad".
2. Nivel estricto (HR > 90 %) y nivel con margen: el margen se calibra con el error de HR del modelo contra el WRF por hora del día y altitud (tarea de Rol A).
3. El texto del video no promete ahorro de fungicida ni exactitud en campo; la cifra del demo es la comparación modelo vs GFS interpolado, rotulada como análisis propio con datos de entrenamiento.

### 5. Línea base en términos de decisión: POD, FAR y CSI (cálculo propio, 7 dic 2026)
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

---

## G. Reporte del producto (borrador)

> Actualizado el 7 dic 2026 tras revisar todo el repositorio. La pregunta 1 ya se redactó con lo que hay en `train/` y en el leaderboard público de Kaggle; falta que Rol A confirme la submission final y que Rol A/B midan el tiempo de inferencia. Las cifras marcadas [COMPLETAR] las aporta el equipo. Cada cita de literatura está respaldada por un PDF en `product/paper/`; las cifras del modelo salen del código y de los comentarios de `train/ronda*.sh`, no de papers. No hubo contacto con usuarios reales; se declara en la pregunta 6.
>
> **Estado de integración al 8 dic, 07:00 (no copiar al reporte final; resolver antes del cierre):** el commit 89635de (Giovanni y Santiago) conectó el pipeline GFS → `predict_pronostico` → `prediccion.npz` → API y agregó `train/submission_notebook.ipynb`, pero el modelo del producto sigue siendo la CNN del starter (`models/modelo.pt`, 0,58 MB; `app/inferencia.py` define `_StarterNet`) y `models/norm_stats.npz` sigue sin estar en el repo. El notebook arranca en `MODO = "prueba"` (U-Net pequeña, 1 época) y en modo final exige los `config.json` de Álvaro (`CONFIGS_FINALES` vacío). Mientras no se integre el ensemble, las frases "mismo modelo de Kaggle" de las preguntas 1 y 5 y del guion no son ciertas, y la regla 7d de las Bases descalifica si el núcleo del producto no es el modelo de la competencia.

### 1. ¿Qué modelo o arquitectura usaron?
Fuente: `train/experimentos.py`, `train/gbm.py`, `train/ronda3.sh` a `ronda17.sh`, `train/starter_notebook.ipynb` y el leaderboard público de Kaggle (consultado el 7 dic 2026, 17:10 hora de Lima). Las cifras de validación salen de los comentarios de los scripts: la carpeta `runs/` no está en el repo y no se pudieron recalcular. Rol A debe confirmarlas y declarar cuáles son las 2 submissions finales.

**Modelo.** Promedio simple (ensemble) de 36 redes entrenadas con todo `train.npz` (12 configuraciones × 3 semillas; submission `full_big36_ctx`). Cada red recibe el GFS de varias horas, normalizado e interpolado bilinealmente a la grilla de 70×35, junto con 5 mapas del relieve (DEM, dos pendientes, latitud y longitud), 8 mapas aprendidos y la hora UTC (seno y coseno). Es una U-Net de 3 niveles; la hora entra por un MLP al cuello de botella, como en el emulador de modelo regional de Doury et al. (2023), y la red predice el residuo sobre el GFS interpolado. Variantes del ensemble: anchos de 48 a 128 canales, ventanas de 3, 5 y 7 horas (incluye horas futuras del pronóstico), regularización por *weight decay*, una ConvLSTM sobre la ventana temporal y un codificador del GFS completo de 17×13 inyectado en el cuello (`--ctx`). Entrenamiento: pérdida MSE ponderada como la métrica (RMSE dividido por el de la climatología), promedio móvil exponencial de pesos (EMA 0,998), 40 épocas con corte en la 21 (una variante corta en la 26), validación temporal con las últimas dos semanas de junio de 2024 y semillas fijas con modo determinista.

| | |
|---|---|
| Arquitectura | Ensemble de 36 modelos (U-Net y ConvLSTM+U-Net), residuo sobre GFS interpolado, EMA, pérdida alineada con la métrica |
| Parámetros / tamaño de los pesos | Conteo desde el código (sin `--ctx`): U-Net de 4,4 M (ancho 48), 7,8 M (64), 17,5 M (96) y 31,0 M (128); ConvLSTM de 4,5 M. El ensemble suma unos 0,5 mil millones de parámetros, cerca de 2 GB en float32 (estimación propia; el starter sí se verificó: 143 956 parámetros = 0,58 MB). Supera los 100 MB de GitHub: hace falta enlace de Drive o Hugging Face (`models/README.md`) |
| Score en el leaderboard público | 0,49761 (puesto 49 de 78 equipos, 16 envíos; el líder tiene 0,53397). Es ~30 % del test; el puntaje final usa el otro 70 % |
| Score en tu validación local | U-Net de ancho 96, media de 3 semillas: 0,3894; ensemble de sus 3 semillas: 0,3973; ensemble de 24 modelos: 0,4010; con el codificador de contexto (`big24_ctx`): 0,4027. CNN del starter: 0,3377 (salida del notebook) |
| Tiempo de inferencia (24 horas de pronóstico) y hardware | [COMPLETAR por Rol A/B: no hay ninguna medición en el repo] |

**Qué dicen los resultados (lectura técnica).**
- Lo que más sumó fue reducir la varianza: EMA y ensembles (comentarios de `ronda11.sh`). En Kaggle, agregar configuraciones distintas aunque fueran algo peores mejoró el puntaje: 0,49430 (12 modelos) → 0,49574 (18) → 0,49662 (27) → 0,49700 (30, con 3 ConvLSTM) → 0,49761 (36, con contexto). Es el comportamiento esperado de un promedio de errores poco correlacionados; la ganancia por paso es de 0,0004 a 0,0014.
- Dos ideas aportaron poco: la ventana temporal más larga no mejoró el modelo individual (`ronda9.sh`: "no ayudó"; se conservó solo para dar diversidad al ensemble) y el contexto global como vector bajó el RMSE de HR cerca de 3 % (`ronda17.sh`) pero sumó solo 0,0017 en validación (0,4010 → 0,4027) y 0,0006 en Kaggle.
- Los scripts de pseudo-etiquetado (`ronda15.sh`) y de contexto espacial (`ronda17.sh`) existen, pero el repo no registra su resultado; no se declaran.
- Las cifras de validación y las de Kaggle no son comparables entre sí: la validación son 15 días de junio dentro de la misma estación del entrenamiento y el test es julio–agosto (otra estación), y la métrica divide por el RMSE de la climatología de cada partición.
- Distancia al líder: 0,036 puntos (0,534 − 0,498) en la tabla pública. El propio equipo atribuye el techo al sobreajuste (`ronda11.sh`).
- Fuente de la arquitectura: Doury et al. (2023), *Climate Dynamics*, 60, 1751–1779, https://doi.org/10.1007/s00382-022-06343-9 (U-Net con red densa de predictores no espaciales en el cuello de botella; verificado en el artículo y en una revisión posterior). Sha et al. (2020) y las demás referencias de `docs-general/estado-del-arte-modelos.md` no se re-verificaron aquí.

### 2. ¿Para quién es y qué problema le resuelve?
Para el productor de papa de la Cordillera Blanca (Áncash), la zona que cubre el modelo del reto (Kaggle, Overview). Hoy decide cuándo proteger su cultivo de la rancha (*Phytophthora infestans*) sin datos de humedad y temperatura a escala de su valle: el manejo convencional es la aplicación profiláctica semanal de fungicida (Meno et al., 2023, p. 1) o la reacción cuando los síntomas ya son visibles, lo que hace reactivos a los sistemas basados en imágenes (Touati et al., 2026, p. 1). El pronóstico global entrega una sola cifra por celda de ~27 km (*El reto*), y en montaña la topografía compleja y el clima vertical dificultan el monitoreo (Wu et al., 2023, p. 1476); estimar la humedad desde una estación base la subestima en condiciones húmedas porque la estación no representa al campo (Wu et al., 2023, p. 1479).

En el Perú, los agricultores encuestados en Pasco y Junín aplican cerca de una vez por semana, con 11–20 aplicaciones por temporada en Paucartambo (Perez et al., 2022, PDF p. 9), y se informan sobre todo con vendedores de agroquímicos o por experiencia (p. 1); no son datos de Áncash. Con el producto, cada mañana ve para su zona cuántas horas de las próximas 24 y 48 h cumplen la condición de infección de la regla CARAH (periodo húmedo continuo con HR > 90 % y temperatura media entre 7 y 27 °C; Wu et al., 2023, p. 1477) y decide si revisa el cultivo o programa una aplicación preventiva. La decisión es accionable con el cultivo ya sembrado, a diferencia de los pronósticos de helada o granizo, que son menos accionables porque hay pocas formas de mitigarlos (Gilles et al., 2023, p. 285, Altiplano boliviano). En La Libertad y Pasco el promedio es de 15 aplicaciones por campaña y la decisión se toma por experiencia, con sobre o sub-aplicación (Pérez Barrera et al., 2024, pp. 12, 22); además, el analfabetismo y el uso del celular casi solo para llamadas obligan a una salida muy simple (pp. 18–19).

### 3. ¿Cuál es la propuesta de valor del producto?
Pasar de aplicar por calendario o por síntomas a decidir según el riesgo de infección de su propio valle, con 3 km de resolución en vez de 27 km. Cuantificación (análisis propio con `train.npz`, ver `07-analisis-datos-competencia.md`): bajo 3 500 m, el WRF contiene 0,082 inicios de infección leve CARAH por píxel-día y el GFS interpolado solo 0,005 (aprox. 16 veces menos; 5,7 veces entre 3 500 y 4 000 m); sobre 4 500 m domina el frío (T media del WRF < 7 °C en 84 % de las horas) y la regla casi no marca riesgo (0,005 inicios por píxel-día). Medido por la decisión (ventanas de 24 h por píxel, verdad = WRF; `verificacion_carah.py`, 116 días de train): el GFS interpolado con HR > 90 % detecta 0,5 % de las ventanas con infección leve del WRF; si se baja el umbral a 85 % detecta 15 % y a 80 % 53 %, pero con 72 % y 83 % de falsas alarmas. Esa es la línea base que el modelo debe superar; su cifra, [COMPLETAR por Rol A con `val_pred.npy`]. Tiempo de inferencia 24 h: [COMPLETAR por Rol A/B]. Todo es un contraste contra el WRF, no contra el campo. No se promete un ahorro de fungicida: ninguna fuente verificada lo mide en los Andes peruanos.

### 4. ¿Por qué tu producto es diferente a algo usual?
Una app de clima común muestra temperatura y humedad; este producto traduce los mapas del modelo en una decisión con una regla publicada y transparente (CARAH, Wu et al., 2023, p. 1477) y no en un mapa que el productor debe interpretar. Además trata la incertidumbre: en un pronóstico operativo de 2.5 km el error medio de la humedad fue de 10.6 % a 21.7 % (Chen y Luo, 2025, p. 7), por lo que el producto muestra un nivel estricto (HR > 90 %) y uno con margen (HR > 85 %, valor provisional en `app/scripts/rancha.py`), en lugar de una certeza. La diferencia propuesta es la escala de 3 km por zona y que el cálculo sale del modelo de downscaling del equipo. Antecedente institucional: SENAMHI publica un producto experimental de rancha basado en Blitecast (Krause et al., 1975) con el GFS de 27 km, en mapas a 4 días (Boletín Agrometeorológico N.° 85, 25–28 mar 2024; el caso mostrado es Junín y Áncash no figura en ese boletín). No lo comparamos con métricas: es una fuente institucional no académica y no hay evaluación publicada. La diferencia propuesta frente a él es la regla CARAH (horas continuas HR > 90 % con temperatura) y la escala de 3 km.

### 5. ¿Cómo usa el producto la salida de tu modelo?
1. **Entrada:** `app/gfs_forecast.py` descarga el pronóstico GFS vigente de Open-Meteo (HR, T, U, V; grilla de 17×13 puntos, ~27 km, horario; 48 h por defecto y 2 horas pasadas) y lo guarda en caché, porque el plan gratuito limita las llamadas (cada descarga completa cuesta ~221 de las 5 000 por hora) y el GFS se actualiza 4 veces al día (*El reto*; docstring de `gfs_forecast.py`).
2. **Modelo:** las ventanas de horas pasan por `app/inferencia.py::predict(Xw, times)` (contrato en `CONTRATO.md`) y salen mapas de 70×35 (3 km) de HR, T, U y V, que se guardan en `app/salidas/prediccion.npz`. Falta integrar el modelo de Kaggle (ver el aviso al inicio).
3. **Regla de riesgo:** `app/scripts/rancha.py` aplica CARAH (nivel leve) a la serie horaria de cada píxel: periodos con HR > 90 % (se une un corte de hasta 3 h), temperatura media entre 7 y 27 °C y duración mínima según la Tabla 2 de Wu et al. (2023, p. 1477). Solo usa T y HR horarias, que son salidas del modelo. Dos niveles: estricto (HR > 90 %) y con margen (HR > 85 %, provisional), por la incertidumbre de HR (Chen y Luo, 2025, p. 7). Se verificó que `rancha.py` y `verificacion_carah.py` dan el mismo resultado en 6 000 comparaciones (3 000 series aleatorias × 2 umbrales).
4. **Salida:** la API (`app/api/main.py`: `/api/rancha`, `/api/rancha/mapa`) entrega por pueblo y por píxel un semáforo (rojo: riesgo con HR > 90 %; amarillo: solo con margen; verde: sin riesgo y el motivo: frío, calor, aire seco o humedad corta), las horas favorables en 24 y 48 h y la hora de inicio. El frontend React tiene tres pantallas: "Mi alerta" (por defecto: elegir pueblo, semáforo grande, íconos y frases cortas; no pide la ubicación y recuerda el pueblo en el celular), "Mapa" con el riesgo por píxel y "Vista técnica". Hay 12 pueblos (`app/zonas.json`); altitud del píxel del modelo: Caraz 2 293, Yungay 2 952, Carhuaz 2 871, Marcará 2 882, Huari 3 095, Pomabamba 3 116, Huaraz 3 187, Chacas 3 347, Recuay 3 533, Catac 3 644, Chavín de Huántar 3 703 y Conococha 4 033 m. "Mi alerta" incluye un desplegable "Ver detalles" con las horas por umbral y los rangos de humedad y temperatura. La API recalcula `prediccion.npz` sola cada 3 horas (descarga el GFS con caché y corre el modelo; se desactiva con `ACTUALIZAR_AUTOMATICO=0`), y si falla conserva el pronóstico anterior.
5. **Herramientas alrededor:** al 7 dic el repo no incluye LLM, traducción ni otras fuentes de datos; el valor agregado es la regla CARAH, el semáforo y el mapa. No se agrega precipitación ni humedad de hoja: el modelo no las predice (ver pregunta 6). [Rol C: actualizar esta línea si se suma algo antes del cierre.]

### 6. Limitaciones y próximos pasos
- **El modelo imita a WRF, no a estaciones:** el objetivo de entrenamiento son simulaciones WRF v4.5 de AIRE-ANDINO (Kaggle, Data); nuestro error de HR se mide contra WRF, no contra el campo.
- **Periodo de entrenamiento corto:** 18 feb–30 jun 2024 con huecos de datos (Kaggle, Data); el modelo no vio septiembre a enero. El demo con GFS actual puede estar fuera de lo aprendido.
- **Sin precipitación ni mojado de hoja:** el modelo no los predice; la rancha también depende del inóculo, que los pronósticos suelen suponer constante (Meno et al., 2023, p. 1).
- **Alerta de baja frecuencia:** en los datos, los inicios CARAH son raros (aprox. 8 % de los píxeles-día bajo 3 500 m y menos en altura); se reporta la detección de episodios y no solo el error medio.
- **Humedad relativa incierta:** con umbral de 90 %, un error pequeño cambia la alerta (Chen y Luo, 2025, p. 7). Error propio del modelo en HR: [COMPLETAR por Rol A]. Zonas y horas donde el modelo es menos fiable: [COMPLETAR por Rol A con su validación].
- **Regla sin validar localmente:** una regla fija de rancha mejoró de 55 % a 77 % de exactitud al ajustarse con datos de campo en la India (Hazra y Padmanaban, 2023, p. 315); sin observaciones en Áncash no podemos ajustar CARAH.
- **Evidencia local limitada:** las fuentes sobre manejo de rancha en el Perú son de la sierra central, no de Áncash (Perez et al., 2022); la lluvia de la cuenca del Río Santa se concentra de septiembre a abril (Hänchen et al., 2025, p. 2728). Ninguna fuente verificada valida CARAH en la Cordillera Blanca.
- **Regla no validada en los Andes:** CARAH se evaluó en Wuxi, Chongqing (139–2797 m; Wu et al., 2023, p. 1476). No hay estudio verificado en el Perú; las alertas no son diagnóstico ni dosis.
- **Sin usuarios reales:** no se pudo entrevistar a productores; la decisión se fundamenta en literatura (Meno 2023; Wu 2023; Gilles 2023).
- **Brecha entre la métrica de Kaggle y la decisión:** el modelo se optimiza con MSE normalizado, que tiende a suavizar valores extremos; la regla CARAH depende de superar 90 % de HR durante horas seguidas. Es una hipótesis [S] que se mide con POD, FAR y CSI de los episodios (`verificacion_carah.py`), no con RMSE. Hasta tener esa cifra no se afirma que el modelo mejora la alerta.
- **Zonas poco informativas:** Catac (3 644 m) y Conococha (4 033 m) están en las bandas donde el WRF tiene 2,4 y 5,5 veces menos inicios CARAH que bajo 3 500 m (0,034 y 0,015 frente a 0,082 por píxel-día); sus alertas serán casi siempre verdes y la causa dominante, frío.
- **Ventana de 24/48 h desde "ahora":** un periodo húmedo que cruza el final de la ventana se evalúa cortado, y las horas finales del pronóstico no tienen las horas futuras que ven varios modelos del ensemble (`windows()` repite la hora t cuando falta; `make_windows` del producto ahora usa la hora t de la misma forma que el starter); el efecto no está medido.
- **Cambio de estación:** el entrenamiento llega al 30 jun 2024 y el demo corre en diciembre (lluvias; Hänchen et al., 2025, p. 2728); la tabla pública de Kaggle ya muestra el efecto de pasar de feb–jun al test de jul–ago (0,498 en Kaggle frente a 0,39–0,40 en validación; no son comparables).
- **Próximos pasos:** calibrar umbral y margen con estaciones de SENAMHI/INIA; añadir humedad de hoja y precipitación de otra fuente en el producto; pronóstico probabilístico por conjuntos: en Chongqing, los cuantiles máximos del pronóstico por conjuntos superaron al pronóstico de control y mejoraron el índice TS del momento de infección en 92.7 % a 1–3 días y 34.6 % a 4–10 días frente al control (Chen y Luo, 2025, p. 1); mensajes en quechua y español.

#### Referencias (APA 7)
Ver sección 6 de `02-arbol-problema-usuario.md` y las fichas en `paper/fichas/` (páginas de la revista en cada ficha).

---

## H. README (borrador)

> Plantilla para el `README.md` del repositorio. Lo marcado [COMPLETAR] depende de Rol B/C (instalación, ejecución) o del equipo. Regla: sin claves de API en el código.

### Qué hace y para quién
Convierte el pronóstico global GFS (~27 km) en mapas de 3 km de humedad relativa y temperatura con nuestro modelo de downscaling, y los usa para decirle al **productor de papa de la Cordillera Blanca (Áncash)** cuántas horas de las próximas 24 y 48 h cumplen la condición de infección de la rancha, según la regla CARAH (periodo húmedo continuo con HR > 90 % y temperatura media de 7 a 27 °C). Con eso decide si revisa el cultivo o programa una aplicación preventiva. Base académica y límites en `REPORTE_PRODUCTO.md`.

**No es** un diagnóstico, ni indica dosis, ni predice lluvia o mojado de hoja.

### Video pitch
[COMPLETAR: link, máx. 5 min]

### Integrantes
Equipo `Debí Tirar Más Prompts` (nombre idéntico al de Kaggle y el formulario).
- Álvaro, Rol A, modelo ([@homew0rk79](https://github.com/homew0rk79))
- Giovanni, Rol B, puente modelo-producto ([@YoshiproRTX](https://github.com/YoshiproRTX))
- Santiago, Rol C, producto ([@sy11219](https://github.com/sy11219))
- Jorge Chamorro, Rol D, usuario y narrativa ([@darkJCdark](https://github.com/darkJCdark))
[COMPLETAR: apellidos de Álvaro, Giovanni y Santiago, tal como figuran en el formulario]

### Cómo ejecutarlo en local (pocos pasos)
Pasos tomados de `app/frontend/README.md` y `CONTRATO.md`; deben probarse en una máquina limpia (tarea de Rol B, lun 7 dic).
1. `git clone https://github.com/homew0rk79/DtMP-hackaton` y `cd DtMP-hackaton` [COMPLETAR: confirmar la URL final del repo público; el plan del equipo menciona `DtMP`].
2. Datos: baja `static.npz` de la pestaña *Data* de la competencia de Kaggle a `data/` (la licencia de la data es CC BY-NC-SA 4.0: no se redistribuye y el uso es no comercial; `data/` está en `.gitignore`).
3. Entorno: `python -m venv .venv`, activarlo y `pip install -r requirements.txt` [COMPLETAR: versión de Python]. `requirements.txt` ya incluye `fastapi`, `uvicorn` y `httpx2` con versiones mínimas [COMPLETAR por Rol B: confirmar que `httpx2` e instalación limpia funcionan; no se verificó].
4. Pesos: `models/` [COMPLETAR: `modelo.pt` de hoy es la CNN del starter (0,58 MB); el ensemble de Kaggle pesa del orden de 2 GB (estimación) y requiere enlace de Drive o Hugging Face; falta `norm_stats.npz`].
5. Pronóstico y modelo: `python app/ejemplo_producto.py --horas 48` descarga el GFS de Open-Meteo (con caché; no requiere clave en el plan gratis) y escribe `app/salidas/prediccion.npz`.
6. Interfaz: `cd app/frontend && npm install && npm run build` (Node.js LTS), y desde la raíz `uvicorn app.api.main:app`; abre http://127.0.0.1:8000. Para desarrollo, `npm run dev` en `app/frontend` abre http://localhost:5173.
El pronóstico se cachea 1–6 h para no pasar los límites de Open-Meteo (5 000 llamadas/h; una descarga completa cuesta ~221).

### Cómo usa el modelo (resumen)
GFS actual (Open-Meteo) -> `app/inferencia.py` con los pesos de `models/` -> mapas 70×35 de RH, T, U, V a 3 km (`app/salidas/prediccion.npz`) -> regla CARAH por píxel (`app/scripts/rancha.py`) -> semáforo por pueblo y mapa (`app/api/main.py` y `app/frontend/`). Deben ser los mismos pesos de la submission final de Kaggle (regla 7d); al 7 dic todavía no lo son (ver `03-borrador-REPORTE_PRODUCTO.md`, aviso inicial).

### Reproducibilidad
- `train/submission_notebook.ipynb` existe desde el commit 287892f, pero arranca en `MODO = "prueba"` (U-Net pequeña, 1 época), fija el runner en la revisión `20edd08` y en modo final exige los `config.json` de Álvaro (`CONFIGS_FINALES`) y el CSV de Kaggle como referencia. Debe correrse en modo final y guardarse con salidas [COMPLETAR por Rol A/B].
- Semillas fijas y modo determinista ya están en `train/experimentos.py` (`--seed`, `--seeds`; `CUBLAS_WORKSPACE_CONFIG`). Rutas relativas a la raíz del repo.
- Tiempo de reproducción: cada corrida guarda `minutes` en `runs/<nombre>/metrics.json`; sumar las de las 36 corridas del ensemble final y declarar si cabe en una GPU T4 de Kaggle o Colab (requisito del reto) [COMPLETAR por Rol A].

### Limitaciones
Ver `REPORTE_PRODUCTO.md`, pregunta 6.

### Referencias
Ver `REPORTE_PRODUCTO.md`. Los PDF de `product/paper/` son de uso interno y no deben subirse al repositorio público (derechos de las editoriales).

---

## I. Guion del video (borrador)

Meta: 4:45. Cifras marcadas [COMPLETAR] las da el equipo; no inventar números.

| Tiempo | Imagen | Texto (hablado) |
|---|---|---|
| 0:00–0:25 | Mapa de la Cordillera Blanca (mapa propio, sin fotos con derechos); una sola diapositiva | "En la Cordillera Blanca, a la misma hora puede haber hasta 20 °C de diferencia entre un valle y un nevado (Kaggle, Overview), pero el pronóstico global da una sola cifra para 27 km. Para un productor de papa, eso dificulta decidir cuándo proteger su cultivo." |
| 0:25–1:05 | Diapositiva 2: el problema | "La rancha ataca cuando hay horas continuas de humedad sobre 90 % con temperaturas templadas (Wu et al., 2023, p. 1477). Hoy el manejo convencional es aplicar fungicida cada semana (Meno et al., 2023, p. 1) o reaccionar cuando ya hay síntomas (Touati et al., 2026, p. 1). Falta la humedad a escala de su zona." |
| 1:05–1:50 | Demo: abrir la app, mapa de 3 km vs 27 km | "Nuestro modelo convierte el GFS de Open-Meteo en mapas de 3 km de humedad y temperatura en [COMPLETAR] segundos en [COMPLETAR hardware]. En los datos de entrenamiento, el GFS interpolado casi no ve los periodos húmedos favorables que sí aparecen en la simulación WRF: unas 16 veces menos inicios bajo 3 500 m, y con la regla de 90 % acierta apenas 0,5 % de las ventanas de 24 h con infección (análisis propio con los datos de entrenamiento). Con nuestro modelo: [COMPLETAR: POD y FAR de `verificacion_carah.py` sobre la validación]." |
| 1:50–3:20 | Demo principal: zona del productor -> horas favorables 24 y 48 h -> nivel estricto y con margen | "Cada mañana ve cuántas horas cumplen la regla CARAH en su zona y decide si revisa o programa una aplicación preventiva. [Mostrar dos zonas con resultados distintos que existan ese día en la app, p. ej. Caraz (2 293 m) frente a Conococha (4 033 m, donde domina el frío). No ensayar con un caso inventado.]" |
| 3:20–3:55 | Diapositiva: límites | "Esto no es diagnóstico ni dosis. No predice lluvia ni mojado de hoja. La humedad es la variable más incierta: en pronósticos operativos el error medio llega a 10–22 % (Chen y Luo, 2025, p. 7), por eso mostramos un margen. Aún no validamos con productores." |
| 3:55–4:25 | Diapositiva: cómo funciona / reproducibilidad | "Mismo modelo que subimos a Kaggle, entrenado solo con la data oficial; el repo trae notebook reproducible y se ejecuta en pocos pasos." |
| 4:25–4:45 | Cierre | "Con más tiempo: calibrar con estaciones de SENAMHI e INIA, sumar precipitación y mensajes en quechua." |

Verificar antes de grabar: que cada cifra del guion venga de `REPORTE_PRODUCTO.md`; que el demo use el pronóstico GFS actual (regla 7d de las Bases); que el video sea ≤ 5:00.
Añadido el 7 dic: si se menciona el puntaje de Kaggle, usar solo el final (el público es ~30 % del test y hoy es 0,49761, puesto 49). No decir "mismo modelo que Kaggle" hasta que `app/inferencia.py` cargue el ensemble final. No mostrar el semáforo del margen (85 %) como "calibrado": es provisional.

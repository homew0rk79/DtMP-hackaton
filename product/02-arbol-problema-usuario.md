# 02 - Usuario, decisión y árbol de problemas (v0.1, decidido por el investigador)

Convención de evidencia: [V] = verificado en texto completo (PDF en `paper/`); [S] = supuesto de diseño sin fuente académica aún. Ventana de fuentes: 2022–2027.

## 1. Decisión de diseño
- **Usuario concreto:** productor/a de papa de la Cordillera Blanca, Áncash [V: la zona del modelo es la Cordillera Blanca, dominio WRF lat -10,26 a -8,40 y lon -78,03 a -77,10 (Kaggle, Overview y Data)]. Que cultive papa en esa zona es [S]: las fuentes peruanas verificadas sobre el manejo de la rancha son de la sierra central (Pasco y Junín; Perez et al., 2022), no de Áncash. La Cordillera Blanca drena al Río Santa, cuenca de la que sí hay estudio de lluvias (Hänchen et al., 2025).
- **Decisión real (cada mañana, horizonte 24–48 h):** ¿hay horas con condiciones favorables a la infección por *Phytophthora infestans* en mi zona y debo programar o adelantar una aplicación preventiva de fungicida / revisar el cultivo?
- **Por qué rancha y no heladas:** el repo oficial ya trae un ejemplo de alerta de heladas (`app/ejemplo_producto.py`) y *El reto* lista heladas como idea (diap. 8); rancha usa las mismas variables del modelo (HR y T horarias) y diferencia el producto (Originalidad, 10 pts). El demo en diciembre cae dentro de la estación lluviosa de la cuenca del Río Santa, que concentra la precipitación entre septiembre y abril [V: Hänchen et al., 2025, p. 2728]; la ventana fenológica de la papa en Áncash sigue siendo [S].

## 2. Coherencia con los datos de la competencia
| Elemento del reto | Evidencia | Uso en el producto |
|---|---|---|
| Entrada GFS 17×13 (~27 km), horaria, vía Open-Meteo | `app/gfs_forecast.py` (HOURLY = T, HR, viento) | pronóstico actual 48 h |
| Salida del modelo: mapas 70×35 (3 km) de `RH, T, U, V` | `README.md` | HR y T horarias por píxel |
| Dominio y periodo de datos | Kaggle Data: entrenamiento 18 feb–30 jun 2024 (2,935 h, con huecos); prueba 2 jul–4 ago 2024; WRF v4.5 de AIRE-ANDINO como objetivo | el modelo no vio sep–ene; el demo en diciembre extrapola de estación |
| Rangos del objetivo | Kaggle Data: HR 17–100 %, T 272–296 K (-1 a 23 °C), percentiles 1–99 | el límite superior de 27 °C de CARAH casi no se activa; el inferior de 7 °C sí excluye las zonas altas y frías |
| Sin precipitación en el modelo | `El reto`; README | la alerta NO usa lluvia; se declara como límite |
| Producto debe usar el modelo de Kaggle tal cual | Bases v1.2, regla 7d | conteo de horas favorables sobre la salida del modelo |

Resultado de la prueba de coherencia con los datos: ver `07-analisis-datos-competencia.md` (GFS interpolado vs WRF con la regla CARAH; aprox. 16 veces menos inicios bajo 3 500 m, 5,7 veces entre 3 500 y 4 000 m y 3,8 veces entre 4 000 y 4 500 m; el riesgo se concentra bajo 4 000 m).

## 3. Árbol de problemas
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

## 4. Cómo responde el producto (hipótesis a validar con métricas del propio modelo)
1. Entrada: GFS actual -> modelo de Kaggle -> HR y T horarias a 3 km.
2. Regla transparente por píxel, basada en CARAH [V: Wu et al., 2023]: periodos húmedos continuos con HR > 90 %, tolerando interrupciones de hasta 3 h, y temperatura media del periodo entre 7 y 27 °C. Salida: número de horas en periodo húmedo favorable en 24/48 h y nivel (bajo/medio/alto). Por la incertidumbre de la HR (ver sección 5) se muestra un nivel estricto (HR > 90 %) y uno con margen (umbral más bajo, a calibrar con el error propio del modelo) [S: diseño propio].
3. Mensaje por zona: "reforzar revisión del cultivo / considerar aplicación preventiva en las próximas 24 h". No se prometen dosis ni diagnóstico.
4. Límites visibles: sin lluvia, sin mojado de hoja, sin datos de campo.

## 5. Riesgos y cómo se tratan en el reporte
- La HR es la variable más difícil. En un pronóstico operativo en rejilla de 2.5 km, el error medio absoluto de HR fue 10.6–21.7 % y el RMSE 16.6–27.2 % según el plazo, con errores sobre todo aleatorios, y la proporción de pronósticos con HR ≥ 90 % cuando la observada era ≥ 90 % osciló entre 30.8 % y 74.1 %, decreciente con el plazo [V: Chen y Luo, 2025]. Con un umbral de 90 %, una HR pronosticada de 89 % frente a una observada de 91 % ya cambia la alerta [V: Chen y Luo, 2025, ejemplo]. Por eso el producto debe comunicar riesgo con margen, no una certeza. Tarea para Rol A/B: reportar el error del modelo en HR (y T) por hora.
- Transferencia: Wu et al. (2023) estudian Wuxi (Chongqing, China), altitudes de 139 a 2797 m; la Cordillera Blanca supera esos valores (el DEM llega a ~5 782 m, Kaggle Data). La regla es biológica, pero su validación local falta; se declara como límite.
- Los modelos de ML de la literatura usan más variables (presión, lluvia, radiación) y evalúan otras regiones [V: Yuan 2026; Touati 2026]; no se compara el accuracy propio con ellos.
- Touati et al. (2026) usa un conjunto de datos meteorológicos público, no andino; sirve solo como argumento de que la predicción desde clima evita la reactividad de las imágenes.

## 6. Referencias verificadas (APA 7, texto completo en `paper/`)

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

## 6b. Origen geográfico de las fuentes (qué es del lugar de los datos y qué no)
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

## 8. Veredicto de coherencia con el proyecto (tras leer los 14 PDF)
Coherente en lo esencial y con tres límites que se declaran:
1. **Variables:** la regla CARAH usa solo T y HR horarias [V: Wu 2023; Chen y Luo 2025], que son 2 de las 4 salidas del modelo. No requiere precipitación. Coherencia total con los datos del reto.
2. **Acción posible:** el cultivo ya sembrado se protege con fungicida [V: Meno 2023; Chen y Luo 2025], mientras que los pronósticos de helada/granizo son menos accionables con el cultivo creciendo [V: Gilles 2023]. Esto respalda elegir rancha sobre heladas, pero NO prueba que el productor peruano vaya a usar la alerta.
3. **Precisión:** la HR a 2.5 km operativa tiene error grande [V: Chen y Luo 2025]; no se puede prometer exactitud, solo riesgo con incertidumbre.
4. **Geografía:** ningún estudio verificado valida CARAH en los Andes peruanos. Wu (2023) y Chen y Luo (2025) son de Chongqing; Gilles (2023) es de Bolivia. Ningún estudio verificado cubre la Cordillera Blanca; vacío declarado.
5. **Fuera de lo respaldado:** Yuan (2026) y Touati (2026) son de apoyo contextual, no prueban eficacia en nuestro caso.

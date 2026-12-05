# Reporte del producto - Debí Tirar Más Prompts - BORRADOR de Rol D (preguntas 1, 2, 3, 4, 5 y 6)

> La pregunta 1 es de Rol A/B/C: aquí solo hay una estructura con campos vacíos, sin datos inventados. La 5 está redactada con el código de `app/` y se ajusta cuando haya modelo. Las cifras marcadas [COMPLETAR] las aporta el equipo. Cada cita está respaldada por un PDF en `product/paper/` (ver `02-arbol-problema-usuario.md`). No hubo contacto con usuarios reales; se declara en la pregunta 6.

## 1. ¿Qué modelo o arquitectura usaron? (estructura; datos de Rol A/B/C)
[COMPLETAR por Rol A/B: arquitectura, entradas (ventana t-2..t del GFS de 17×13 con RH, T, U, V, relieve y variables extra), función de pérdida y corte temporal de validación. Ningún dato se escribe hasta que exista el modelo; el repo aún no tiene pesos.]

| | |
|---|---|
| Arquitectura | [COMPLETAR] |
| Parámetros / tamaño de los pesos | [COMPLETAR] |
| Score en el leaderboard público | [COMPLETAR] |
| Score en tu validación local | [COMPLETAR] |
| Tiempo de inferencia (24 horas de pronóstico) y hardware | [COMPLETAR] |

## 2. ¿Para quién es y qué problema le resuelve?
Para el productor de papa de la Cordillera Blanca (Áncash), la zona que cubre el modelo del reto (Kaggle, Overview). Hoy decide cuándo proteger su cultivo de la rancha (*Phytophthora infestans*) sin datos de humedad y temperatura a escala de su valle: el manejo convencional es la aplicación profiláctica semanal de fungicida (Meno et al., 2023, p. 1) o la reacción cuando los síntomas ya son visibles, lo que hace reactivos a los sistemas basados en imágenes (Touati et al., 2026, p. 1). El pronóstico global entrega una sola cifra por celda de ~27 km (*El reto*), y en montaña la topografía compleja y el clima vertical dificultan el monitoreo (Wu et al., 2023, p. 1476); estimar la humedad desde una estación base la subestima en condiciones húmedas porque la estación no representa al campo (Wu et al., 2023, p. 1479).

En el Perú, los agricultores encuestados en Pasco y Junín aplican cerca de una vez por semana, con 11–20 aplicaciones por temporada en Paucartambo (Perez et al., 2022, PDF p. 9), y se informan sobre todo con vendedores de agroquímicos o por experiencia (p. 1); no son datos de Áncash. Con el producto, cada mañana ve para su zona cuántas horas de las próximas 24 y 48 h cumplen la condición de infección de la regla CARAH (periodo húmedo continuo con HR > 90 % y temperatura media entre 7 y 27 °C; Wu et al., 2023, p. 1477) y decide si revisa el cultivo o programa una aplicación preventiva. La decisión es accionable con el cultivo ya sembrado, a diferencia de los pronósticos de helada o granizo, que son menos accionables porque hay pocas formas de mitigarlos (Gilles et al., 2023, p. 285, Altiplano boliviano). En La Libertad y Pasco el promedio es de 15 aplicaciones por campaña y la decisión se toma por experiencia, con sobre o sub-aplicación (Pérez Barrera et al., 2024, pp. 12, 22); además, el analfabetismo y el uso del celular casi solo para llamadas obligan a una salida muy simple (pp. 18–19).

## 3. ¿Cuál es la propuesta de valor del producto?
Pasar de aplicar por calendario o por síntomas a decidir según el riesgo de infección de su propio valle, con 3 km de resolución en vez de 27 km. Cuantificación (análisis propio con `train.npz`, ver `07-analisis-datos-competencia.md`): bajo 3 500 m, el WRF contiene 0,082 inicios de infección leve CARAH por píxel-día y el GFS interpolado solo 0,005 (aprox. 16 veces menos; 5,7 veces entre 3 500 y 4 000 m); sobre 4 500 m domina el frío (T media del WRF < 7 °C en 84 % de las horas) y la regla casi no marca riesgo (0,005 inicios por píxel-día). Tiempo de inferencia 24 h: [COMPLETAR por Rol A/B]. Es un contraste contra el WRF, no contra el campo. No se promete un ahorro de fungicida: ninguna fuente verificada lo mide en los Andes peruanos.

## 4. ¿Por qué tu producto es diferente a algo usual?
Una app de clima común muestra temperatura y humedad; este producto traduce los mapas del modelo en una decisión con una regla publicada y transparente (CARAH, Wu et al., 2023, p. 1477) y no en un mapa que el productor debe interpretar. Además trata la incertidumbre: en un pronóstico operativo de 2.5 km el error medio de la humedad fue de 10.6 % a 21.7 % (Chen y Luo, 2025, p. 7), por lo que el producto muestra un nivel estricto (HR > 90 %) y uno con margen, en lugar de una certeza. La diferencia propuesta es la escala de 3 km por zona y que el cálculo sale del modelo de downscaling del equipo. Antecedente institucional: SENAMHI publica un producto experimental de rancha basado en Blitecast (Krause et al., 1975) con el GFS de 27 km, en mapas a 4 días (Boletín Agrometeorológico N.° 85, 25–28 mar 2024; el caso mostrado es Junín y Áncash no figura en ese boletín). No lo comparamos con métricas: es una fuente institucional no académica y no hay evaluación publicada. La diferencia propuesta frente a él es la regla CARAH (horas continuas HR > 90 % con temperatura) y la escala de 3 km.

## 5. ¿Cómo usa el producto la salida de tu modelo?
1. **Entrada:** `app/gfs_forecast.py` descarga el pronóstico GFS vigente de Open-Meteo (HR, T, U, V; grilla de 17×13 puntos, ~27 km, horario) y lo guarda en caché, porque el plan gratuito limita las llamadas y el GFS se actualiza 4 veces al día (*El reto*; docstring de `gfs_forecast.py`).
2. **Modelo:** las ventanas t-2..t pasan por el mismo modelo del Kaggle (regla 7d de las bases) y salen mapas de 70×35 (3 km) de HR, T, U y V.
3. **Regla de riesgo:** el producto calcula, por píxel y para las próximas 24 y 48 h, los periodos continuos con HR > 90 % (se permiten interrupciones de hasta 3 h) y temperatura media entre 7 y 27 °C, según CARAH (Wu et al., 2023, p. 1477). Solo usa T y HR horarias, que son salidas del modelo. Se muestran dos niveles, estricto (HR > 90 %) y con margen, por la incertidumbre de HR (Chen y Luo, 2025, p. 7).
4. **Salida:** un mapa del valle con las horas favorables a la rancha y un mensaje corto para decidir si revisar el cultivo o aplicar de forma preventiva.
5. **Herramientas alrededor:** [COMPLETAR por Rol B/C: interfaz, mapa, LLM o traducción si se usan, y qué aporta cada una]. No se agrega precipitación ni humedad de hoja: el modelo no las predice (ver pregunta 6).

## 6. Limitaciones y próximos pasos
- **El modelo imita a WRF, no a estaciones:** el objetivo de entrenamiento son simulaciones WRF v4.5 de AIRE-ANDINO (Kaggle, Data); nuestro error de HR se mide contra WRF, no contra el campo.
- **Periodo de entrenamiento corto:** 18 feb–30 jun 2024 con huecos de datos (Kaggle, Data); el modelo no vio septiembre a enero. El demo con GFS actual puede estar fuera de lo aprendido.
- **Sin precipitación ni mojado de hoja:** el modelo no los predice; la rancha también depende del inóculo, que los pronósticos suelen suponer constante (Meno et al., 2023, p. 1).
- **Alerta de baja frecuencia:** en los datos, los inicios CARAH son raros (aprox. 8 % de los píxeles-día bajo 3 500 m y menos en altura); se reporta la detección de episodios y no solo el error medio.
- **Humedad relativa incierta:** con umbral de 90 %, un error pequeño cambia la alerta (Chen y Luo, 2025, p. 7). Error propio del modelo en HR: [COMPLETAR por Rol A]. Zonas y horas donde el modelo es menos fiable: [COMPLETAR por Rol A con su validación].
- **Regla sin validar localmente:** una regla fija de rancha mejoró de 55 % a 77 % de exactitud al ajustarse con datos de campo en la India (Hazra y Padmanaban, 2023, p. 315); sin observaciones en Áncash no podemos ajustar CARAH.
- **Evidencia local limitada:** las fuentes sobre manejo de rancha en el Perú son de la sierra central, no de Áncash (Perez et al., 2022); la lluvia de la cuenca del Río Santa se concentra de septiembre a abril (Hänchen et al., 2025, p. 2728). Ninguna fuente verificada valida CARAH en la Cordillera Blanca.
- **Regla no validada en los Andes:** CARAH se evaluó en Wuxi, Chongqing (139–2797 m; Wu et al., 2023, p. 1476). No hay estudio verificado en el Perú; las alertas no son diagnóstico ni dosis.
- **Sin usuarios reales:** no se pudo entrevistar a productores; la decisión se fundamenta en literatura (Meno 2023; Wu 2023; Gilles 2023).
- **Próximos pasos:** calibrar umbral y margen con estaciones de SENAMHI/INIA; añadir humedad de hoja y precipitación de otra fuente en el producto; pronóstico probabilístico por conjuntos: en Chongqing, los cuantiles máximos del pronóstico por conjuntos superaron al pronóstico de control y mejoraron el índice TS del momento de infección en 92.7 % a 1–3 días y 34.6 % a 4–10 días frente al control (Chen y Luo, 2025, p. 1); mensajes en quechua y español.

### Referencias (APA 7)
Ver sección 6 de `02-arbol-problema-usuario.md` y las fichas en `paper/fichas/` (páginas de la revista en cada ficha).

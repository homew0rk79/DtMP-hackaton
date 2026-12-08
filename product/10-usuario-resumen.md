# 10 - El usuario: quién es, qué decide y por qué (documento único)

Etiquetas: [V] verificado en texto completo de un PDF de `paper/` (Scopus o IEEE, 2022–2027) o en Kaggle/archivos de `D:\hack-ai\Data`; [S] supuesto de diseño sin fuente académica. Detalle y páginas: `02-arbol-problema-usuario.md`, `06-matriz-afirmaciones.md`, `paper/fichas/`.

## 1. Quién es
Productor de papa de la Cordillera Blanca, Áncash.
- La zona es la del reto: el modelo cubre la Cordillera Blanca (lat -10,26 a -8,40; lon -78,03 a -77,10) [V: Kaggle Overview y Data].
- Que cultive papa en esa zona es una decisión de diseño [S]; que viva en la cuenca del Río Santa también [S].
- En el valle del Río Santa la agricultura es sobre todo de secano y la estación lluviosa va de mediados de septiembre u octubre a mayo o junio [V: Klein et al., 2023, p. 2]. Eso ubica al usuario, pero no prueba que cultive papa.
- No inventamos un perfil (edad, tamaño de parcela, acceso a internet). No hubo entrevistas ni contacto con usuarios; se declara como límite.

## 2. Qué decide hoy y qué decidiría con el producto
| | Hoy | Con el producto |
|---|---|---|
| Decisión | Cuándo proteger el cultivo de la rancha (*Phytophthora infestans*) | Cada mañana, a 24–48 h: ¿hay horas favorables a la infección en mi zona? ¿reviso el cultivo o programo una aplicación preventiva? |
| Información | El manejo convencional es la aplicación profiláctica semanal de fungicida [V: Meno et al., 2023, p. 1]; o se reacciona cuando hay síntomas, y los sistemas por imágenes son reactivos [V: Touati et al., 2026, p. 1]. Los productores aplican sin un sistema de apoyo a la decisión confiable [V: Biri et al., 2026, p. 1]. En los Andes peruanos aplican en promedio 15 veces por campaña y deciden por experiencia, con sobre o sub-aplicación [V: Pérez Barrera et al., 2024, pp. 12, 22] | Horas del día en que se cumple la regla CARAH, por zona de 3 km: HR > 90 %, T media del periodo entre 7 y 27 °C, interrupciones ≤ 3 h, duración mínima según temperatura [V: Wu et al., 2023, p. 1477] |

## 3. Por qué es un problema real (árbol resumido)
**Problema central:** decide cuándo proteger el cultivo sin información de humedad y temperatura a escala de su valle.
- **Efectos:** gasto y contaminación por aplicar por calendario [V: Meno, p. 1; Biri, p. 1]; detección tardía [V: Touati, p. 1]; pérdidas de rendimiento por la enfermedad (la cifra de 30–100 % de Biri, p. 2, es de Etiopía y secundaria; **no la usamos**).
- **Causas:** (1) el pronóstico global es grueso: una cifra por ~27 km, mientras en la Cordillera Blanca puede haber hasta 20 °C de diferencia entre un valle y un nevado a la misma hora [V: Kaggle Overview]; en montaña, el monitoreo es difícil por topografía compleja y clima vertical [V: Wu, p. 1476] y la HR estimada desde una estación base se subestima en condiciones húmedas [V: Wu, p. 1479]; (2) reglas fijas que no se adaptan a la zona [V: Yuan et al., 2026, p. 3]; (3) los pronósticos suponen inóculo constante y no miden mojado de hoja [V: Meno, p. 1]; (4) falta evidencia de adopción de alertas de rancha en Perú; lo más cercano es Gilles et al. (2023, p. 285) en el Altiplano boliviano.

## 4. Por qué la rancha y no las heladas
Las heladas son el ejemplo del repo. La rancha usa las mismas variables del modelo (HR y T horarias), diferencia el producto y la decisión es accionable con el cultivo sembrado; los pronósticos de eventos severos como heladas y granizo son menos accionables porque hay pocas formas de mitigarlos [V: Gilles et al., 2023, p. 285].

## 5. Qué dicen los datos de la competencia sobre este usuario (cálculo propio, `07-analisis-datos-competencia.md`)
- Bajo 3 500 m, el WRF contiene 0,082 inicios de infección leve por píxel-día; el GFS interpolado, 0,005 (aprox. 16 veces menos; la brecha baja a 5,7 veces entre 3 500 y 4 000 m). Por eso el modelo puede aportar a esta decisión, si cierra esa brecha.
- Sobre 4 000 m, la T media suele ser < 7 °C y la regla casi no marca infección: el producto debe decir "sin riesgo por frío".
- El riesgo sigue un ciclo diario (más alto de noche y madrugada) y baja de marzo a junio.
- Datos: entrenamiento 18 feb–30 jun 2024; el objetivo es el modelo WRF, no estaciones [V: Kaggle Data].
- Como decisión, el GFS interpolado con HR > 90 % acierta 0,5 % de las ventanas de 24 h con infección del WRF (POD 0,005; con 85 % sube a 0,15 pero con 72 % de falsas alarmas; `07`, sección 5). El POD del modelo del equipo está por medir.
- La app tiene 12 pueblos, de 2 293 m (Caraz) a 4 033 m (Conococha), según el píxel del modelo; Conococha y los de más de 3 600 m tendrán alertas verdes casi siempre, por frío.

## 5b. Qué exige el diseño del producto (fuentes)
- Salida simple y visual: el analfabetismo, sobre todo en mayores de 50 años, limita las herramientas, y el celular se usa sobre todo para llamadas [V: Pérez Barrera et al., 2024, pp. 18-19].
- Los reanálisis sobreestiman un poco la HR y no captan procesos locales en terreno complejo; se recomienda downscaling [V: Khadka et al., 2022, pp. 931, 940].
- Evaluación por decisión: aciertos, fallos y falsas alarmas (POD, FAR, CSI) [V: Nitha et al., 2025, p. 7].

## 6. Qué no sabemos (límites declarados)
- No hay estudio verificado que valide CARAH en los Andes peruanos: Wu (2023) y Chen y Luo (2025) son de Chongqing, China (139–2 797 m).
- El modelo no vio septiembre a enero; el demo de diciembre extrapola.
- No predecimos lluvia ni mojado de hoja; el error de HR es la mayor incertidumbre (en un pronóstico operativo de 2,5 km, el MAE fue 10,6–21,7 % [V: Chen y Luo, 2025, p. 7]).
- Una regla fija de rancha mejoró de 55 % a 77 % de exactitud al ajustarse con datos de campo en la India [V: Hazra y Padmanaban, 2023, p. 315]; sin observaciones en Áncash no podemos ajustar CARAH.
- No hay estudio de rancha en la Cordillera Blanca en Scopus ni IEEE (búsquedas del 5 dic 2026).
- No prometemos ahorro de fungicida, dosis ni diagnóstico.

## 7. Dónde está cada cosa
| Tema | Archivo |
|---|---|
| Este resumen | `10-usuario-resumen.md` |
| Cadena metodológica decisión -> evaluación | `08-coherencia-metodologica.md` |
| Recomendaciones para Rol A, B y C | `09-recomendaciones-para-el-equipo.md` |
| Usuario, decisión, árbol completo, referencias APA | `02-arbol-problema-usuario.md` |
| Respuestas listas para el reporte (preguntas 2, 3, 4, 6) | `03-borrador-REPORTE_PRODUCTO.md` |
| Cada afirmación -> ficha -> página | `06-matriz-afirmaciones.md` |
| Fuentes (PDF y fichas con DOI) | `paper/` |
| Coherencia con los datos | `07-analisis-datos-competencia.md` |
| Procedimiento para rehacerlo todo | `00-SDD-investigacion-rol-D.md` sección 0 |

# Guion para leer y grabar el video (5 min) - versión final, 8 dic 2026, 23:05 (repo en f003353)

**Duración:** unas 648 palabras habladas (contando una variante de "SI VES"). A 150 palabras por minuto son unos 4:19 de lectura; con los clics de la demo (30 a 40 segundos) quedas cerca de 5:00. **Mide la primera toma.** Si pasas de 5:00, habla un poco más rápido en los bloques 1 y 2, que son los menos importantes; no recortes el bloque 7 (límites) ni la frase sobre las diferencias del notebook.

**Prototipo en pantalla:** la app está visible durante la mayor parte del video: Mapa en el bloque 3, "Mi alerta" y "Mapa" en los bloques 4 a 7. Solo las diapositivas 1 y 2 (apertura y problema, 1 minuto) van sin la app.

**Cámara:** apareces en una esquina. Mira a la cámara en la apertura, en los límites y en el cierre; mira la pantalla durante la demo. Habla en "nosotros": el video es del equipo y tú lo presentas. Cada término técnico va con una frase simple al lado.

**Cómo leer este guion.** Cada bloque tiene:
- **HACER:** qué presionar o mostrar.
- **DECIR:** el texto en voz alta.
- **SI VES:** qué decir según lo que muestre la app ese día (no sé qué color saldrá; léelo de la pantalla, no lo inventes).
- **PARA TI:** qué significa esa parte y de dónde sale la cifra, por si te preguntan.

---

## Antes de grabar (fuera de cámara)

1. Pesos: ya tienes `D:\hack-ai\resultados\full_big36_ctx_pack.tgz`. Extráelo con la raíz del repo como carpeta actual: `cd D:\hack-ai\DtMP-hackaton` y `tar -xzf "D:\hack-ai\resultados\full_big36_ctx_pack.tgz"`. Comprueba `Test-Path runs/full_big36_ctx/members.json` = `True`. (Evita otro `git pull` antes de grabar.)
2. Genera el pronóstico: `python app/ejemplo_producto.py --ensemble runs/full_big36_ctx/members.json --horas 50`. Tarda unos 7 minutos en CPU: hazlo antes de grabar.
3. `cd app/frontend`, `npm install`, `npm run build`; luego en la raíz: `$env:ACTUALIZAR_AUTOMATICO = "0"` y `python -m uvicorn app.api.main:app`. Con eso el pronóstico queda fijo mientras grabas.
4. Comprueba en el navegador: `http://127.0.0.1:8000/api/estado` debe decir `"hay_prediccion": true` y `"modelo": "full_big36_ctx"`. `http://127.0.0.1:8000/api/rancha/mapa` debe cargar y decir `horas_analizadas: 48`.
5. Abre `http://127.0.0.1:8000`. Arriba debe verse "Pronóstico 3 km · Cordillera Blanca" y dos pestañas: **Mi alerta** y **Mapa**.
6. Ensaya la demo una vez, sin grabar, y anota qué color y cuántas horas salen en Caraz y en Conococha.
7. Si algún paso del README falló, avísale a Giovanni qué paso fue (pidió registrarlo como prueba en máquina limpia).

---

## 1. Apertura (0:00 – 0:25)

**HACER:** Diapositiva 1 con el título "Debí Tirar Más Prompts" y un mapa de la Cordillera Blanca (mapa propio, sin fotos con derechos). Tu cámara en la esquina; mira a la cámara.

**DECIR:**
"Hola, soy Jorge y presento el trabajo de nuestro equipo, Debí Tirar Más Prompts. Somos cuatro: Álvaro entrenó el modelo, Giovanni lo conectó con la aplicación, Santiago construyó la aplicación, y yo me encargué de entender al usuario y contar la historia. En la Cordillera Blanca, a la misma hora puede haber hasta 20 grados de diferencia entre un valle y un nevado. Pero el pronóstico global da una sola cifra para cada cuadro de 27 kilómetros. Para un productor de papa, eso hace difícil decidir cuándo proteger su cultivo."

**PARA TI:** Roles del README: Álvaro, Rol A (modelo); Giovanni, Rol B (puente modelo-producto); Santiago, Rol C (producto); tú, Rol D. Los 20 °C y los 27 km vienen del Overview de Kaggle. El pronóstico global es el GFS.

## 2. El problema (0:25 – 1:00)

**HACER:** Diapositiva 2: "La rancha de la papa" con tres ideas: humedad > 90 %, temperaturas templadas, hoy se aplica por calendario.

**DECIR:**
"La rancha es una enfermedad de la papa. Aparece cuando hay muchas horas seguidas de humedad por encima de 90 por ciento, con temperaturas templadas. Hoy se suele aplicar fungicida cada semana, o reaccionar cuando ya hay síntomas. Falta saber qué humedad habrá en su valle."

**PARA TI:** La regla es CARAH (Wu et al., 2023, p. 1477). El manejo semanal es de Meno et al. (2023); reaccionar con síntomas, de Touati et al. (2026). Son fuentes de otras regiones; no afirmamos que sea lo que hace cada productor de Áncash.

## 3. El modelo (1:00 – 1:45)

**HACER:** Cambia a la app (navegador) y abre la pestaña **Mapa**, en "48 horas". Déjala en pantalla mientras hablas: es el "mapa de 3 km" del que hablas. No hace falta diapositiva.

**DECIR:**
"Nuestro modelo, que entrenó Álvaro, es un conjunto de 36 redes neuronales, es decir, 36 programas que aprenden y luego promedian sus respuestas. Toma el pronóstico global y lo convierte en mapas de 3 kilómetros de humedad, temperatura y viento. Lo entrenamos solo con los datos oficiales de la competencia. En esos datos, el pronóstico global ve unas 16 veces menos inicios de infección que una simulación detallada de referencia, en las zonas por debajo de 3 500 metros. Midiendo la alerta en dos semanas de junio que apartamos para validar, con la regla de 90 por ciento: el pronóstico global no detecta ninguna ventana de 24 horas con infección, y nuestro modelo detecta 79 por ciento, con 5 por ciento de falsas alarmas."

**PARA TI:**
- **GFS:** pronóstico global (27 km). **WRF:** simulación detallada (3 km) que el modelo aprende a imitar. Todo se mide contra WRF, no contra el campo.
- **79 % y 5 %:** POD y FAR de la regla CARAH (HR > 90 %) aplicada a la salida del modelo, en 14 días de validación (34 300 ventanas de 24 h por píxel; 648 con infección leve en el WRF): POD 78,7 %, FAR 4,7 %, CSI 0,758. El pronóstico global interpolado: POD 0 % en las mismas ventanas (en los 116 días de entrenamiento: 0,5 %). Con 85 %: POD 98,3 %, FAR 27,2 %.
- **Ojo:** esa cifra es de `big24_ctx_val.npz` (24 de las 36 redes, validación de Álvaro), solo 14 días, contra el WRF y no contra el campo. Confirma con Álvaro que ese archivo se entrenó sin esas dos semanas. Por eso la frase dice "dos semanas de junio que apartamos para validar".
- **16 veces menos:** 0,005 inicios de infección por píxel y día en el GFS frente a 0,082 en el WRF, bajo 3 500 m.

## 4. Demo 1: "Mi alerta" con Caraz (1:45 – 2:35)

**HACER:**
1. Cambia al navegador con la app abierta, pestaña **Mi alerta**.
2. Abre el desplegable **"Elige tu pueblo"** y elige **Caraz**.
3. Muestra el título grande (Riesgo, Cuidado o Sin riesgo; se calcula con las próximas 48 horas) y las dos tarjetas **"Próximas 24 horas"** y **"Próximas 48 horas"**.
4. Presiona **"Ver detalles"** y deja que se despliegue la tabla.

**DECIR:**
"Esta es la aplicación que armó Santiago. Así la usa el productor: elige su pueblo, sin dar su ubicación. Aquí, Caraz, a 2 293 metros de altitud. El semáforo aplica una regla científica llamada CARAH: la rancha se activa con horas seguidas de humedad sobre 90 por ciento y una temperatura media entre 7 y 27 grados. El color se decide mirando las próximas 48 horas."

**SI VES (elige una y di):**
- **"Riesgo" (rojo):** "Hoy aparece en rojo: la regla se cumple durante [X] horas en las próximas 24 y [Y] horas en las próximas 48." (lee X e Y de las tarjetas).
- **"Cuidado" (amarillo):** "Hoy aparece en amarillo: con el umbral estricto de 90 por ciento no se cumple, pero sí con un margen de 85 por ciento, durante [X] horas. Mostramos ese margen porque la humedad es la variable más incierta."
- **"Sin riesgo" (verde):** "Hoy aparece en verde, y la app dice el motivo: [lee el motivo bajo el título: 'Hace mucho frío para la rancha', 'El aire está seco' o 'La humedad no dura lo suficiente']."

**DECIR (al abrir "Ver detalles"):**
"En 'Ver detalles' vemos cuántas horas cumplen con 90 y con 85 por ciento, y los rangos de humedad y temperatura previstos para 24 y 48 horas."

**PARA TI:**
- **Estricto:** humedad > 90 %. **Margen:** humedad > 85 %, aviso temprano; es un valor del equipo, no calibrado con datos de campo.
- Las **horas** son horas del pronóstico que cumplen la regla, no una probabilidad de enfermar.
- **2 293 m** es la altitud del píxel del modelo para Caraz, no la del pueblo exacto.

## 5. Demo 2: Conococha (2:35 – 3:05)

**HACER:** En el mismo desplegable elige **Conococha**. Espera a que cambien el semáforo y las tarjetas.

**DECIR:**
"Cambio a Conococha, a 4 033 metros. [Lee el resultado.] En las partes altas el frío domina: la temperatura media suele quedar bajo 7 grados y la regla casi no marca riesgo."

**SI VES:** si el motivo es "Hace mucho frío para la rancha", di eso. Si es otro, di el que muestre la pantalla. **Si Conococha sale en riesgo, no digas lo del frío**: di "aquí también hay riesgo hoy" y sigue.

**PARA TI:** En los datos de entrenamiento, sobre 4 500 m la temperatura media del WRF está bajo 7 °C en el 84 % de las horas. Es una tendencia, no una garantía para hoy.

## 6. Demo 3: pestaña "Mapa" (3:05 – 3:40)

**HACER:**
1. Presiona la pestaña **Mapa**. Abre en **"48 horas"**.
2. Presiona **"24 horas"** y luego **"48 horas"** para mostrar que cambia.
3. Señala la leyenda (Riesgo, Cuidado, Sin riesgo, Sin riesgo por frío).
4. Presiona un pueblo de la lista (por ejemplo Huaraz) para ubicarlo en el mapa.

**DECIR:**
"En el mapa vemos todo el valle a 3 kilómetros, con los 12 pueblos. Rojo es riesgo, amarillo es cuidado, verde es sin riesgo y azul es sin riesgo por frío."

**SI VES:** si no hay ninguna zona con riesgo hoy, di: "Hoy no hay zonas con riesgo en este horizonte; el mapa lo muestra igual de claro".

**PARA TI:** Cada cuadro es un píxel de 3 km. "Sin riesgo por frío" (azul) es un caso aparte de "Sin riesgo" (verde). La renovación cada tres horas existe en el producto, aunque para grabar la dejaste apagada.

## 7. Límites (3:40 – 4:15)

**HACER:** Deja la app en pantalla (por ejemplo en "Mi alerta" con "Ver detalles" abierto) y mira a la cámara al hablar. Opcional: una diapositiva corta "Lo que no hace" solo si te sobra tiempo.

**DECIR:**
"Antes de terminar, los límites. Esto es una alerta, no un diagnóstico: no indica dosis ni predice lluvia. La humedad es lo más incierto: en pronósticos de otras regiones el error medio llega a 10–22 por ciento, por eso mostramos un margen. Medimos contra una simulación, no contra el campo, y no pudimos validar con productores. Y la mejora que mostré se midió en solo dos semanas, con una versión de 24 de las 36 redes."

**PARA TI:** El 10–22 % es de Chen y Luo (2025, p. 7), un estudio chino a 2,5 km; explica el margen, no es el error de nuestro modelo. La última frase es la honestidad central: la cifra de 79 % es de 14 días y de 24 redes, no del conjunto final ni del campo. **No la quites.**

## 8. Cómo funciona y reproducibilidad (4:15 – 4:45)

**HACER:** Muestra la página del repositorio en GitHub (README con el flujo y los pasos de instalación), o una diapositiva con el flujo "Pronóstico global (Open-Meteo) → 36 redes → mapas de 3 km → regla CARAH → alerta" y el enlace del repo.

**DECIR:**
"Giovanni conectó todo. El pronóstico de entrada viene de Open-Meteo, de acceso abierto. La aplicación usa el mismo conjunto de 36 redes de nuestro envío a Kaggle. Calcular el pronóstico tarda unos siete minutos en una laptop sin tarjeta gráfica. El repositorio trae el notebook que entrena el conjunto con los datos oficiales. Lo corrimos completo: 36 entrenamientos en 261 minutos. Su resultado difiere un poco del envío original: en humedad, 0,24 puntos porcentuales en promedio. Todavía no coincide exactamente, y lo decimos abiertamente en el README."

**PARA TI:**
- **7 minutos:** 428,5 s para los 36 miembros en un Intel i7-9750H con CPU y 4 hilos (reporte).
- **Diferencias del notebook vs. el envío (media / máxima):** humedad 0,244 / 4,223 puntos; temperatura 0,032 / 0,867 °C; viento U 0,039 / 1,054 m/s; viento V 0,036 / 1,129 m/s. Cambió al menos una predicción en cada una de las 646 800 filas, con los mismos identificadores. Es pequeña pero mayor que el redondeo.
- **Por qué no decir "reproduce exactamente":** porque no coincide fila por fila.

## 9. Cierre (4:45 – 5:00)

**HACER:** Diapositiva final con el nombre del equipo, los cuatro integrantes con su rol y el enlace del repositorio. Mira a la cámara.

**DECIR:**
"Con más tiempo, calibraríamos los umbrales con estaciones de SENAMHI e INIA, sumaríamos la lluvia y haríamos avisos en quechua. Gracias de parte de Álvaro, Giovanni, Santiago y mío."

---

## Qué NO decir en ningún momento
- "Reproduce exactamente nuestro envío": no es cierto.
- "Detecta 79 % en el campo" o cualquier cifra sin decir que es en validación contra la simulación, 14 días y 24 redes.
- "Ahorra fungicida" o "validado con productores": no hay datos.
- Si mencionas el puntaje de Kaggle, usa solo el final de la competencia (el público del 7 dic era 0,49761, puesto 49, y es ~30 % del test).

## Después de grabar
1. Sube el archivo del video (no la carpeta) a Drive o YouTube "no listado", con acceso para cualquiera con el enlace; ábrelo en incógnito para comprobarlo; que dure 5:00 o menos.
2. En el `README.md` de la raíz, reemplaza la línea `[COMPLETAR: link, máx. 5 min]` (sección "Video pitch") por ese enlace.
3. Pon el mismo enlace en el formulario, junto con la URL del repo y el nombre del equipo idéntico al de Kaggle.

## Glosario rápido (por si te preguntan)
- **GFS:** pronóstico global, 27 km. **WRF:** simulación local, 3 km; es la "verdad" contra la que se entrena y se mide.
- **CARAH:** regla de riesgo de rancha: horas seguidas de humedad > 90 % y temperatura media entre 7 y 27 °C.
- **POD:** porcentaje de episodios de infección que la alerta detecta. **FAR:** porcentaje de alertas que fueron falsas.
- **Conjunto (ensemble):** promedio de 36 redes con distintas configuraciones; reduce el error al promediar.

## Fuentes de las cifras
- 20 °C, 27 km, datos: Kaggle (Overview, Data). Regla CARAH: Wu et al. (2023, p. 1477). Error de HR: Chen y Luo (2025, p. 7).
- 16 veces, 84 %: análisis propio, `07-analisis-datos-competencia.md` y `07-resultados-verificacion-carah.json`. 79 % y 5 %: `07-resultados-verificacion-carah-modelo.json` (`verificacion_carah.py` sobre `big24_ctx_val.npz`).
- 428,5 s, 261 min, diferencias del notebook: `REPORTE_PRODUCTO.md` y README de la raíz de `main` (8 dic).

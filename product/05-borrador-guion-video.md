# Guion del video pitch (≤ 5 min; borrador de Rol D) - más demo que diapositivas

Meta: 4:45. Cifras marcadas [COMPLETAR] las da el equipo; no inventar números.

| Tiempo | Imagen | Texto (hablado) |
|---|---|---|
| 0:00–0:25 | Mapa de la Cordillera Blanca (mapa propio, sin fotos con derechos); una sola diapositiva | "En la Cordillera Blanca, a la misma hora puede haber hasta 20 °C de diferencia entre un valle y un nevado (Kaggle, Overview), pero el pronóstico global da una sola cifra para 27 km. Para un productor de papa, eso dificulta decidir cuándo proteger su cultivo." |
| 0:25–1:05 | Diapositiva 2: el problema | "La rancha ataca cuando hay horas continuas de humedad sobre 90 % con temperaturas templadas (Wu et al., 2023, p. 1477). Hoy el manejo convencional es aplicar fungicida cada semana (Meno et al., 2023, p. 1) o reaccionar cuando ya hay síntomas (Touati et al., 2026, p. 1). Falta la humedad a escala de su zona." |
| 1:05–1:50 | Demo: abrir la app, mapa de 3 km vs 27 km | "Nuestro modelo convierte el GFS de Open-Meteo en mapas de 3 km de humedad y temperatura en [COMPLETAR] segundos en [COMPLETAR hardware]. En los datos de entrenamiento, el GFS interpolado casi no ve los periodos húmedos favorables que sí aparecen en la simulación WRF: unas 16 veces menos bajo 3 500 m (análisis propio)." |
| 1:50–3:20 | Demo principal: zona del productor -> horas favorables 24 y 48 h -> nivel estricto y con margen | "Cada mañana ve cuántas horas cumplen la regla CARAH en su zona y decide si revisa o programa una aplicación preventiva. [Mostrar dos zonas con resultados distintos.]" |
| 3:20–3:55 | Diapositiva: límites | "Esto no es diagnóstico ni dosis. No predice lluvia ni mojado de hoja. La humedad es la variable más incierta: en pronósticos operativos el error medio llega a 10–22 % (Chen y Luo, 2025, p. 7), por eso mostramos un margen. Aún no validamos con productores." |
| 3:55–4:25 | Diapositiva: cómo funciona / reproducibilidad | "Mismo modelo que subimos a Kaggle, entrenado solo con la data oficial; el repo trae notebook reproducible y se ejecuta en pocos pasos." |
| 4:25–4:45 | Cierre | "Con más tiempo: calibrar con estaciones de SENAMHI e INIA, sumar precipitación y mensajes en quechua." |

Verificar antes de grabar: que cada cifra del guion venga de `REPORTE_PRODUCTO.md`; que el demo use el pronóstico GFS actual (regla 7d de las Bases); que el video sea ≤ 5:00.

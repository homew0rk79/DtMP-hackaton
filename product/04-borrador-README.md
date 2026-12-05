# Debí Tirar Más Prompts - Alerta de rancha para papa en la Cordillera Blanca (BORRADOR de Rol D)

> Plantilla para el `README.md` del repositorio. Lo marcado [COMPLETAR] depende de Rol B/C (instalación, ejecución) o del equipo. Regla: sin claves de API en el código.

## Qué hace y para quién
Convierte el pronóstico global GFS (~27 km) en mapas de 3 km de humedad relativa y temperatura con nuestro modelo de downscaling, y los usa para decirle al **productor de papa de la Cordillera Blanca (Áncash)** cuántas horas de las próximas 24 y 48 h cumplen la condición de infección de la rancha, según la regla CARAH (periodo húmedo continuo con HR > 90 % y temperatura media de 7 a 27 °C). Con eso decide si revisa el cultivo o programa una aplicación preventiva. Base académica y límites en `REPORTE_PRODUCTO.md`.

**No es** un diagnóstico, ni indica dosis, ni predice lluvia o mojado de hoja.

## Video pitch
[COMPLETAR: link, máx. 5 min]

## Integrantes
[COMPLETAR: 4 nombres y roles; Jorge Chamorro, usuario y narrativa]

## Cómo ejecutarlo en local (pocos pasos)
1. `git clone [COMPLETAR url]` y `cd [carpeta]`
2. `pip install -r requirements.txt` [COMPLETAR versión de Python]
3. Pesos del modelo: están en `models/` [COMPLETAR; si superan 100 MB, link de Drive/Hugging Face con acceso público]
4. Variables de entorno: [COMPLETAR si se usa alguna]; Open-Meteo no requiere clave en el plan gratis
5. `python app/[COMPLETAR].py` y abrir [COMPLETAR]
Necesita `data/static.npz` [COMPLETAR dónde obtenerlo]. El pronóstico se cachea 1–6 h para no pasar los límites de Open-Meteo (5,000 llamadas/h).

## Cómo usa el modelo (resumen)
GFS actual (Open-Meteo) -> modelo de Kaggle (`models/`) -> mapas 70×35 de RH, T, U, V a 3 km -> conteo de horas en periodo húmedo favorable por píxel -> nivel por zona (estricto y con margen). Los mismos pesos de la submission final.

## Reproducibilidad
- `train/submission_notebook.ipynb` genera el `submission.csv` solo con la data oficial [COMPLETAR por Rol B].
- Semillas fijas y rutas relativas [COMPLETAR].

## Limitaciones
Ver `REPORTE_PRODUCTO.md`, pregunta 6.

## Referencias
Ver `REPORTE_PRODUCTO.md`. Los PDF de `product/paper/` son de uso interno y no deben subirse al repositorio público (derechos de las editoriales).

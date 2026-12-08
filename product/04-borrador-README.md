# Debí Tirar Más Prompts - Alerta de rancha para papa en la Cordillera Blanca (BORRADOR de Rol D)

> Plantilla para el `README.md` del repositorio. Lo marcado [COMPLETAR] depende de Rol B/C (instalación, ejecución) o del equipo. Regla: sin claves de API en el código.

## Qué hace y para quién
Convierte el pronóstico global GFS (~27 km) en mapas de 3 km de humedad relativa y temperatura con nuestro modelo de downscaling, y los usa para decirle al **productor de papa de la Cordillera Blanca (Áncash)** cuántas horas de las próximas 24 y 48 h cumplen la condición de infección de la rancha, según la regla CARAH (periodo húmedo continuo con HR > 90 % y temperatura media de 7 a 27 °C). Con eso decide si revisa el cultivo o programa una aplicación preventiva. Base académica y límites en `REPORTE_PRODUCTO.md`.

**No es** un diagnóstico, ni indica dosis, ni predice lluvia o mojado de hoja.

## Video pitch
[COMPLETAR: link, máx. 5 min]

## Integrantes
Equipo `Debí Tirar Más Prompts` (nombre idéntico al de Kaggle y el formulario).
- Álvaro, Rol A, modelo ([@homew0rk79](https://github.com/homew0rk79))
- Giovanni, Rol B, puente modelo-producto ([@YoshiproRTX](https://github.com/YoshiproRTX))
- Santiago, Rol C, producto ([@sy11219](https://github.com/sy11219))
- Jorge Chamorro, Rol D, usuario y narrativa ([@darkJCdark](https://github.com/darkJCdark))
[COMPLETAR: apellidos de Álvaro, Giovanni y Santiago, tal como figuran en el formulario]

## Cómo ejecutarlo en local (pocos pasos)
Pasos tomados de `app/frontend/README.md` y `CONTRATO.md`; deben probarse en una máquina limpia (tarea de Rol B, lun 7 dic).
1. `git clone https://github.com/homew0rk79/DtMP-hackaton` y `cd DtMP-hackaton` [COMPLETAR: confirmar la URL final del repo público; el plan del equipo menciona `DtMP`].
2. Datos: baja `static.npz` de la pestaña *Data* de la competencia de Kaggle a `data/` (la licencia de la data es CC BY-NC-SA 4.0: no se redistribuye y el uso es no comercial; `data/` está en `.gitignore`).
3. Entorno: `python -m venv .venv`, activarlo y `pip install -r requirements.txt` [COMPLETAR: versión de Python]. `requirements.txt` ya incluye `fastapi`, `uvicorn` y `httpx2` con versiones mínimas [COMPLETAR por Rol B: confirmar que `httpx2` e instalación limpia funcionan; no se verificó].
4. Pesos: `models/` [COMPLETAR: `modelo.pt` de hoy es la CNN del starter (0,58 MB); el ensemble de Kaggle pesa del orden de 2 GB (estimación) y requiere enlace de Drive o Hugging Face; falta `norm_stats.npz`].
5. Pronóstico y modelo: `python app/ejemplo_producto.py --horas 48` descarga el GFS de Open-Meteo (con caché; no requiere clave en el plan gratis) y escribe `app/salidas/prediccion.npz`.
6. Interfaz: `cd app/frontend && npm install && npm run build` (Node.js LTS), y desde la raíz `uvicorn app.api.main:app`; abre http://127.0.0.1:8000. Para desarrollo, `npm run dev` en `app/frontend` abre http://localhost:5173.
El pronóstico se cachea 1–6 h para no pasar los límites de Open-Meteo (5 000 llamadas/h; una descarga completa cuesta ~221).

## Cómo usa el modelo (resumen)
GFS actual (Open-Meteo) -> `app/inferencia.py` con los pesos de `models/` -> mapas 70×35 de RH, T, U, V a 3 km (`app/salidas/prediccion.npz`) -> regla CARAH por píxel (`app/scripts/rancha.py`) -> semáforo por pueblo y mapa (`app/api/main.py` y `app/frontend/`). Deben ser los mismos pesos de la submission final de Kaggle (regla 7d); al 7 dic todavía no lo son (ver `03-borrador-REPORTE_PRODUCTO.md`, aviso inicial).

## Reproducibilidad
- `train/submission_notebook.ipynb` existe desde el commit 287892f, pero arranca en `MODO = "prueba"` (U-Net pequeña, 1 época), fija el runner en la revisión `20edd08` y en modo final exige los `config.json` de Álvaro (`CONFIGS_FINALES`) y el CSV de Kaggle como referencia. Debe correrse en modo final y guardarse con salidas [COMPLETAR por Rol A/B].
- Semillas fijas y modo determinista ya están en `train/experimentos.py` (`--seed`, `--seeds`; `CUBLAS_WORKSPACE_CONFIG`). Rutas relativas a la raíz del repo.
- Tiempo de reproducción: cada corrida guarda `minutes` en `runs/<nombre>/metrics.json`; sumar las de las 36 corridas del ensemble final y declarar si cabe en una GPU T4 de Kaggle o Colab (requisito del reto) [COMPLETAR por Rol A].

## Limitaciones
Ver `REPORTE_PRODUCTO.md`, pregunta 6.

## Referencias
Ver `REPORTE_PRODUCTO.md`. Los PDF de `product/paper/` son de uso interno y no deben subirse al repositorio público (derechos de las editoriales).

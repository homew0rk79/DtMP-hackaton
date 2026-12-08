# Debí Tirar Más Prompts - Alerta de rancha para papa en la Cordillera Blanca


## Qué hace y para quién
Convierte el pronóstico global GFS (~27 km) en mapas de 3 km de humedad relativa y temperatura con nuestro modelo de downscaling, y los usa para decirle al **productor de papa de la Cordillera Blanca (Áncash)** cuántas horas de las próximas 24 y 48 h cumplen la condición de infección de la rancha, según la regla CARAH (periodo húmedo continuo con HR > 90 % y temperatura media de 7 a 27 °C). Con eso decide si revisa el cultivo o programa una aplicación preventiva. Base académica y límites en `REPORTE_PRODUCTO.md`.

**No es** un diagnóstico, ni indica dosis, ni predice lluvia o mojado de hoja.

## Video pitch
[COMPLETAR: link, máx. 5 min]

## Integrantes
Equipo `Debí Tirar Más Prompts` (nombre idéntico al de Kaggle y el formulario).
- Álvaro, Rol A, modelo ([@homew0rk79](https://github.com/homew0rk79))
- Giovanni, Rol B, puente modelo-producto ([@YoshiproRTX](https://github.com/YoshiproRTX))
- Santiago Yábar Reaño, Rol C, producto ([@sy11219](https://github.com/sy11219))
- Jorge Chamorro, Rol D, usuario y narrativa ([@darkJCdark](https://github.com/darkJCdark))

## Cómo ejecutarlo en local (pocos pasos)
Requisitos: Git, Python 3.14 y Node.js LTS. Todos los comandos se corren desde la raíz del repo, salvo donde se indica.

## Cómo ejecutarlo en local (pocos pasos)
Requisitos: Git, Python 3.14 y Node.js LTS.

1. **Clonar el repositorio**
   ```bash
   git clone https://github.com/homew0rk79/DtMP-hackaton
   cd DtMP-hackaton
   ```
   Todos los comandos siguientes se corren desde esta carpeta (la raíz del repo), salvo donde se indica.

2. **Datos:** baja `static.npz` de la pestaña *Data* de la competencia de Kaggle y guárdalo en `data/`.

3. **Crear el entorno de Python**
   ```bash
   python -m venv .venv
   ```

4. **Activar el entorno**
   - Windows: `.venv\Scripts\activate`
   - Linux/Mac: `source .venv/bin/activate`

   Al activarlo, la línea de la terminal empieza con `(.venv)`. Repite este paso cada vez que abras una terminal nueva.

5. **Instalar las dependencias de Python**
   ```bash
   pip install -r requirements.txt
   ```
   Incluye `fastapi`, `uvicorn` y `httpx2` con versiones mínimas [COMPLETAR por Rol B: confirmar que `httpx2` e instalación limpia funcionan; no se verificó].

6. **Pesos del modelo:** `models/` [COMPLETAR: `modelo.pt` de hoy es la CNN del starter (0,58 MB); el ensemble de Kaggle pesa del orden de 2 GB (estimación) y requiere enlace de Drive o Hugging Face; falta `norm_stats.npz`].

7. **Construir e iniciar la app en Windows**

   Con el entorno de Python activo, ejecuta estos comandos en PowerShell desde la raíz del repositorio:

   ```powershell
   cd app/frontend
   npm install
   npm run build
   cd ../..
   python app/ejemplo_producto.py --ensemble runs/full_big36_ctx/members.json --horas 50
   $env:ACTUALIZAR_AUTOMATICO = "0"
   python -m uvicorn app.api.main:app
   ```

   Abre http://127.0.0.1:8000. El comando con `--ensemble` genera el pronóstico. Uvicorn arranca la API para que la app pueda leerlo.

**Opcional**
- Generar el pronóstico a mano: `python app/ejemplo_producto.py --horas 48`.
- Desactivar la actualización automática: `ACTUALIZAR_AUTOMATICO=0` (PowerShell: `$env:ACTUALIZAR_AUTOMATICO="0"`, antes de `uvicorn`).
- Desarrollo del frontend con recarga automática: `npm run dev` en `app/frontend` y abre http://localhost:5173 (detalles en `app/frontend/README.md`).

La API renueva el pronóstico cada 3 h (el GFS se actualiza cada 6 h) y reutiliza la descarga del GFS si tiene menos de 1 h, para no pasar los límites de Open-Meteo (5 000 llamadas/h; una descarga completa cuesta ~221).

## Cómo usa el modelo (resumen)
GFS actual (Open-Meteo) -> `app/inferencia.py` con los pesos de `models/` -> mapas 70×35 de RH, T, U, V a 3 km (`app/salidas/prediccion.npz`) -> regla CARAH por píxel (`app/scripts/rancha.py`) -> semáforo por pueblo y mapa (`app/api/main.py` y `app/frontend/`). Usa los mismos pesos de la submission final de Kaggle. [COMPLETAR por Rol B tras integrar el ensemble]

## Reproducibilidad
- `train/submission_notebook.ipynb` reproduce el envío con la data oficial, con semillas fijas y el runner de `train/experimentos.py` fijado en una revisión de Git [COMPLETAR por Rol A/B: ejecutar en modo final, con salidas guardadas, y declarar el tiempo total en GPU T4].
- Semillas fijas y modo determinista ya están en `train/experimentos.py` (`--seed`, `--seeds`; `CUBLAS_WORKSPACE_CONFIG`). Rutas relativas a la raíz del repo.
- Tiempo de reproducción: cada corrida guarda `minutes` en `runs/<nombre>/metrics.json`; sumar las de las 36 corridas del ensemble final y declarar si cabe en una GPU T4 de Kaggle o Colab (requisito del reto) [COMPLETAR por Rol A].

## Limitaciones
Ver `REPORTE_PRODUCTO.md`, pregunta 6.

## Referencias
Lista completa en `REPORTE_PRODUCTO.md`.

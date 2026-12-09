# Debí Tirar Más Prompts - Alerta de rancha para papa en la Cordillera Blanca


## Qué hace y para quién
Convierte el pronóstico global GFS (~27 km) en mapas de 3 km de humedad relativa y temperatura con nuestro modelo de downscaling, y los usa para decirle al **productor de papa de la Cordillera Blanca (Áncash)** cuántas horas de las próximas 24 y 48 h cumplen la condición de infección de la rancha, según la regla CARAH (periodo húmedo continuo con HR > 90 % y temperatura media de 7 a 27 °C). Con eso decide si revisa el cultivo o programa una aplicación preventiva. Base académica y límites en `REPORTE_PRODUCTO.md`.

**No es** un diagnóstico, ni indica dosis, ni predice lluvia o mojado de hoja.

## Video pitch
[Ver el video pitch (carpeta de Drive)](https://drive.google.com/drive/folders/1ZyUjVe2HICmmV2HryTl9gaeQTS32lVhA?usp=sharing)

## Integrantes
Equipo `Debí Tirar Más Prompts` (nombre idéntico al de Kaggle y el formulario).
- Álvaro Pesantes Advíncula, Rol A, modelo ([@homew0rk79](https://github.com/homew0rk79))
- Giovanni Junior Rojas Turin, Rol B, puente modelo-producto ([@YoshiproRTX](https://github.com/YoshiproRTX))
- Santiago Yábar Reaño, Rol C, producto ([@sy11219](https://github.com/sy11219))
- Jorge Chamorro, Rol D, usuario y narrativa ([@darkJCdark](https://github.com/darkJCdark))

## Cómo ejecutarlo en local (pocos pasos)
Necesitas Git, Python 3.14 y una versión de Node.js compatible con Vite (`^20.19.0` o `>=22.12.0`). En Windows, abre PowerShell antes de empezar. Ejecuta los comandos desde la raíz del repositorio, salvo donde se indica.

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

4. **Usar el entorno de Python**
   - Windows (PowerShell): los comandos siguientes llaman directamente a `.\.venv\Scripts\python.exe`.
   - Linux/macOS: activa el entorno con `source .venv/bin/activate`.

5. **Instalar las dependencias de Python**
   En PowerShell:

   ```powershell
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

   En Linux/macOS, con el entorno activo, ejecuta `python -m pip install -r requirements.txt`.

   FastAPI y Uvicorn sirven la API. `httpx2` permite que `TestClient` haga peticiones a la API durante la prueba del mapa (`python app/scripts/probar_rancha_mapa.py`). Se verificó la instalación de estas dependencias y la ejecución de esa prueba en Windows con Python 3.13.

6. **Pesos del modelo final.** Descarga [`full_big36_ctx_pack.tgz` (1,97 GB) desde Google Drive](https://drive.google.com/file/d/1JmH0AyVC4oX5VShYzj0fkB7qAnFryVZN/view?usp=sharing). Cualquier persona con el enlace puede descargarlo. Guarda el archivo en Descargas y extráelo desde la raíz del repositorio:

   ```powershell
   tar -xzf "$env:USERPROFILE\Downloads\full_big36_ctx_pack.tgz"
   Test-Path runs/full_big36_ctx/members.json
   ```

   `Test-Path` debe devolver `True`. El paquete contiene el manifiesto y las 36 carpetas de corridas dentro de `runs/`. Cada corrida trae sus pesos (`model.pt`), estadísticas (`stats.npz`) y configuración (`config.json`). Conserva esta estructura y guarda el paquete fuera del repositorio. SHA-256 del paquete: `3ad77d5d3e887afc3a568e9c51c48a07b1433c3f18d3b036579dec047d1e5afa`.

7. **Construir e iniciar la app en Windows**

   Ejecuta estos comandos en PowerShell desde la raíz del repositorio:

   ```powershell
   cd app/frontend
   npm.cmd install
   npm.cmd run build
   cd ../..
   .\.venv\Scripts\python.exe app/ejemplo_producto.py --ensemble runs/full_big36_ctx/members.json --horas 50
   $env:ACTUALIZAR_AUTOMATICO = "0"
   .\.venv\Scripts\python.exe -m uvicorn app.api.main:app
   ```

   Abre http://127.0.0.1:8000. El comando con `--ensemble` genera el pronóstico. Uvicorn arranca la API para que la app pueda leerlo.

   En `/api/estado`, comprueba que `hay_prediccion` sea `true` y `modelo` sea `full_big36_ctx`. En `/api/meta`, la primera fila corresponde al sur y la primera columna al oeste. En `/api/rancha/mapa`, verifica que `horas_analizadas` sea 48.

**Opcional**
- Para desarrollar el frontend con recarga automática, ejecuta `npm.cmd run dev` en PowerShell (o `npm run dev` en Linux/macOS) desde `app/frontend` y abre http://localhost:5173. Consulta `app/frontend/README.md`.

Con `ACTUALIZAR_AUTOMATICO=0`, el pronóstico se mantiene fijo para la demo. Para renovarlo, vuelve a ejecutar el comando con `--ensemble`. Si prefieres que la API lo renueve cada tres horas, ejecuta `$env:ACTUALIZAR_AUTOMATICO = "1"` antes de arrancar Uvicorn. En ambos casos se usa `full_big36_ctx` y `/api/estado` identifica el modelo que generó la salida.

## Cómo usa el modelo (resumen)
El pronóstico GFS de Open-Meteo alimenta a `full_big36_ctx`, el ensemble del envío final a Kaggle. [`app/ensemble.py`](app/ensemble.py) usa la configuración y las estadísticas de cada corrida y promedia los 36 mapas en unidades físicas. El pipeline escribe la humedad, la temperatura y las dos componentes del viento en una grilla de 70 × 35 a 3 km en `app/salidas/prediccion.npz`. La API lee esos mapas y aplica la regla CARAH para mostrar el semáforo de rancha por pueblo y por píxel.

## Reproducibilidad
- [`train/submission_notebook.ipynb`](train/submission_notebook.ipynb) entrena el ensemble con la data oficial y una revisión fija de `train/experimentos.py`. El 8 de diciembre, el modo final completó 36 corridas y generó sus pesos, estadísticas y un `submission.csv` de 646 800 filas.
- La comparación final verificó los `id` e identificó diferencias en las predicciones de las 646 800 filas frente al envío de 0,49761. La coincidencia exacta sigue pendiente. La app utiliza los pesos originales publicados en el paso 6.
- Semillas fijas y modo determinista ya están en `train/experimentos.py` (`--seed`, `--seeds`; `CUBLAS_WORKSPACE_CONFIG`). Rutas relativas a la raíz del repo.
- Las 36 corridas sumaron 261 minutos en una NVIDIA GeForce GTX 1660 Ti Max-Q con PyTorch 2.11.0 y CUDA 12.8. Cada corrida guarda su duración en `metrics.json`. El tiempo en una GPU T4 de Kaggle o Colab sigue sin medirse.

## Limitaciones
Ver `REPORTE_PRODUCTO.md`, pregunta 6.

## Referencias
Lista completa en `REPORTE_PRODUCTO.md`.

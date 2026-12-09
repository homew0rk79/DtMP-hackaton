# Contrato entre el modelo y el producto

Contrato acordado por Giovanni (integración), Álvaro (modelo) y Santiago (producto). Toma como referencia el baseline CNN de [`train/starter_notebook.ipynb`](train/starter_notebook.ipynb), la descarga en [`app/gfs_forecast.py`](app/gfs_forecast.py) y el flujo de [`app/ejemplo_producto.py`](app/ejemplo_producto.py).

## Interfaz para el producto

La interfaz propuesta es `predict(Xw, times) -> Y`. El módulo de inferencia se encarga de cargar los pesos, las estadísticas y el archivo estático. La app le entrega las ventanas GFS y sus fechas en UTC, y consume los mapas WRF en unidades físicas.

| Valor | Formato | Significado |
| --- | --- | --- |
| `Xw` | `numpy.ndarray`, `float32`, `(N, 3, 17, 13, 4)` | Una ventana por hora objetivo. El segundo eje contiene `[t-2, t-1, t]`. Grilla GFS con fila 0 al norte y columna 0 al oeste. |
| `times` | Arreglo de cadenas `(N,)`, formato `YYYYMMDDHH` | `times[i]` es la hora UTC de `Xw[i, -1]` y de `Y[i]`. Los dos últimos caracteres identifican la hora que usa el baseline. |
| `Y` | `numpy.ndarray`, `float32`, `(N, 70, 35, 4)` | Mapas WRF de 3 km, alineados con `dem`, `wrf_lats` y `wrf_lons` de `data/static.npz`. Fila 0 al sur y columna 0 al oeste. |

El orden de canales de entrada y salida es **RH (%)**, **T (K)**, **U (m/s, positiva hacia el este)** y **V (m/s, positiva hacia el norte)**. `get_gfs_forecast()` ya convierte la temperatura a kelvin y la velocidad y dirección del viento a componentes `U` y `V`. La app convierte la temperatura a °C y los horarios a hora de Lima (UTC−5) al presentar los resultados.

### Ventanas y horas faltantes

El notebook y `make_windows()` buscan `t-2` y `t-1` por su fecha exacta. Si falta un desfase, usan el mapa de la hora objetivo `t` para ese lugar de la ventana. Por ejemplo, si hay mapas de las 00, 01 y 03 UTC, la ventana de las 03 UTC queda `[01, 03, 03]`. `get_gfs_forecast()` descarta horas incompletas. El reemplazo se aplica dentro de la ventana de entrada, y el archivo de predicción conserva las fechas reales de la descarga.

## Archivos necesarios para inferencia

| Archivo | Contenido y estado |
| --- | --- |
| `models/modelo.pt` | El notebook exporta el `state_dict` de `Net` de la época con el mejor score de validación local. El módulo debe instanciar la arquitectura correspondiente y cargar esos pesos en modo de evaluación. |
| `models/norm_stats.npz` | La última celda del starter exporta `mu_x`, `sd_x`, `clim_all` y `anom_sd` al guardar los pesos de la misma ejecución. |
| `data/static.npz` | Archivo oficial de la competencia. Del mismo se leen `gfs_lats`, `gfs_lons`, `wrf_lats`, `wrf_lons` y `dem` para reconstruir `GRID` y el relieve normalizado como en el notebook. Se obtiene junto con los datos de Kaggle. |

La red recibe `Xn = (Xw - mu_x) / sd_x` y la hora UTC `h`. Devuelve una anomalía normalizada `A`. La salida en unidades físicas se recupera con `Y = clim_all[h] + A * anom_sd`. `mu_x`, `sd_x` y `anom_sd` tienen forma `(4,)`. `clim_all` tiene forma `(24, 70, 35, 4)` y contiene un mapa climatológico por hora UTC. Estos valores se calculan con la partición de entrenamiento que produjo los pesos y se reutilizan en la app.

El patrón `*.npz` de `.gitignore` también cubre la ruta propuesta para las estadísticas. Álvaro y Giovanni deben acordar cómo distribuir el archivo junto con los pesos. Si los pesos superan 100 MB, [`models/README.md`](models/README.md) indica publicarlos mediante un enlace accesible y registrarlo en el README principal y en `models/README.md`.

## Propuesta de integración para revisión

El primer hito conecta la CNN del starter al producto. Después se incorporará el modelo que genere el envío final a Kaggle. Los fragmentos muestran cómo se exporta y se conecta el baseline para que Álvaro y Santiago puedan revisar la implementación.

### 1. Exportar el baseline · Álvaro y Giovanni

**Dónde va.** En la celda final de [`train/starter_notebook.ipynb`](train/starter_notebook.ipynb), `ruta_pesos` se resuelve a la carpeta `models/`. Después de entrenar, la celda guarda los pesos y las estadísticas que ya calculó el starter.

```python
torch.save(model.state_dict(), ruta_pesos)
ruta_stats = os.path.join(os.path.dirname(ruta_pesos), "norm_stats.npz")
np.savez(
    ruta_stats,
    mu_x=mu_x,
    sd_x=sd_x,
    clim_all=clim_all,
    anom_sd=anom_sd,
)
```

**Qué se entrega.** `modelo.pt` contiene los pesos de la CNN y `norm_stats.npz` contiene los cuatro arreglos de entrenamiento. Giovanni coloca los dos archivos de la misma ejecución en `models/` y usa `data/static.npz` para reconstruir la grilla y el relieve. Incluir ambos archivos del modelo en la misma entrega evita mezclar estadísticas y pesos de entrenamientos distintos.

Álvaro y Santiago aprobaron el contrato. Para compartir el modelo final se requiere un enlace al paquete descrito en la sección 4.

### 2. Conectar el baseline al producto · Giovanni y Santiago

FastAPI lee `app/salidas/prediccion.npz` con `Y` y `times`. El pipeline del baseline genera el mismo formato usando `predict_pronostico(X, times)`. `Y` conserva la temperatura en kelvin y `times` conserva las fechas UTC. La API convierte a °C y a hora de Lima al presentar los datos. [API de Santiago](https://github.com/homew0rk79/DtMP-hackaton/blob/9e8c314a8cca4838e481165f67f4ee980049fc7c/app/api/main.py)

**Preparar la entrada.** `predict_pronostico` recibe el GFS de forma `(N, 17, 13, 4)` y sus fechas. Internamente llama a `make_windows` para buscar los dos mapas anteriores por fecha.

```python
Xw, times = make_windows(X, times)
Y = predict(Xw, times, static_path=static_path)
```

**Generar la salida para la API.** En `app/ejemplo_producto.py`, `main()` descarga el GFS vigente o las fechas históricas solicitadas. La descarga vigente reutiliza la caché si coinciden el horizonte y las horas pasadas. Después de la descarga, este es el bloque que conecta la inferencia con la API y el PNG de heladas.

```python
Y = predict_pronostico(X, times, static_path=static_path)
if Y.shape != (len(times), 70, 35, 4) or not np.isfinite(Y).all():
    raise ValueError("El modelo debe devolver un mapa WRF válido por fecha.")
np.clip(Y[..., 0], 0, 100, out=Y[..., 0])
tmin, hora_min, helada = alerta_heladas(Y, times)
salidas = APP / "salidas"
salidas.mkdir(exist_ok=True)
guardar_prediccion(salidas / "prediccion.npz", Y, times)
```

- [x] **Santiago** dio su visto bueno al contrato.

### 3. Verificar el flujo con el baseline · Giovanni y Santiago

- **Giovanni** compara `predict(Xw, times)` con el starter usando los mismos pesos, estadísticas, ventanas y horas UTC. La salida debe tener forma `(N, 70, 35, 4)`, conservar el orden de las horas y contener valores finitos.
- **Santiago y Giovanni** ejecutan el pipeline GFS con caché, comprueban que la API lea `prediccion.npz` y revisan en la app que el mapa de temperatura se alinee con el relieve de `static.npz` y muestre las horas en Lima.

Para la prueba de punta a punta, ejecutar `python app/ejemplo_producto.py --horas 48` desde la raíz con el entorno del proyecto. El módulo devuelve los mapas sin ajustar para compararlos con el notebook. Al publicar el pronóstico para la app, el pipeline acota la humedad relativa al intervalo físico de 0 a 100 %. Con FastAPI en marcha (`uvicorn app.api.main:app`), comprobar `/api/campo?var=T&hora=0` para verificar la grilla de `70 × 35`, los °C y la hora en Lima. Para comprobar la alerta, usar `/api/rancha/mapa` y revisar `horas_analizadas` antes de interpretar la ventana de 48 horas.

### 4. Incorporar el modelo del envío final · Álvaro y Giovanni

Álvaro confirmó `full_big36_ctx` y compartió el paquete con sus artefactos. `runs/full_big36_ctx/members.json` enumera las 36 corridas en el orden de promedio. Cada corrida conserva su propio `config.json`, `model.pt` y `stats.npz`. [Exportación del runner](https://github.com/homew0rk79/DtMP-hackaton/blob/20edd0878dd4c18cbbfd3e7cfddc2ea618b05d06/train/experimentos.py#L484) · [Promedio de corridas](https://github.com/homew0rk79/DtMP-hackaton/blob/20edd0878dd4c18cbbfd3e7cfddc2ea618b05d06/train/experimentos.py#L521)

[`Ensemble.predict(X, times, indices=...)`](app/ensemble.py) recibe la serie GFS y sus fechas UTC. Construye las ventanas que indica cada configuración, con hasta tres horas de GFS a cada lado de la hora objetivo. Transforma las salidas de cada miembro a unidades físicas antes de promediarlas. El ejemplo de producto y el actualizador de la API publican `prediccion.npz` con `Y` de forma `(N, 70, 35, 4)`, `N` fechas UTC y el campo `modelo` con el valor `full_big36_ctx`. La API sirve el pronóstico cuando el campo identifica al ensemble final. Los pasos de ejecución y verificación están en el [README](README.md#cómo-ejecutarlo-en-local-pocos-pasos).

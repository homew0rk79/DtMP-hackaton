# Contrato entre el modelo y el producto

Propuesta para revisión de Giovanni (integración), Álvaro (modelo) y Santiago (producto). El contrato toma como referencia el baseline CNN de [`train/starter_notebook.ipynb`](train/starter_notebook.ipynb), la descarga en [`app/gfs_forecast.py`](app/gfs_forecast.py) y el flujo de [`app/ejemplo_producto.py`](app/ejemplo_producto.py).

## Interfaz para el producto

La interfaz propuesta es `predict(Xw, times) -> Y`. El módulo de inferencia se encarga de cargar los pesos, las estadísticas y el archivo estático. La app le entrega las ventanas GFS y sus fechas en UTC, y consume los mapas WRF en unidades físicas.

| Valor | Formato | Significado |
| --- | --- | --- |
| `Xw` | `numpy.ndarray`, `float32`, `(N, 3, 17, 13, 4)` | Una ventana por hora objetivo. El segundo eje contiene `[t-2, t-1, t]`. Grilla GFS con fila 0 al norte y columna 0 al oeste. |
| `times` | Arreglo de cadenas `(N,)`, formato `YYYYMMDDHH` | `times[i]` es la hora UTC de `Xw[i, -1]` y de `Y[i]`. Los dos últimos caracteres identifican la hora que usa el baseline. |
| `Y` | `numpy.ndarray`, `float32`, `(N, 70, 35, 4)` | Mapas WRF de 3 km, alineados con `dem`, `wrf_lats` y `wrf_lons` de `data/static.npz`. Fila 0 al sur y columna 0 al oeste. |

El orden de canales de entrada y salida es **RH (%)**, **T (K)**, **U (m/s, positiva hacia el este)** y **V (m/s, positiva hacia el norte)**. `get_gfs_forecast()` ya convierte la temperatura a kelvin y la velocidad y dirección del viento a componentes `U` y `V`. La app convierte la temperatura a °C y los horarios a hora de Lima (UTC−5) al presentar los resultados.

### Ventanas y horas faltantes

El notebook busca `t-2` y `t-1` por su fecha exacta. Si falta un desfase, usa el mapa de la hora objetivo `t` para ese lugar de la ventana. `get_gfs_forecast()` descarta horas incompletas, y el `make_windows()` de la app usa posiciones del arreglo resultante. Por ejemplo, si hay mapas de las 00, 01 y 03 UTC, la ventana de las 03 UTC queda `[00, 01, 03]` con el código de la app y `[01, 03, 03]` con el del notebook. Para reproducir el preprocesamiento del baseline, la integración debe construir las ventanas por fecha con la misma regla del notebook.

## Archivos necesarios para inferencia

| Archivo | Contenido y estado |
| --- | --- |
| `models/modelo.pt` | El notebook exporta el `state_dict` de `Net` de la época con el mejor score de validación local. El módulo debe instanciar la arquitectura correspondiente y cargar esos pesos en modo de evaluación. |
| `models/norm_stats.npz` | Ruta propuesta para exportar `mu_x`, `sd_x`, `clim_all` y `anom_sd` en la misma ejecución que exporta los pesos. El starter todavía no genera este archivo. |
| `data/static.npz` | Archivo oficial de la competencia. Del mismo se leen `gfs_lats`, `gfs_lons`, `wrf_lats`, `wrf_lons` y `dem` para reconstruir `GRID` y el relieve normalizado como en el notebook. Se obtiene junto con los datos de Kaggle. |

La red recibe `Xn = (Xw - mu_x) / sd_x` y la hora UTC `h`. Devuelve una anomalía normalizada `A`. La salida en unidades físicas se recupera con `Y = clim_all[h] + A * anom_sd`. `mu_x`, `sd_x` y `anom_sd` tienen forma `(4,)`. `clim_all` tiene forma `(24, 70, 35, 4)` y contiene un mapa climatológico por hora UTC. Estos valores se calculan con la partición de entrenamiento que produjo los pesos y se reutilizan en la app.

El patrón `*.npz` de `.gitignore` también cubre la ruta propuesta para las estadísticas. Álvaro y Giovanni deben acordar cómo distribuir el archivo junto con los pesos. Si los pesos superan 100 MB, [`models/README.md`](models/README.md) indica publicarlos mediante un enlace accesible y registrarlo en el README principal y en `models/README.md`.

## Integración y verificación

El ejemplo actual construye `Xw, times`, llama a `predecir(Xw, static)` con interpolación y corrección por altura, y consume el canal `T` para generar el mapa de heladas. La integración usará `predict(Xw, times)` en ese punto. `static.npz` seguirá aportando las coordenadas y el relieve para el mapa. La entrega final del producto debe cargar los mismos pesos que generaron su envío a Kaggle.

- **Álvaro** exporta los pesos y las estadísticas de la misma ejecución y confirma la arquitectura con Giovanni.
- **Giovanni** implementa la interfaz y verifica que, con los mismos pesos, ventanas y horas UTC, la inferencia reproduzca la salida del notebook en validación. La salida debe tener forma `(N, 70, 35, 4)`, conservar el orden de las horas y contener valores finitos.
- **Santiago** conecta la app con la interfaz y comprueba que el mapa se alinee con el relieve de `static.npz` y muestre las horas en Lima.

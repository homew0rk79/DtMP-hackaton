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

## Propuesta de integración para revisión

El primer hito es conectar la CNN del starter al producto. Después de validar ese flujo, se incorporará el modelo que genere el envío final a Kaggle. Los siguientes fragmentos muestran los cambios propuestos para que Álvaro y Santiago puedan revisarlos.

### 1. Exportar el baseline · Álvaro y Giovanni

**Dónde va.** Reemplazar la celda final de exportación de [`train/starter_notebook.ipynb`](train/starter_notebook.ipynb) por esta propuesta para ejecutar en el repositorio local. La celda usa `model`, `mu_x`, `sd_x`, `clim_all` y `anom_sd` ya calculados por el starter. Puede ejecutarse desde la raíz o desde `train/`.

```python
from pathlib import Path

import numpy as np
import torch

raiz = Path.cwd()
if raiz.name == "train":
    raiz = raiz.parent
if not (raiz / "train" / "starter_notebook.ipynb").is_file():
    raise RuntimeError("Ejecuta el starter desde la raíz del repositorio o desde train/.")

modelos = raiz / "models"
modelos.mkdir(exist_ok=True)
torch.save(model.state_dict(), modelos / "modelo.pt")
np.savez(
    modelos / "norm_stats.npz",
    mu_x=mu_x,
    sd_x=sd_x,
    clim_all=clim_all,
    anom_sd=anom_sd,
)
```

**Qué se entrega.** `modelo.pt` contiene los pesos de la CNN y `norm_stats.npz` contiene los cuatro arreglos de entrenamiento. Giovanni coloca los dos archivos de la misma ejecución en `models/` y usa `data/static.npz` para reconstruir la grilla y el relieve. Incluir ambos archivos del modelo en la misma entrega evita mezclar estadísticas y pesos de entrenamientos distintos.

- [ ] **Álvaro** confirma quién añade la exportación y dónde se compartirán juntos `modelo.pt` y `norm_stats.npz`.

### 2. Conectar el baseline al producto · Giovanni y Santiago

En la rama de Santiago, el script del producto ya escribe `app/salidas/prediccion.npz` con `Y` y `times`, y FastAPI lee ese archivo. La propuesta es cambiar la llamada a `predecir(Xw, static)` dentro del script, manteniendo el formato que consume FastAPI. `Y` conserva la temperatura en kelvin y `times` conserva las fechas UTC. La API convierte a °C y a hora de Lima al presentar los datos. [Pipeline de Santiago](https://github.com/homew0rk79/DtMP-hackaton/blob/9113aec51762f8ac103c2e118152779f2f319822/app/ejemplo_producto.py) · [API de Santiago](https://github.com/homew0rk79/DtMP-hackaton/blob/9113aec51762f8ac103c2e118152779f2f319822/app/api/main.py)

**Preparar la entrada.** Agregar esta función a `app/gfs_forecast.py`. Recibe el arreglo GFS de forma `(N, 17, 13, 4)` y las fechas de la descarga. Busca los dos mapas anteriores por fecha y construye las tres posiciones de cada ventana. Por ejemplo, con mapas de las 00, 01 y 03 UTC, la ventana de las 03 UTC usa `[01, 03, 03]`.

```python
from datetime import datetime, timedelta

import numpy as np


def preparar_ventanas(X, times):
    horas = [datetime.strptime(str(t), "%Y%m%d%H") for t in times]
    filas = {hora: i for i, hora in enumerate(horas)}
    indices = np.empty((len(horas), 3), dtype=np.intp)
    for i, hora in enumerate(horas):
        indices[i] = [filas.get(hora - timedelta(hours=h), i) for h in (2, 1, 0)]
    return X[indices], times
```

**Generar la salida para la API.** En `app/ejemplo_producto.py`, importar `preparar_ventanas` y `predict`, y agregar `generar_prediccion` antes de `main()`. Esta función recibe el GFS recién descargado, llama a [`predict`](app/inferencia.py) con las ventanas y sus fechas, y guarda el archivo que FastAPI ya consume. El módulo de inferencia carga los pesos y las estadísticas, normaliza las ventanas y devuelve los mapas en unidades físicas.

```python
from gfs_forecast import preparar_ventanas
from inferencia import predict


def generar_prediccion(X, times):
    if len(times) == 0:
        raise ValueError("GFS no devolvió horas completas para generar el pronóstico.")

    Xw, times = preparar_ventanas(X, times)
    Y = predict(Xw, times)
    if Y.shape != (len(times), 70, 35, 4) or not np.isfinite(Y).all():
        raise ValueError("El modelo debe devolver un mapa WRF válido por fecha.")

    salidas = APP / "salidas"
    salidas.mkdir(exist_ok=True)
    np.savez_compressed(salidas / "prediccion.npz", Y=Y, times=times)
    return Y, times
```

**Conectar con `main()`.** Después de cargar `static` y procesar los argumentos, conservar la descarga actual y llamar a la función nueva tras cualquiera de las dos ramas. Este bloque sustituye la preparación de ventanas y la llamada a `predecir`. Retirar el guardado anterior de `prediccion.npz` de `main()` porque `generar_prediccion` ya lo escribe. El resto del código sigue usando `tmin`, `hora_min` y `helada` para generar el PNG y su resumen.

```python
if a.desde:
    X, times = get_gfs_forecast(start_date=a.desde, end_date=a.hasta or a.desde)
else:
    X, times = get_gfs_forecast(
        forecast_hours=a.horas,
        cache_path=str(APP / "gfs_cache.npz"),
    )

Y, times = generar_prediccion(X, times)
tmin, hora_min, helada = alerta_heladas(Y, times)
```

- [ ] **Santiago** confirma que el script es el punto de conexión, que la API puede seguir leyendo `Y` y `times` y que la regla de fechas queda en el pipeline GFS.

### 3. Verificar el flujo con el baseline · Giovanni y Santiago

- **Giovanni** compara `predict(Xw, times)` con el starter usando los mismos pesos, estadísticas, ventanas y horas UTC. La salida debe tener forma `(N, 70, 35, 4)`, conservar el orden de las horas y contener valores finitos.
- **Santiago y Giovanni** ejecutan el pipeline GFS con caché, comprueban que la API lea `prediccion.npz` y revisan en la app que el mapa de temperatura se alinee con el relieve de `static.npz` y muestre las horas en Lima.

Para la prueba de punta a punta, ejecutar `python app/ejemplo_producto.py --horas 24` desde la raíz con el entorno del proyecto. Con FastAPI en marcha (`uvicorn app.api.main:app`), abrir `http://127.0.0.1:8000/api/estado` y comprobar que `hay_prediccion` sea `true` y `n_horas` sea mayor que cero. En `http://127.0.0.1:8000/api/campo?var=T&hora=0`, comprobar que `z` tenga 70 filas por 35 columnas, que `unidad` sea `°C` y que la hora en Lima corresponda a la fecha UTC de esa predicción.

### 4. Incorporar el modelo del envío final · Álvaro y Giovanni

El runner de Álvaro ya exporta `model.pt`, `stats.npz` y `config.json` por corrida. Si se elige un promedio de varias corridas, también se necesita `members.json` y el conjunto de archivos de cada miembro. El runner usa una arquitectura y un cálculo del residuo distintos de los del starter. Giovanni adaptará la carga y el preprocesamiento dentro del módulo de inferencia para conservar `predict(Xw, times)` y el formato que consume la API. [Exportación del runner](https://github.com/homew0rk79/DtMP-hackaton/blob/5abf3edbb5b33e963b100355b7f7821216440f3e/train/experimentos.py#L364) · [Promedio de corridas](https://github.com/homew0rk79/DtMP-hackaton/blob/5abf3edbb5b33e963b100355b7f7821216440f3e/train/experimentos.py#L401)

- [ ] **Álvaro** confirma si el envío final usará una corrida individual o un promedio y comparte los archivos correspondientes para reproducirlo en el producto.

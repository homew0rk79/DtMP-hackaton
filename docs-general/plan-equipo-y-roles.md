# Debí Tirar Más Prompts · Reunión de kickoff y reparto de tareas

29 nov 2026 · Álvaro

**Nombre del equipo (debe ser idéntico en Luma, el formulario y Kaggle):** `Debí Tirar Más Prompts` · Repositorio: `github.com/homew0rk79/DtMP`

Propuesta para repartir el trabajo entre 4 roles y llegar al cierre del mar 8 dic, 23:59 con los 4 entregables. El modelo vale 35 de 100 puntos: el resto es producto, integración, reproducibilidad y video.

## Contexto en 1 minuto

**El reto:** convertir el pronóstico GFS (grilla 17×13, ~27 km) en mapas WRF de 3 km (70×35) de humedad, temperatura y viento para la Cordillera Blanca. Luego usar ESE mismo modelo en un producto alimentado con el GFS actual de Open-Meteo, para un usuario concreto.

| Criterio de preselección | Puntos | Quién lo cuida |
| --- | --- | --- |
| Modelo en Kaggle (proporcional al mejor score privado) | 35 | A |
| Valor para el usuario: usuario concreto y decisión real | 20 | D |
| Uso del modelo y funcionamiento de punta a punta | 15 | B |
| Originalidad de la idea | 10 | D + C |
| Reproducibilidad | 10 | B |
| Video pitch (máx. 5 min) | 10 | D |

**Filtros eliminatorios (no dan puntos, pero sin ellos quedamos fuera):**

- Nombre del equipo en Kaggle idéntico al del formulario de registro.
- Los 4 entregables a tiempo: Kaggle, repo público, producto (README o link), video.
- Score privado mayor que 0.
- El producto usa el mismo modelo de Kaggle, entrenado solo con la data oficial.
- Repo y video accesibles públicamente.

**Datos de Kaggle que corrigen las diapositivas:** son **5 envíos por día** (no 10), y al cierre se eligen 2. Se evalúan solo las horas 00, 03, …, 21 UTC. El leaderboard público es ~30% del test; el privado (~70%) define el puntaje.

## Agenda de la reunión (60 min)

La reunión termina con cada rol asignado y una persona responsable por entregable.

| Min | Bloque | Resultado esperado |
| --- | --- | --- |
| 0–10 | Inventario de habilidades: quién sabe ML, backend/frontend, edición de video, y cuántas horas reales tiene cada uno hasta el 8 dic | Tabla de habilidades y disponibilidad |
| 10–20 | Leer juntos la rúbrica y los filtros (sección anterior) | Todos entienden por qué el modelo no lo es todo |
| 20–35 | Asignar roles A–D según el inventario, no a priori | Un nombre por rol y por entregable |
| 35–50 | Lluvia de ideas de usuario, sin elegir todavía (ver riesgo de estación) | Lista de 5–10 ideas; se decide el 2 dic |
| 50–60 | Acuerdos de trabajo y tareas de mañana | Check-in diario, tablero de issues, quién valida envíos |

**Antes de la reunión, cada integrante:** clona `github.com/homew0rk79/DtMP`, baja la data de Kaggle a `data/` y corre `train/starter_notebook.ipynb` y `app/ejemplo_producto.py`, aunque no sea su rol.

## Roles

Cuatro roles, cada uno dueño de un entregable. El líder además revisa a diario que las piezas encajen.

| Rol | Responsable | GitHub | Responsabilidad principal | Entregable que posee | Perfil ideal |
| --- | --- | --- | --- | --- | --- |
| A · Modelo | Álvaro | [@homew0rk79](https://github.com/homew0rk79) | Experimentos, validación temporal, leaderboard, elegir las 2 submissions finales | A · Kaggle | ML / PyTorch |
| B · Puente modelo–producto | Giovanni | [@YoshiproRTX](https://github.com/YoshiproRTX) | Contrato, notebook reproducible `submission_notebook.ipynb`, exportar pesos + normalización, módulo de inferencia GFS → mapas 3 km | B · Repositorio | Python ordenado, testing |
| C · Producto | Santiago | [@sy11219](https://github.com/sy11219) | App (backend + frontend), mapas, alertas, LLM o lo que se agregue alrededor, caché de Open-Meteo | C · Producto | Full stack |
| D · Usuario y narrativa | Jorge | [@darkJCdark](https://github.com/darkJCdark) | Usuario y decisión real, validarlo con alguien, README, `REPORTE_PRODUCTO.md`, guion y edición del video | D · Video + reporte | Producto, comunicación |

**Por qué B importa tanto:** protege 25 puntos (15 de punta a punta + 10 de reproducibilidad). Sin un dueño explícito, A asume que C integra el modelo y C asume que A se lo entrega listo.

## Tareas por día

El hito crítico es el **jue 3 dic: producto funcionando de punta a punta con el modelo baseline**. Si se atrasa, es la alarma más importante del proyecto. Desde ahí, mejorar el modelo solo cambia los pesos.

| Día | A · Modelo | B · Puente | C · Producto | D · Usuario y narrativa |
| --- | --- | --- | --- | --- |
| Lun 30 nov | Crear equipo en Kaggle con el nombre exacto. Primer envío con el starter | Revisar que el repo esté público y todos sean colaboradores. Correr el starter de punta a punta | Correr `ejemplo_producto.py`. Probar `gfs_forecast.py` con caché | Lista de usuarios candidatos. Revisar la Guía del participante |
| Mar 1 dic | Validación temporal (últimas 2 semanas de junio). Medir error por variable | Escribir `CONTRATO.md` con A y C. Guardar estadísticas de normalización junto a los pesos | Elegir stack de la app. Esqueleto que lea un mapa 70×35×4 de prueba | Hablar con 1–2 usuarios reales o expertos. Reservar mentoría de producto |
| Mié 2 dic | Primeros experimentos (DEM, hora del día, arquitectura) | Módulo `predict(X_gfs) → mapas` que carga `models/` | Pantalla principal para la decisión del usuario | **Decidir usuario y decisión.** Primer borrador del guion |
| Jue 3 dic | Seguir experimentos; máximo 5 envíos | **Integrar el baseline en la app** | **Integrar el baseline en la app** | Probar la app como usuario. Borrador del README |
| Vie 4 – Sáb 5 dic | Mejores modelos. Exportar pesos con el formato del contrato | Notebook reproducible con semillas fijas y rutas relativas | Alertas, LLM, mapas: lo que aporte a la decisión | `REPORTE_PRODUCTO.md` (6 preguntas). Material para el video |
| Dom 6 dic | Candidato final del modelo | Cambiar pesos en la app y verificar | **Congelar funcionalidades** | Guion final |
| Lun 7 dic | Elegir las 2 submissions finales | Prueba en máquina limpia siguiendo el README (alguien que no escribió el código) | Corregir lo que falle en la prueba limpia | **Grabar y editar el video** |
| Mar 8 dic | Verificar submissions finales marcadas | Revisar checklist del repo | Margen | **Enviar el formulario en la mañana** |

## Contrato modelo–producto

B lo escribe el mar 1 dic en `CONTRATO.md` y es su dueño. Si A o C quieren cambiarlo, lo acuerdan con B primero.

| Punto | Acuerdo inicial |
| --- | --- |
| Entrada | `(N, 3, 17, 13, 4)`: ventanas `[t-2, t-1, t]` del GFS. Variables RH (%), T (K), U, V (m/s) |
| Salida | `(N, 70, 35, 4)` en las mismas unidades, fila 0 = sur |
| Orientación | GFS fila 0 = norte; WRF y DEM fila 0 = sur. Columna 0 = oeste en ambos |
| Tiempo | Todo en UTC; la app convierte a hora de Perú (UTC − 5) solo al mostrar |
| Huecos en la data | Revisar `times`: si falta t-1 o t-2, repetir la hora disponible más cercana |
| Normalización | Medias y desviaciones guardadas en `models/` junto a los pesos, nunca recalculadas en la app |
| Pesos | Solo `state_dict` (sin optimizador) en `models/`. Si pasan 100 MB, link en el README |
| Interfaz | Una función `predict(X) → Y` que la app importa; la app nunca toca el modelo por dentro |

## Riesgos y acuerdos de trabajo

El riesgo más grande no es técnico: es el cambio de estación entre la data y la demo.

| Riesgo | Por qué importa | Mitigación | Dueño |
| --- | --- | --- | --- |
| Cambio de estación | Train es feb–jun, test jul–ago (invierno) y la demo corre en diciembre (lluvias). Una alerta de heladas puede verse floja en vivo | Validar con un corte temporal. Elegir un usuario cuya decisión tenga sentido en diciembre | A + D |
| Normalización perdida | El modelo corre en la app pero predice basura | Estadísticas guardadas con los pesos (contrato) | B |
| Orientación de grillas | Mapas volteados norte–sur sin que nadie lo note | Test visual con el DEM: los nevados deben quedar donde están | B |
| Gastar envíos de Kaggle | Solo 5 por día | Un responsable valida cada envío contra la validación local | A |
| Límite de Open-Meteo | Cada descarga completa = ~221 llamadas (5,000/hora gratis) | Caché de 1–6 horas; nunca descargar por consulta | C |
| Data en el repo | Licencia CC BY-NC-SA: no se puede redistribuir | `.gitignore` ya excluye `data/`; no forzar con `git add -f` | Todos |
| Producto "decorativo" | Una interfaz que solo muestra la salida sobre test no cuenta como producto | Todo gira en torno a la decisión del usuario | D + C |

**Acuerdos propuestos:**

- Check-in diario de 15 minutos: qué hice, qué haré, qué me bloquea.
- Tareas como issues de GitHub en el repo del equipo, una etiqueta por rol.
- Ramas por tarea y PR pequeños; `main` siempre debe correr.
- Nunca subir claves de API: van en variables de entorno (`.env` ya está en `.gitignore`).
- Mentorías: se reservan con 6 horas de anticipación. Producto ~2 dic, modelo ~3 dic, pitch ~6 dic.

## Decisiones a tomar en la reunión

- [x] Quién ocupa cada rol (A, B, C, D)
- [x] Nombre exacto del equipo: `Debí Tirar Más Prompts` (verificar tildes y mayúsculas contra el formulario)
- [ ] Quién crea el equipo en Kaggle y agrega a los demás (lun 30 nov)
- [ ] Quién valida cada envío a Kaggle antes de subirlo
- [ ] Hora fija del check-in diario
- [ ] Lista de ideas de usuario (la elección final es el mié 2 dic)
- [ ] Quién consigue la Guía del participante (tiene el detalle de la rúbrica)

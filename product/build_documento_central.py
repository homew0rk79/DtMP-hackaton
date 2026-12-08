"""Regenera 00-ROL-D-DOCUMENTO-CENTRAL.md uniendo los archivos fuente del Rol D. Uso: python build_documento_central.py
Si cambias 02, 03, 04, 05, 06 o 07, vuelve a correrlo. No edites el documento central a mano."""
import re
def rd(f): return open(f, encoding='utf8').read()
def body(f, drop_h1=True):
    s = rd(f)
    if drop_h1: s = re.sub(r'^# .*\n', '', s, count=1)
    return re.sub(r'^(#+) ', lambda m: '#' + m.group(1) + ' ', s, flags=re.M).strip()
head = '''# Documento central - Rol D (Usuario y narrativa) - Debí Tirar Más Prompts

Dueño: Jorge Chamorro - Generado a partir de los archivos de `product/` (regenerar con `python build_documento_central.py`) - Reglas: sin commit ni push; cada afirmación con fuente (PDF de `paper/`, Kaggle/`Data`, o cálculo reproducible); lo no respaldado va como [S].

## Qué debe leer cada compañero (actualizado 7 dic 2026)
| Rol | Lea primero | Para qué |
|---|---|---|
| A - Modelo | Sección D3 (recomendaciones para Rol A), sección F (incluye la 5, POD/FAR/CSI) | Línea base que hay que superar (GFS interpolado: POD 0,005 con HR > 90 %; aprox. 16 veces menos inicios de infección que el WRF bajo 3 500 m), correr `verificacion_carah.py` sobre `val_pred.npy`, límites del entrenamiento |
| B - Puente de datos | Sección D3 (Rol B), sección G (aviso inicial) | **Bloqueante:** el producto carga la CNN del starter y no el ensemble de Kaggle; falta `norm_stats.npz`; el notebook de envío existe pero está en modo `prueba`; las dependencias de la API ya están en `requirements.txt` (8 dic, commit 89635de) |
| C - Producto | Sección C, sección D3 (Rol C) | Usuario, decisión, restricciones de diseño con fuente, margen de HR provisional, pueblos de 3 600 a 4 000 m con alertas casi siempre verdes |
| Todos | Sección E y "Qué no afirmar" en sección D3 | Límites declarados y afirmaciones prohibidas |

Para escribir el reporte, README o guion: usar sección G, sección H y sección I, y citar solo lo que figure en la matriz de sección D (cada fila tiene fuente y página).

## A. Qué te pidió el equipo y en qué estado está
Fuente: `docs-general/plan-equipo-y-roles.md` (rol D) y `REPORTE_PRODUCTO.md`.

| Tarea del Rol D (plan del equipo) | Estado | Dónde está |
|---|---|---|
| Lista de usuarios candidatos | Hecho | `equipo/borradores-D/01-usuarios-candidatos.md` (primera pasada) y sección C de este documento |
| Hablar con 1–2 usuarios reales o expertos; reservar mentoría | **No se pudo hacer** (requiere contactar personas). Se reemplazó por evidencia documental y se declara en la pregunta 6 | Sección E |
| Decidir usuario y decisión | Hecho | Sección C |
| Evidencia académica del usuario (árbol de causas y efectos) | Hecho | Sección C y sección D |
| Coherencia con la data de la competencia | Hecho (con cálculo reproducible) | Sección F |
| `REPORTE_PRODUCTO.md` (6 preguntas) | Las 6 redactadas con datos del repo y de Kaggle al 7 dic. Faltan tiempo de inferencia, POD del modelo y confirmar la submission final (Rol A/B) | Sección G |
| README | Borrador con pasos tomados del repo; faltan link del video, apellidos, URL final, versión de Python y el notebook de envío | Sección H |
| Guion del video (≤ 5 min) | Borrador con tiempos y citas | Sección I |
| Probar la app como usuario | **Pendiente**: depende de la app del Rol C | Aún no hay archivo |
| Grabar y editar el video (lun 7 dic) | Pendiente (Jorge) | Sección I |
| Enviar el formulario (mar 8 dic) | Pendiente (Jorge) | Aún no hay archivo |

Pendientes que no son del Rol D (cada uno con su dueño): Rol A, tiempo de inferencia, POD del modelo y submission final; Rol B, integrar el ensemble en `app/inferencia.py`, `norm_stats.npz` y el modo final de `submission_notebook.ipynb`; Rol C, margen de HR y herramientas alrededor; equipo, apellidos y link del video. Detalle en el SDD secciones 0.7 y 27.

## Índice
Qué debe leer cada compañero - B. Resumen en una página - C. Usuario, decisión y árbol de problemas - D. Fuentes y matriz de afirmaciones - D2. Coherencia metodológica - D3. Recomendaciones para los demás roles - E. Límites y lo que no se pudo hacer - F. Coherencia con los datos de la competencia - G. Reporte del producto (borrador) - H. README (borrador) - I. Guion del video (borrador)

## B. Resumen en una página
- **Usuario:** productor de papa de la Cordillera Blanca (Áncash), zona del modelo del reto (Kaggle).
- **Decisión:** cada mañana, a 24–48 h, ¿hay horas favorables a la infección por rancha (*Phytophthora infestans*) en mi zona, y debo revisar el cultivo o programar un fungicida preventivo?
- **Problema (con fuentes):** hoy se aplica por calendario o se reacciona al síntoma (Meno 2023 p. 1; Touati 2026 p. 1; Biri 2026 p. 1); en Perú se aplica en promedio 15 veces por campaña y se decide por experiencia (Pérez Barrera 2024 pp. 12, 22); el pronóstico global da una cifra por celda de ~27 km y en montaña la humedad estimada desde una estación base se subestima (Wu 2023 p. 1479).
- **Regla de riesgo:** CARAH, con HR y T horarias, las mismas variables que entrega el modelo (Wu 2023 p. 1477).
- **Dato propio de coherencia:** en los datos de entrenamiento, el GFS interpolado detecta unas 16 veces menos inicios de infección que el WRF bajo 3 500 m (5,7 veces entre 3 500 y 4 000 m); sobre 4 500 m domina el frío (sección F).
- **Diseño del producto:** salida simple (semáforo e íconos) por baja alfabetización y uso del celular casi solo para llamadas (Pérez Barrera 2024 pp. 18–19).
- **Evaluación:** aciertos, fallos y falsas alarmas de los inicios de infección (POD, FAR, CSI; Nitha 2025 p. 7), además del error de HR.
- **Estado del modelo (7 dic):** ensemble de 36 U-Net/ConvLSTM, 0,49761 en el leaderboard público (puesto 49 de 78); como decisión, el GFS interpolado con HR > 90 % tiene POD 0,005 y el POD del modelo está por medir (sección F.5).
- **Límites:** una regla fija de rancha mejora con ajuste local (Hazra y Padmanaban 2023 p. 315) y no hay observaciones para ajustarla; sin precipitación ni mojado de hoja; HR muy incierta (Chen y Luo 2025 p. 7); el modelo imita al WRF, no a estaciones; entrenado feb–jun 2024; regla no validada en los Andes; sin entrevistas a usuarios.

'''
parts = [head,
 '## C. Usuario, decisión y árbol de problemas\n\n' + body('02-arbol-problema-usuario.md'),
 '## D. Fuentes y matriz de afirmaciones\n\nLas fichas completas están en `paper/fichas/` y el índice en `paper/INDICE.md`.\n\n' + body('06-matriz-afirmaciones.md'),
 '## D2. Coherencia metodológica\n\n' + body('08-coherencia-metodologica.md'),
 '## D3. Recomendaciones para los demás roles\n\n' + body('09-recomendaciones-para-el-equipo.md'),
 '## E. Límites y lo que no se pudo hacer\n\n- No se contactó a productores ni expertos: no hay entrevistas; la decisión se fundamenta en literatura (2022–2027, Scopus/IEEE) y en los datos del reto.\n- Ninguna fuente verificada valida CARAH en los Andes peruanos ni mide ahorro de fungicida en la zona; por eso el producto no promete ahorro, dosis ni diagnóstico.\n- Que el productor viva en la cuenca del Río Santa es un supuesto [S]; la Cordillera Blanca viene de Kaggle.\n- SENAMHI ya publica un producto experimental de rancha (Blitecast, GFS de 27 km; boletín N.° 85, 2024): fuente institucional, se cita solo como antecedente. Umbrales de INIA: sin fuente; no se usan.\n- El producto del repo aún no ejecuta el modelo de Kaggle (ver aviso en sección G). El margen de HR de 85 % es provisional.\n- Eficiencia computacional: la tesis de Carhuancho (2026) reporta 13 MB y 0,08 s frente al WRF (Tabla 16, p. 75), pero su texto difiere (p. 76: 31.306 GB); no se usa. El tiempo de inferencia es el que mida el equipo con su propio modelo.',
 '## F. Coherencia con los datos de la competencia\n\n' + body('07-analisis-datos-competencia.md'),
 '## G. Reporte del producto (borrador)\n\n' + body('03-borrador-REPORTE_PRODUCTO.md'),
 '## H. README (borrador)\n\n' + body('04-borrador-README.md'),
 '## I. Guion del video (borrador)\n\n' + body('05-borrador-guion-video.md')]
open('00-ROL-D-DOCUMENTO-CENTRAL.md', 'w', encoding='utf8').write('\n\n---\n\n'.join(p.strip() for p in parts) + '\n')

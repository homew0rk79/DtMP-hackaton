"""Regenera 00-ROL-D-DOCUMENTO-CENTRAL.md uniendo los archivos fuente del Rol D. Uso: python build_documento_central.py
Si cambias 02, 03, 04, 05, 06 o 07, vuelve a correrlo. No edites el documento central a mano."""
import re
def rd(f): return open(f, encoding='utf8').read()
def body(f, drop_h1=True):
    s = rd(f)
    if drop_h1: s = re.sub(r'^# .*\n', '', s, count=1)
    return re.sub(r'^(#+) ', lambda m: '#' + m.group(1) + ' ', s, flags=re.M).strip()
head = '''# Documento central · Rol D (Usuario y narrativa) · Debí Tirar Más Prompts

Dueño: Jorge Chamorro · Generado a partir de los archivos de `product/` (regenerar con `python build_documento_central.py`) · Reglas: sin commit ni push; cada afirmación con fuente (PDF de `paper/`, Kaggle/`Data`, o cálculo reproducible); lo no respaldado va como [S].

## A. Qué te pidió el equipo y en qué estado está
Fuente: `docs-general/plan-equipo-y-roles.md` (rol D) y `REPORTE_PRODUCTO.md`.

| Tarea del Rol D (plan del equipo) | Estado | Dónde está |
|---|---|---|
| Lista de usuarios candidatos | Hecho | `equipo/borradores-D/01-usuarios-candidatos.md` (primera pasada) y §C de este documento |
| Hablar con 1–2 usuarios reales o expertos; reservar mentoría | **No se pudo hacer** (requiere contactar personas). Se reemplazó por evidencia documental y se declara en la pregunta 6 | §E |
| Decidir usuario y decisión | Hecho | §C |
| Evidencia académica del usuario (árbol de causas y efectos) | Hecho | §C y §D |
| Coherencia con la data de la competencia | Hecho (con cálculo reproducible) | §F |
| `REPORTE_PRODUCTO.md` (6 preguntas) | Preguntas 2, 3, 4, 5 y 6 redactadas; la 1 es estructura. Faltan cifras del modelo (equipo) | §G |
| README | Borrador; faltan datos de instalación y del equipo | §H |
| Guion del video (≤ 5 min) | Borrador con tiempos y citas | §I |
| Probar la app como usuario | **Pendiente**: depende de la app del Rol C | — |
| Grabar y editar el video (lun 7 dic) | Pendiente (Jorge) | §I |
| Enviar el formulario (mar 8 dic, mañana) | Pendiente (Jorge) | — |

Pendientes que no son del Rol D: pesos y métricas del modelo, instalación, link del video, nombres de integrantes.

## Índice
B. Resumen en una página · C. Usuario, decisión y árbol de problemas · D. Fuentes y matriz de afirmaciones · E. Límites y lo que no se pudo hacer · F. Coherencia con los datos de la competencia · G. Reporte del producto (borrador) · H. README (borrador) · I. Guion del video (borrador)

## B. Resumen en una página
- **Usuario:** productor de papa de la Cordillera Blanca (Áncash), zona del modelo del reto (Kaggle).
- **Decisión:** cada mañana, a 24–48 h, ¿hay horas favorables a la infección por rancha (*Phytophthora infestans*) en mi zona, y debo revisar el cultivo o programar un fungicida preventivo?
- **Problema (con fuentes):** hoy se aplica por calendario o se reacciona al síntoma (Meno 2023 p. 1; Touati 2026 p. 1; Biri 2026 p. 1); el pronóstico global da una cifra por celda de ~27 km y en montaña la humedad estimada desde una estación base se subestima (Wu 2023 p. 1479).
- **Regla de riesgo:** CARAH, con HR y T horarias, las mismas variables que entrega el modelo (Wu 2023 p. 1477).
- **Dato propio de coherencia:** en los datos de entrenamiento, el GFS interpolado detecta unas 16 veces menos inicios de infección que el WRF bajo 3 500 m; sobre 4 000 m domina el frío (§F).
- **Límites:** sin precipitación ni mojado de hoja; HR muy incierta (Chen y Luo 2025 p. 7); el modelo imita al WRF, no a estaciones; entrenado feb–jun 2024; regla no validada en los Andes; sin entrevistas a usuarios.

'''
parts = [head,
 '## C. Usuario, decisión y árbol de problemas\n\n' + body('02-arbol-problema-usuario.md'),
 '## D. Fuentes y matriz de afirmaciones\n\nLas fichas completas están en `paper/fichas/` y el índice en `paper/INDICE.md`.\n\n' + body('06-matriz-afirmaciones.md'),
 '## E. Límites y lo que no se pudo hacer\n\n- No se contactó a productores ni expertos: no hay entrevistas; la decisión se fundamenta en literatura (2022–2027, Scopus/IEEE) y en los datos del reto.\n- Ninguna fuente verificada valida CARAH en los Andes peruanos ni mide ahorro de fungicida en la zona; por eso el producto no promete ahorro, dosis ni diagnóstico.\n- Que el productor viva en la cuenca del Río Santa es un supuesto [S]; la Cordillera Blanca viene de Kaggle.\n- Alertas de SENAMHI y umbrales de INIA: sin fuente académica; no se usan.\n',
 '## F. Coherencia con los datos de la competencia\n\n' + body('07-analisis-datos-competencia.md'),
 '## G. Reporte del producto (borrador)\n\n' + body('03-borrador-REPORTE_PRODUCTO.md'),
 '## H. README (borrador)\n\n' + body('04-borrador-README.md'),
 '## I. Guion del video (borrador)\n\n' + body('05-borrador-guion-video.md')]
open('00-ROL-D-DOCUMENTO-CENTRAL.md', 'w', encoding='utf8').write('\n\n---\n\n'.join(p.strip() for p in parts) + '\n')

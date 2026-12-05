Para elaborar una tesis académica, proyecto de titulación o investigación aplicada de alto nivel, la metodología formal exige articular rigurosamente cada componente mediante el enfoque de **Revisión Sistemática de Literatura (RSL)**, la **Metodología del Marco Lógico (MML)** y metodologías de ingeniería de software/ciencia de datos (como CRISP-DM).

A continuación, se detalla la metodología completa paso a paso para cada uno de los bloques solicitados:

---

### 1. Estado del Arte (Revisión Sistemática de Literatura - RSL)

El Estado del Arte no debe ser una recopilación informal de resúmenes, sino una revisión sistemática basada en protocolos estandarizados como **PRISMA 2020**, **Kitchenham & Charters (2007)** para ingeniería y el marco **PICOC**.

#### Paso 1: Formulación de las 3 Preguntas de Investigación (RQs)
Las preguntas deben estar alineadas con la problemática y las causales del proyecto:
* **P1 (Sesgo y Complejidad):** ¿Qué evidencia documenta la literatura sobre el sesgo o subjetividad interobservador en la evaluación cualitativa/categórica del sujeto, y qué factores o zonas anatómicas dificultan la delimitación de bordes o contornos?
* **P2 (Arquitecturas e Intervención Tecnológica):** ¿Qué arquitecturas de aprendizaje profundo (convolucionales, Transformers, redes de grafos) se han aplicado para la extracción de siluetas, contornos o puntos clave en el dominio?
* **P3 (Métricas y Rendimiento Operativo):** ¿Qué evidencia cuantitativa (tasas de error, tiempos de inferencia, costo) documenta la literatura sobre las limitaciones de la medición/evaluación manual frente a métodos automatizados?

#### Paso 2: Matriz PICOC
Se define la estructura conceptual de la búsqueda:
* **P (Population):** El sujeto de estudio (ej. especie o producto en evaluación).
* **I (Intervention):** Visión computacional, procesamiento de imágenes o aprendizaje profundo.
* **C (Comparison):** Métodos tradicionales de inspección o biometría manual.
* **O (Outcomes):** Obtención de descriptores continuos, reducción del error de medición o sesgo interobservador.
* **C (Context):** Entorno de producción, cosecha o evaluación comercial.

#### Paso 3: Cadena de Búsqueda
Se construyen bloques booleanos uniendo los conceptos del PICOC con conectores `AND` y sintónimos con `OR`.
* **Scopus (`TITLE-ABS-KEY`):** Rango de años de 5 años (ej. 2022–2026), tipos de documento (artículos, ponencias), idioma.
* **IEEE Xplore (`ALL-METADATA`):** Misma lógica ajustada a campos de metadatos globales.

#### Paso 4: Criterios de Inclusión (CI) y Exclusión (CE)
* **Inclusión (CI):** Rango temporal (2022–2026); el sujeto es el foco principal; aplica técnicas de visión artificial/deep learning para contorno o morfometría; presenta datos experimentales y métricas cuantitativas; texto completo disponible.
* **Exclusión (CE):** Registros duplicados por coincidencia de DOI (CE1); estudios enfocados en temas ajenos como seguimiento, comportamiento, conteo o enfermedades sin análisis morfológico (CE2); evaluación de producto procesado/filetes y no del ejemplar completo (CE3); peso/biomasa sin geometría de forma (CE4).

#### Paso 5: Diagrama de Flujo PRISMA 2020
Se documenta el filtrado cuantitativo en 4 fases secuenciales:
1. **Identificación:** Registros totales encontrados en bases de datos (ej. 249) menos duplicados removidos (ej. 17).
2. **Cribado (Screening):** Lectura de título, resumen y palabras clave. Se descartan estudios irrelevantes (ej. 171 descartados).
3. **Elegibilidad:** Lectura a texto completo del subconjunto restante (ej. 61 reportes). Se descartan según criterios CI/CE específicos.
4. **Inclusión:** Selección del corpus final cerrado de estudios primarios (ej. 20 estudios).

#### Paso 6: Formulario de Extracción y Respuesta a las Preguntas
Se construye una matriz estructurada (con campos como especie, dataset, modelo base, mecanismo de atención, error, velocidad) y se sintetizan las respuestas a P1, P2 y P3, identificando patrones, consensos en la literatura y el **vacío de investigación** sobre el cual se posiciona la tesis.

---

### 2. Problemática (Técnica del Árbol de Problemas)

Siguiendo la metodología del ILPES/CEPAL, la problemática se diagnostica mediante la técnica del **Árbol de Problemas**.

```
                     ÁRBOLES DE PROBLEMAS Y OBJETIVOS

   [Efectos / Copa del Árbol]                          [Fines / Impacto Indirecto]
   ├── E1. Inconsistencia de valor comercial           ├── F1. Valorización comercial justa
   ├── E2. Sobrecosto en tiempo y mano de obra         ├── F2. Optimización de tiempos y costos
   └── E3. Monitoreo de baja resolución                └── F3. Registros digitales continuos
                ▲                                                   ▲
                │                                                   │
   [PROBLEMA CENTRAL / Tronco del Árbol]               [PROPÓSITO / Objetivo General]
   └── Subjetividad y variabilidad del juicio           └── Modelo de visión computacional
       visual humano en la clasificación                   para clasificación objetiva
                ▲                                                   ▲
                │                                                   │
   [CAUSAS / Raíces del Árbol]                         [MEDIOS / Objetivos Específicos]
   ├── C1. Delimitación manual de contornos            ├── OE1. Segmentación de contorno (C1)
   ├── C2. Medición física manual (calibrador)         ├── OE2. Extracción morfométrica (C2)
   └── C3. Escalas discretas/ordinales                 └── OE3. Clasificador continuo (C3)
```

#### Reglas de Formulación Rigurosa:
1. **Situaciones Negativas Reales:** Tanto las causas, el problema central como los efectos se deben redactar como estados o condiciones negativas existentes (ej. "Inprecisión...", "Lentitud...", "Subjetividad...").
2. **Regla de Oro (El problema NO es la falta de solución):** Jamás debe formularse el problema diciendo "Falta un sistema de IA" o "Ausencia de una herramienta web". Eso es confundir el problema con la falta de solución. El problema debe centrarse en la situación adversa real que sufren los usuarios o personas (ej. *Subjetividad y variabilidad del juicio visual humano en la clasificación comercial...*).
3. **Mapeo del Usuario:** Se describe cómo la situación afecta la toma de decisiones, la rentabilidad, los costos operativos o la fatiga de los actores del sistema (productores, clasificadores, evaluadores).
4. **Sustentación Factual:** Cada afirmación en el árbol de problemas (raíces, tronco y copa) debe estar respaldada por fuentes indexadas.

#### Estructura Causal Estándar:
* **Causas (Raíces):**
  * **C1 (Percepción/Contorno):** Dependencia del juicio visual para delimitar la silueta o regiones anatómicas.
  * **C2 (Cuantificación/Medición):** Dependencia de mediciones físicas manuales (lentas, invasivas o estresantes).
  * **C3 (Clasificación/Escala):** Imprecisión y baja resolución de las escalas de puntuación categóricas o cualitativas.
* **Problema Central (Tronco):** Subjetividad y variabilidad del juicio visual entre evaluadores durante la inspección manual del producto/ejemplar.
* **Efectos (Copa):**
  * **E1:** Inconsistencia de calidad y variabilidad no cuantificada del valor comercial.
  * **E2:** Sobrecosto en tiempo de manejo y mano de obra en la selección manual.
  * **E3:** Monitoreo y registro de la forma limitados a información de baja resolución.

---

### 3. Marcos de Referencia (Conceptual, Teórico y Legal)

Los marcos no deben ser un diccionario genérico; **deben referirse única y exclusivamente a los nodos de la problemática**.

* **Marco Conceptual:** Desarrolla de manera precisa cada concepto nombrado en el árbol de problemas (Contexto, C1, C2, C3, Problema Central, E1, E2, E3). Ejemplos: definición de contorno corporal, descriptores morfométricos continuos, escalas categóricas y variabilidad interobservador.
* **Marco Teórico:** Fundamenta las teorías científicas subyacentes:
  1. *Teoría del Marco Lógico y causalidad ascendente*.
  2. *Teoría de los niveles de medición y resolución de rasgos:* Demuestra que las variables cuantitativas continuas reducen el error y capturan mayor varianza que las escalas categóricas discretas.
  3. *Propiedad psicofísica de falibilidad del juicio humano:* Demuestra que la variabilidad inter/intra-evaluador es una propiedad intrínseca de la inspección visual.
  4. *Teoría de forma de referencia y desviación continua:* Cuantificación de desviaciones respecto a una geometría estándar.
* **Marco Legal:** Analiza las normas sectoriales (Leyes de desarrollo, reglamentos sanitarios y de inocuidad). Se debe demostrar formalmente qué aspectos regulan (ej. volumen, higiene) y constatar los vacíos (ej. la norma no define estándares estéticos de contorno), justificando la propuesta del proyecto.

---

### 4. Objetivos y Resultados Esperados (Matriz de Marco Lógico)

Los objetivos se construyen convirtiendo las situaciones negativas del árbol de problemas en estados positivos deseados (Árbol de Objetivos).

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          CADENA CAUSAL DEL PROYECTO                         │
├───────────────────────────────────┬─────────────────────────────────────────┤
│ Árbol de Problemas (Negativo)     │ Árbol de Objetivos / MML (Positivo)     │
├───────────────────────────────────┼─────────────────────────────────────────┤
│ Problema Central (Tronco)         │ Objetivo General (Propósito)            │
│ Causa C1 (Delimitación manual)    │ Objetivo Específico 1 (OE1 - Módulo 1)  │
│ Causa C2 (Medición física)        │ Objetivo Específico 2 (OE2 - Módulo 2)  │
│ Causa C3 (Escalas discretas)      │ Objetivo Específico 3 (OE3 - Módulo 3)  │
└───────────────────────────────────┴─────────────────────────────────────────┘
```

#### Objetivo General (Propósito)
Responde directamente al problema central: propone reemplazar el juicio visual variable por un modelo computacional que entregue una medida objetiva y reproducible.

#### Objetivos Específicos (Medios)
Cada objetivo específico resuelve una única causa de la raíz:
* **OE1 (Causa C1):** Desarrollar/implementar el módulo de segmentación automática para delimitar el contorno completo.
* **OE2 (Causa C2):** Sistematizar la extracción de descriptores morfométricos continuos y calibración métrica a partir de imágenes.
* **OE3 (Causa C3):** Diseñar el modelo de decisión/clasificación basado en la desviación continua respecto a una referencia geométrica.

#### Resultados Esperados (RE) e Indicadores Objetivamente Verificables (IOV)
Cada OE se desglosa en Resultados Esperados con sus respectivos IOVs sustanciados en la literatura:

| OE | Resultado Esperado (RE) | Medio de Verificación | Indicador Objetivamente Verificable (IOV) | Sustento Numérico en Literatura |
| :--- | :--- | :--- | :--- | :--- |
| **OE1** | **RE1.3:** Modelo de segmentación de contornos | Repositorio, código y reporte de prueba | **Boundary IoU \\(\ge 82.1\%\\)** (meta 89.4%) en el conjunto de prueba. | Umbrales de Zhu et al. (2026, p. 9). |
| **OE2** | **RE2.3:** Algoritmo de extracción de variables | Código fuente y reporte de validación biométrica | **Error relativo promedio \\(\le 5.5\%\\)** en longitudes/alturas y **\\(\le 5.34\%\\)** en ratios. | Tonachella et al. (2022), Gu et al. (2026) y Feng et al. (2025). |
| **OE3** | **RE3.1:** Modelo de clasificación continua | Reporte de matriz de confusión y concordancia | **Kappa de Cohen \\(\ge 0.68\\)** (meta 0.81) de acuerdo con el experto. | Coeficientes de Banno et al. (2024) y Lindberg et al. (2023). |

---

### 5. Métodos, Herramientas y Procedimientos

* **Metodología de Desarrollo:** Se adopta un estándar metodológico para proyectos de ciencia de datos/IA, como **CRISP-DM** (seis fases: Comprensión del negocio, Comprensión de datos, Preparación de datos, Modelado, Evaluación y Despliegue).
* **Herramientas:** Lenguajes (Python), librerías de aprendizaje profundo (PyTorch, OpenCV, SciPy), herramientas de anotación (LabelMe) y marcos de despliegue (Streamlit).
* **Procedimientos:** Secuencia cronológica que detalla el flujo desde la curaduría del dataset (~1 000 imágenes), preprocesamiento, partición estratificada (entrenamiento, validación y prueba), entrenamiento con aumentación de datos, benchmarking de arquitecturas, pruebas de ablación, hasta la evaluación en el conjunto de prueba un solo uso.

---

### 6. Resultados, Discusiones, Conclusiones y Trabajos Futuros

* **Resultados:** Presentación objetiva de las métricas obtenidas por los modelos (mIoU, Boundary IoU, Error relativo %, Kappa de Cohen, matrices de confusión, sensibilidad y especificidad).
* **Discusiones (Alcance y Limitaciones):**
  * **Alcance:** Define el rango exacto de operación (ej. imágenes estáticas en plano cenital con referencia métrica, ejemplares completos).
  * **Limitaciones:** Aceptación explícita de bordes o factores biológicos que pueden alterar la forma (grasa visceral, estado digestivo, rigidez cadavérica) y la herencia del criterio de anotación cuando se trabaja con un único especialista.
* **Conclusiones:** Síntesis cualitativa y cuantitativa que responde directamente al Objetivo General y a cada Objetivo Específico, validando la hipótesis central del proyecto.
* **Trabajos Futuros:** Propuestas de investigación emergentes para superar las limitaciones encontradas (ej. extensión a modelos 3D, integración en tiempo real en sistemas embebidos de campo, o automatización de cámaras submarinas).
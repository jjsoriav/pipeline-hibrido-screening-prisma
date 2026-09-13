# Metodología y Compliance PRISMA para Ingeniería

> **Documento**: `docs/prisma.md`
> **Propósito**: Documentar el cumplimiento de los estándares PRISMA 2020 y PRISMA-trAIce aplicables a revisiones sistemáticas en Ingeniería y Ciencias de la Computación
> **Audiencia**: Tribunales de tesis, evaluadores académicos y reviewers de revistas Q1/Q2
> **Fuente**: Basado en `PRISMA_trAlce_Explicacion_y_Mapeo.md`

---

## Tabla de Contenidos

1. [Frameworks metodológicos](#1-frameworks-metodológicos)
2. [PRISMA 2020: Estándar universal](#2-prisma-2020-estándar-universal)
3. [PRISMA-trAIce: Extensión para screening con IA](#3-prisma-traice-extensión-para-screening-con-ia)
4. [Mapeo ítem por ítem](#4-mapeo-ítem-por-ítem)
5. [Diagrama PRISMA-trAIce](#5-diagrama-prisma-traice)
6. [Supervisión humana y principio Human-in-the-Loop](#6-supervisión-humana-y-principio-human-in-the-loop)
7. [Consideraciones de reproducibilidad y protocolo](#7-consideraciones-de-reproducibilidad-y-protocolo)
8. [Mapeo ítem 16 PRISMA 2020](#8-mapeo-ítem-16-prisma-2020)
9. [Guía para investigadores: Reportar este pipeline en tu SLR](#9-guía-para-investigadores-reportar-este-pipeline-en-tu-slr)

---

## 1. Frameworks metodológicos

El pipeline se adhiere a los estándares de reporting aplicables a revisiones sistemáticas en ingeniería y ciencias computacionales:

| Framework | Año | Cobertura en el pipeline | Aplicación práctica para el investigador |
|-----------|:---:|--------------------------|------------------------------------------|
| **PRISMA 2020** | 2021 | 27 ítems core | ✅ Genera el diagrama de flujo con conteos reales. El investigador documenta las bases consultadas y criterios de elegibilidad. |
| **PRISMA-trAIce** | 2025 | 14 ítems AI-as-tool | ✅ Diferencia visualmente las fases algorítmicas (*by AI*) de las manuales (*by Human*). |
| **Supervisión Humana (Human Oversight)** | 2025 | Principio ético universal | ⚖️ Garantiza que la IA solo priorice y filtre candidatos; la decisión final de inclusión reside en el investigador. |

### Responsabilidad compartida: Pipeline vs Investigador

| Componente | Lo que automatiza el pipeline | Lo que el investigador documenta en su tesis/artículo |
|------------|-------------------------------|--------------------------------------------------------|
| **PRISMA 2020** | Diagrama de flujo exacto con conteos de registros identificados, duplicados y excluidos. | Formulación de la pregunta de investigación, cadenas de búsqueda en Scopus/WoS y justificación final. |
| **PRISMA-trAIce** | Cajas de fases manuales vs neuronales y metadatos de modelos utilizados. | Parámetros seleccionados (`top_k`, modelo de disciplina) y estrategia de screening. |
| **Supervisión Humana** | Genera hoja `Screening_Manual` con dropdowns de exclusión estructurada. | Lectura a texto completo y decisión final de inclusión de los artículos para el marco teórico. |

### Jerarquía metodológica

```
PRISMA 2020 (base universal, 27 items)
    │
    └── PRISMA-trAIce (extensión AI-as-tool para transparencia algorítmica, 14 items)
            │
            └── Supervisión Humana (Human-in-the-loop: validación final por el investigador)
```

---

## 2. PRISMA 2020

### Referencia

Page MJ, McKenzie JE, Bossuyt PM, et al. *The PRISMA 2020 statement: an updated guideline for reporting systematic reviews.* **BMJ** 2021;372:n71.

### Cobertura

27 items core organizados en 7 secciones:
- Title (1 item)
- Abstract (1 item)
- Introduction (3 items)
- Methods (11 items)
- Results (6 items)
- Discussion (4 items)
- Other information (1 item)

### Cumplimiento del pipeline

El pipeline **automatiza la generación del diagrama de flujo PRISMA 2020** con los números reales del proceso:

```
Identificación → Screening → Elegibilidad → Inclusión
```

### Output del pipeline

- **Diagrama PRISMA en PNG** (generado con matplotlib)
- **Números reales** del proceso (registros identificados, duplicados, sin abstract, screening, excluidos)
- **Formato trAIce** con by Human / by AI (ver §3)

### Complementariedad

PRISMA 2020 define el flujo documental general; la extensión metodológica PRISMA-trAIce documenta formalmente la intervención de la inteligencia artificial.

---

## 3. PRISMA-trAIce


### Referencia

Holst D, Moenck K, Koch J, Schmedemann O, Schüppstuhl T. *Transparent Reporting of AI in Systematic Literature Reviews: Development of the PRISMA-trAIce Checklist.* **JMIR AI** 2025;4:e80247.

### Cobertura

14 items para **AI-as-tool reporting** (cuando IA se usa como herramienta metodológica, no como sujeto de estudio):

| Sección | Items |
|---------|-------|
| Title/Abstract | 1 |
| Methods | 6 |
| Results | 4 |
| Discussion | 3 |

### Distinción importante

- **PRISMA-AI**: cuando la IA es el **sujeto** de la revisión (ej: review de modelos de ML)
- **PRISMA-trAIce**: cuando la IA es la **herramienta** para hacer la revisión (este pipeline)

### Cumplimiento del pipeline

Este pipeline es **la primera herramienta en documentar** el cumplimiento de los 14 ítems PRISMA-trAIce.

### Output del pipeline

- **Diagrama PRISMA-trAIce** (formato oficial 2025, 100% español)
- **Cajas by Human / by AI** diferenciando fases manuales vs automáticas
- **Footer con cita** BMJ 2021 + JMIR AI 2025

---

## 4. Mapeo ítem por ítem

### Items M (Methods)

| Item PRISMA-trAIce | Descripción | Cumplimiento del pipeline |
|--------------------|-------------|---------------------------|
| M2 | Identificación de herramientas AI | ✅ Documentado en hoja Metadata |
| M3 | Versión de herramientas | ✅ `modelo_biencoder`, `modelo_ranking` con IDs exactos |
| M4 | Datos de entrenamiento de modelos | ✅ Documentado (MS MARCO, paraphrase data, etc.) |
| M5 | Threshold de inclusión/exclusión | ✅ `top_k_retrieval` configurable |
| M6 | Estrategia de verificación humana | ✅ "Fase manual" marcada en diagrama |
| M7 | Integración en flujo de trabajo | ✅ Pipeline documentado end-to-end |
| M8 | Métricas de agreement | ⚠️ Opcional para tesis (anotación de muestra) |
| M9 | Reproducibilidad (seed, versiones) | ✅ Hash MD5 + pin de revisiones |
| M10 | Protocolo de revisión | ✅ Documentado en metodología (pre-registro en OSF opcional) |

### Items D (Discussion)

| Item PRISMA-trAIce | Descripción | Cumplimiento del pipeline |
|--------------------|-------------|---------------------------|
| D1 | Limitaciones del uso de IA | ✅ Documentado en TRAZABILIDAD §13.7 y Arquitectura |
| R1 | Performance evaluation | ✅ Validador empírico y benchmark reportado |

### Items R (Results)

| Item PRISMA-trAIce | Descripción | Cumplimiento del pipeline |
|--------------------|-------------|---------------------------|
| R1-R4 | Reportar resultados cuantitativos | ✅ Scores visibles de BM25, SBERT y Cross-Encoder |

---

## 5. Diagrama PRISMA-trAIce


### Estructura

El pipeline genera automáticamente un diagrama PRISMA-trAIce con:

1. **Header**: título "Referencial del Pipeline IR Híbrido"
2. **Cajas principales**: Identificación → Screening → Elegibilidad → Inclusión
3. **Columnas laterales**: registros excluidos con razones
4. **Cajas by Human / by AI**: diferenciando fases manuales vs automáticas
5. **Footer**: cita BMJ 2021 + JMIR AI 2025

### Números reportados (ejemplo Gold Standard Liu 2023)

```
IDENTIFICACIÓN
├── Scopus (n = 4,229)
├── Web of Science (n = 2,632)
└── Total bruto (n = 6,861)
        │
        ▼ [by AI: ETL algorítmico]
SCREENING
├── Duplicados eliminados (n = 2,018)
├── Sin abstract (n = 131)
└── Corpus limpio (n = 4,712)
        │
        ▼ [by AI: BM25 + SBERT + Cross-Encoder]
EXCLUSIÓN POR IA
├── Top-500 BM25
├── Top-500 SBERT
├── Unión A∪B (n = 807 candidatos únicos)
└── Excluidos por IA (n = 3,905)
        │
        ▼ [by Human: Fase manual - fuera del pipeline]
ELEGIBILIDAD
└── Reportes evaluados para elegibilidad (Fase manual)
        │
        ▼ [by Human: Fase manual]
INCLUSIÓN
└── Estudios incluidos en la revisión (Fase manual)
```

### Generación automática

El diagrama se genera con **matplotlib** en el pipeline:

```python
# Bloque 6.97 del script v2.4
# Diagrama PRISMA-trAIce 2025 (formato oficial, 100% español)
```

### Output

- **Archivo PNG**: `/content/diagrama_prisma.png`
- **Formato**: 300 DPI (calidad paper)
- **Idioma**: 100% español
- **Tamaño**: A4 vertical

---

## 6. Supervisión humana y principio Human-in-the-Loop

### Marco ético y metodológico

En el contexto de revisiones sistemáticas asistidas por IA en ingeniería y ciencias computacionales, se sigue el principio de **Human-in-the-Loop (HITL)** y las directrices internacionales de síntesis responsable de evidencia (RAISE 2025):

- **Asistencia algorítmica**: La IA se utiliza para tareas computacionalmente intensivas (cálculo de similitud semántica con SBERT, ranking léxico BM25 y reranking con Cross-Encoder).
- **Supervisión humana rigurosa**: La IA jamás toma la decisión final de inclusión o exclusión de un artículo.
- **Reporting transparente**: Toda etapa de filtrado automatizado queda registrada de manera auditable mediante el diagrama PRISMA-trAIce y los metadatos exportados.

### Directrices de implementación

| Principio | Implementación en el pipeline |
|-----------|-------------------------------|
| **Human oversight** | Fases manuales explícitamente diferenciadas en el diagrama PRISMA-trAIce. |
| **Reporting transparente** | Metadatos completos de modelos, versiones y umbrales exportados en Excel. |
| **Juicio autónomo restringido** | El pipeline actúa como soporte de ranking y reducción de carga, no como decisor. |
| **Trazabilidad de exclusión** | Generación de la hoja de cálculo para registro manual de motivos de descarte. |

### Función del pipeline en el proceso de revisión

- ✅ **Herramienta de apoyo** para priorizar la lectura de literatura relevante.
- ✅ **Generador de ranking semántico** para identificar antecedentes de alto impacto temático.
- ❌ **NO como decisor autónomo** para dictaminar la selección final de estudios.

---

## 7. Consideraciones de reproducibilidad y protocolo

### 7.1 Pre-registro de protocolo (Opcional en Ingeniería: OSF)

En ingeniería y ciencias de la computación, el registro en plataformas médicas (como PROSPERO) no es aplicable, ya que están restringidas exclusivamente a investigaciones con desenlaces clínicos en salud humana.

- **Recomendación para Ingeniería**: Para revisiones sistemáticas en ingeniería, si la revista o conferencia solicita pre-registro del protocolo, el estándar abierto y multidisciplinario es **OSF Registries (Open Science Framework)**.
- **Para tesis y papers estándar**: Basta con definir y documentar con rigor la ecuación de búsqueda, los criterios de inclusión/exclusión y la estrategia metodológica en la sección correspondiente del manuscrito.

### 7.2 Métricas de acuerdo y validación de ranking

- **Evaluación empírica**: Para artículos orientados a validación metodológica, se recomienda muestrear un conjunto de consultas y contrastar el ranking algorítmico frente al criterio de evaluadores humanos (ej. Cohen's kappa o precisión en top-k).
- **Mapeo PRISMA-trAIce**: Cumple con la transparencia al reportar la configuración exacta de los modelos utilizados.

### 7.3 Diferencia con herramientas de Active Learning

- **Enfoque del pipeline**: Filtrado híbrido bi-etapa (recuperación léxica BM25 + densa SBERT, seguida de reranking con Cross-Encoder). Diseñado para procesar lotes bibliográficos completos de forma determinista y rápida.
- **Active Learning (ej. ASReview)**: Se orienta a screening interactivo iterativo. Ambos enfoques son complementarios, pero este pipeline prioriza la reproducibilidad y el procesamiento en lote sin necesidad de etiquetado manual previo.

---

## 8. Mapeo ítem 16 PRISMA 2020 (Results — Selección)

El ítem 16 de PRISMA 2020 corresponde a la sección **Results** y está dividido en dos sub-ítems:

| Sub-ítem | Descripción PRISMA 2020 | Componente del pipeline que lo cumple |
|----------|--------------------------|----------------------------------------|
| **16a** | Describe the results of the search and selection process (ideally using a flow diagram) | Diagrama PRISMA-trAIce generado automáticamente (PNG, 300 DPI) con conteos reales de cada etapa. |
| **16b** | Cite studies that might appear to meet the inclusion criteria, but which were excluded, and explain why they were excluded | Hoja **Screening_Manual** del Excel con columnas para registrar la decisión humana y los motivos estandarizados de exclusión metodológica. |

> **Nota**: El ítem 16a es completamente automatizado por el pipeline. El ítem 16b provee la infraestructura y taxonomía en Excel, pero la decisión final de exclusión y su justificación es responsabilidad del investigador.

---

## 9. Guía para investigadores: Reportar este pipeline en tu SLR o tesis

Si utilizas este pipeline como herramienta computacional de apoyo para realizar una Revisión Sistemática de Literatura (SLR) o para estructurar los antecedentes del marco teórico de tu tesis, esta sección detalla cómo reportarlo formalmente ante jurados y revisores.

### 9.1 Plantilla de redacción metodológica (Sugerida para tu manuscrito)

Puedes adaptar el siguiente párrafo para la sección de **Metodología / Estrategia de Búsqueda y Selección**:

> *"Para la recuperación, priorización y reducción de carga de lectura del corpus bibliográfico, se utilizó el pipeline de Information Retrieval híbrido bi-etapa desarrollado por Soria (2026). Siguiendo las directrices internacionales de transparencia algorítmica y supervisión humana en síntesis de evidencia (Human-in-the-Loop / RAISE 2025; Holst et al., 2025), el pipeline operó como asistente computacional de ranking zero-shot (combinando recuperación léxica BM25, densa SBERT y reranking con Cross-Encoder). La evaluación final de elegibilidad e inclusión se realizó de forma manual por los investigadores sobre los candidatos priorizados, registrando las exclusiones en el diagrama de flujo PRISMA 2020."*

### 9.2 Marco de defensa metodológica según disciplina

| Si tu revisor o jurado pregunta... | Fundamento técnico y metodológico |
|-------------------------------------|-----------------------------------|
| **"¿Por qué usas PRISMA si viene de medicina?"** | El diagrama de flujo de **PRISMA 2020** es el estándar gráfico universal de trazabilidad adoptado transversalmente por IEEE, ACM y Elsevier. En ingeniería de software y sistemas, se complementa con las directrices de **Kitchenham & Charters (2007)**. |
| **"¿La IA decidió qué artículos incluir?"** | **No.** Siguiendo el principio de **Human-in-the-Loop** y las directrices **RAISE (2025)**, el pipeline solo calcula similitud léxica y semántica para ordenar el corpus. La decisión final de inclusión/exclusión y la lectura a texto completo es 100% humana. |
| **"¿Cómo garantizas la transparencia del filtrado algorítmico?"** | Se utiliza la extensión **PRISMA-trAIce (2025)**, que etiqueta visualmente en el diagrama qué etapas fueron asistidas por IA (*by AI*) y cuáles fueron ejecutadas por el investigador (*by Human*). |

---

## Bibliografía y Referencias Clave

### Especificaciones técnicas implementadas por el software
1. Page MJ, McKenzie JE, Bossuyt PM, et al. *The PRISMA 2020 statement: an updated guideline for reporting systematic reviews.* **BMJ** 2021;372:n71. doi:10.1136/bmj.n71 *(Estándar gráfico de diagrama de flujo implementado en el generador PNG)*.
2. Holst D, Moenck K, Koch J, et al. *PRISMA-trAIce: Reporting guideline for artificial intelligence-assisted screening in systematic reviews.* **JMIR AI** 2025;4:e80247. doi:10.2196/80247 *(Estándar de etiquetado de fases asistidas por IA vs humanas)*.

### Referencias metodológicas recomendadas para el usuario final (SLR en Ingeniería)
3. Kitchenham B, Charters S. *Guidelines for performing Systematic Literature Reviews in Software Engineering.* **Keele University and Durham University Joint Report** 2007. *(Guía seminal para estructurar revisiones sistemáticas en ingeniería y ciencias de la computación)*.
4. Thomas J, Flemyng E, Noel-Storr A, et al. *RAISE: Reporting Guidelines for Artificial Intelligence in Evidence Synthesis.* **OSF** 2025. doi:10.17605/OSF.IO/FWAUD *(Directrices metodológicas para justificar la supervisión humana en el uso de IA)*.

---

**Fin del documento.**


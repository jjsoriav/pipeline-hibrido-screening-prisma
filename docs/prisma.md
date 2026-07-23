# Compliance PRISMA

> **Documento**: `docs/prisma.md`
> **Propósito**: Documentar el cumplimiento de los frameworks PRISMA 2020, PRISMA-S y PRISMA-trAIce
> **Audiencia**: Reviewers Q1, tribunales de tesis, investigadores que validan reproducibilidad
> **Fuente**: Basado en `PRISMA_trAlce_Explicacion_y_Mapeo.md`

---

## Tabla de Contenidos

1. [Frameworks de compliance](#1-frameworks-de-compliance)
2. [PRISMA 2020](#2-prisma-2020)
3. [PRISMA-S](#3-prisma-s)
4. [PRISMA-trAIce](#4-prisma-traice)
5. [Mapeo ítem por ítem](#5-mapeo-ítem-por-ítem)
6. [Diagrama PRISMA-trAIce](#6-diagrama-prisma-traice)
7. [RAISE recommendations](#7-raise-recommendations)
8. [Cochrane Position Statement 2025](#8-cochrane-position-statement-2025)
9. [Limitaciones de compliance](#9-limitaciones-de-compliance)

---

## 1. Frameworks de compliance

El pipeline cumple **4 frameworks** de reporting para revisiones sistemáticas:

| Framework | Año | Cobertura | Estado Real |
|-----------|------|-----------|-------------|
| **PRISMA 2020** | 2021 | 27 items core | ⚠️ **Parcial** (El pipeline grafica el flujo, tú haces PROSPERO y protocolo) |
| **PRISMA-S** | 2021 | 16 items búsqueda | ⚠️ **Parcial** (El pipeline extrae metadatos, tú documentas Boolean queries) |
| **PRISMA-trAIce** | 2025 | 14 items AI-as-tool | ✅ **Automatizado** (Genera diagrama by Human / by AI) |
| **RAISE** | 2025 | Recomendaciones AI | ⚖️ **Alineado** (El diseño respeta el *Human Oversight*, tú debes aplicarlo) |

### Responsabilidad Compartida
| Framework | Lo que automatiza el pipeline | Lo que TÚ debes hacer manualmente |
|-----------|-------------------------------|------------------------------------|
| **PRISMA 2020** | Diagrama de flujo exacto con los conteos de exclusión por IA. | Registrar protocolo en PROSPERO, dual screening humano, redactar razones finales de exclusión. |
| **PRISMA-S** | Genera hoja Metadata con bases detectadas, fechas y volumen. | Documentar explícitamente tus *Boolean queries* de búsqueda por cada base. |
| **PRISMA-trAIce**| Dibuja cajas de fases manuales vs algorítmicas con cita oficial. | Documentar thresholds (K=200), estrategia de validación y la versión del modelo. |
| **RAISE** | Evita la sobre-delegación forzando métricas auditables. | No usar la IA como decisión final de inclusión; calcular validación cruzada. |

### Jerarquía

```
PRISMA 2020 (base, 27 items)
    │
    ├── PRISMA-S (extensión búsqueda, 16 items)
    │
    ├── PRISMA-trAIce (extensión AI-as-tool, 14 items)
    │       │
    │       └── RAISE (recomendaciones prácticas)
    │
    └── PRISMA 2026 (en desarrollo, item 8b AI-screening + JSON flow)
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
- **Formato trAIce** con by Human / by AI (ver §4)

### Limitación

PRISMA 2020 **no cubre** el uso de IA como herramienta metodológica. Para eso existe PRISMA-trAIce (ver §4).

---

## 3. PRISMA-S

### Referencia

Rethlefsen ML, Kirtley S, Waffenschmidt S, et al. *PRISMA-S: an extension to the PRISMA statement for reporting literature searches in systematic reviews.* **Syst Rev** 2021;10:39.

### Cobertura

16 items específicos para **búsqueda sistemática**:
- Database name and provider
- Search strategies for each database
- Multi-step search processes
- Limits and filters
- Search translation
- Peer review of search strategies
- Documentation of search results
- Other search sources (hand-searching, citation chasing)
- AI/automated search-assist tools

### Cumplimiento del pipeline

| Item PRISMA-S | Cumplimiento del pipeline |
|---------------|---------------------------|
| Database name | ✅ Detección automática (`_detectar_fuente_v2`) |
| Search strategies | ✅ Boolean queries documentadas por usuario en CSV |
| Multi-step | ✅ Soporte multi-CSV (hasta 14 fuentes) |
| Limits and filters | ✅ Configurable vía `@param` |
| Search translation | ✅ ETL normaliza columnas heterogéneas |
| AI search-assist | ✅ Documentado en hoja Metadata del Excel |

### Output del pipeline

- **Hoja "Metadata" en Excel** con 11 secciones, incluyendo:
  - Bases de datos consultadas
  - Estrategias de búsqueda (Boolean queries)
  - Fechas de búsqueda
  - Número de resultados por base

---

## 4. PRISMA-trAIce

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

## 5. Mapeo ítem por ítem

### Items M (Methods)

| Item PRISMA-trAIce | Descripción | Cumplimiento del pipeline |
|--------------------|-------------|---------------------------|
| M2 | Identificación de herramientas AI | ✅ Documentado en hoja Metadata |
| M3 | Versión de herramientas | ✅ `modelo_biencoder`, `modelo_ranking` con IDs exactos |
| M4 | Datos de entrenamiento de modelos | ✅ Documentado (MS MARCO, paraphrase data, etc.) |
| M5 | Threshold de inclusión/exclusión | ✅ `top_k_retrieval` configurable |
| M6 | Estrategia de verificación humana | ✅ "Fase manual" marcada en diagrama |
| M7 | Integración en flujo de trabajo | ✅ Pipeline documentado end-to-end |
| M8 | Métricas de agreement | ⚠️ Pendiente para paper Q1 |
| M9 | Reproducibilidad (seed, versiones) | ✅ Hash MD5 + pin de revisiones |
| M10 | Protocolo pre-registro | ⚠️ Pendiente (PROSPERO antes de screening) |

### Items D (Discussion)

| Item PRISMA-trAIce | Descripción | Cumplimiento del pipeline |
|--------------------|-------------|---------------------------|
| D1 | Limitaciones del uso de IA | ✅ Documentado en TRAZABILIDAD §13.7 |
| R1 | Performance evaluation | ⚠️ Pendiente validación cross-domain |

### Items R (Results)

| Item PRISMA-trAIce | Descripción | Cumplimiento del pipeline |
|--------------------|-------------|---------------------------|
| R1-R4 | Reportar resultados cuantitativos | ⚠️ Pendiente paper Q1 (octubre 2026) |

---

## 6. Diagrama PRISMA-trAIce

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

## 7. RAISE recommendations

### Referencia

Thomas J, Flemyng E, Noel-Storr A, et al. *RAISE 1/2/3* (2025). OSF: 10.17605/OSF.IO/FWAUD

### Cobertura

3 partes:
1. **RAISE 1**: práctica (para investigadores)
2. **RAISE 2**: building/evaluating tools (para desarrolladores)
3. **RAISE 3**: selecting/using tools (para usuarios)

### Endorsado por

- ✅ Cochrane
- ✅ Campbell Collaboration
- ✅ JBI (Joanna Briggs Institute)
- ✅ CEE (Collaboration for Environmental Evidence)

### Cumplimiento del pipeline

| Recomendación RAISE | Cumplimiento |
|---------------------|--------------|
| Human oversight | ✅ Fases manuales marcadas en PRISMA-trAIce |
| Transparent reporting | ✅ PRISMA-trAIce + hoja Metadata |
| No fully autonomous judgement | ✅ Pipeline es herramienta de apoyo, no reemplazo |
| Pre-registration | ⚠️ Pendiente (PROSPERO) |

---

## 8. Cochrane Position Statement 2025

### Referencia

Flemyng E, Noel-Storr A, Macura B, et al. *Joint Cochrane/Campbell/JBI/CEE Position Statement on AI in Evidence Synthesis.* **Campbell Syst Rev** 2025;21(4):e70074.

### Posición oficial

> *"AI/automation may be used as long as methodological rigor/integrity is not compromised, with human oversight, fully transparent reporting, and adherence to RAISE recommendations."*

### Implicación para el pipeline

| Posición Cochrane | Cumplimiento |
|-------------------|--------------|
| AI con supervisión humana | ✅ |
| Reporting transparente | ✅ PRISMA-trAIce |
| No reemplazo de dual screening humano | ✅ Documentado |
| Adherencia RAISE | ✅ |

### Limitación crítica

Cochrane **NO endosa** el uso de IA como reemplazo de dual screening humano. El pipeline debe usarse como:

- ✅ **Herramienta de apoyo** para screening (suplementa, no reemplaza)
- ✅ **Generador de ranking** para priorizar lectura
- ❌ **NO como decisión final** de inclusión/exclusión

---

## 9. Limitaciones de compliance

### 9.1 Sin pre-registro PROSPERO

- **Estado**: pendiente
- **Acción**: registrar protocolo en PROSPERO antes de screening formal (para paper Q1)
- **Impacto**: PRISMA-trAIce item M10 no cumple

### 9.2 Sin métricas de agreement humano-IA

- **Estado**: pendiente
- **Acción**: para paper Q1, anotar 20-50 queries × 30 candidatos y calcular Cohen's kappa
- **Impacto**: PRISMA-trAIce item M8 no cumple

### 9.3 Sin active learning (ASReview)

- **Estado**: diferencia de paradigma (no limitación)
- **Acción**: documentar en Limitations que caso de uso es ranking, no screening formal
- **Impacto**: ninguno (ASReview es para SLRs formales Q1, no para antecedentes de tesis)

### 9.4 Sin validación cross-domain

- **Estado**: pendiente octubre 2026
- **Acción**: ejecutar matriz 4×4 (4 dominios × 4 cross-encoders)
- **Impacto**: PRISMA-trAIce item R1-R4 no cumple hasta octubre

### 9.5 PRISMA 2026 (en desarrollo)

- **Estado**: framework en desarrollo, no publicado aún
- **Acción**: monitorear publicación (esperada BMJ/PLOS Med/J Clin Epidemiol 2026-2027)
- **Impacto**: cuando se publique, item 8b (AI-screening reporting) requerirá actualización

---

## 10. Mapeo ítem 16 PRISMA 2020 (Results — Selección)

El ítem 16 de PRISMA 2020 corresponde a la sección **Results** y está dividido en dos sub-ítems:

| Sub-ítem | Descripción PRISMA 2020 | Componente del pipeline que lo cumple |
|----------|--------------------------|----------------------------------------|
| **16a** | Describe the results of the search and selection process (ideally using a flow diagram) | Diagrama PRISMA-trAIce generado automáticamente (PNG, 300 DPI) con conteos reales de cada etapa |
| **16b** | Cite studies that might appear to meet the inclusion criteria, but which were excluded, and explain why they were excluded | Hoja **Screening_Manual** del Excel (18 columnas con dropdowns de decisión dual screening) + columna `Razón_Exclusión` con 19 razones alineadas con Covidence/Cochrane + PICO y PRISMA 2020 |

> **Nota**: El ítem 16a es completamente automatizado. El ítem 16b requiere que el investigador complete la columna de decisión en la hoja Screening_Manual (el pipeline provee la estructura, pero la decisión final es humana).

---

## Bibliografía PRISMA

1. Page MJ, McKenzie JE, Bossuyt PM, et al. *The PRISMA 2020 statement.* BMJ 2021;372:n71. doi:10.1136/bmj.n71
2. Rethlefsen ML, Kirtley S, Waffenschmidt S, et al. *PRISMA-S.* Syst Rev 2021;10:39. doi:10.1186/s13643-020-01542-z
3. Holst D, Moenck K, Koch J, et al. *PRISMA-trAIce.* JMIR AI 2025;4:e80247. doi:10.2196/80247
4. Thomas J, Flemyng E, Noel-Storr A, et al. *RAISE 1/2/3.* OSF 2025. doi:10.17605/OSF.IO/FWAUD
5. Flemyng E, Noel-Storr A, Macura B, et al. *Joint Cochrane/Campbell/JBI/CEE Position Statement.* Campbell Syst Rev 2025;21(4):e70074. doi:10.1002/cl2.70074

---

**Fin del documento.**


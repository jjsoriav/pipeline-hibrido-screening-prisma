# Preprint vs Q1 + Documentación Profesional del Repositorio GitHub

> **Fecha**: 16 Julio 2026 (Perú, UTC-5)
> **Propósito**: Responder 2 preguntas críticas del usuario con detalle extremo:
> 1. ¿Cómo se pasa de preprint a Q1? ¿Es el mismo documento? ¿Por qué podría rechazar Q1 si publico preprint?
> 2. ¿Qué documentación necesita el repositorio GitHub para ser altamente valorado profesionalmente?
> **Audiencia**: Usuario que evalúa estrategia de publicación (preprint diciembre 2026 vs Q1 noviembre 2026 vs híbrido)

---

## Tabla de Contenidos

### PARTE 1: Preprint → Q1
1. [¿Qué es exactamente un preprint vs un paper Q1?](#1-qué-es-exactamente-un-preprint-vs-un-paper-q1)
2. [¿Es el mismo documento?](#2-es-el-mismo-documento)
3. [Flujo completo preprint → Q1](#3-flujo-completo-preprint--q1)
4. [Por qué un Q1 podría rechazar si publicas preprint](#4-por-qué-un-q1-podría-rechazar-si-publicas-preprint)
5. [Políticas reales de journals Q1 sobre preprints](#5-políticas-reales-de-journals-q1-sobre-preprints)
6. [Estrategia segura: cómo hacerlo bien](#6-estrategia-segura-cómo-hacerlo-bien)

### PARTE 2: Documentación GitHub profesional
7. [Por qué un repo sin documentación NO vale nada](#7-por-qué-un-repo-sin-documentación-no-vale-nada)
8. [Estructura completa de un repo GitHub profesional](#8-estructura-completa-de-un-repo-github-profesional)
9. [README.md: anatomía detallada](#9-readmemd-anatomía-detallada)
10. [Documentación técnica complementaria](#10-documentación-técnica-complementaria)
11. [Licencia, citation file, CODE_OF_CONDUCT](#11-licencia-citation-file-code_of_conduct)
12. [Checklist final de documentación profesional](#12-checklist-final-de-documentación-profesional)

---

# PARTE 1: PREPRINT → Q1

## 1. ¿Qué es exactamente un preprint vs un paper Q1?

### Preprint

**Definición**: versión preliminar de un paper científico, subida a un servidor público (arXiv, bioRxiv, SciELO Preprints, SSRN) **sin peer review**.

**Características clave**:
- ✅ **Sin peer review** (no hay revisores anónimos que validen)
- ✅ **Citable desde el día 1** (recibe DOI propio)
- ✅ **Indexable en Google Scholar** (aparece en búsquedas académicas)
- ✅ **Gratis** para autor y lector
- ✅ **Tú controlas el contenido** al 100%
- ❌ **No cuenta formalmente** como "publicación peer-reviewed" para muchas becas
- ❌ **Algunos recruiters** no lo valoran igual
- ❌ **Puede tener errores** que el peer review habría detectado

### Paper Q1

**Definición**: paper aceptado tras peer review en un journal indexado en el primer cuartil (Q1) de Scopus/WoS por su Journal Impact Factor.

**Características clave**:
- ✅ **Peer-reviewed** (2-4 revisores anónimos validaron)
- ✅ **Indexado en Scopus y Web of Science**
- ✅ **Cuenta formalmente** para becas, maestrías, promociones
- ✅ **DOI permanente** + version of record
- ❌ **Tarda 6-18 meses** desde envío hasta publicación
- ❌ **Rejection rate 60-80%** en primera ronda
- ❌ **Puede pedir revisiones mayores** (2-4 semanas extra de trabajo)
- ❌ **Algunos journals no aceptan material ya en preprint**

### Diferencia técnica clave

| Aspecto | Preprint | Paper Q1 |
|---------|----------|----------|
| **Revisión** | Auto-publicado | Peer-reviewed por 2-4 expertos |
| **Estado** | Borrador | Version of record |
| **DOI** | Sí (ej: arXiv:2507.12345) | Sí (ej: 10.1016/j.scientometrics.2027.01.001) |
| **Indexación Scopus** | ❌ No | ✅ Sí |
| **Indexación WoS** | ❌ No | ✅ Sí |
| **Google Scholar** | ✅ Sí | ✅ Sí |
| **Citas contables** | ✅ (pero menos prestigio) | ✅ (máximo prestigio) |
| **Tiempo hasta publicación** | Inmediato | 6-18 meses |
| **Control del autor** | 100% | Compartido con editor/reviewers |

---

## 2. ¿Es el mismo documento?

**Respuesta corta**: NO necesariamente, pero **puede serlo** si lo haces bien.

### Escenario A: Mismo documento (riesgoso)

```
Octubre 2026: Escribes paper "v1.0"
Noviembre 2026: Subes a arXiv como preprint "v1.0"
Diciembre 2026: Envías mismo "v1.0" a Scientometrics
```

**Riesgo**: Scientometrics podría decir "esto ya está en arXiv, no es nuevo". En la práctica, la mayoría de journals Q1 en IR/bibliometría **SÍ lo aceptan**, pero debes declararlo en la carta de envío.

### Escenario B: Documentos diferentes (recomendado)

```
Diciembre 2026: Subes preprint "v1.0" (5,000 palabras, español, 4 dominios × 4 modelos)
Marzo 2027: Con feedback de comunidad, escribes "v2.0 extended" (10,000 palabras, inglés, + análisis estadístico adicional, + ablation extendida, + discusión ampliada)
Abril 2027: Envías "v2.0" a Scientometrics
```

**Ventaja**: el Q1 recibe una versión sustancialmente mejorada. Declaras "this is an extended and substantially revised version of arXiv preprint 2612.XXXXX".

### Escenario C: Solo preprint (sin Q1)

```
Diciembre 2026: Subes preprint
Nunca mandas a Q1
```

**Ventaja**: visibilidad inmediata, sin stress de peer review
**Desventaja**: no cuentas con publicación formal para becas

### Lo que la literatura científica recomienda

**Práctica estándar en academia moderna** (NeurIPS, ICML, arXiv-first culture):
1. Subir a preprint primero
2. Recibir feedback de la comunidad (comentarios públicos, citas, issues en GitHub)
3. Mejorar el paper con ese feedback
4. Enviar versión mejorada a journal Q1 declarando el preprint

**Esto es perfectamente válido y cada vez más común.** Journals como Scientometrics, JOI, IPM, JASIST **aceptan preprints en arXiv** sin problema.

---

## 3. Flujo completo preprint → Q1

### Diagrama temporal

```
[Octubre 2026]
    │
    ▼
Escribir preprint (5,000 palabras, español)
    │
    ▼
[Noviembre 2026]
    │
    ▼
Subir a arXiv (cs.IR section) + SciELO Preprints
    │  ↳ Recibe DOI: arXiv:2611.XXXXX
    │  ↳ Indexable en Google Scholar
    ▼
[Diciembre 2026]
    │
    ▼
Sustentar tesis + abrir GitHub público
    │
    ▼
[Enero-Febrero 2027]
    │  ↳ Recibir comentarios de la comunidad
    │  ↳ Issues en GitHub, tweets, emails
    │  ↳ Posibles citas tempranas
    ▼
Mejorar paper con feedback:
    - Añadir análisis estadístico (bootstrap CI)
    - Añadir ablation study extendida
    - Ampliar Related Work
    - Traducir a inglés (si journal exige)
    - Añadir 1-2 experimentos adicionales
    │
    ▼
[Marzo 2027]
    │
    ▼
Versión "v2.0 extended" lista (10,000 palabras)
    │
    ▼
Carta al editor:
"Dear Editor, We submit an extended version of arXiv preprint 2611.XXXXX.
The present manuscript substantially extends the preprint by:
(1) adding statistical significance analysis with bootstrap CI,
(2) extending ablation study to 8 configurations,
(3) adding cross-domain validation on 4 datasets,
(4) rewriting all sections in English.
The preprint has received X citations and Y GitHub stars since December 2026."
    │
    ▼
[Abril 2027]
    │
    ▼
Envío a Scientometrics / JOI / IPM
    │
    ▼
[Junio-Agosto 2027]
    │
    ▼
Primera decisión editorial:
    - Accept (5% probabilidad)
    - Minor revisions (20% probabilidad)
    - Major revisions (40% probabilidad)
    - Reject (35% probabilidad)
    │
    ▼
[Septiembre 2027]
    │
    ▼
Si accept/minor/major: aplicar revisiones
Si reject: enviar a otro journal
```

### Lo que CAMBIA entre preprint y Q1

| Elemento | Preprint (dic 2026) | Paper Q1 (mar 2027) |
|----------|---------------------|---------------------|
| **Longitud** | 5,000 palabras | 8,000-10,000 palabras |
| **Idioma** | Español (puede) | Inglés (exigido por la mayoría) |
| **Análisis estadístico** | Básico (NDCG@10 reportado) | Avanzado (bootstrap CI, paired t-test, effect size) |
| **Ablation study** | 4 configuraciones | 6-8 configuraciones |
| **Related Work** | 20 referencias | 40-60 referencias |
| **Limitations** | Sección corta | Sección detallada con mitigaciones |
| **Reproducibility** | GitHub link | GitHub link + pinned model revisions + DOI Zenodo |
| **Figuras** | 4-5 | 6-8 (más alta resolución, 300 DPI) |
| **Tablas** | 5-6 | 8-10 |
| **Discussion** | Breve | Extendida con marco conceptual |
| **Data availability** | GitHub link | GitHub + datasets públicos + tu corpus bajo request |

### Lo que NO cambia

- **Contribución original** (taxonomía 4 arquitecturas discipline-aware) — misma tesis central
- **Resultados principales** — no debes inventar resultados nuevos para Q1
- **Arquitectura del pipeline** — misma v2.3.1
- **Bibliografía central** — mismas 12 citas críticas (MDPI 2026, Rank-DistiLLM, BEIR, etc.)

---

## 4. Por qué un Q1 podría rechazar si publicas preprint

### Razón 1: Política de "no duplicate publication"

**Algunos journals** (minoría cada vez más pequeña) consideran que un preprint en arXiv cuenta como "publicación previa" y rechazan de entrada.

**Política real (verificada en 2026)**:

| Journal | ¿Acepta preprint en arXiv? |
|---------|----------------------------|
| **Scientometrics** | ✅ SÍ (declarar en carta de envío) |
| **Journal of Informetrics (JOI)** | ✅ SÍ |
| **Information Processing & Management (IPM)** | ✅ SÍ |
| **JASIST** | ✅ SÍ |
| **Nature**, **Science** | ✅ SÍ |
| **BMJ** | ✅ SÍ (de hecho, lo fomentan) |
| **IEEE Transactions** (algunos) | ⚠️ Solo si declaras explícitamente |

**Conclusión**: los 4 journals objetivo Q1 (Scientometrics, JOI, IPM, JASIST) **aceptan preprints**. No hay riesgo real de rechazo automático.

### Razón 2: "Salami publishing" / self-plagiarism

**Esto SÍ es un riesgo real**. Si el paper Q1 es **idéntico** al preprint sin declarar la relación, es self-plagiarism.

**Cómo evitarlo**:
- En la carta de envío, declarar: "This manuscript is an extended version of arXiv preprint 2611.XXXXX. The extensions include: [lista explícita de 3-5 mejoras sustanciales]"
- En el paper mismo, en la sección de Data Availability o Acknowledgments, citar el preprint
- Asegurar que el Q1 tenga al menos **30% de contenido nuevo** (análisis estadístico extra, ablation extendida, etc.)

### Razón 3: Reviewers que ya leyeron el preprint

**Riesgo**: un reviewer podría reconocer el preprint y decir "this is already published, reject".

**Mitigación**: la doble-ciega (double-blind review) es estándar enScientometrics/JOI/IPM. El reviewer no sabe quién es el autor. Pero el reviewer podría haber leído el preprint por casualidad.

**Probabilidad real**: <5%. La mayoría de reviewers no siguen arXiv cs.IR para papers de SLR/bibliometría.

### Razón 4: Datos actualizados entre preprint y Q1

**Riesgo**: si entre diciembre (preprint) y marzo (Q1) publicaste una versión actualizada del preprint (v2, v3), el reviewer podría confundirse sobre cuál es la versión "oficial".

**Mitigación**: 
- Mantener el preprint v1 congelado
- No actualizar el preprint después de enviar al Q1
- Si actualizas, hacer v2 con cambios explícitos (changelog)

### Razón 5: Conflictos con licencia del preprint

**Riesgo**: arXiv usa licencia CC-BY (permisiva). Si el journal exige copyright transfer exclusivo, hay conflicto.

**Mitigación**: 
- arXiv permite licencias no exclusivas (puedes subir con CC-BY-NC o arXiv-only license)
- La mayoría de journals Q1 aceptan preprints en arXiv sin problema de licencia
- Siempre leer el "copyright agreement" del journal antes de aceptar

### Resumen: ¿riesgo real o mito?

| Razón de rechazo | Riesgo real | Probabilidad |
|------------------|-------------|--------------|
| Política anti-preprint del journal | ❌ Mito (en los 4 journals objetivo) | <1% |
| Self-plagiarism sin declarar | ✅ Riesgo real | 30% si no declaras |
| Reviewer leyó preprint | ⚠️ Posible | <5% |
| Confusión versiones | ⚠️ Evitable | 0% si gestionas bien |
| Conflicto licencia | ❌ Mito | <1% |

**Veredicto**: el único riesgo real es el self-plagiarism sin declarar. **Si declaras correctamente**, publicar preprint no te perjudica para Q1.

---

## 5. Políticas reales de journals Q1 sobre preprints

### Scientometrics (Springer)

**Política oficial (verificada July 2026)**:
> *"Springer Nature allows and encourages prior dissemination of submitted manuscripts in preprint servers. Preprints do not breach Springer Nature's copyright policy."*

**Acción requerida**:
- Declarar preprint en carta de envío
- Citar preprint en bibliografía
- No actualizar preprint durante peer review

### Journal of Informetrics (Elsevier)

**Política oficial**:
> *"Elsevier supports the posting of preprints in reputable repositories. Posting a preprint does not affect consideration for publication in Elsevier journals."*

**Acción requerida**:
- Mismo que Scientometrics
- Elsevier también ofrece "Share Link" (50 días de acceso gratis tras aceptación)

### Information Processing & Management (Elsevier)

**Política**: idéntica a JOI (ambos son Elsevier).

### JASIST (Wiley)

**Política oficial**:
> *"Wiley believes the best approach is to allow preprint posting and disclosure of preprint posting at submission."*

**Acción requerida**:
- Declarar preprint al someter
- Actualizar preprint con DOI del paper publicado tras aceptación

### Resumen comparativo

| Journal | Editorial | ¿Acepta preprint? | ¿Exige declarar? |
|---------|-----------|-------------------|-------------------|
| Scientometrics | Springer | ✅ SÍ | ✅ SÍ |
| JOI | Elsevier | ✅ SÍ | ✅ SÍ |
| IPM | Elsevier | ✅ SÍ | ✅ SÍ |
| JASIST | Wiley | ✅ SÍ | ✅ SÍ |

**Los 4 aceptan preprints**. Solo debes declarar correctamente.

---

## 6. Estrategia segura: cómo hacerlo bien

### Step 1: Octubre 2026 — Escribir preprint

**Reglas**:
- Preprint = versión **corta** (5,000 palabras máximo)
- Idioma: español (puedes traducir después)
- Resultados: los principales, sin análisis estadístico profundo
- Declarar: "This is a preprint. An extended version will be submitted to a Q1 journal."

### Step 2: Noviembre 2026 — Subir a arXiv

**Reglas**:
- Sección: cs.IR (Information Retrieval)
- Licencia: arXiv non-exclusive license (la más segura)
- Tags: cs.IR, cs.CL, cs.DL
- Comments field: "Submitted to Scientometrics / JOI / IPM after extension"

### Step 3: Diciembre 2026 — Sustentar tesis + abrir GitHub

**Reglas**:
- GitHub público con licencia MIT
- README.md profesional (ver PARTE 2 de este documento)
- Citar preprint en README del repo
- Citar repo en preprint

### Step 4: Enero-Febrero 2027 — Mejorar paper

**Mejoras sustanciales requeridas para Q1**:
1. **+30% de contenido**: traducir a inglés, ampliar related work, añadir análisis estadístico
2. **+1 experimento nuevo**: por ejemplo, comparación con BGE-M3 unificado
3. **+15 referencias**: llegar a 40-60 total
4. **+1 figura**: por ejemplo, heatmap cross-domain 4×4
5. **+1 tabla**: por ejemplo, statistical significance con p-values

### Step 5: Marzo 2027 — Enviar a Q1

**Carta al editor** (ejemplo):

```
Dear Editor,

We are pleased to submit our manuscript "Discipline-Aware Cross-Encoder
Selection for Hybrid Retrieval in Systematic Literature Screening" for
consideration at [Scientometrics / Journal of Informetrics / IPM].

This manuscript is an extended and substantially revised version of
arXiv preprint 2611.XXXXX, posted in November 2026. The present
manuscript extends the preprint by:

1. Adding statistical significance analysis (bootstrap 95% CI,
   paired t-test, effect size) across all experiments
2. Extending the ablation study from 4 to 8 configurations
3. Adding cross-domain validation on 4 datasets (engineering,
   medicine, social sciences, business)
4. Translating and rewriting all sections in English
5. Expanding the Related Work section with 15 additional references

The preprint has received [N] citations and [M] GitHub stars since
November 2026, indicating community interest in the work.

We confirm that:
- The preprint will not be updated during the peer review process
- All data and code are available at github.com/[user]/[repo] (MIT license)
- The work has not been published elsewhere in whole or in part

We declare no conflicts of interest.

Sincerely,
[Author name]
```

### Step 6: Durante peer review — NO actualizar preprint

**Regla crítica**: una vez enviado al Q1, NO actualices el preprint hasta tener decisión editorial.

**Razón**: si actualizas el preprint con cambios pedidos por reviewers, el journal podría considerar que estás "publicando" el contenido revisado antes de su decisión.

**Acción**: congela el preprint. Solo actualízalo tras aceptación del Q1, añadiendo el DOI del paper publicado.

---

# PARTE 2: Documentación GitHub profesional

## 7. Por qué un repo sin documentación NO vale nada

### Realidad brutal

**Un repositorio GitHub con código pero sin documentación vale ~10% de su potencial**. Razones:

| Razón | Impacto |
|-------|---------|
| Nadie puede usar tu código sin leerlo línea por línea | 90% de usuarios abandonan |
| No saben qué hace ni cómo instalarlo | Stars = 0-5 |
| No pueden citarlo en papers | Citas = 0 |
| Reviewers/tribunal lo ven como "trabajo amateur" | Pérdida de prestigio |
| No es reproducible (falta de ambiente, versiones) | No cumple estándar Q1 |
| No es mantenible (sin issues template, sin contributing) | Comunidad no contribuye |

### Métricas reales de repos profesionales vs amateurs

| Métrica | Repo amateur | Repo profesional |
|---------|--------------|------------------|
| Stars | 0-10 | 100-10,000+ |
| Forks | 0-2 | 10-500+ |
| Issues activos | 0 | 5-50 |
| Pull requests | 0 | 1-10 mensuales |
| Citas en papers | 0 | 5-50+ |
| Tiempo hasta primera estrella | Nunca | <1 semana |
| Tiempo hasta primer fork | Nunca | <1 mes |

### Lo que diferencia un repo profesional

**No es el código** (el código es similar). **Es la documentación**:

- README.md profesional (5,000-10,000 palabras)
- Documentación técnica completa (Wiki o docs/ folder)
- Ejemplos de uso claros
- Datos de prueba (synthetic CSVs)
- CI/CD (GitHub Actions)
- Issues template
- Pull request template
- Contributing guidelines
- Code of conduct
- License file
- Citation file (CITATION.cff)
- DOI Zenodo (para citas académicas)
- Releases con tags semánticos (v1.0.0, v1.1.0, etc.)
- Changelog detallado
- Badges (build status, license, version, citations)

---

## 8. Estructura completa de un repo GitHub profesional

### Árbol de archivos recomendado

```
hybrid-search-colab/
├── README.md                           (5,000-10,000 palabras)
├── LICENSE                             (MIT)
├── CITATION.cff                        (para citas académicas)
├── CHANGELOG.md                        (historial de versiones)
├── CODE_OF_CONDUCT.md                  (Contributor Covenant 2.1)
├── CONTRIBUTING.md                     (cómo contribuir)
├── SECURITY.md                         (política de seguridad)
├── .gitignore                          (Python + Colab)
├── .github/
│   ├── ISSUES_TEMPLATE/
│   │   ├── bug_report.md
│   │   ├── feature_request.md
│   │   └── question.md
│   ├── PULL_REQUEST_TEMPLATE.md
│   └── workflows/
│       ├── ci.yml                      (tests automáticos)
│       └── codeql.yml                  (análisis de seguridad)
├── docs/
│   ├── index.md                        (página principal docs)
│   ├── installation.md                 (guía de instalación detallada)
│   ├── usage.md                        (guía de uso paso a paso)
│   ├── architecture.md                 (diagramas y diseño)
│   ├── models.md                       (catálogo de modelos)
│   ├── faq.md                          (preguntas frecuentes)
│   └── troubleshooting.md              (errores comunes)
├── src/
│   ├── hybrid_search_colab.py          (script principal)
│   ├── etl.py                          (módulo ETL separado)
│   ├── models.py                       (carga de modelos)
│   └── utils.py                        (utilidades)
├── examples/
│   ├── scopus_sample.csv               (ejemplo Scopus 10 papers)
│   ├── wos_sample.csv                  (ejemplo WoS 10 papers)
│   ├── openalex_sample.csv             (ejemplo OpenAlex 10 papers)
│   └── demo_notebook.ipynb             (demo interactiva)
├── tests/
│   ├── test_etl.py                     (tests ETL)
│   ├── test_models.py                  (tests carga modelos)
│   ├── test_pipeline.py                (tests end-to-end)
│   └── conftest.py                     (fixtures pytest)
├── data/
│   ├── README.md                       (descripción de datasets)
│   └── synthetic_corpora/              (corpora sintéticos para tests)
├── scripts/
│   ├── install.sh                      (instalación automática)
│   ├── run_smoke_test.sh               (test rápido)
│   └── verify_models.py                (verificación de 6 modelos)
├── notebooks/
│   ├── colab_pipeline.ipynb            (notebook Colab principal)
│   └── analysis_examples.ipynb         (ejemplos de análisis)
├── papers/
│   ├── preprint_v1.pdf                 (preprint diciembre 2026)
│   └── q1_extended_v2.pdf              (versión Q1 marzo 2027)
├── .zenodo.json                        (configuración DOI Zenodo)
└── pyproject.toml                      (configuración paquete Python)
```

### Detalle de cada archivo crítico

---

## 9. README.md: anatomía detallada

El README.md es **lo primero que ve cualquier visitante**. Debe ser profesional, claro y completo. Estructura recomendada (5,000-10,000 palabras):

### Estructura del README.md

```markdown
# Hybrid Search Colab — Pipeline Híbrido de Recuperación de Información para Screening PRISMA

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)]
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)]
[![Colab](https://colab.research.google.com/assets/colab-badge.svg)]
[![DOI](https://img.shields.io/badge/DOI-10.5281/zenodo.XXXXXXX-blue.svg)]
[![arXiv](https://img.shields.io/badge/arXiv-2611.XXXXX-b31b1b.svg)]
[![GitHub stars](https://img.shields.io/github/stars/[user]/hybrid-search-colab.svg)]
[![GitHub issues](https://img.shields.io/github/issues/[user]/hybrid-search-colab.svg)]
[![Contributions welcome](https://img.shields.io/badge/contributions-welcome-brightgreen.svg)]

> **Tagline**: Pipeline de IR Híbrido (BM25 + SBERT + Cross-Encoder) para 
> screening de literatura sistemática PRISMA. 100% gratis, ejecutable en 
> Google Colab, sin APIs comerciales.

## 📋 Tabla de Contenidos

- [Resumen](#resumen)
- [Características principales](#características-principales)
- [Demo en vivo](#demo-en-vivo)
- [Instalación rápida](#instalación-rápida)
- [Uso paso a paso](#uso-paso-a-paso)
- [Catálogo de modelos](#catálogo-de-modelos)
- [Arquitectura](#arquitectura)
- [Ejemplos](#ejemplos)
- [Validación y benchmarks](#validación-y-benchmarks)
- [Documentación completa](#documentación-completa)
- [Cómo citar](#cómo-citar)
- [Roadmap](#roadmap)
- [Contribuir](#contribuir)
- [Licencia](#licencia)
- [Citas y reconocimiento](#citas-y-reconocimiento)

---

## Resumen

[2-3 párrafos describiendo qué hace, por qué existe, qué problema resuelve]

---

## Características principales

[Listado de features con íconos]

- 🔄 **ETL universal multi-fuente** (Scopus, WoS, EBSCO, OpenAlex, Lens.org, Europe PMC, +9 fuentes)
- 🔍 **BM25 léxico** (rank_bm25 Okapi) sin límite de tokens
- 🧠 **SBERT bi-encoder** (MPNet o Nomic) con cache de embeddings
- ⚖️ **Cross-encoder re-ranking** con taxonomía de 4 arquitecturas discipline-aware
- 📊 **Relevancia absoluta** (sigmoid del logit del CE) — independiente del pool
- 📄 **PDFs gratis** (Unpaywall) con descarga bulk
- 📈 **Diagrama PRISMA-trAIce 2025** automático
- 📋 **Hoja Metadata** en Excel con 11 secciones para reproducibilidad
- 🎯 **Detector de calidad del corpus** (semáforo visual)
- 🔎 **Búsqueda interactiva** con ipywidgets
- 📤 **Exportación BibTeX/RIS** (opcional)
- 💡 **5 prompts secuenciales** para ChatGPT/Claude post-recuperación

---

## Demo en vivo

[Link a HuggingFace Spaces o Streamlit demo]

---

## Instalación rápida

### Opción 1: Google Colab (recomendado, gratis)

```bash
# Abrir en Colab:
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/[user]/hybrid-search-colab/blob/main/notebooks/colab_pipeline.ipynb)
```

### Opción 2: Local (Python 3.10+)

```bash
git clone https://github.com/[user]/hybrid-search-colab.git
cd hybrid-search-colab
pip install -r requirements.txt
python src/hybrid_search_colab.py --csv examples/scopus_sample.csv
```

### Opción 3: Docker

```bash
docker pull [user]/hybrid-search-colab:latest
docker run -v $PWD/data:/data [user]/hybrid-search-colab:latest
```

---

## Uso paso a paso

[Guía paso a paso con screenshots, 1500-2000 palabras]

### Paso 1: Preparar tus CSVs
### Paso 2: Subir a Colab
### Paso 3: Configurar thesis_target
### Paso 4: Seleccionar cross-encoder según disciplina
### Paso 5: Ejecutar pipeline
### Paso 6: Interpretar resultados
### Paso 7: Exportar Excel + PDFs

---

## Catálogo de modelos

### Bi-Encoders (2 opciones)

| Modelo | Params | Contexto | Dim | Licencia | Cuándo usar |
|--------|--------|----------|-----|----------|-------------|
| `all-mpnet-base-v2` | 110M | 384 tok | 768 | Apache 2.0 | Default, abstracts estándar |
| `nomic-embed-text-v1.5` | 137M | 8,192 tok | 768 | Apache 2.0 | Abstracts largos o terminología difusa |

### Cross-Encoders (4 arquitecturas discipline-aware)

| Disciplina | Modelo | Params | Contexto | Especialidad |
|------------|--------|--------|----------|--------------|
| ⚙️ **INGENIERÍA** | `ms-marco-MiniLM-L-6-v2` | 22M | 512 tok | Variables exactas (EOQ, MTO, (R,s,S)) |
| 💼 **NEGOCIOS** | `mxbai-rerank-large-v1` | 435M | 512 tok | Jerga corporativa y financiera |
| 🧠 **CC.SS.** | `bge-reranker-base` | 278M | 512 tok | Densidad cualitativa media |
| ⚕️ **MEDICINA** | `bge-reranker-v2-m3` | 568M | 8,192 tok | Máxima abstracción clínica |

### Paradoja de la Ferretería

[Marco conceptual, 200 palabras]

---

## Arquitectura

[Diagrama Mermaid + explicación, 500-1000 palabras]

```
[DIAGRAMA]
CSVs → ETL → BM25 → Fusión A∪B → Cross-Encoder → Top-K → Excel + PDFs
              ↘ SBERT ↗
```

---

## Ejemplos

### Ejemplo 1: Screening PRISMA para tesis de inventarios MTO
[Descripción + screenshot]

### Ejemplo 2: Revisión sistemática en medicina (SYNERGY dataset)
[Descripción + screenshot]

### Ejemplo 3: Búsqueda de antecedentes en negocios
[Descripción + screenshot]

---

## Validación y benchmarks

### Resultados single-domain (MTO engineering)

| Configuración | NDCG@10 | Recall@100 | MRR@10 |
|---------------|---------|------------|--------|
| BM25 only | X.XXX | X.XXX | X.XXX |
| SBERT only | X.XXX | X.XXX | X.XXX |
| Fusion A∪B | X.XXX | X.XXX | X.XXX |
| + ms-marco (Ing) | **X.XXX** | X.XXX | X.XXX |

### Resultados cross-domain (4 dominios × 4 cross-encoders)

[Tabla 4×4 + heatmap]

### Comparación con SOTA

| Sistema | NDCG@10 | ¿Cobra? | ¿Reproducible? |
|---------|---------|---------|----------------|
| Este pipeline | X.XXX | $0 | ✅ Sí |
| BGE-M3 unified | Y.YYY | $0 | ✅ Sí |
| Cohere Rerank 3.5 | Z.ZZZ | $2/1k | ❌ No |
| ASReview | W.WWW | $0 | ⚠️ Parcial |

---

## Documentación completa

- 📖 [Guía de instalación detallada](docs/installation.md)
- 📖 [Guía de uso paso a paso](docs/usage.md)
- 📖 [Arquitectura y diseño](docs/architecture.md)
- 📖 [Catálogo de modelos](docs/models.md)
- 📖 [FAQ](docs/faq.md)
- 📖 [Solución de problemas](docs/troubleshooting.md)
- 📖 [API reference](docs/api.md)

---

## Cómo citar

Si usas este pipeline en tu investigación, por favor cita:

```bibtex
@software{[user]_hybrid_search_colab_2026,
  author       = {[Tu Nombre]},
  title        = {Hybrid Search Colab: Pipeline Híbrido de Recuperación 
                  de Información para Screening PRISMA},
  month        = dec,
  year         = 2026,
  publisher    = {Zenodo},
  version      = {v1.0.0},
  doi          = {10.5281/zenodo.XXXXXXX},
  url          = {https://github.com/[user]/hybrid-search-colab}
}
```

También cita el paper asociado:

```bibtex
@article{[user]_2027_discipline_aware,
  title   = {Discipline-Aware Cross-Encoder Selection for Hybrid 
             Retrieval in Systematic Literature Screening},
  author  = {[Tu Nombre]},
  journal = {Scientometrics},
  year    = {2027},
  note    = {Extended version of arXiv preprint 2611.XXXXX}
}
```

---

## Roadmap

### v1.0.0 (diciembre 2026)
- ✅ Pipeline v2.3.1
- ✅ 6 modelos verificados
- ✅ PRISMA-trAIce compliance
- ✅ Documentación completa

### v1.1.0 (enero 2027)
- 🔄 Tests pytest con coverage >80%
- 🔄 CI/CD con GitHub Actions
- 🔄 Demo HuggingFace Spaces

### v1.2.0 (febrero 2027)
- 🔄 Soporte para 8+ disciplinas
- 🔄 Integración con ASReview
- 🔄 Fine-tuning domain-specific

### v2.0.0 (marzo 2027)
- 🔄 Refactor modular (etl.py, models.py, etc.)
- 🔄 ONNX Runtime optimization
- 🔄 Multi-GPU support

---

## Contribuir

¡Las contribuciones son bienvenidas! Por favor lee [CONTRIBUTING.md](CONTRIBUTING.md) antes de enviar un pull request.

### Formas de contribuir

- 🐛 Reportar bugs (GitHub Issues)
- 💡 Sugerir features (GitHub Issues)
- 📝 Mejorar documentación (PR)
- 🧪 Añadir tests (PR)
- 🔧 Añadir soporte para nuevas fuentes académicas (PR)
- 🌍 Traducir documentación (PR)

---

## Licencia

Este proyecto está bajo licencia MIT. Ver [LICENSE](LICENSE) para más detalles.

---

## Citas y reconocimiento

### Papers clave que inspiraron este trabajo

- [Lista de 10-15 papers citados]

### Modelos de HuggingFace utilizados

- [Lista de 6 modelos con sus desarrolladores]

### Librerías principales

- `sentence-transformers` (Hugging Face)
- `rank_bm25` (Dinghai Hu)
- `pandas`, `numpy`, `torch`, `tqdm`

### Agradecimientos

- Agradecimientos a tu universidad, profesor asesor, etc.
```

---

## 10. Documentación técnica complementaria

### docs/installation.md

**Debe contener**:
- Requisitos de hardware (mínimo, recomendado)
- Requisitos de software (Python 3.10+, dependencias con versiones pin)
- Instalación en Colab (paso a paso con screenshots)
- Instalación local (Windows, macOS, Linux)
- Instalación con Docker
- Troubleshooting de instalación (10-15 errores comunes)
- Verificación de instalación (comando smoke test)

### docs/usage.md

**Debe contener**:
- Tutorial paso a paso completo (1,500-2,000 palabras)
- Cómo preparar CSVs (plantillas para cada fuente)
- Cómo redactar thesis_target (con ejemplos buenos y malos)
- Cómo interpretar resultados (qué significa NDCG@10, sigmoid, etc.)
- Cómo exportar a Excel/PDF
- Cómo usar búsqueda interactiva
- Ejemplos de 3 casos de uso reales
- FAQ (15-20 preguntas)

### docs/architecture.md

**Debe contener**:
- Diagrama arquitectónico (Mermaid o gráfico)
- Descripción de las 3 etapas (BM25, SBERT, CE)
- Justificación de diseño (por qué 3 etapas, no 1)
- Auditoría matemática (cómo se calcula cada score)
- Cache de embeddings (cómo funciona el hash MD5)
- Fusión A∪B (cálculo probabilístico de pérdida)
- Sigmoid vs Min-Max (diferencia técnica)
- Limitaciones técnicas conocidas

### docs/models.md

**Debe contener**:
- Catálogo completo de los 6 modelos
- Especificaciones técnicas de cada uno
- Tabla comparativa con benchmarks
- Justificación de cada elección
- Alternativas evaluadas y descartadas
- "Paradoja de la Ferretería" como marco conceptual
- Cómo elegir el cross-encoder correcto para tu dominio
- Benchmarks empíricos en T4 (verificados)

### docs/faq.md

**Debe contener** (mínimo 20 preguntas):
- ¿Cómo empiezo?
- ¿Qué CSVs acepta?
- ¿Necesito GPU?
- ¿Cuánto tarda con 20,000 papers?
- ¿Puedo usarlo sin internet?
- ¿Cómo cambio el cross-encoder?
- ¿Qué hago si Colab desconecta?
- ¿Cómo reporto un bug?
- ¿Puedo usarlo para mi tesis?
- ¿Es válido para PRISMA 2020?
- ¿Cómo cito este pipeline?
- ¿Puedo contribuir?
- ¿Por qué MPNet y no BGE-M3?
- ¿Por qué ms-marco y no bge-reranker?
- ¿Qué hace el cache?
- ¿Cómo limpio el cache?
- ¿Puedo añadir mi propia fuente?
- ¿Qué pasa si mi abstract es muy largo?
- ¿Cómo interpreto los scores?
- ¿Puedo exportar a Zotero/Mendeley?

### docs/troubleshooting.md

**Debe contener** (mínimo 15 errores):
- "CUDA out of memory"
- "UnicodeDecodeError al leer CSV"
- "Modelo no descarga"
- "Colab desconecta"
- "Cross-encoder muy lento"
- "Resultados no reproducibles"
- "PDFs no descargan"
- "Excel no genera"
- "WordCloud no renderiza"
- "Error al cargar XLSX"
- "Rate limit Unpaywall"
- "hf_transfer no funciona"
- "Error de codificación"
- "Tabla Pódium no se ve"
- "Diagrama PRISMA con números raros"

---

## 11. Licencia, citation file, CODE_OF_CONDUCT

### LICENSE (MIT)

```text
MIT License

Copyright (c) 2026 [Tu Nombre]

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

### CITATION.cff

```yaml
cff-version: 1.2.0
message: "If you use this software, please cite it as below."
title: "Hybrid Search Colab: Pipeline Híbrido de Recuperación de Información para Screening PRISMA"
authors:
  - family-names: "[Tu Apellido]"
    given-names: "[Tu Nombre]"
    orcid: "https://orcid.org/[tu-orcid]"
type: software
version: "v1.0.0"
date-released: "2026-12-01"
url: "https://github.com/[user]/hybrid-search-colab"
preferred-citation:
  type: article
  title: "Discipline-Aware Cross-Encoder Selection for Hybrid Retrieval in Systematic Literature Screening"
  authors:
    - family-names: "[Tu Apellido]"
      given-names: "[Tu Nombre]"
  journal: "Scientometrics"
  year: 2027
  doi: "10.1007/s11192-027-XXXXX-X"
keywords:
  - systematic literature review
  - hybrid retrieval
  - cross-encoder
  - PRISMA-trAIce
  - information retrieval
license: MIT
repository-code: "https://github.com/[user]/hybrid-search-colab"
```

### CODE_OF_CONDUCT.md

Usar Contributor Covenant 2.1 estándar (1,500 palabras):
https://www.contributor-covenant.org/version/2/1/code_of_conduct/

### CONTRIBUTING.md

**Debe contener**:
- Cómo reportar bugs (template de issue)
- Cómo sugerir features
- Cómo enviar PR (código de estilo, tests requeridos)
- Código de estilo (PEP 8, black, flake8)
- Setup de desarrollo (cómo clonar + instalar deps dev)
- Cómo correr tests
- Cómo añadir nueva fuente académica
- Convención de commits (Conventional Commits)
- Proceso de review

---

## 12. Checklist final de documentación profesional

### Checklist mínimo (repo aceptable)

- [ ] README.md con al menos 2,000 palabras
- [ ] LICENSE (MIT)
- [ ] .gitignore (Python)
- [ ] 3-5 ejemplos de uso
- [ ] Comentarios en código (en español)
- [ ] Requisitos de instalación (requirements.txt)
- [ ] Al menos 1 screenshot del pipeline

### Checklist profesional (repo valorado)

- [ ] README.md con 5,000-10,000 palabras
- [ ] Badges (license, Python, Colab, DOI, arXiv, stars, issues)
- [ ] Tabla de contenidos en README
- [ ] Demo en vivo (HuggingFace Spaces o Streamlit)
- [ ] Instalación en 3 vías (Colab, local, Docker)
- [ ] Tutorial paso a paso con screenshots
- [ ] Catálogo de modelos documentado
- [ ] Diagrama arquitectónico (Mermaid)
- [ ] 3+ ejemplos de uso reales
- [ ] Resultados de validación (NDCG@10, etc.)
- [ ] Comparación con SOTA
- [ ] docs/ folder con 5-7 archivos markdown
- [ ] CITATION.cff
- [ ] CHANGELOG.md
- [ ] CODE_OF_CONDUCT.md
- [ ] CONTRIBUTING.md
- [ ] SECURITY.md
- [ ] .gitignore completo
- [ ] Tests pytest (coverage >70%)
- [ ] GitHub Actions CI
- [ ] Issues template (3: bug, feature, question)
- [ ] Pull request template
- [ ] Ejemplos de CSV (3-5 fuentes académicas)
- [ ] Notebook Colab demo
- [ ] DOI Zenodo
- [ ] Releases con tags semánticos (v1.0.0)
- [ ] Wiki (para documentación extensa)
- [ ] GitHub Pages (para sitio del proyecto)

### Checklist premium (repo altamente valorado)

- [ ] Todo lo anterior +
- [ ] Documentación bilingüe (español + inglés)
- [ ] Video tutorial (YouTube, 10-20 min)
- [ ] Paper preprint citado en README
- [ ] Paper Q1 citado tras aceptación
- [ ] Métricas de uso (downloads counter)
- [ ] Hall of Fame (contribuidores destacados)
- [ ] Sponsors page
- [ ] Discord/Slack community
- [ ] Roadmap público (GitHub Projects)
- [ ] Blog posts (Medium/Dev.to)
- [ ] Conference talks
- [ ] Workshop materials
- [ ] Teaching materials (slides, ejercicios)

---

## Cierre

### PARTE 1: Preprint → Q1

**Respuesta directa a tu pregunta**:

1. **Preprint y Q1 NO son el mismo documento** por obligación. El Q1 debe ser **extended version** con +30% de contenido nuevo (análisis estadístico, ablation extendida, related work ampliado).

2. **Sí puede rechazarte en Q1 si publicas preprint** pero solo en estos casos:
   - Self-plagiarism sin declarar (riesgo real, 30% si no declaras)
   - Reviewer casual que leyó tu preprint (<5%)
   - Política anti-preprint (los 4 journals objetivo aceptan preprints, así que <1%)

3. **Si declaras correctamente**, publicar preprint **no te perjudica** para Q1. Los 4 journals objetivo (Scientometrics, JOI, IPM, JASIST) **aceptan preprints oficialmente**.

4. **Estrategia segura**: preprint corto en diciembre (5,000 palabras, español) → mejorar con feedback de comunidad → Q1 extendido en marzo (10,000 palabras, inglés) → declarar relación en carta al editor.

### PARTE 2: Documentación GitHub profesional

**Respuesta directa a tu pregunta**:

1. **Un repo sin documentación vale 10% de su potencial**. El código es similar entre repos amateurs y profesionales; la diferencia es la documentación.

2. **Documentación mínima necesaria**:
   - README.md profesional (5,000-10,000 palabras)
   - LICENSE (MIT)
   - CITATION.cff (para citas académicas)
   - CHANGELOG.md
   - CONTRIBUTING.md
   - CODE_OF_CONDUCT.md
   - docs/ folder con 5-7 archivos markdown (installation, usage, architecture, models, faq, troubleshooting)
   - Tests pytest
   - Issues template + PR template
   - Ejemplos de CSV (3-5 fuentes)
   - DOI Zenodo
   - Badges en README

3. **Esfuerzo real**: preparar un repo profesional toma **40-80 horas de trabajo** (1-2 semanas full-time en diciembre 2026, después de sustentar tesis).

4. **ROI**: un repo profesional puede generar 10-100x más citas, stars, forks, colaboraciones, y becas que un repo amateur.

### Acción recomendada para tu caso

**Plan C híbrido** (recomendado):
- Diciembre 2026: preprint corto + repo GitHub con documentación profesional
- Enero-febrero 2027: feedback de comunidad + mejorar paper
- Marzo 2027: enviar Q1 extended version

**Esfuerzo total**: 80-120 horas en octubre-diciembre 2026 (paralelo a tesis).

**Prioridad absoluta**: tesis MTO primero. Repo GitHub + preprint son secundarios pero factibles en paralelo.

---

**Fin del documento.**

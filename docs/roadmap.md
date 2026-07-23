# Roadmap del Proyecto

> **Documento**: `docs/roadmap.md`
> **Propósito**: Hoja de ruta pública del proyecto, versiones planificadas y features futuros
> **Versión actual**: v2.4 (23 Julio 2026)

---

## Tabla de Contenidos

1. [Visión general](#1-visión-general)
2. [Versiones lanzadas](#2-versiones-lanzadas)
3. [Versiones planificadas](#3-versiones-planificadas)
4. [Features descartados (no se implementarán)](#4-features-descartados-no-se-implementarán)
5. [Mantenimiento a largo plazo](#5-mantenimiento-a-largo-plazo)

---

## 1. Visión general

### Filosofía de versionado

- **SemVer** (Semantic Versioning): `MAJOR.MINOR.PATCH`
- **MAJOR**: cambios que rompen compatibilidad
- **MINOR**: nuevas funcionalidades backward-compatible
- **PATCH**: bug fixes backward-compatible

### Filosofía del proyecto

Este pipeline está diseñado para **Google Colab con GPU T4 gratuita** y **un solo archivo Python** (no modularizado). Las decisiones de roadmap respetan esta filosofía: cualquier feature que rompa el "single-click Colab" o que requiera infraestructura externa es descartado.

### Cadencia de releases

| Tipo | Cadencia | Ejemplo |
|------|----------|---------|
| PATCH | Semanal (si hay bugs) | v2.3.2 |
| MINOR | Mensual | v2.4 |
| MAJOR | Trimestral | v3.0 |

### Cronograma 2026-2027

```
2026
├── Jul: v2.4 ✅ (actual)
├── Ago: tesis MTO (sin releases)
├── Sep: respuesta LACCEI
├── Oct: validación cross-domain + docs/installation, usage, benchmarks
├── Nov: envío paper Q1 + preprint arXiv
├── Dic: v1.0.0 (GitHub público + DOI Zenodo)

2027
├── Ene: v1.1.0 (tests pytest + CI/CD básico)
├── Mar: v1.2.0 (paper Q1 aceptado + validación cross-domain completa)
└── Jul: v2.0.0 (estabilización post peer review)
```

---

## 2. Versiones lanzadas

### v2.4 (23 Julio 2026) ✅ ACTUAL

**Cambios principales**:
- Validador de thesis_target no bloqueante (6 checks de calidad)
- Export Top-N unificado: 8 opciones (Todo, Top-10/20/50/100/200, Solo PDF, Solo AMBOS) + n_custom
- Hoja Screening_Manual en Excel: 18 columnas con dropdowns para dual screening PRISMA
- Seed Pack para snowballing visual: CSV Top-20 compatible con Research Rabbit + Local Citation Network + Litmaps
- Asistente thesis_target opcional: formulario ipywidgets con 5 campos en inglés

**Documentación**: [CHANGELOG.md](../CHANGELOG.md#v24---2026-07-23)

### v2.3.2 (21 Julio 2026)

**Cambios principales**:
- Guard de división por cero en Match_Score (%)
- Export ASReview compatible (CSV con columnas estándar ASReview)
- Aplicación real de TODAS las optimizaciones v2.3 que no estaban físicamente aplicadas (regex precompilados, función `_leer_con_encoding_cascada`, fix del cache hash, eliminación de `except:` desnudos, etc.)
- 7/7 tests funcionales PASS

**Documentación**: [CHANGELOG.md](../CHANGELOG.md#v232---2026-07-21)

### v2.3.1 (16 Julio 2026)

**Cambios principales**:
- Eliminación de funcionalidad fantasma `detector_conceptos`
- Verificación 6/6 modelos OK
- Documento ADDENDUM_Correccion_Informe_SOTA

**Documentación**: [CHANGELOG.md](../CHANGELOG.md#v231---2026-07-16)

### v2.3 (15 Julio 2026)

**Cambios principales**:
- Fix crítico de integridad científica del cache hash (muestreo equidistante)
- FASE 1: Cirugía de código muerto
- FASE 2: Consolidación DRY
- 20/20 tests de no-regresión PASS

**Documentación**: [CHANGELOG.md](../CHANGELOG.md#v23---2026-07-15)

### v2.2 (14 Julio 2026)

**Cambios principales**:
- ETL universal multi-fuente (14+ fuentes)
- Tabla Pódium Final con CSS scoped
- Diagrama PRISMA-trAIce 2025
- Hoja Metadata en Excel
- 5 prompts secuenciales para ChatGPT/Claude

**Documentación**: [CHANGELOG.md](../CHANGELOG.md#v22---2026-07-14)

### v2.1 (13 Julio 2026)

**Cambios principales**:
- PRISMA 2020 oficial (formato trAIce)
- Auditoría de calidad del corpus
- Eliminados filtros de idioma y tipo de paper

**Documentación**: [CHANGELOG.md](../CHANGELOG.md#v21---2026-07-13)

### v2.0 (12 Julio 2026)

**Cambios principales**:
- Refactor completo desde v1.0 (748 → ~1,500 líneas)
- Soporte multi-fuente (3 fuentes iniciales)
- Cache de embeddings básico
- Fallback OOM de GPU

**Documentación**: [CHANGELOG.md](../CHANGELOG.md#v20---2026-07-12)

### v1.0 (12 Julio 2026)

**Cambios principales**:
- Pipeline inicial (748 líneas)
- BM25 + SBERT MPNet + Cross-Encoder MiniLM-L-6
- Validación contra Gold Standard Liu et al. 2023
- Resultados: Recall 54.7%, MRR 1.0, NDCG@10 0.4479
- Base del paper LACCEI 2026 enviado

**Documentación**: [CHANGELOG.md](../CHANGELOG.md#v10---2026-07-12)

---

## 3. Versiones planificadas

### v1.0.0 — Diciembre 2026

**Estado**: en progreso
**Tareas**:
- [x] Pipeline v2.3.2 congelado
- [x] Documentación profesional completa (este docs/)
- [x] README profesional
- [x] CHANGELOG.md profesional
- [x] CITATION.cff, CODE_OF_CONDUCT.md, SECURITY.md, CONTRIBUTING.md
- [x] Issues templates + PR template
- [x] docs/ folder con 6 archivos (architecture, models, asreview_integration, validation, prisma, roadmap)
- [ ] 5 CSVs sintéticos de ejemplo (Scopus, WoS, OpenAlex, Lens, EuropePMC)
- [ ] Notebook demo limpio (sin código de desarrollo)
- [ ] docs/installation.md (con screenshots reales)
- [ ] docs/usage.md (tutorial con screenshots)
- [ ] docs/benchmarks.md (con resultados validación octubre)
- [ ] docs/faq.md (20+ preguntas)
- [ ] docs/troubleshooting.md (15+ errores)
- [ ] Repo GitHub público
- [ ] Preprint en arXiv (cs.IR)
- [ ] DOI Zenodo

**Entregable**: release público v1.0.0 con tag git + Zenodo DOI

---

### v1.1.0 — Enero 2027

**Tareas**:
- [ ] Tests pytest básicos (coverage >70% sobre funciones críticas: ETL, hashing, fusión)
- [ ] CI/CD básico con GitHub Actions (solo smoke test de sintaxis)
- [x] ✅ **Validador thesis_target (no bloqueante)** — COMPLETADO en v2.4
- [x] ✅ **Export Top-N unificado con n_custom** — COMPLETADO en v2.4
- [x] ✅ **Hoja decisión manual en Excel (Screening_Manual)** — COMPLETADO en v2.4
- [x] ✅ **Seed Pack para snowballing visual (Research Rabbit + Local Citation Network + Litmaps)** — COMPLETADO en v2.4
- [x] ✅ **Asistente thesis_target (formulario opcional)** — COMPLETADO en v2.4
- [ ] Aplicar configuración RoPE a Nomic v1.5 para 8192 tokens reales (solo si se identifica necesidad real en validación cross-domain)

**Entregable**: release v1.1.0 con tests + CI básico

**Descartado de esta versión** (no aporta valor al caso de uso):
- ~~Demo HuggingFace Spaces~~ — requiere hosting externo, el notebook Colab es suficiente
- ~~Soporte para 2 fuentes más (Dimensions, Semantic Scholar)~~ — baja demanda, las 14 fuentes actuales cubren 95% de casos

---

### v1.2.0 — Marzo 2027

**Tareas**:
- [ ] Validación cross-domain completa (4 dominios × 4 cross-encoders: MTO engineering + SYNERGY medicine + ASReview CC.SS. + Business corpus)
- [ ] Paper Q1 enviado (Scientometrics/JOI/IPM)
- [ ] Anotar gold standard (20-50 queries × 30 candidatos)
- [ ] Calcular NDCG@10, Recall@K, MRR con bootstrap 95% CI

**Entregable**: release v1.2.0 con cross-domain validation + paper Q1 submitted

**Descartado de esta versión** (no aporta valor al caso de uso):
- ~~Fine-tuning domain-specific~~ — es trabajo de tesis de maestría, no de pregrado; el zero-shot con taxonomía discipline-aware ya cumple su función
- ~~Integración bidireccional con ASReview~~ — el export unidireccional v2.3.2 ya es suficiente para screening formal

---

### v2.0.0 — Julio 2027

**Tareas**:
- [ ] Estabilización post peer review del paper Q1
- [ ] Aplicar correcciones solicitadas por reviewers (si las hay)
- [ ] Migrar cache pickle a `.npy` (solo si hay reportes de seguridad o corrupción)

**Entregable**: release v2.0.0 con paper Q1 aceptado + estabilización

**Descartado de esta versión** (no aporta valor al caso de uso):
- ~~Refactor modular (etl.py, models.py, etc.)~~ — rompe el principio "single-click Colab", pierde simplicidad
- ~~ONNX Runtime optimization~~ — el pipeline ya corre en 9 min para 20k papers, no hay cuello de botella
- ~~Soporte multi-GPU~~ — en Colab Free solo hay 1 GPU T4, no aplica
- ~~Migrar cache pickle a .safetensors~~ — pickle con hash MD5 + validación doble es suficiente

---

## 4. Features descartados (no se implementarán)

Esta sección documenta **explícitamente** las features que se evaluaron y se descartaron por no aportar valor al caso de uso específico (Google Colab + T4 + tesis de pregrado + paper Q1). Esto evita que vuelvan a proponerse en el futuro.

### 4.1 Features descartados por romper el principio "single-click Colab"

| Feature | Razón de descarte |
|---------|-------------------|
| **Refactor modular** (etl.py, models.py, etc.) | Si se divide en múltiples archivos, el usuario tendría que clonar repo + instalar como paquete + importar módulos. Pierde la simplicidad de "ejecutar celda en Colab" |
| **PyPI package** (`pip install hybrid-search-colab`) | Requiere refactor modular + setup.py + mantenimiento continuo. El notebook Colab cumple mejor la función de distribución |
| **Docker image oficial** | No aplica a Colab. Solo justificable si alguien quiere correr localmente sin Colab, lo cual no es el caso de uso |
| **Plugin system para fuentes custom** | Prematuro sin refactor modular. Mejor: aceptar PRs para añadir fuentes directamente al código |

### 4.2 Features descartados por no aplicar a GPU T4 de Colab

| Feature | Razón de descarte |
|---------|-------------------|
| **Soporte multi-GPU** | En Colab Free solo hay 1 GPU T4. No aplica |
| **Long-context 32k tokens** | Modelos LLM como `gte-Qwen2-7B` soportan 32k pero pesan 14GB FP16 (apenas cabe en T4) y la VRAM para batch con 32k tokens colapsa. Para full papers, mejor chunking |
| **ONNX Runtime optimization** | El pipeline ya corre en 9 min para 20k papers. No hay cuello de botella que justifique la complejidad |

### 4.3 Features descartados por romper el paradigma zero-shot

| Feature | Razón de descarte |
|---------|-------------------|
| **Active learning loop (estilo ASReview integrado)** | Rompe el zero-shot. Requiere etiquetado humano iterativo. Mejor: export a ASReview (ya implementado en v2.3.2) para screening formal externo |
| **Fine-tuning domain-specific** | Es trabajo de tesis de maestría, no de pregrado. El zero-shot con taxonomía discipline-aware ya cumple su función para el caso de uso |

### 4.4 Features descartados por redundancia con arquitectura actual

| Feature | Razón de descarte |
|---------|-------------------|
| **Multi-vector retrieval (ColBERTv2)** | Redundante con BM25. La arquitectura actual (BM25 + SBERT + Cross-Encoder) ya captura el matching técnico vía BM25. ColBERTv2 requeriría almacenamiento 100x mayor sin beneficio claro |
| **Instruction-tuned retrieval (FollowIR)** | Requiere cambiar el bi-encoder a un modelo instruction-tuned (ej: `FollowIR-7B`, no cabe en T4). Las `eligibility criteria` ya están embebidas en el `thesis_target` denso |
| **8+ disciplinas (química, civil, eléctrica, etc.)** | Mantener 4 arquitecturas discipline-aware es suficiente para el 80% de casos. Ampliar a 8+ requiere investigación por dominio sin demanda real |

### 4.5 Features descartados por no necesarios para el caso de uso

| Feature | Razón de descarte |
|---------|-------------------|
| **Multilingual (español, portugués, francés)** | El dominio del autor (ingeniería industrial) está mayoritariamente en inglés. Los modelos MPNet y BGE-Reranker-v2-m3 ya tienen cierta capacidad multilingüe si se necesita |
| **RoPE para Nomic 8192 tokens** | Para abstracts académicos (~250 palabras = ~330 tokens), el contexto de 384 tokens de MPNet ya cubre 95% de casos. Solo aplicaría si se procesan full papers, lo cual no es el caso de uso |
| **Web UI con Gradio** | El notebook Colab ya funciona. Gradio requiere hosting (HuggingFace Spaces gratis pero con límites). Pierde simplicidad |
| **Migrar cache pickle a .safetensors** | Pickle con hash MD5 + validación doble al cargar es suficiente para integridad. .safetensors es estándar para pesos de modelos, no para caches de embeddings |

### 4.6 Resumen de descartes

**Total features descartados**: 14

**Categoría con más descartes**: "Features descartados por no necesarios para el caso de uso" (5 features)

**Principio rector**: cada feature debe aportar valor cuantificable al caso de uso específico (Colab + T4 + tesis + paper Q1). Si no aporta valor, se descarta explícitamente.

---

## 5. Mantenimiento a largo plazo

### Política de soporte

| Versión | Soporte | Hasta |
|---------|---------|-------|
| v2.4 (actual)  | ✅ Completo     | v1.0.0 release |
| v2.3.2 | ✅ Solo críticos | v1.0.0 release |
| v2.3.1 | ✅ Solo críticos | v1.0.0 release |
| v2.3 | ⚠️ Solo security | v1.0.0 release |
| v2.0-v2.2 | ❌ EOL | — |
| v1.0 | ❌ EOL | — |

### Dependencias externas

El pipeline depende de varias entidades externas. Plan de mitigación:

| Dependencia | Riesgo | Mitigación |
|-------------|--------|------------|
| HuggingFace Hub | 🟢 Bajo | Pesos descargados son del usuario para siempre |
| Google Colab | 🟡 Medio | Código ejecutable localmente también |
| sentence-transformers | 🟢 Bajo | Librería open-source mantenida por HF |
| rank_bm25 | 🟢 Bajo | Librería estable, sin cambios críticos |
| Modelos BAAI | 🟠 Alto (sanciones EE.UU. marzo 2025) | Solo 2 de 6 modelos son BAAI; core (INGENIERÍA) es HF |
| Modelos Mixedbread | 🟡 Medio (startup $5.5M) | Pesos descargados funcionan indefinidamente |
| Nomic AI | 🟡 Medio (startup $17M) | Licencia Apache 2.0, pesos públicos para siempre |

### Política de actualización de modelos

- **No actualizar** modelos automáticamente (rompe reproducibilidad)
- **Pin de revisiones** de HuggingFace en código
- **Evaluar nuevas versiones** manualmente antes de integrar
- **Documentar migración** en CHANGELOG.md

### Sucesión del mantenedor

Actualmente el proyecto tiene un único mantenedor (José Jesús Alejandro Soria Vásquez). Plan de sucesión:

- **Corto plazo (2026-2027)**: mantenedor único
- **Medio plazo (2028+)**: buscar co-mantenedores de la comunidad
- **Largo plazo**: si el mantenedor no puede continuar, transferir a organización GitHub

---

## Cómo influir en el roadmap

### Solicitar features

1. Abre un issue con label `feature request`
2. Describe el caso de uso específico
3. Justifica por qué no está cubierto por las features existentes
4. La comunidad discute en GitHub Discussions
5. Si hay consenso Y el feature no rompe el principio "single-click Colab", se añade al roadmap

### Votar features

Las features con más 👍 en Issues tienen prioridad.

### Contribuir

Ver [CONTRIBUTING.md](../CONTRIBUTING.md) para cómo implementar features del roadmap.

---

## Cambios del roadmap

### Histórico de cambios

| Fecha | Cambio |
|-------|--------|
| 2026-07-23 | Roadmap v3 publicado: v2.4 como actual, 5 funciones nuevas v2.4 documentadas |
| 2026-07-21 | Roadmap v2 publicado: v2.3.2 como actual, 14 features descartados explícitamente |
| 2026-07-16 | Roadmap inicial publicado (post v2.3.1) |
| 2026-07-15 | v2.3 planificado como "fix crítico cache hash" |
| 2026-07-14 | v2.2 planificado como "ETL multi-fuente" |

### Cambios futuros planeados

- **Septiembre 2026**: ajustar roadmap según respuesta LACCEI
- **Octubre 2026**: ajustar según resultados validación cross-domain
- **Marzo 2027**: ajustar según decisión editorial Q1

---

**Fin del documento.**

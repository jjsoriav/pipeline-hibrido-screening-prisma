# Catálogo de Modelos

> **Documento**: `docs/models.md`
> **Propósito**: Catálogo detallado de los 6 modelos del pipeline, con verificación técnica, justificación de elecciones, comparación con SOTA 2026, y mitigación de Deriva Semántica
> **Audiencia**: Usuarios avanzados, investigadores, reviewers Q1

---

## Tabla de Contenidos

1. [Visión general](#1-visión-general)
2. [Bi-Encoders (Fase 2)](#2-bi-encoders-fase-2)
3. [Cross-Encoders (Fase 3)](#3-cross-encoders-fase-3)
4. [Mitigación de Deriva Semántica](#4-mitigación-de-deriva-semántica)
5. [Verificación técnica](#5-verificación-técnica)
6. [Advertencias técnicas](#6-advertencias-técnicas)
7. [Justificación de NO migración a BGE-M3](#7-justificación-de-no-migración-a-bge-m3)
8. [Comparación con SOTA 2026](#8-comparación-con-sota-2026)
9. [Bibliografía clave](#9-bibliografía-clave)

---

## 1. Visión general

El pipeline implementa **6 modelos** distribuidos en 2 capas:

| Capa | Cantidad | Función |
|------|----------|---------|
| Bi-Encoders (Fase 2) | 2 | Codificación semántica densa |
| Cross-Encoders (Fase 3) | 4 | Re-ranking neuronal discipline-aware |
| **Total** | **6** | Verificados 6/6 OK el 16 Julio 2026 |

### Diversidad arquitectónica

El selector de 4 cross-encoders usa **3 familias arquitectónicas distintas**:

- ✅ **BERT** (ms-marco-MiniLM-L-6-v2)
- ✅ **DeBERTaV2** (mxbai-rerank-large-v1) — superior a BERT clásico
- ✅ **XLM-RoBERTa** (bge-reranker-base, bge-reranker-v2-m3) — multilingüe

Esto refuerza la diversidad arquitectónica del selector discipline-aware.

---

## 2. Bi-Encoders (Fase 2)

### 2.1 `all-mpnet-base-v2` (DEFAULT)

| Atributo | Valor |
|----------|-------|
| Repositorio HuggingFace | `sentence-transformers/all-mpnet-base-v2` |
| Arquitectura real | `MPNetForMaskedLM` |
| Parámetros | 110M |
| Dimensiones | 768 |
| Contexto máximo | 384 tokens (~250 palabras) |
| Licencia | Apache 2.0 |
| Mantenedor | sentence-transformers (Hugging Face desde Oct 2025) |
| Descargas/mes | 29M (el más descargado del mundo) |
| Rol en el pipeline | Bi-Encoder por defecto para INGENIERÍA |

#### Especificidad

- Modelo de similitud de oraciones general-purpose
- Entrenado en ~1,170M pares de textos (paraphrase, NLI, etc.)
- No requiere prefijos de tarea (a diferencia de Nomic, E5, BGE)
- Mean-pooling + L2-normalization

#### Cuándo usarlo

- ✅ Default para la mayoría de casos
- ✅ Abstracts académicos estándar (~250 palabras)
- ✅ Campos con terminología estandarizada
- ✅ Máxima velocidad en T4 (batch_size=64)

#### Cuándo NO usarlo

- ❌ Abstracts extremadamente largos (>384 tokens) → usar Nomic
- ❌ Corpus multilingüe → usar Nomic o BGE-M3

---

### 2.2 `nomic-embed-text-v1.5` (CONTEXTO EXTENDIDO)

| Atributo | Valor |
|----------|-------|
| Repositorio HuggingFace | `nomic-ai/nomic-embed-text-v1.5` |
| Arquitectura real | `NomicBertModel` |
| Parámetros | 137M |
| Dimensiones | 768 (Matryoshka: shortable a 64/128/256/512) |
| Contexto máximo | 8,192 tokens (requiere configuración RoPE — ver §6.1) |
| Licencia | Apache 2.0 + HE-Rail (acceptable use policy) |
| Mantenedor | nomic-ai ($17M funding) |
| Descargas/mes | 10.7M |
| Rol en el pipeline | Alternativa para abstracts largos |

#### Especificidad

- Long-context BERT con positional embeddings rotatorios (RoPE)
- Entrenado con contrastive + instruction tuning
- Requiere prefijos `search_query:` y `search_document:` (inyectados automáticamente por el pipeline)
- `trust_remote_code=True` necesario (validado)

#### Cuándo usarlo

- ✅ Abstracts consistentemente largos (>384 tokens)
- ✅ Terminología difusa o ambigua
- ✅ Multilingüe limitado (principalmente inglés)

#### Cuándo NO usarlo

- ❌ Corpus muy grande (>20k papers) en Colab Free — tarda ~31 min vs 9 min MPNet
- ❌ Si el timepo de sesión Colab es crítico

---

## 3. Cross-Encoders (Fase 3)

### 3.1 `ms-marco-MiniLM-L-6-v2` (⚙️ INGENIERÍA, DEFAULT)

| Atributo | Valor |
|----------|-------|
| Repositorio HuggingFace | `cross-encoder/ms-marco-MiniLM-L-6-v2` |
| Arquitectura real | `BertForSequenceClassification` |
| Parámetros | 22M |
| Contexto máximo | 512 tokens (query + doc concatenados) |
| Licencia | Apache 2.0 |
| Mantenedor | sentence-transformers (cross-encoder org) |
| Rol en el pipeline | Cross-Encoder por defecto para INGENIERÍA |

#### Especialidad

**Rigidez transaccional**. Captura variables exactas (EOQ, MTO, (R,s,S), ALNS) con precisión de "buscador avanzado". Implacable buscando ecuaciones exactas y operaciones explícitas.

#### Benchmark oficial

| Métrica | Valor |
|---------|-------|
| MS MARCO MRR@10 | 39.01 |
| TREC-DL'19 MRR@10 | 74.30 |
| Velocidad (GPU T4) | ~1,800 docs/seg |

#### Por qué L6 y no L12

El benchmark oficial muestra:
- `MiniLM-L-6-v2`: NDCG 74.30, MRR 39.01, 1,800 docs/seg
- `MiniLM-L-12-v2`: NDCG 74.31, MRR 39.02, 960 docs/seg

Diferencia: 0.01 en ambas métricas (ruido estadístico). L12 es 47% más lento. **L6 es punto óptimo (frontera de Pareto)**.

---

### 3.2 `mxbai-rerank-large-v1` (💼 NEGOCIOS)

| Atributo | Valor |
|----------|-------|
| Repositorio HuggingFace | `mixedbread-ai/mxbai-rerank-large-v1` |
| Arquitectura real | `DebertaV2ForSequenceClassification` |
| Parámetros | 435M |
| Contexto máximo | 512 tokens |
| Licencia | Apache 2.0 |
| Mantenedor | mixedbread-ai ($5.5M funding) |
| Rol en el pipeline | Cross-Encoder para NEGOCIOS |

#### Especialidad

**Adaptabilidad semántica general**. Interpola conceptos abstractos con lenguaje corporativo y de startups. Útil para management, supply chain management corporativo, finanzas, marketing.

#### Nota técnica

El modelo usa **DeBERTaV2** (no BERT clásico). DeBERTaV2 tiene disentangled attention y es superior a BERT. La clase `CrossEncoder()` de `sentence-transformers` maneja ambas arquitecturas transparentemente.

---

### 3.3 `bge-reranker-base` (🧠 CIENCIAS SOCIALES)

| Atributo | Valor |
|----------|-------|
| Repositorio HuggingFace | `BAAI/bge-reranker-base` |
| Arquitectura real | `XLMRobertaForSequenceClassification` |
| Parámetros | 278M |
| Contexto máximo | 514 tokens |
| Licencia | MIT |
| Mantenedor | BAAI (instituto estatal chino) |
| Rol en el pipeline | Cross-Encoder para CIENCIAS SOCIALES |

#### Especialidad

**Densidad cualitativa media**. Destaca ante tesis que evalúan dinámicas abstractas mitigando el sobre-peso numérico y literal. Útil para psicología, sociología, educación, antropología.

---

### 3.4 `bge-reranker-v2-m3` (⚕️ MEDICINA)

| Atributo | Valor |
|----------|-------|
| Repositorio HuggingFace | `BAAI/bge-reranker-v2-m3` |
| Arquitectura real | `XLMRobertaForSequenceClassification` |
| Parámetros | 568M |
| Contexto máximo | 8,194 tokens |
| Licencia | Apache 2.0 |
| Mantenedor | BAAI |
| Rol en el pipeline | Cross-Encoder para MEDICINA |

#### Especialidad

**Máxima asociación semántica mundial**. Logra relacionar un cuadro general asumiendo contextos complejísimos. Útil para casos clínicos, preguntas PICO, abstracción máxima. No usar para variables matemáticas exactas.

#### Multi-funcionalidad

Es el único cross-encoder del selector que soporta 8,192 tokens de contexto, permitiendo evaluar abstracts largos sin truncamiento.

---

## 4. Mitigación de Deriva Semántica

### Marco conceptual

> **1. El riesgo de "pensar de más" (Deriva Semántica):** Es un error creer que el modelo de IA más grande y complejo siempre es el mejor. Si buscas variables técnicas muy exactas (como las fórmulas "EOQ" o "MTO"), un modelo demasiado avanzado tiende a divagar: buscará conceptos generales y pasará por alto la matemática exacta que necesitas. Para temas técnicos, es mejor usar un modelo más directo y literal que te asegure encontrar las palabras clave sin desviarse.
> 
> **2. Elegir la IA según tu objetivo, no tu carrera:** Debes configurar el modelo pensando en el tipo de texto que buscas encontrar. Por ejemplo, si un administrador busca fórmulas estrictas, debe usar la configuración de "Ingeniería". Por el contrario, si un ingeniero investiga el estrés laboral de sus obreros, debe usar "Ciencias Sociales" para que la IA logre entender mejor las ideas abstractas y cualitativas.

### Aplicación al selector discipline-aware

El selector de 4 cross-encoders **NO elige "el mejor modelo"** según benchmarks agregados. Elige según el **comportamiento deseado** en el dominio:

| Disciplina | Comportamiento óptimo | Modelo elegido |
|------------|----------------------|----------------|
| Ingeniería | Rigidez transaccional, variables exactas | ms-marco-MiniLM-L-6 (22M, 2021) |
| Negocios | Adaptabilidad semántica, jerga corporativa | mxbai-rerank-large-v1 (435M, 2024) |
| CC.SS. | Densidad cualitativa, dinámicas abstractas | bge-reranker-base (278M, 2023) |
| Medicina | Abstracción máxima, contextos complejos | bge-reranker-v2-m3 (568M, 2024) |

### Polinización cruzada

El dominio se elige por comportamiento, no por carrera:
- Un **administrador** buscando metodologías matemáticas estrictas usará **Ingeniería**
- Un **ingeniero** investigando el estrés psicológico de sus obreros usará **Ciencias Sociales**

### Por qué esto es contribución original

La literatura revisada (24 papers 2024-2026) **NO contiene ningún paper** que proponga un selector de cross-encoders consciente de disciplina. La taxonomía de 4 arquitecturas es **contribución original** de este proyecto.

---

## 5. Verificación técnica

### 5.1 Metodología

**Fecha**: 16 Julio 2026
**Herramienta**: `huggingface_hub` (descarga de `config.json` + `README.md` sin pesos)
**Caché**: `/home/z/.hf_cache/`

### 5.2 Resultado

| Modelo | Existe | Arquitectura | Contexto | Licencia | Estado |
|--------|--------|--------------|----------|----------|--------|
| `all-mpnet-base-v2` | ✅ | ✅ MPNetForMaskedLM | ✅ 514 tok | ✅ Apache 2.0 | OK |
| `nomic-embed-text-v1.5` | ✅ | ✅ NomicBertModel | ⚠️ Ver §6.1 | ✅ Apache 2.0 | OK con nota |
| `ms-marco-MiniLM-L-6-v2` | ✅ | ✅ BertForSequenceClassification | ✅ 512 tok | ✅ Apache 2.0 | OK |
| `mxbai-rerank-large-v1` | ✅ | ✅ DebertaV2 (no BERT) | ✅ 512 tok | ✅ Apache 2.0 | OK con nota |
| `bge-reranker-base` | ✅ | ✅ XLMRoberta | ✅ 514 tok | ✅ MIT | OK |
| `bge-reranker-v2-m3` | ✅ | ✅ XLMRoberta | ✅ 8,194 tok | ✅ Apache 2.0 | OK |

**Conclusión**: 6/6 modelos accesibles y correctamente asignados.

---

## 6. Advertencias técnicas

### 6.1 Advertencia N°1: Nomic v1.5 requiere configuración RoPE para 8192 tokens

#### Problema

El `config.json` de Nomic v1.5 declara `max_position_embeddings: 2048`, no 8192 como dice la UI del pipeline.

#### Verificación

El README oficial de Nomic confirma que **SÍ soporta 8192 tokens nativamente**, pero requiere configuración RoPE dinámica:

```python
# Configuración requerida para 8192 tokens (según README Nomic oficial):
tokenizer = AutoTokenizer.from_pretrained('bert-base-uncased', model_max_length=8192)
rope_parameters = {"rope_theta": 1000.0, "rope_type": "dynamic", "factor": 2.0}
model = AutoModel.from_pretrained('nomic-ai/nomic-embed-text-v1.5', rope_parameters=rope_parameters)
```

#### Impacto

- **Ninguno** para el caso actual (abstracts académicos ~250 palabras = ~330 tokens, muy por debajo de 2048)
- El riesgo solo aparece si procesas documentos extremadamente largos (full papers, no abstracts)

#### Acción planificada

- Para diciembre 2026 (repo GitHub público): aplicar configuración RoPE para que la promesa de 8192 tokens sea real
- Para paper Q1: declarar Nomic como "alternativa de contexto extendido (hasta 8,192 tokens con configuración RoPE dinámica)"

---

### 6.2 Advertencia N°2: mxbai-rerank-large-v1 usa DeBERTaV2 (no BERT)

#### Hallazgo

El `config.json` declara arquitectura `DebertaV2ForSequenceClassification`, no `BertForSequenceClassification` como podría esperarse.

#### Impacto

- **Ninguno funcional**: la clase `CrossEncoder()` de `sentence-transformers` maneja cualquier arquitectura de clasificación de secuencias (BERT, RoBERTa, DeBERTa, XLM-RoBERTa)
- **DeBERTaV2 es de hecho superior** a BERT clásico: tiene disentangled attention y mask deberta

#### Acción

- En el paper Q1, declarar mxbai-rerank-large-v1 como "reranker basado en DeBERTaV2 (435M parámetros)"
- Positivo para paper: muestra diversidad arquitectónica (3 familias: BERT + DeBERTa + XLM-RoBERTa)

---

## 7. Justificación de NO migración a BGE-M3

### Decisión formal

**Decisión**: NO migrar a `BAAI/bge-m3` (568M, 8192 tokens, MIT). Mantener arquitectura modular con MPNet + taxonomía de 4 cross-encoders.

### 6 razones técnicas

| # | Razón | Detalle |
|---|-------|--------|
| 1 | **Evidencia empírica del usuario** | ms-marco-MiniLM-L-6 superó a bge-reranker en su dominio (ingeniería industrial: routing vehículos, inventarios MTO). El bge "divagaba demasiado" con conceptos abstractos (Lean, JIT) en lugar de anclar en variables exactas (EOQ, MTO, (R,s,S)) |
| 2 | **Paper MDPI 2026 valida la arquitectura** | *Applied Sciences* 2026, 16(10):4813 confirma que BM25 + SBERT-family + Cross-Encoder es SOTA peer-reviewed. Hallazgo citable: *"cross-encoder reranking is the primary driver of final performance gains"* |
| 3 | **BEIR justifica MS MARCO-trained models en dominios léxico-precisos** | Thakur et al. (NeurIPS 2021) documentó que BM25 es baseline fuerte y que modelos densos no siempre superan en dominios especializados |
| 4 | **Rank-DistiLLM blinda vs "¿por qué no LLM reranker?"** | Fröbe et al. (ECIR 2025) demuestran que small cross-encoders destilados igualan LLM rerankers a 173x la velocidad y 24x la eficiencia de memoria |
| 5 | **Auditabilidad de 3 scores separados** | Mantener MPNet + ms-marco preserva defensa metodológica ante tribunal ("BM25 dio 18.7, SBERT dio 0.82, CE dio 98.5%"). BGE-M3 destruiría esta auditabilidad |
| 6 | **BAAI tiene sanciones EE.UU.** (marzo 2025) | Revisor Q1 puede cuestionar dependencia en entidad sancionada. El core del pipeline (INGENIERÍA) NO depende de BAAI |

### Veredicto

Migrar a BGE-M3 **destruiría** la contribución original (taxonomía 4 arquitecturas) + invalidaría evidencia empírica + perdería auditabilidad de 3 scores. **No se migra.**

---

## 8. Comparación con SOTA 2026

### 8.1 Bi-Encoders SOTA

| Modelo | Año | Params | MTEB Retrieval (NDCG@10) | ¿Cabe en T4? |
|--------|-----|--------|--------------------------|---------------|
| `all-mpnet-base-v2` (tu pipeline) | 2021 | 110M | ~42.9 | ✅ Rápido |
| `nomic-embed-text-v1.5` (tu pipeline) | 2024 | 137M | ~53.6 | ✅ Rápido |
| `BAAI/bge-m3` (alternativa descartada) | 2024 | 568M | 54.4 | ✅ OK |
| `BAAI/bge-large-en-v1.5` | 2023 | 335M | 54.3 | ✅ OK |
| `Snowflake/snowflake-arctic-embed-l-v2.0` | 2024 | 568M | 55.6 | ✅ OK |
| `Qwen/Qwen3-Embedding-0.6B` | 2025 | 600M | 64.7 | ✅ OK |
| `Alibaba-NLP/gte-Qwen2-7B-instruct` | 2024 | 7B | ~60.1 | ⚠️ Apretado |

### 8.2 Cross-Encoders SOTA

| Modelo | Año | Params | BEIR NDCG@10 | Latencia T4 (100 pares) |
|--------|-----|--------|---------------|-------------------------|
| `ms-marco-MiniLM-L-6-v2` (tu pipeline) | 2021 | 22M | Bajo (degrada en Q&A) | ~0.5-1 seg |
| `mxbai-rerank-large-v1` (tu pipeline) | 2024 | 435M | 0.608 | ~2-4 seg |
| `bge-reranker-base` (tu pipeline) | 2023 | 278M | ~56.8 | ~1.7-3.5 seg |
| `bge-reranker-v2-m3` (tu pipeline) | 2024 | 568M | ~60.1 | ~4-8 seg |
| `bge-reranker-v2-gemma` | 2024 | 2.51B | ~61.8 | ~12-30 seg |
| `NV-RerankQA-Mistral-4B-v3` | 2024 | 4B | 0.753 | ~6.6 ms/pair |
| Cohere Rerank 3.5 (API) | 2024 | propietario | SOTA claim | ~150-450 ms/100 docs |

### 8.3 Veredicto de comparación

- **Arquitectura (3 stages)**: ✅ SOTA 2026 (industry default, validada por MDPI 2026)
- **Componentes específicos**: NO son SOTA absoluto, pero son óptimos para evitar la deriva semántica
- **Ventaja competitiva**: auditabilidad + selector discipline-aware + costo $0

---

## 9. Bibliografía clave

### Papers que validan la arquitectura

1. **MDPI Applied Sciences 2026;16(10):4813** — "A Multi-Stage Hybrid Retrieval Framework for the Scientific Literature with Cross-Encoder Re-Ranking". Valida BM25 + SBERT-family + Cross-Encoder.
2. **Thakur N et al. NeurIPS 2021** — BEIR benchmark. Justifica MS MARCO-trained models en dominios léxicos.
3. **Fröbe M et al. ECIR 2025** — Rank-DistiLLM. Blinda vs "¿por qué no LLM reranker?".
4. **Chen J et al. ACL 2024 Findings** — BGE-M3. Related Work: evaluado y descartado.
5. **Reimers N, Gurevych I. EMNLP 2019** — Sentence-BERT. Foundation de MPNet.

### Papers de compliance

6. **Page MJ et al. BMJ 2021;372:n71** — PRISMA 2020.
7. **Holst D et al. JMIR AI 2025;4:e80247** — PRISMA-trAIce.
8. **Rethlefsen ML et al. Syst Rev 2021;10:39** — PRISMA-S.
9. **van de Schoot R et al. Nat Mach Intell 2021;3:125-133** — ASReview.

### Benchmarks

10. **Muennighoff N et al. EACL 2023** — MTEB.
11. **Enevoldsen K et al. ICLR 2026** — MMTEB.
12. **Weller O et al. NAACL 2025** — FollowIR (instruction-tuned retrieval).

### Modelos

13. **Santhanam K et al. NAACL 2022** — ColBERTv2.
14. **Sun W et al. NeurIPS 2023** — RankGPT.

---

**Fin del documento.**


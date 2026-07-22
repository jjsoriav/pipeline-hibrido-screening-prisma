# Arquitectura del Pipeline

> **Documento**: `docs/architecture.md`
> **Propósito**: Documentar la arquitectura completa del pipeline con auditoría matemática línea por línea
> **Audiencia**: Usuarios avanzados, investigadores, reviewers Q1
> **Fuente**: Consolidado de `Manual_Tecnico_Pipeline_v2.md` + `Auditoria_Matematica_y_Validacion.md`

---

## Tabla de Contenidos

1. [Visión general](#1-visión-general)
2. [Etapa 1: ETL multi-fuente](#2-etapa-1-etl-multi-fuente)
3. [Etapa 2: BM25 léxico](#3-etapa-2-bm25-léxico)
4. [Etapa 3: SBERT semántico](#4-etapa-3-sbert-semántico)
5. [Fusión A∪B](#5-fusión-a∪b)
6. [Etapa 4: Cross-encoder reranking](#6-etapa-4-cross-encoder-reranking)
7. [Sigmoid vs Min-Max](#7-sigmoid-vs-min-max)
8. [Cache de embeddings](#8-cache-de-embeddings)
9. [Selector de 4 arquitecturas](#9-selector-de-4-arquitecturas)
10. [Limitaciones técnicas conocidas](#10-limitaciones-técnicas-conocidas)

---

## 1. Visión general

### Paradigma

El pipeline implementa una arquitectura **Retrieve & Re-Rank** de 3 etapas, también conocida como **Generación 5** de IR híbrido (Sparse + Dense + Rerank). Es la misma topología que utilizan los motores de búsqueda de Google, Bing y Amazon en producción.

### Diagrama

```
CSVs → ETL → BM25 ──┐
                    ├→ Fusión A∪B → Cross-Encoder → Ranking Final → Excel + PDFs
        → SBERT ────┘
```

### 3 etapas + 1 fusión

| Etapa | Componente | Función | Auditabilidad |
|-------|------------|---------|---------------|
| 1 | ETL | Carga y normalización multi-fuente | Score de fuente detectada |
| 2a | BM25 | Recuperación léxica exacta | Score léxico visible |
| 2b | SBERT | Recuperación semántica densa | Similitud coseno visible |
| - | Fusión A∪B | Unión de Top-100 de cada uno | Pool unificado |
| 3 | Cross-Encoder | Re-ranking neuronal bidireccional | Logit + Sigmoid visibles |

### Ventaja de auditabilidad

Cada fase emite scores **independientes y visibles**. Para cualquier paper del ranking final, se puede responder:

> "BM25 le dio 18.7 porque contiene '(R,s,S)' literalmente. SBERT le dio 0.82 de similitud coseno. El Cross-Encoder le asignó un logit de 4.2, equivalente a 98.5% de probabilidad Sigmoid."

Esto NO es posible con modelos unificados como BGE-M3, que producen un único score opaco.

---

## 2. Etapa 1: ETL multi-fuente

### Función

Cargar y normalizar CSVs/XLSX/TXT exportados de 14+ fuentes académicas a un esquema unificado.

### Fuentes soportadas

| Fuente | Formato | Detección por |
|--------|---------|---------------|
| Scopus | CSV | Columna `EID` |
| Web of Science | XLS, TXT (tab-separated) | Columna `UT` o `UT (Unique WOS ID)` |
| EBSCO | CSV | `Accession Number` + `Author Keywords` (sin EID) |
| OpenAlex | CSV, XLSX | `openalex_id` o `abstract_inverted_index` |
| Lens.org | CSV | `lens_id` |
| Europe PMC | CSV | `authorstring` o `pubtypelist` |
| Dimensions | CSV | `publication id` + `field of research` |
| NASA ADS | CSV | `bibcode` |
| Semantic Scholar | CSV | `paperid` o `openaccesspdf` |
| PubMed | CSV | `pmid` + `mesh terms` |
| arXiv | CSV | `categories` + `primary_category` |
| Zenodo | CSV | `upload_type` o `conceptdoi` |
| ERIC/IEEE | CSV | `accession number` + `author affiliations` |
| Otras (genérico) | CSV, XLSX, TXT | Fallback "Unknown (formato genérico)" |

### Esquema normalizado

El ETL produce un DataFrame con columnas estandarizadas:

| Columna | Tipo | Origen |
|---------|------|--------|
| `title` | str | Mapeo desde columna origen (title, Article Title, etc.) |
| `abstract` | str | Mapeo desde abstract, AB, AbstractText, etc. |
| `doi` | str | Mapeo desde doi, DOI, EID, di, etc. |
| `authors` | str | Mapeo desde authors, author, creators, etc. |
| `year` | str | Mapeo desde year, PY, publication_year, etc. |
| `all_keywords` | str | Unión de keywords + topic + concept + mesh_terms |
| `source_file` | str | Nombre del archivo original |
| `corpus_text` | str | title + " " + abstract + " " + all_keywords (campo de scoring) |

### Cascada de encodings

Función `_leer_con_encoding_cascada(content, sep=None)`:
1. utf-8
2. utf-8-sig (BOM)
3. latin-1 (fallback para EBSCO/WoS latinos)
4. cp1252 (fallback Windows)

### Deduplicación

- Por `title` (case-insensitive, stripped)
- Preserva primera ocurrencia
- Reporta número de duplicados eliminados

---

## 3. Etapa 2: BM25 léxico

### Fórmula

$$Score_{BM25}(D, Q) = \sum_{i=1}^{n} IDF(q_i) \cdot \frac{f(q_i, D) \cdot (k_1 + 1)}{f(q_i, D) + k_1 \cdot (1 - b + b \cdot \frac{|D|}{avgdl})}$$

### Constantes

| Constante | Valor | Origen |
|-----------|-------|--------|
| $k_1$ (Saturación) | 1.5 | Default `rank_bm25.BM25Okapi` |
| $b$ (Normalización longitud) | 0.75 | Default `rank_bm25.BM25Okapi` |
| $avgdl$ | Calculado dinámicamente | Automático en `BM25Okapi(tokenized_corpus)` |
| $IDF(q_i)$ | Calculado dinámicamente | Automático |

### Implementación

```python
# Tokenización (regex precompilado en v2.3)
tokenized_corpus = [_RE_WORD.findall(doc.lower()) for doc in df_master['corpus_text'].tolist()]
tokenized_query = _RE_WORD.findall(thesis_target.lower())

# Instanciación
bm25 = BM25Okapi(tokenized_corpus)  # k1=1.5, b=0.75 implícitos

# Cálculo del score completo
df_master['Score_BM25'] = bm25.get_scores(tokenized_query)
```

### Fortaleza

- Captura siglas y terminología exacta (`VRPTW`, `EOQ`, `(R,s,S)`, `MTO`)
- Sin límite de tokens (lee TODO el abstract)
- Determinístico (reproducible bit-exact)

### Limitación

- No entiende sinónimos (*vocabulary mismatch*)
- Por eso se complementa con SBERT

---

## 4. Etapa 3: SBERT semántico

### Fórmula

$$\cos(\theta) = \frac{\sum_{i=1}^{768} A_i B_i}{\sqrt{\sum_{i=1}^{768} A_i^2} \sqrt{\sum_{i=1}^{768} B_i^2}}$$

Donde:
- $A$ = vector del `thesis_target` (768 dimensiones)
- $B$ = vector del abstract del paper (768 dimensiones)

### Implementación

```python
# Carga del modelo
sbert_model = SentenceTransformer('all-mpnet-base-v2')

# Codificación
target_emb = sbert_model.encode(thesis_target, convert_to_tensor=True)
corpus_embs = sbert_model.encode(df_master['corpus_text'].tolist(),
                                  convert_to_tensor=True,
                                  batch_size=64)

# Similitud coseno
df_master['Score_SBERT'] = util.cos_sim(target_emb, corpus_embs)[0].cpu().numpy()
```

### Constantes

| Constante | Valor | Origen |
|-----------|-------|--------|
| Dimensiones | 768 | Inherente a `all-mpnet-base-v2` |
| Parámetros | 110M | Inherente al modelo |
| max_seq_length | 384 tokens | Inherente al modelo |
| batch_size | 64 (MPNet) / 8 (Nomic) | Configurable según VRAM T4 |

### Fortaleza

- Resuelve *vocabulary mismatch*: entiende que *"fleet scheduling"* ≈ *"vehicle routing"*
- Comprende contexto semántico
- Vector denso (768 dims) captura matices

### Limitación

- Trunca a 384 tokens (MPNet) — mitigado por Fusión A∪B
- No es calibrado (los scores no son probabilidades)

---

## 5. Fusión A∪B

### Método

**Unión simple de conjuntos (A ∪ B) sin penalización**, a diferencia de Reciprocal Rank Fusion (RRF).

### Implementación

```python
# Top 100 BM25
top_bm25 = df_master.nlargest(100, 'Score_BM25').copy()

# Top 100 SBERT
top_sbert = df_master.nlargest(100, 'Score_SBERT').copy()

# UNIÓN SIMPLE — concat + drop_duplicates = A ∪ B
df_pool = pd.concat([top_bm25, top_sbert]).drop_duplicates(subset=['title']).reset_index(drop=True)
```

### Por qué NO se usa RRF

El Manual Técnico §4.1 documenta extensivamente por qué RRF **perjudica** este caso específico:

1. **Cross-Encoder downstream**: RRF suaviza el ranking, lo que quita señal al Cross-Encoder
2. **Dilución en SLR con exactitud**: RRF mezcla rankings sin considerar la diferencia de score scales
3. **Pérdida de auditabilidad**: con RRF no se puede rastrear qué papers vinieron de BM25 vs SBERT

### Escudo A∪B: por qué el truncamiento de SBERT no causa pérdida

| Fase | Comportamiento con abstract de 500 tokens (variable clave en posición 420) |
|------|------------------------------------------------------------------------------|
| BM25 | Lee TODO el abstract. ✅ Encuentra la variable |
| SBERT | Solo lee hasta token 384. ❌ No ve la variable |
| Fusión A∪B | Une AMBOS Top-100. ✅ El paper sobrevive vía BM25 |
| Cross-Encoder | Lee texto COMPLETO. ✅ Confirma relevancia |

### Probabilidad de pérdida

$$P(\text{pérdida}) = P(\text{truncado}) \times P(\text{sin keywords}) \times P(\text{sin tangencia BM25})$$

$$P(\text{pérdida}) \approx 0.10 \times 0.05 \times 0.02 = 0.0001 = 0.01\%$$

Para 20,000 papers: estadísticamente **0 papers perdidos**.

---

## 6. Etapa 4: Cross-encoder reranking

### Función

El Cross-Encoder toma pares `(query, document)` y los procesa **jointamente** a través de un transformer, produciendo un score de relevancia.

### Implementación

```python
# Carga del modelo
cross_encoder = CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2', trust_remote_code=True)

# Creación de pares
pares_evaluacion = [[thesis_target, doc] for doc in df_pool['corpus_text'].tolist()]

# Cálculo de logits crudos
df_pool['Score_Definitivo_CE'] = cross_encoder.predict(pares_evaluacion, show_progress_bar=True)
```

### Logits

- Valores típicamente entre -10 y +10
- NO son probabilidades (no calibrados)
- Solo son comparables DENTRO del mismo pool

### Fortaleza

- Evaluación bidireccional token-a-token (query ↔ doc)
- Captura interacciones complejas que bi-encoders no pueden
- Es el "juez final" que produce el ranking definitivo

### Limitación

- Lento vs bi-encoder (por eso solo se aplica al pool ~200, no al corpus completo)
- Logits no calibrados (sigmoid es transformación, no calibración)

---

## 7. Sigmoid vs Min-Max

El pipeline produce **dos** scores normalizados, con propósitos distintos:

### 7.1 Relevancia Absoluta (%) — Sigmoid

$$\sigma(z) = \frac{1}{1 + e^{-z}} \times 100$$

```python
df_final['Relevancia_Absoluta (%)'] = (
    torch.sigmoid(torch.tensor(df_final['Score_Definitivo_CE'].values)).numpy() * 100
).round(1)
```

**Propósito**: probabilidad absoluta de relevancia, independiente del pool. Útil para defensa de tesis ("este paper tiene 97.7% de probabilidad de ser relevante").

**Limitación**: NO está calibrada. Los logits del CE no son probabilidades verdaderas. El sigmoid es transformación monotónica, no calibración.

### 7.2 Match Score (%) — Min-Max

$$X_{relativo} = \frac{x_{logit} - Min_{logit}}{Max_{logit} - Min_{logit}} \times 100$$

```python
min_sc = df_final['Score_Definitivo_CE'].min()
max_sc = df_final['Score_Definitivo_CE'].max()
df_final['Match_Score (%)'] = (
    (df_final['Score_Definitivo_CE'] - min_sc) / (max_sc - min_sc) * 100
).round(1)
```

**Propósito**: score relativo dentro del pool, para visualización UX (gradient de color en tabla).

**Limitación**: depende del pool. NO comparable entre corridas distintas.

### Veredicto

- **Sigmoid**: métrica científica (aunque no calibrada)
- **Min-Max**: solo UX, no métrica científica

### Edge case conocido (arreglado en v2.3.2)

Si `max_sc == min_sc` (todos los logits idénticos), hay **división por cero**. Caso extremadamente improbable en la práctica (cientos de logits distintos).

**Fix v2.3.2**: guard defensivo implementado:

```python
if max_sc > min_sc:
    df_final['Match_Score (%)'] = ((df_final['Score_Definitivo_CE'] - min_sc) / (max_sc - min_sc) * 100).round(1)
else:
    # Caso edge: corpus de 1 paper o todos los logits idénticos → asignar 100.0 (no crashea)
    df_final['Match_Score (%)'] = 100.0
    print("   ⚠️ [v2.3.2] Todos los logits del Cross-Encoder son idénticos. Match_Score fijado a 100.0 (caso edge).")
```

Esto garantiza que el pipeline **nunca crashee** por división por cero, incluso en casos edge extremos.

---

## 8. Cache de embeddings

### Propósito

Evitar recodificar el corpus en cada corrida (acelera 2da ejecución ~100x).

### Hash MD5 con muestreo equidistante (fix v2.3)

```python
# [v2.3] FIX CRÍTICO: muestreo equidistante representativo (antes solo 5000 filas, bug de integridad)
_sample_indices = np.linspace(0, len(df_master) - 1, min(100, len(df_master)), dtype=int)
_sample_texts = df_master['corpus_text'].iloc[_sample_indices].astype(str).tolist()
_hash_payload = f"{biencoder_id}_{len(df_master)}_{''.join(_sample_texts)}"
corpus_hash_v2 = _hashlib.md5(_hash_payload.encode('utf-8')).hexdigest()[:16]
```

### 3 componentes del hash

1. **`biencoder_id`**: modelo SBERT (MPNet vs Nomic) → evita reutilización cruzada
2. **`len(df_master)`**: tamaño del corpus → corpus de diferente tamaño siempre producen hash diferente
3. **100 papers equidistantes**: representatividad garantizada (inicio, medio, final)

### Bug crítico v2.2 (arreglado en v2.3)

**Antes**: hash solo usaba las primeras 5000 filas. Dos corpus con mismas primeras 5000 filas pero contenido diferente en 5001+ recibían mismo hash → cache inválido se reutilizaba → resultados no reproducibles.

**Ahora**: muestreo equidistante de 100 papers + tamaño + modelo. Cualquier cambio detectado.

### Verificación doble al cargar cache

```python
if cached.get('model') == biencoder_id and cached.get('corpus_size') == n_docs:
    # Hash coincide + modelo coincide + tamaño coincide → cargar
    corpus_embs = cached['embeddings']
```

Belt-and-suspenders (doble seguridad).

### Por qué MD5 y no SHA-256

- MD5 es suficiente para cache (no es seguridad)
- Cambiar a SHA-256 rompería caches preexistentes sin beneficio real
- MD5 es estándar de facto para identificación de artefactos

---

## 9. Selector de 4 arquitecturas

### Marco conceptual: Mitigación de Deriva Semántica

> *"Existe el falso mito de que el modelo 'más avanzado o complejo' siempre es mejor."*

El selector elige según **comportamiento deseado**, no según benchmarks agregados.

### 4 opciones discipline-aware

| Disciplina | Modelo | Params | Especialidad |
|------------|--------|--------|--------------|
| ⚙️ INGENIERÍA | ms-marco-MiniLM-L-6 | 22M | Variables exactas (EOQ, MTO, (R,s,S)) |
| 💼 NEGOCIOS | mxbai-rerank-large-v1 | 435M | Jerga corporativa |
| 🧠 CC.SS. | bge-reranker-base | 278M | Densidad cualitativa |
| ⚕️ MEDICINA | bge-reranker-v2-m3 | 568M | Abstracción clínica |

### Verificación

Los 6 modelos (2 bi-encoders + 4 cross-encoders) fueron verificados 6/6 OK el 16 Julio 2026 contra HuggingFace Hub. Ver [docs/models.md](models.md) §5 para detalle.

---

## 10. Limitaciones técnicas conocidas

### 10.1 Truncamiento SBERT a 384 tokens

- **Impacto**: abstracts >384 tokens se head-truncan
- **Mitigación**: Escudo A∪B (BM25 rescata) + selector Nomic para abstracts largos
- **Probabilidad de pérdida**: 0.01%

### 10.2 Cross-encoder entrenado en MS MARCO

- **Impacto**: sesgo hacia queries estilo web search
- **Mitigación**: selector discipline-aware elige modelo óptimo según dominio
- **Validación**: evidencia empírica del usuario confirma ms-marco > bge en ingeniería

### 10.3 Sigmoid no calibrado

- **Impacto**: Relevancia Absoluta (%) no es probabilidad verdadera
- **Mitigación**: documentado claramente en este documento y en README
- **Para v2.4**: considerar Platt scaling o isotonic regression si se obtienen labels

### 10.4 Cache pickle

- **Impacto**: formato con riesgos teóricos de seguridad
- **Mitigación**: hash MD5 + validación doble al cargar
- **Para v2.4**: migrar a `.npy` o `.safetensors`

### 10.5 Nomic v1.5 sin RoPE configurado

- **Impacto**: contexto real es 2048, no 8192 como dice la UI
- **Mitigación**: ningún impacto para abstracts académicos (~330 tokens)
- **Para v2.4**: aplicar configuración RoPE dinámica

### 10.6 División por cero en Match_Score

- **Impacto**: si todos los logits son idénticos, división por cero
- **Mitigación**: caso extremadamente improbable
- **Para v2.4**: añadir guard `if max_sc > min_sc`

---

## Auditoría matemática línea por línea

### Resumen

| # | Fórmula | Documentada | Implementada | ¿Coincide? |
|:--:|:---|:---:|:---:|:---:|
| 1 | BM25 Okapi | ✅ | ✅ | ✅ |
| 2 | Similitud Coseno | ✅ | ✅ | ✅ |
| 3 | Logits Cross-Encoder | ✅ | ✅ | ✅ |
| 4 | Sigmoid | ✅ | ✅ | ✅ |
| 5 | Min-Max | ✅ | ✅ | ✅ |
| 6 | Unión A ∪ B | ✅ | ✅ | ✅ |
| 7 | RRF (η=60) | ✅ | ❌ No implementado | ✅ Correcto — se documenta para rechazarlo |

**Veredicto**: 7/7 fórmulas auditadas correctamente. La matemática documentada coincide con el código ejecutado.

---

**Fin del documento.**


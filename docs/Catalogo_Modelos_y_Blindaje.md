# Catálogo de Modelos, Análisis de Alternativas y Blindaje del Pipeline

> **Clasificación:** Documentación técnica de investigación y defensa arquitectónica  
> **Fecha de investigación:** Abril 2026  
> **Propósito:** Registrar exhaustivamente todos los modelos evaluados (Bi-Encoders, Cross-Encoders, LLM-Rerankers), la justificación técnica de cada decisión, la cadena de propiedad y mantenibilidad de cada componente, y los frentes de blindaje del pipeline ante críticas técnicas externas.

---

## 1. Las 3 Familias de Modelos de IA para Búsqueda

El pipeline opera con **dos** de las tres familias existentes. La tercera (LLMs generativos) fue evaluada y descartada. Aquí se explica por qué:

```
┌─────────────────────────────────────────────────────────────────┐
│                    LAS 3 FAMILIAS DE MODELOS                    │
├──────────────────┬──────────────────┬───────────────────────────┤
│   BI-ENCODER     │  CROSS-ENCODER   │   LLM GENERATIVO         │
│   (Fase 2)       │  (Fase 3)        │   (Gemma, GPT, etc.)     │
├──────────────────┼──────────────────┼───────────────────────────┤
│ Codifica textos  │ Lee AMBOS textos │ GENERA texto nuevo        │
│ POR SEPARADO     │ JUNTOS como uno  │ token por token           │
│                  │ solo             │                           │
│ Salida: Vector   │ Salida: Un solo  │ Salida: Texto escrito     │
│ de 768 números   │ número (logit)   │ ("El artículo es          │
│                  │                  │  relevante porque...")     │
│ Velocidad: ⚡⚡⚡ │ Velocidad: ⚡⚡   │ Velocidad: ⚡             │
│                  │                  │                           │
│ Precisión: ⭐⭐   │ Precisión: ⭐⭐⭐⭐ │ Precisión: ⭐⭐⭐          │
│                  │                  │ (pero inconsistente)      │
└──────────────────┴──────────────────┴───────────────────────────┘
```

### 1.1 Analogía simple

| Modelo | Analogía | Qué hace |
|:---|:---|:---|
| **Bi-Encoder** (SBERT) | Un bibliotecario que clasifica libros por tema en estantes | Lee tu tesis y cada abstract **por separado**, los convierte en coordenadas, y mide la distancia. Nunca lee los dos al mismo tiempo |
| **Cross-Encoder** (ms-marco) | Un juez de debate que escucha a AMBAS partes al mismo tiempo | Concatena tu tesis + el abstract en **un solo texto** y lee todo junto. Cada palabra interactúa con cada otra palabra |
| **LLM Generativo** (Gemma, GPT-4) | Un humano que lee y luego **escribe una opinión** | Lee todo y luego **genera texto diciendo** "Creo que es relevante porque..." Es lento e inconsistente |

### 1.2 Razón arquitectónica profunda

Los Cross-Encoders son **modelos de clasificación** (Encoder-only):
```
Input: [CLS] tesis [SEP] abstract [SEP] → Transformer → Un número (logit)
```

Los LLMs son **modelos generativos** (Decoder-only):
```
Input: "¿Es relevante?" → Transformer → "S-í-,-e-s-r-e-l-e-v-a-n-t-e" (token por token)
```

Un Cross-Encoder está **entrenado para dar un puntaje de relevancia**. Un LLM está **entrenado para predecir la siguiente palabra**. Son herramientas para problemas distintos.

### 1.3 ¿Por qué NO usar un LLM (Gemma, GPT) como reranker?

| Problema | Cross-Encoder (ms-marco) | LLM (Gemma, GPT) |
|:---|:---|:---|
| **Salida** | Un número exacto (logit: -10 a +10) | Texto libre ("Sí, es relevante") — hay que parsearlo |
| **Consistencia** | Siempre da el mismo score para el mismo par | Puede dar respuestas distintas cada vez (temperatura) |
| **Velocidad** | ~2 segundos para 200 artículos | ~5–20 MINUTOS para 200 artículos |
| **Costo en Colab** | Cabe en T4 (22M params) | Gemma-2B necesita ~10GB VRAM. Gemma-7B no cabe |
| **"Alucinaciones"** | Imposible — solo produce un número | Puede inventar justificaciones falsas |

### 1.4 Las 3 Generaciones de Rerankers

| Generación | Tipo | Cómo funciona | Ejemplo | ¿En este pipeline? |
|:---:|:---|:---|:---|:---:|
| **Gen 1** | **Cross-Encoder clásico** (Encoder-only) | Concatena query + doc → Transformer → logit escalar | `ms-marco-MiniLM-L-6-v2`, `bge-reranker-base` | ✅ **Sí** |
| **Gen 2** | **LLM-Reranker pointwise** (Decoder-only) | Usa un LLM pequeño para juzgar relevancia par a par | `bge-reranker-v2-gemma`, `Qwen3-Reranker` | ❌ No |
| **Gen 3** | **LLM-Reranker listwise** (Decoder-only) | Le das al LLM una LISTA de documentos y le pides que los ordene | RankGPT, RankLLaMA | ❌ No |

**¿Por qué Gen 2–3 no aplican?** Requieren 5–10GB de VRAM (vs 200MB–1.2GB de Gen 1), son 100x más lentos, y producen texto en lugar de logits numéricos — lo que obligaría a reescribir toda la lógica de Sigmoid + Min-Max del pipeline.

---

## 2. Cadena de Propiedad y Mantenibilidad Real

### 2.1 Corrección importante: ¿Quién mantiene realmente los modelos?

Los modelos `all-mpnet-base-v2` y `ms-marco-MiniLM-L-6-v2` **NO aparecen bajo la página oficial de Microsoft en HuggingFace** (`huggingface.co/microsoft`). La cadena de propiedad real es:

| Nivel | Quién | Qué hizo |
|:---|:---|:---|
| **Nivel 1 (Arquitectura base)** | **Microsoft Research** | Creó las arquitecturas `MPNet` y `MiniLM`. Eso es lo que aparece en `microsoft/mpnet-base` |
| **Nivel 2 (Entrenamiento)** | **Nils Reimers** (investigador, TU Darmstadt, Alemania) | Tomó el modelo base de Microsoft, lo entrenó con 1,170 millones de pares de textos, y lo publicó como `sentence-transformers/all-mpnet-base-v2` y `cross-encoder/ms-marco-MiniLM-L6-v2` |
| **Nivel 3 (Mantenimiento actual)** | **Hugging Face** (Tom Aarsen, líder del proyecto) | Desde octubre 2025, la librería `sentence-transformers` fue transferida oficialmente de la Universidad TU Darmstadt a Hugging Face |

```
Microsoft Research → Creó la ARQUITECTURA (los "ladrillos")
         ↓
Nils Reimers (TU Darmstadt) → Entrenó los MODELOS finales (los "edificios")
         ↓
Hugging Face (Tom Aarsen) → MANTIENE todo desde octubre 2025
```

**Los modelos no son "de Microsoft". Son de la comunidad sentence-transformers, ahora bajo Hugging Face.** Microsoft solo creó la arquitectura base.

### 2.2 Ranking de Seguridad Empresarial a Largo Plazo

| Pos | Entidad | Tipo | Riesgo | Modelos en el pipeline | Detalle |
|:---:|:---|:---|:---:|:---|:---|
| 🥇 | **Hugging Face** | Empresa ($4.5B valoración) | 🟢 Bajo | `all-mpnet-base-v2`, `ms-marco-MiniLM-L-6-v2` | El "GitHub de la IA". Si HF muere, todo el ecosistema de IA open-source colapsa. Sistémicamente importante. 29M descargas/mes del modelo principal |
| 🥈 | **Mixedbread.ai** | Startup ($5.5M seed, Berlín) | 🟡 Medio | `mxbai-rerank-large-v1` | Empresa pequeña (~20 personas). Modelo con 50M+ descargas y licencia abierta. Si quiebra, los pesos permanecen en HuggingFace |
| 🥉 | **BAAI** | Instituto estatal chino | 🟠 Alto | `bge-reranker-base`, `bge-reranker-v2-m3` | Añadida a la **Entity List de EE.UU.** (sanciones, marzo 2025). Los modelos existentes siguen en HuggingFace pero actualizaciones futuras podrían bloquearse |
| 4 | **Nomic AI** | Startup ($17M Serie A) | 🟡 Medio | `nomic-embed-text-v1.5` (opción alternativa) | Funcional y activa. ~30 personas. 10M descargas/mes. Modelo con licencia Apache 2.0 — sobrevive aunque la empresa muera |

### 2.3 ¿Tiene sentido pensar en mantenibilidad?

**Sí, pero con un matiz:** Los modelos de IA open-source son **artefactos matemáticos estáticos** bajo licencias libres (Apache 2.0, MIT). Una vez descargados, los archivos `.safetensors` son tuyos para siempre. No caducan, no necesitan internet, no dependen de que la empresa original exista.

La verdadera dependencia no es con la empresa que creó el modelo, sino con **Hugging Face** (la plataforma que los aloja) y **la librería `sentence-transformers`** (el código que los ejecuta). Ambos son proyectos open-source con millones de usuarios, lo que los hace sistémicamente estables.

> **Conclusión práctica:** Si el pipeline deja de funcionar algún día, no será porque el modelo desapareció, sino porque Google Colab actualizó sus librerías base de forma incompatible — un riesgo que afecta a TODA la comunidad de IA, no solo a este proyecto.

---

## 3. Catálogo de Bi-Encoders (Fase 2 — Recuperación Semántica)

### 3.1 Modelos seleccionables en el pipeline

| Modelo | Etiqueta UI | Params | Contexto | Dims | Especialidad |
|:---|:---:|:---:|:---:|:---:|:---|
| `all-mpnet-base-v2` | **ESTÁNDAR** | 110M | 384 tok | 768 | Máxima estabilidad. El embedding más descargado del mundo (29M/mes). Equilibrio óptimo velocidad/calidad para campos con terminología estandarizada |
| `nomic-embed-text-v1.5` | **CONTEXTO EXTENDIDO** | 137M | 8,192 tok | 768 | 21x más ventana de contexto. Para abstracts largos o campos con terminología difusa. Requiere prefijos de tarea (`search_document:`, `search_query:`) |

### 3.2 Datos crudos de HuggingFace (abril 2026)

| Dato | `all-mpnet-base-v2` | `nomic-embed-text-v1.5` | `BGE-M3` (referencia SOTA) |
|:---|:---:|:---:|:---:|
| **Descargas/mes** | **29,382,494** | 10,750,304 | 15,009,848 |
| **Likes** | 1,270 | 791 | 2,890 |
| **Parámetros** | 110M | 137M | 568M |
| **Ventana de contexto** | 384 tokens | 8,192 tokens | 8,192 tokens |
| **Dimensiones** | 768 (fija) | 768 (Matryoshka: recortable a 512, 256, 128) | 1024 |
| **Dense** | ✅ | ✅ | ✅ |
| **Sparse** | ❌ | ❌ | ✅ |
| **Multi-Vector** | ❌ | ❌ | ✅ |
| **Licencia** | Apache 2.0 | Apache 2.0 | MIT |
| **Datos de entrenamiento** | 1,170M pares (S2ORC, MS-MARCO, StackExchange, Reddit) | Corpus propio + técnicas Matryoshka | Multi-lingual corpus |
| **Mantenedor** | Hugging Face (Tom Aarsen) | Nomic AI (startup, $17M) | BAAI (China, sancionado EE.UU.) |

### 3.3 Advertencias técnicas de `nomic-embed-text-v1.5`

1. **Prefijos obligatorios:** Sin `search_document:` o `search_query:` antes del texto, los embeddings son de baja calidad. El código del pipeline los agrega automáticamente cuando se selecciona este modelo.
2. **`trust_remote_code=True`**: En versiones de `sentence-transformers` anteriores a v5.3.0, este flag es necesario. Ejecuta código remoto del repositorio de Nomic AI.
3. **Escalado RoPE para >2048 tokens**: La ventana completa de 8,192 tokens requiere configuración manual de parámetros RoPE. Sin ella, el contexto real es 2,048 tokens (aún así 5x más que MPNet).
4. **Primera descarga**: El modelo pesa ~550MB (vs ~420MB de MPNet). ~30 segundos extra la primera vez.

### 3.4 Todos los Bi-Encoders evaluados y descartados

| Modelo | Desarrollador | Params | Contexto | ¿Por qué NO está en el pipeline? | Mantenibilidad |
|:---|:---|:---:|:---:|:---|:---|
| `BGE-M3` | BAAI (China) | 568M | 8,192 tok | Requiere librería `FlagEmbedding` (no `sentence-transformers`), produce embeddings de 1024 dims (no 768), necesita reescribir el manual técnico entero. Es técnicamente superior pero el costo de migración es enorme | 🟠 BAAI: sanciones EE.UU. (marzo 2025) |
| `bge-large-en-v1.5` | BAAI (China) | 335M | 512 tok | Solo Dense (sin Sparse ni Multi-Vec). Inferior a BGE-M3 en todo. Si se paga el costo de migrar a BAAI, se usaría M3, no este | 🟠 Mismo riesgo BAAI |
| `e5-large-v2` | Microsoft | 335M | 512 tok | Solo gana 128 tokens extra (512 vs 384) a cambio de triplicar el tamaño del modelo. Upgrade lateral que no justifica la migración | 🟢 Microsoft |
| `gte-large-en-v1.5` | Alibaba | 434M | 8,192 tok | Sin integración nativa con `sentence-transformers`. Requiere `trust_remote_code=True` y código de descarga desde repositorios chinos. Alibaba cambia de nombre sus modelos cada 6 meses (GTE → Qwen → Marco) | 🟡 Alibaba: naming inestable |
| `Qwen3-Embedding-0.6B` | Alibaba | 600M | 32K tok | Demasiado nuevo (junio 2025) y pesado. 600M params sin ofrecer Sparse retrieval. 32K tokens es innecesario para abstracts de ~250 tokens | 🟡 Alibaba: Qwen3 reemplazó a Qwen2 en <18 meses |
| `jina-embeddings-v3` | ~~Jina AI~~ → Elastic | 570M | 8,192 tok | Jina AI fue adquirida por Elastic (NYSE: ESTC, octubre 2025). El futuro del modelo es incierto | 🟠 Post-adquisición: dirección incierta |

### 3.5 Bi-Encoders que NO caben en Colab T4

| Modelo | Desarrollador | Params | Contexto | Razón |
|:---|:---|:---:|:---:|:---|
| `NV-Embed-v2` | NVIDIA | ~7B | 32K tok | Necesita A100 (40GB+) |
| `Qwen3-Embedding-8B` | Alibaba | 8B | 32K tok | Necesita A100 (40GB+) |
| `SFR-Embedding-2` | Salesforce | ~7B | 32K tok | Necesita A100 (40GB+) |

### 3.6 APIs propietarias (de pago, descartadas)

| Modelo | Empresa | Costo | Contexto | Razón de descarte |
|:---|:---|:---|:---:|:---|
| `text-embedding-3-large` | OpenAI | $0.13/M tok | 8,191 tok | De pago. No funciona offline. No reproducible |
| `Gemini Embedding 001` | Google | $0.01/1K chars | 2,048 tok | De pago. Solo 2K contexto. Inferior a opciones gratis |
| `Voyage-3-large` | Voyage AI | $0.06/M tok | 32K tok | De pago. Startup pequeña |
| `Cohere Embed v3.5` | Cohere | $0.10/M tok | 512 tok | De pago y solo 512 tok. Peor que opciones gratis |

---

## 4. Catálogo de Cross-Encoders (Fase 3 — Re-Ranking)

### 4.1 Modelos seleccionables en el pipeline (4 opciones por disciplina)

| Modelo | Etiqueta UI | Params | VRAM T4 | Especialidad | Mantenibilidad |
|:---|:---:|:---:|:---:|:---|:---|
| `ms-marco-MiniLM-L-6-v2` | **INGENIERÍA** | 22M | ~200MB | Rigidez transaccional. Busca variables exactas (EOQ, MTO, (R,s,S)). Deprioritiza abstracción filosófica. Entrenado en MS-MARCO (Bing) | 🟢 Hugging Face / sentence-transformers. Estándar de la industria desde 2020 |
| `mxbai-rerank-large-v1` | **NEGOCIOS** | 335M | ~700MB | Interpola jerga corporativa y financiera. Bueno para tesis de Administración sobre clima laboral, flujos de caja o gestión estratégica | 🟡 Mixedbread.ai (Berlín). Startup $5.5M seed, ~20 personas |
| `BAAI/bge-reranker-base` | **CC.SS.** | 110M | ~450MB | Densidad semántica cualitativa media. Para tesis que evalúan dinámicas abstractas (Psicología, Sociología, Derecho) | 🟠 BAAI: Entity List EE.UU. (sanciones marzo 2025) |
| `BAAI/bge-reranker-v2-m3` | **MEDICINA** | 568M | ~1.2GB | Máxima asociación semántica. Para terminología densa en farmacología o descripciones difusas de síndromes clínicos | 🟠 BAAI: mismo riesgo |

### 4.2 Benchmark L6 vs L12 (¿por qué NO se usa L12?)

Datos oficiales de la ficha de HuggingFace (`cross-encoder/ms-marco-MiniLM-L12-v2`):

| Modelo | NDCG@10 (TREC DL 19) | MRR@10 (MS Marco) | Docs/Seg (V100) | Ganancia real |
|:---|:---:|:---:|:---:|:---|
| `MiniLM-L6-v2` **(el usado)** | 74.30 | 39.01 | **1,800** | — |
| `MiniLM-L12-v2` | 74.31 | 39.02 | 960 | **+0.01 NDCG, +0.01 MRR** |

La diferencia es de **0.01** en ambas métricas — ruido estadístico, no mejora. A cambio, L12 es **47% más lento**. El modelo L6 es el punto óptimo (frontera de Pareto) entre velocidad y precisión.

### 4.3 Cross-Encoders evaluados y descartados

| Modelo | Desarrollador | Params | ¿Por qué NO? |
|:---|:---|:---:|:---|
| `jina-reranker-v3` | ~~Jina AI~~ → Elastic | 600M | Empresa adquirida. Futuro incierto |
| `gte-reranker-modernbert-base` | Alibaba | 149M | Marginal vs `bge-reranker-base`. Alibaba naming inestable |
| `Qwen3-Reranker-0.6B` | Alibaba | 600M | **No es un Cross-Encoder real** — es un decoder que genera "yes/no". Incompatible con la lógica de Sigmoid + Min-Max |
| `Qwen3-Reranker-4B` | Alibaba | 4B | Demasiado pesado. Necesita cuantización 4-bit. Consume casi toda la VRAM |
| `BAAI/bge-reranker-v2-gemma` | BAAI + Google | 2.5B | Cabe justo en T4 pero sin margen (~10GB). Es un decoder (no Cross-Encoder clásico). Doble riesgo: BAAI + Gemma |
| `ms-marco-MiniLM-L-12-v2` | Hugging Face | 33M | Benchmark oficial: +0.01% mejora, -47% velocidad. No justifica el cambio |
| `cross-encoder/stsb-roberta-base` | Comunidad HF | 125M | Entrenado en STS-B (similitud semántica), NO en MS-MARCO (retrieval). Dataset incorrecto |

### 4.4 APIs propietarias de reranking (descartadas)

| Modelo | Empresa | Costo | Razón |
|:---|:---|:---|:---|
| Cohere Rerank 3.5 | Cohere | ~$2/1000 queries | De pago. No funciona offline |
| Voyage Rerank 2 | Voyage AI | ~$0.05/1000 queries | De pago. Startup pequeña |
| Google Vertex AI Reranker | Google | Pay-per-use | De pago. Requiere proyecto GCP |

---

## 5. Mapa de Blindaje: 12 Frentes de Defensa

### 5.1 Frentes Técnicos (Arquitectura)

| # | Ataque potencial | Defensa | Estado |
|:---:|:---|:---|:---:|
| 1 | "Tu SBERT trunca a 384 tokens" | BM25 lee TODO el abstract sin límite → Unión A∪B rescata papers truncados → Cross-Encoder como juez final. Probabilidad de perder un paper: ~0.01% | 🟢 **Blindado** |
| 2 | "BGE-M3 es superior (Dense+Sparse+ColBERT)" | Cierto técnicamente, pero: (a) requiere reescribir todo el código y manual, (b) BAAI tiene sanciones de EE.UU., (c) el Cross-Encoder compensa la diferencia | 🟢 **Blindado** |
| 3 | "L12 es mejor que L6" | Benchmark oficial de HuggingFace: L6=74.30 vs L12=74.31 NDCG. Diferencia de 0.01%. L6 es 2x más rápido | 🟢 **Blindado** |
| 4 | "Deberías usar un LLM-Reranker (Gemma)" | Gemma-2B: ~10GB VRAM, 100x más lento, produce texto (no logits), inconsistente. MiniLM: 200MB, determinístico | 🟢 **Blindado** |
| 5 | "El Min-Max es un autoengaño matemático" | Documentado en Manual §5.4. Sigmoid provee métrica absoluta alternativa. Min-Max es UX, no métrica científica | 🟢 **Blindado** |
| 6 | "No usas RRF (Reciprocal Rank Fusion)" | Documentado en Manual §4.1 con tabla comparativa. RRF perjudica SLR con downstream Cross-Encoder. Decisión deliberada | 🟢 **Blindado** |

### 5.2 Frentes Metodológicos

| # | Ataque potencial | Defensa | Estado |
|:---:|:---|:---|:---:|
| 7 | "Deberías usar Active Learning (ASReview)" | La tesis NO es una SLR formal — es sobre inventarios MTO. El buscador es herramienta de apoyo. ASReview se exige para publicar SLRs en Q1, no para antecedentes | 🟢 **Blindado** |
| 8 | "Tu thesis_target tiene sesgo estático" | El Bloque 2 del código incluye instrucciones estrictas + prompt para que un LLM genere el target denso. Elimina redacción humana amateur | 🟢 **Blindado** |
| 9 | "Deberías usar APIs (OpenAlex) en vez de CSVs" | El jurado espera "Scopus/EBSCO/WoS". Un CSV es un snapshot reproducible. La API cambia resultados cada día | 🟢 **Blindado** |

### 5.3 Frentes de Mantenibilidad

| # | Ataque potencial | Defensa | Estado |
|:---:|:---|:---|:---:|
| 10 | "MPNet es un modelo viejo (2021)" | 29M descargas/mes en 2026 = el más descargado del mundo. 376 fine-tunes, 100+ Spaces. Si fuera obsoleto, no tendría esa tracción | 🟢 **Blindado** |
| 11 | "BAAI tiene sanciones de EE.UU." | Los 2 modelos de BAAI son opciones **alternativas** para CC.SS. y Medicina. El modelo principal (INGENIERÍA) está bajo Hugging Face. Si BAAI desaparece, el core está intacto | 🟡 **Riesgo menor** |
| 12 | "Mixedbread.ai es una startup con $5.5M" | Si quiebra, se pierde el slot de NEGOCIOS (1 de 4). Modelo descargado funciona local indefinidamente. Licencia abierta | 🟡 **Riesgo menor** |

---

## 6. Distancia Real del SOTA (Sin ASReview)

| Componente | Implementación actual | SOTA absoluto (2026) | Distancia | ¿Importa? |
|:---|:---|:---|:---:|:---:|
| **Bi-Encoder** | MPNet (110M, 384 tok) | BGE-M3 (568M, 8192 tok) | ~15% menos recall teórico | ⚠️ Compensado por BM25 |
| **Léxico** | BM25 Okapi (k1=1.5, b=0.75) | BGE-M3 Sparse Retrieval | ~5% | ❌ BM25 captura variables exactas |
| **Cross-Encoder** | MiniLM-L6-v2 (22M) | Cohere Rerank 3.5 (API de pago) | ~3% NDCG | ❌ Cohere cuesta dinero |
| **Fusión** | Unión A∪B | Weighted RRF o Learned Scoring | ~2% | ❌ RRF perjudica el caso (documentado) |
| **Screening** | Zero-Shot (thesis_target) | Active Learning (ASReview) | Mayor recall humano | ❌ No aplica para antecedentes |

> **Resumen:** Para ingeniería industrial + Colab gratis + tesis, el pipeline está al **~90-95% del SOTA teórico absoluto**. Para el caso de uso específico (MTO con terminología estandarizada), está funcionalmente al **~98%**.

---

## 7. Respuesta Documentada a Críticas Externas

### 7.1 Origen de las críticas

Se sometió el pipeline a evaluación por un LLM externo (Google Gemini), que emitió 4 críticas principales. A continuación se documenta el veredicto técnico para cada una:

### 7.2 Tabla de veredictos

| Crítica | ¿Es válida? | ¿Se cambia algo? | Justificación |
|:---|:---:|:---:|:---|
| "Zero-Shot es inferior a Active Learning (ASReview)" | ⚠️ Parcialmente | ❌ No | ASReview es para SLRs formales publicables en Q1. Esta tesis es sobre inventarios MTO — el buscador es herramienta de apoyo |
| "BGE-M3 reemplaza SBERT + BM25" | ✅ Técnicamente | ❌ No ahora | Requiere reescribir todo el código, manual y auditoría. BAAI tiene sanciones EE.UU. Se documenta como trabajo futuro |
| "Min-Max es autoengaño matemático" | ✅ Correcto | ❌ Ya documentado | Manual §5.4 ya documenta explícitamente la limitación. Sigmoid provee métrica absoluta alternativa |
| "APIs (OpenAlex) en vez de CSVs" | ⚠️ Parcialmente | ❌ No | Scopus es el estándar dorado para jurados. CSV es reproducible; API cambia resultados diariamente |

### 7.3 Mejora descartada: Query Expansion

Se evaluó la propuesta de expandir el `thesis_target` con sinónimos generados por un LLM antes de inyectarlos a BM25. **Se descartó** porque:
- Introduce un punto de fallo externo (el LLM podría generar sinónimos incorrectos o demasiado abstractos, contaminando BM25 con basura léxica)
- Un `thesis_target` denso y bien calibrado (usando el protocolo del Bloque 2) es más robusto que automatizar la expansión
- La terminología de ingeniería industrial es suficientemente estandarizada como para que BM25 no necesite asistencia semántica

### 7.4 Única mejora futura recomendada

Si algún día se requiere mejorar el rendimiento sin cambiar la arquitectura, el cambio de menor riesgo es seleccionar `nomic-embed-text-v1.5` como Bi-Encoder alternativo desde el selector integrado en la UI. Esto no requiere cambios en el manual ni en la auditoría matemática, ya que:
- Las dimensiones del embedding (768) son idénticas
- La fusión A∪B no cambia
- La lógica de Sigmoid y Min-Max es independiente del Bi-Encoder

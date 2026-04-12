# Auditoría Exhaustiva: Matemática del Manual vs Código Real

## Alcance

Se cruza **cada fórmula** del Manual Técnico v2 contra su implementación en `src/hybrid_search_colab.py` para verificar:
1. ¿Las constantes existen en el código?
2. ¿Las fórmulas documentadas coinciden con lo ejecutado?
3. ¿Cómo se valida que funciona?

---

## 1. BM25 Okapi (Fase 1)

### Fórmula documentada (Manual §2.2, línea 172)

$$Score_{BM25}(D, Q) = \sum_{i=1}^{n} IDF(q_i) \cdot \frac{f(q_i, D) \cdot (k_1 + 1)}{f(q_i, D) + k_1 \cdot (1 - b + b \cdot \frac{|D|}{avgdl})}$$

### Constantes documentadas (Manual §2.3, líneas 176–181)

| Constante | Valor Estándar | Documentado en Manual | ¿Está en el código? |
|:---|:---:|:---:|:---:|
| $k_1$ (Saturación) | `1.5` | ✅ Sí (línea 180) | ⚠️ **Implícita** — la usa la librería `rank_bm25` internamente con valores por defecto `k1=1.5` |
| $b$ (Normalización) | `0.75` | ✅ Sí (línea 181) | ⚠️ **Implícita** — `BM25Okapi()` usa `b=0.75` por defecto |
| $avgdl$ (Longitud promedio) | Calculada dinámicamente | ✅ Sí (línea 181) | ✅ Calculada automáticamente por `BM25Okapi(tokenized_corpus)` |
| $IDF(q_i)$ | Calculada dinámicamente | ✅ Sí (línea 178) | ✅ Calculada automáticamente por la librería |

### ¿Dónde está en el código? (Líneas 197–203)

```python
# Línea 199: Tokenización
tokenized_corpus = [re.findall(r'\w+', doc.lower()) for doc in df_master['corpus_text'].tolist()]
tokenized_query = re.findall(r'\w+', thesis_target.lower())

# Línea 202: Instanciación — las constantes k1=1.5 y b=0.75 son INTERNAS de la clase
bm25 = BM25Okapi(tokenized_corpus)

# Línea 203: Cálculo del score completo
df_master['Score_BM25'] = bm25.get_scores(tokenized_query)
```

### Veredicto BM25

| Aspecto | Estado | Detalle |
|:---|:---:|:---|
| **Fórmula correcta** | ✅ | La fórmula documentada coincide exactamente con la implementación canónica de `rank_bm25.BM25Okapi` |
| **Constantes correctas** | ✅ | `k1=1.5` y `b=0.75` son los valores por defecto de la librería, coinciden con el manual |
| **Constantes visibles en código** | ⚠️ | No se pasan explícitamente: `BM25Okapi(tokenized_corpus)` usa defaults. No hay `BM25Okapi(tokenized_corpus, k1=1.5, b=0.75)` escrito en tu `.py` |
| **Resultado funcional** | ✅ | La librería ejecuta la fórmula completa internamente. El output es correcto |

> **Para validar:** Podrías agregar `BM25Okapi(tokenized_corpus, k1=1.5, b=0.75)` explícitamente en el código para que coincida al pie de la letra con la documentación. Actualmente funciona idénticamente, pero hacerlo explícito es más auditable.

---

## 2. Similitud Coseno — SBERT (Fase 2)

### Fórmula documentada (Manual §3.3, línea 248)

$$\cos(\theta) = \frac{\sum_{i=1}^{768} A_i B_i}{\sqrt{\sum_{i=1}^{768} A_i^2} \sqrt{\sum_{i=1}^{768} B_i^2}}$$

### ¿Dónde está en el código? (Líneas 207–210)

```python
# Línea 207: Carga del modelo de 768 dimensiones
sbert_model = SentenceTransformer('all-mpnet-base-v2')

# Línea 208: Codifica la tesis a un vector de 768 dimensiones
target_emb = sbert_model.encode(thesis_target, convert_to_tensor=True)

# Línea 209: Codifica TODOS los abstracts a vectores de 768 dims
corpus_embs = sbert_model.encode(df_master['corpus_text'].tolist(), convert_to_tensor=True, batch_size=64)

# Línea 210: Calcula similitud coseno (fórmula del manual)
df_master['Score_SBERT'] = util.cos_sim(target_emb, corpus_embs)[0].cpu().numpy()
```

### Constantes

| Constante | Valor | Documentado | En código |
|:---|:---:|:---:|:---:|
| Dimensiones del vector | 768 | ✅ Sí (línea 206) | ✅ Inherente al modelo `all-mpnet-base-v2` |
| Parámetros del modelo | 110M | ✅ Sí (línea 206) | ✅ Inherente al modelo |
| `max_seq_length` | 384 tokens | ✅ Sí (línea 543) | ✅ Inherente al modelo (no configurable en el código) |
| `batch_size` | 64 | ❌ No documentado en manual | ✅ Está en el código (línea 209) — solo afecta velocidad, no resultados |

### Veredicto Similitud Coseno

| Aspecto | Estado | Detalle |
|:---|:---:|:---|
| **Fórmula correcta** | ✅ | `util.cos_sim()` de `sentence-transformers` implementa exactamente la fórmula del manual |
| **768 dimensiones** | ✅ | Correcto. El modelo `all-mpnet-base-v2` produce vectores de exactamente 768 floats |
| **Resultado funcional** | ✅ | El score de SBERT que genera es el coseno entre el vector de la tesis y cada abstract |

---

## 3. Cross-Encoder — Logits (Fase 3)

### ¿Dónde está en el código? (Líneas 242–253)

```python
# Línea 242: Extrae el ID del modelo
modelo_elegido_id = modelo_ranking.split(" ")[0]

# Línea 246: Carga el Cross-Encoder
cross_encoder = CrossEncoder(modelo_elegido_id, trust_remote_code=True)

# Línea 249: Crea pares [tesis, abstract]
pares_evaluacion = [[thesis_target, doc] for doc in df_pool['corpus_text'].tolist()]

# Línea 253: CALCULA LOS LOGITS CRUDOS
df_pool['Score_Definitivo_CE'] = cross_encoder.predict(pares_evaluacion, show_progress_bar=True)
```

### Constantes del Cross-Encoder

El Cross-Encoder **NO tiene constantes configurables por el usuario**. Los logits son valores crudos (típicamente entre -10 y +10) que salen directamente de la última capa neuronal. No hay hiperparámetros ajustables.

| Elemento | Documentado | En código | Correcto |
|:---|:---:|:---:|:---:|
| Logits crudos ($z$) | ✅ (línea 379) | ✅ (línea 253) | ✅ |
| Rango típico: -10 a +10 | ✅ (línea 252 del manual) | ✅ (línea 252 del código, comentario) | ✅ |

---

## 4. Transformación Sigmoid — Relevancia Absoluta (%)

### Fórmula documentada (Manual §5.4, línea 385)

$$\sigma(z) = \frac{1}{1 + e^{-z}} \times 100$$

### ¿Dónde está en el código? (Línea 273)

```python
df_final['Relevancia_Absoluta (%)'] = (torch.sigmoid(torch.tensor(df_final['Score_Definitivo_CE'].values)).numpy() * 100).round(1)
```

### Desglose de la validación

| Paso | Manual dice | Código hace | ¿Coincide? |
|:---|:---|:---|:---:|
| 1. Tomar logit crudo $z$ | $z$ = Score del CE | `df_final['Score_Definitivo_CE'].values` | ✅ |
| 2. Aplicar sigmoid | $\frac{1}{1+e^{-z}}$ | `torch.sigmoid(torch.tensor(...))` | ✅ |
| 3. Multiplicar por 100 | $\times 100$ | `.numpy() * 100` | ✅ |
| 4. Redondear | No especificado | `.round(1)` | ✅ (mejora de UX, no altera la matemática) |

### Veredicto Sigmoid

| Aspecto | Estado | Detalle |
|:---|:---:|:---|
| **Fórmula correcta** | ✅ | `torch.sigmoid` implementa exactamente $\frac{1}{1+e^{-z}}$ |
| **×100** | ✅ | Coincide con el manual |
| **Resultado funcional** | ✅ | Produce valores entre 0% y 100% — probabilidad absoluta |

---

## 5. Normalización Min-Max — Match Score Relativo (%)

### Fórmula documentada (Manual §5.4, línea 397)

$$X_{relativo} = \frac{x_{logit} - Min_{logit}}{Max_{logit} - Min_{logit}} \times 100$$

### ¿Dónde está en el código? (Líneas 268–270)

```python
min_sc = df_final['Score_Definitivo_CE'].min()
max_sc = df_final['Score_Definitivo_CE'].max()
df_final['Match_Score (%)'] = ((df_final['Score_Definitivo_CE'] - min_sc) / (max_sc - min_sc) * 100).round(1)
```

### Desglose

| Paso | Manual dice | Código hace | ¿Coincide? |
|:---|:---|:---|:---:|
| 1. Obtener $Min_{logit}$ | Mínimo de los logits | `df_final['Score_Definitivo_CE'].min()` | ✅ |
| 2. Obtener $Max_{logit}$ | Máximo de los logits | `df_final['Score_Definitivo_CE'].max()` | ✅ |
| 3. Aplicar fórmula | $\frac{x - min}{max - min}$ | `(x - min_sc) / (max_sc - min_sc)` | ✅ |
| 4. ×100 | $\times 100$ | `* 100` | ✅ |

### Veredicto Min-Max

| Aspecto | Estado | Detalle |
|:---|:---:|:---|
| **Fórmula correcta** | ✅ | Implementación textbook de escalado Min-Max |
| **Edge case** | ⚠️ | Si `max_sc == min_sc` (todos los logits idénticos), habría **división por cero**. Esto es extremadamente improbable en la práctica (cientos de logits distintos), pero teóricamente posible |

---

## 6. Fusión de Conjuntos: Unión Simple (A ∪ B)

### Documentado (Manual §4, línea 276)

> "Unión Simple (`A ∪ B`) sin penalización"

### ¿Dónde está en el código? (Líneas 217–228)

```python
# Top 100 BM25
top_bm25 = df_master.nlargest(100, 'Score_BM25').copy()

# Top 100 SBERT
top_sbert = df_master.nlargest(100, 'Score_SBERT').copy()

# UNIÓN SIMPLE — concat + drop_duplicates = A ∪ B
df_pool = pd.concat([top_bm25, top_sbert]).drop_duplicates(subset=['title']).reset_index(drop=True)
```

### Veredicto Fusión

| Aspecto | Estado | Detalle |
|:---|:---:|:---|
| **Método correcto** | ✅ | `pd.concat().drop_duplicates()` es literalmente la unión de conjuntos `A ∪ B` |
| **K = 100** | ✅ | Documentado implícitamente en Manual (100–200 candidatos) y explícito en código |
| **Resultado: 100–200 arts** | ✅ | Si hay 0 overlap → 200, si hay 100 overlap → 100. Coincide con el manual |

---

## 7. Constantes del RRF — Solo documentadas, NO implementadas

### Fórmula documentada (Manual §4.1, línea 282)

$$Score_{RRF} = \frac{1}{\eta + Rank_{Léxico}} + \frac{1}{\eta + Rank_{Semántico}}$$

### Constante η = 60

| Aspecto | Estado | Detalle |
|:---|:---:|:---|
| **¿Está en el código?** | ❌ No | Correcto — RRF **no se usa**. Solo se documenta para explicar por qué se rechaza |
| **¿Debería estar?** | ❌ No | El manual explica con tablas por qué RRF perjudica la SLR. Es correcto no implementarlo |

---

## Resumen Global de la Auditoría

| # | Fórmula | Manual | Código | ¿Coinciden? | Constantes |
|:---:|:---|:---:|:---:|:---:|:---|
| 1 | **BM25 Okapi** | ✅ §2.2 | ✅ L202–203 | ✅ | `k1=1.5`, `b=0.75` (implícitas en `rank_bm25`) |
| 2 | **Similitud Coseno** | ✅ §3.3 | ✅ L210 | ✅ | 768 dims (inherente al modelo) |
| 3 | **Logits Cross-Encoder** | ✅ §5.4 | ✅ L253 | ✅ | Sin constantes configurables |
| 4 | **Sigmoid** | ✅ §5.4 | ✅ L273 | ✅ | $e$ = constante de Euler (inherente a `torch.sigmoid`) |
| 5 | **Min-Max** | ✅ §5.4 | ✅ L268–270 | ✅ | Ninguna — operación sobre datos vivos |
| 6 | **Unión A ∪ B** | ✅ §4.3 | ✅ L224 | ✅ | K = 100 (top de cada fase) |
| 7 | **RRF (η=60)** | ✅ §4.1 | ❌ No implementado | ✅ | Correcto — se documenta para rechazarlo |

---

## ¿Cómo validar que la matemática funciona? (Para un paper/artículo)

### Método 1: Validación por Caso Controlado (Gold Standard)

La técnica más directa y más rigurosa para un artículo académico:

1. **Construir un corpus de 50 papers controlados** donde el investigador ya sabe cuáles son los 10 más relevantes (porque los leyó manualmente).
2. **Ejecutar el pipeline** con esos 50 papers.
3. **Medir la coincidencia** entre el Top 10 del pipeline y los 10 que el investigador seleccionó humanamente.
4. **Reportar métricas estándar de IR:**

| Métrica | Fórmula | Qué mide |
|:---|:---|:---|
| **Precision@K** | $\frac{\text{Relevantes encontrados en Top K}}{\text{K}}$ | ¿Cuántos de los K papers mostrados son realmente buenos? |
| **Recall@K** | $\frac{\text{Relevantes encontrados en Top K}}{\text{Total de relevantes}}$ | ¿Cuántos de los papers buenos logré capturar? |
| **NDCG@K** | Normalizada descuento por posición | ¿Los papers buenos están en los primeros puestos o enterrados al final? |
| **MRR** | $\frac{1}{\text{Posición del primer resultado correcto}}$ | ¿Qué tan rápido encuentro algo bueno? |

### Método 2: Validación por Ablación (Probar qué pasa si quitas una fase)

Te sirve para un artículo: corres el pipeline 3 veces:

| Experimento | Configuración | ¿Qué demuestra? |
|:---|:---|:---|
| **Control** | BM25 + SBERT + Cross-Encoder (pipeline completo) | El baseline |
| **Sin BM25** | Solo SBERT + Cross-Encoder | Que sin exactitud léxica pierdes siglas/variables clave |
| **Sin SBERT** | Solo BM25 + Cross-Encoder | Que sin semántica pierdes sinónimos importantes |
| **Sin Cross-Encoder** | Solo BM25 + SBERT | Que sin el juez, el ranking pierde discriminación subtemática |

Si los resultados empeoran cuando quitas cualquier fase, demuestras que **cada fase es necesaria e irreductible** — argumento fuertísimo para un paper.

### Método 3: Inspección Manual Rápida (Mínimo viable para tesis)

Si no tienes tiempo o presupuesto para un experimento formal:

	1.	Ejecuta el pipeline con tus CSVs reales.
	2.	Toma los **Top 5 artículos** del ranking.
	3.	Lee manualmente sus abstracts y confirma que son relevantes.
	4.	Toma los **5 artículos de peor ranking**.
	5.	Lee manualmente y confirma que son irrelevantes.
	6.	Si los Top 5 son buenos y los Bottom 5 son basura: el sistema funciona. Documéntalo como "validación por inspección experta".

---

## 8. Auditoría Matemática de Límites de Hardware (VRAM)

El Catálogo de Blindaje (sección 8.5) cita capacidades máximas del pipeline en una GPU T4 (15 GB VRAM). Estos límites teóricos se derivan de las siguientes ecuaciones matemáticas estructurales del procesamiento de tensores:

### 8.1 Cálculo del tamaño en memoria de los Embeddings ($E_{mem}$)

Cada embedding de salida es un vector de $d$ dimensiones, donde cada dimensión es un número de coma flotante de precisión simple (`float32` = 4 bytes).

**Fórmula de huella de memoria:**
$$E_{mem} = N \times d \times 4 \text{ bytes}$$

**Para MPNet/Nomic ($d = 768$):**
- **Para 50,000 artículos:** 
  $$E_{mem} = 50,000 \times 768 \times 4 = 153,600,000 \text{ bytes} \approx 146.5 \text{ MB}$$
- **Para 30,000 artículos:**
  $$E_{mem} = 30,000 \times 768 \times 4 = 92,160,000 \text{ bytes} \approx 87.9 \text{ MB}$$

### 8.2 Modelos base estacionarios ($M_{mem}$)

El tamaño de base de un modelo neuronal en VRAM se calcula típicamente multiplicando su número de parámetros ($P$) por el tamaño del tipo de dato numérico (`float32`):

**Fórmula base:**
$$M_{mem} = P \times 4 \text{ bytes}$$

- **MPNet (110M parámetros):**
  $$110,000,000 \times 4 = 440,000,000 \text{ bytes} \approx 419.6 \text{ MB}$$ (Corroborado por los ~438 MB que Colab descarga y guarda en la tarjeta)
- **Nomic (137M parámetros):**
  $$137,000,000 \times 4 = 548,000,000 \text{ bytes} \approx 522.6 \text{ MB}$$ (Corroborado por los ~547 MB del binario oficial)

### 8.3 Complejidad Cuadrática de los Batches de Atención ($B_{mem}$)

El verdadero cuello de botella de la memoria RAM de GPU es la matriz de inferencia en tiempo real (Self-Attention Matrix de Transformers), la cual dictamina que la memoria escala cuadráticamente junto a la longitud máxima de token procesable ($L$).

**Crecimiento asintótico de VRAM:**
$$B_{mem} \propto b \times L^2 \times d$$
*(donde $b$ = batch_size)*

**El origen matemático del OOM (Out Of Memory):**
* MPNet maneja topes de $L_{max} = 384$. 
  $\rightarrow 384^2 = 147,456$ operaciones por cabeza.
* Nomic v1.5 maneja márgenes masivos de $L_{max} = 8,192$.
  $\rightarrow 8,192^2 = 67,108,864$ operaciones por cabeza.

Por diseño trigonométrico, el cálculo de atención interna en Nomic consume exponencialmente más memoria (hasta 455 veces más por documento). De ahí se deriva que por fórmula matemática comprobable, `batch_size` tiene que desplomarse a `8` (comparado con el `64` de MPNet) y por qué el pipeline activa dinámicamente un OOM Recovery y estipula la meseta prudente de ~30,000 artículos en la Tesla T4 antes requerir partición paginada en VRAM.

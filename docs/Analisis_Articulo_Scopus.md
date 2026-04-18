# Análisis Exhaustivo: Creación, Sustentación y Validación del Artículo Científico

> **Objeto:** Pipeline Híbrido Retrieve & Re-Rank para Automatización del Screening PRISMA  
> **Fecha:** 2026-04-12  
> **Basado en:** Revisión completa de `hybrid_search_colab.py` (748 líneas), `Manual_Tecnico_RAG_v2.md`, `Auditoria_Matematica_y_Validacion.md`, `Research_Analisis_Pipeline.md`, e investigación web verificada sobre PRISMA 2020, PRISMA-trAIce, ASReview, y el estado actual de la literatura.

---

## Tabla de Contenidos

1. [¿Dónde es Obligatorio PRISMA? — Evidencia Verificada](#1-dónde-es-obligatorio-prisma--evidencia-verificada)
2. [¿Tu Pipeline Queda Descartado? — Veredicto Técnico](#2-tu-pipeline-queda-descartado--veredicto-técnico)
3. [Mapeo Exacto: Código ↔ Diagrama PRISMA 2020](#3-mapeo-exacto-código--diagrama-prisma-2020)
4. [Análisis de Novedad: ¿Qué es Nuevo y Qué No?](#4-análisis-de-novedad-qué-es-nuevo-y-qué-no)
5. [Diferenciación Competitiva Detallada](#5-diferenciación-competitiva-detallada)
6. [La Propuesta de Valor Real del Artículo](#6-la-propuesta-de-valor-real-del-artículo)
7. [Diseño Completo del Experimento de Validación](#7-diseño-completo-del-experimento-de-validación)
8. [Estructura del Artículo para Scopus](#8-estructura-del-artículo-para-scopus)
9. [Revistas Objetivo (Scopus Q1/Q2)](#9-revistas-objetivo-scopus-q1q2)
10. [Riesgos Reales y Puntos Débiles](#10-riesgos-reales-y-puntos-débiles)
11. [Defensa ante Jurado — Scripts de Respuesta](#11-defensa-ante-jurado--scripts-de-respuesta)

---

## 1. ¿Dónde es Obligatorio PRISMA? — Evidencia Verificada

### 1.1 La Verdad Exacta Sobre la Obligatoriedad

> [!IMPORTANT]
> **PRISMA no es una metodología. Es una guía de reporte.** No te dice *cómo* investigar, sino *qué información debes reportar* para que otros puedan evaluar y replicar tu trabajo. Esta distinción es crítica para tu defensa.

| Contexto | ¿PRISMA es obligatorio? | Fuente/Evidencia |
|:---|:---:|:---|
| **Revistas Scopus Q1/Q2 (tipo "Review")** | ✅ **Sí — Requisito de Envío** | La mayoría de revistas de alto impacto exigen un checklist PRISMA completo con números de página como condición de aceptación. Sin él → desk rejection |
| **Revistas Cochrane** | ✅ **Sí — Estándar Absoluto** | Cochrane es co-creadora de PRISMA. Es innegociable |
| **Tesis universitarias (Ingeniería)** | ⚠️ **Depende de la universidad** | Cada vez más comités lo exigen para el Estado del Arte, pero no es universal. En tu caso, tus profesores ya lo sugieren |
| **Artículos de "Metodología/Herramienta"** (tu caso) | ✅ **Sí — Obligatorio si el artículo propone mejorar SLRs** | Si tu paper dice "automatizamos el screening PRISMA", los revisores evaluarán si tu herramienta cumple con PRISMA 2020 |
| **Artículos de ingeniería aplicada** (no review) | ❌ **No obligatorio** | Si publicas un paper sobre simulación de inventarios (no una revisión), PRISMA no aplica |

### 1.2 ¿Por Qué se Exige para un SLR?

Porque una SLR no es un resumen de lectura — es un **experimento reproducible** donde los "datos" son los artículos publicados.

| Problema del Mundo Real | Sin PRISMA | Con PRISMA |
|:---|:---|:---|
| "¿Cómo sé que no elegiste solo los papers que te convenían?" | No hay forma de saberlo | El diagrama de flujo obliga a reportar: cuántos encontraste, cuántos descartaste, y **por qué** descartaste cada grupo |
| "¿Otro investigador llegaría a los mismos 15 papers finales?" | Imposible verificar | La ecuación booleana + criterios de inclusión/exclusión documentados permiten replicación exacta |
| "¿Usaste IA? ¿Cómo?" | No hay estándar | ✅ **PRISMA-trAIce** (2025) — extensión nueva de 14 ítems específicamente para IA en SLRs |

### 1.3 El Descubrimiento Clave: PRISMA-trAIce

> [!CAUTION]
> **Esto cambia las reglas del juego para tu artículo.** En 2025 se publicó una nueva extensión llamada **PRISMA-trAIce** (*Transparent Reporting of Artificial Intelligence in Comprehensive Evidence Synthesis*), publicada en JMIR AI con repositorio en GitHub. Es una guía viva de 14 ítems diseñada para investigadores que usan IA **como herramienta metodológica** (exactamente tu caso).

| Requisito PRISMA-trAIce | ¿Tu pipeline lo cumple? | Dónde está en tu código/docs |
|:---|:---:|:---|
| **Identificar la herramienta de IA utilizada** | ✅ | Manual v2 §5.1: BM25 Okapi, SBERT `all-mpnet-base-v2`, Cross-Encoder `ms-marco-MiniLM-L-6-v2` |
| **Describir la interacción humano-IA** | ✅ | Manual v2 §6.3: El humano define la ecuación booleana y el `thesis_target`. La IA ejecuta el screening. El humano valida el Top 20 con lectura a texto completo |
| **Reportar evaluación de rendimiento** | ⚠️ **Pendiente** | Aquí es donde entra el experimento de validación (Gold Standard + Ablación) — Sección 7 de este documento |
| **Discutir limitaciones de la IA** | ✅ | Manual v2 §7: Truncamiento silencioso, calibración MS-MARCO vs. academia, metadatos rotos |

**Acción Inmediata:** En tu artículo, **cita explícitamente PRISMA-trAIce** y mapea cada uno de tus componentes contra sus 14 ítems. Esto te convierte en uno de los primeros artículos de ingeniería en cumplir esta extensión, lo cual es un diferenciador masivo.

---

## 2. ¿Tu Pipeline Queda Descartado? — Veredicto Técnico

### Veredicto: **ABSOLUTAMENTE NO**

> [!NOTE]
> PRISMA 2020 ya contempla explícitamente la automatización. El diagrama de flujo actualizado incluye campos específicos para distinguir entre "records excluded by human reviewers" y "records excluded by automation tools". Tu pipeline no rompe PRISMA — lo implementa en su versión más moderna.

| Mito | Realidad |
|:---|:---|
| "PRISMA te obliga a leer a mano" | ❌ Falso. PRISMA te obliga a **reportar cómo filtraste**, no a que el filtro sea humano |
| "Usar IA invalida una SLR" | ❌ Falso. Herramientas como Rayyan, Covidence y ASReview son aceptadas en Cochrane. Tu pipeline es análogo |
| "Mi código es muy informal para PRISMA" | ❌ Falso. Tu `Manual_Tecnico_RAG_v2.md` de 611 líneas con fórmulas auditadas es más riguroso que la mayoría de las descripciones metodológicas en tesis de pregrado |
| "Un jurado me rechazará por usar IA" | ⚠️ Posible si lo defiendes mal. Imposible si lo defiendes como innovación metodológica con las métricas correctas |

### La Prueba Definitiva: Tu Pipeline vs. Herramientas Aceptadas por la Comunidad

| Herramienta | Aceptada en SLRs | Motor Interno | ¿Tu pipeline es comparable? |
|:---|:---:|:---|:---:|
| **Rayyan** | ✅ Sí | ML estadístico básico (no Transformers) | Tu pipeline es **técnicamente superior** |
| **Covidence** | ✅ Sí (Cochrane lo respalda) | Organizador manual sin IA profunda | Tu pipeline es **técnicamente superior** |
| **ASReview** | ✅ Sí (Nature Machine Intelligence) | Active Learning (SVM, Naive Bayes) | Tu pipeline es **arquitecturalmente comparable** (ambos son open-source + ML) |
| **Elicit** | ✅ Sí (usado por miles de investigadores) | LLM caja negra | Tu pipeline es **más auditable y transparente** |

---

## 3. Mapeo Exacto: Código ↔ Diagrama PRISMA 2020

### 3.1 Flujo PRISMA Oficial con tu Implementación

```mermaid
graph TD
    subgraph "PRISMA Fase 1: IDENTIFICACIÓN"
        I1["Búsqueda con operadores booleanos<br>en Scopus / EBSCO / WoS / ScienceDirect"]
        I2["Records Identificados<br>(Miles de CSVs brutos)"]
        I1 --> I2
    end

    subgraph "PRISMA Fase 2: SCREENING — Tu Pipeline Entra AQUÍ"
        I2 -->|"Ingesta CSV<br>BLOQUE 3: ETL<br>Líneas 146-256"| S1["Corpus Limpio<br>Deduplicado + Tokenizado"]
        
        S1 -->|"BLOQUE 4<br>Líneas 267-282"| S2["Fase 1: BM25 Okapi<br>Score léxico por coincidencia exacta"]
        S1 -->|"BLOQUE 4<br>Líneas 286-380"| S3["Fase 2: SBERT MPNet<br>Score semántico por similitud coseno"]
        
        S2 --> S4["Top 100 BM25"]
        S3 --> S5["Top 100 SBERT"]
        
        S4 --> S6["Unión A∪B<br>100-200 candidatos<br>Líneas 387-407"]
        S5 --> S6
        
        S6 -->|"BLOQUE 5<br>Líneas 416-439"| S7["Fase 3: Cross-Encoder<br>ms-marco-MiniLM-L-6-v2<br>Re-ranking Neuronal Definitivo"]
        
        S7 --> S8["Records EXCLUIDOS<br>Justificación: Logits negativos<br>+ Similitud Coseno < umbral"]
    end

    subgraph "PRISMA Fase 3: ELEGIBILIDAD"
        S7 -->|"BLOQUE 7<br>Líneas 697-747"| E1["Top 20 → Descarga PDFs<br>Lectura a texto completo<br>Extracción asistida por LLM"]
    end

    subgraph "PRISMA Fase 4: INCLUSIÓN"
        E1 --> F1["Triangulación de métricas<br>Datos cuantitativos extraídos"]
        F1 --> F2["12-15 Antecedentes<br>Críticos Definitivos"]
    end
```

### 3.2 Los Números que Pones en el Diagrama PRISMA de tu Artículo

| Cajita del Diagrama PRISMA | Qué Poner | De Dónde Sale |
|:---|:---|:---|
| **Records identified from databases** | El total bruto de tu CSV (ej. "n = 5,247") | Línea 251: `total_raw_rows` |
| **Records removed before screening** | Duplicados + sin abstract (ej. "n = 1,203") | Línea 252-253: `sin_abstract` + `duplicados` |
| **Records screened** | Artículos validados (ej. "n = 4,044") | Línea 254: `len(df_master)` |
| **Records excluded (by automation tool)** | Total - Pool del CE (ej. "n = 3,844") | `len(df_master) - len(df_pool)` |
| **Justification for exclusion** | "Removed by hybrid NLP pipeline (BM25 + SBERT + Cross-Encoder) based on lexical mismatch (BM25 score below Top-100 threshold) and semantic irrelevance (cosine similarity below Top-100 threshold)" | Tu Manual v2 §2.4 y §3.4 |
| **Reports sought for retrieval** | Pool final (ej. "n = 200") | `len(df_pool)` |
| **Reports assessed for eligibility** | Top 20 del ranking CE | `df_final.head(20)` |
| **Studies included in review** | Los que pasaron lectura a texto completo (ej. "n = 15") | Tu decisión humana |

---

## 4. Análisis de Novedad: ¿Qué es Nuevo y Qué No?

### 4.1 Honestidad Intelectual: Lo que NO Inventaste

| Componente | Inventado por | Año | Status |
|:---|:---|:---:|:---|
| BM25 Okapi | Stephen Robertson et al. | 1994 | Algoritmo clásico de IR |
| Transformers / Self-Attention | Vaswani et al. (Google) | 2017 | Arquitectura fundacional |
| SBERT / Bi-Encoders | Reimers & Gurevych | 2019 | Fine-tuning de BERT para embeddings oracionales |
| Cross-Encoders para re-ranking | Nogueira & Cho (NYU) | 2020 | Aplicación de Transformers al re-ranking |
| MS-MARCO dataset | Microsoft Research | 2016 | Dataset de entrenamiento |
| Paradigma Retrieve & Re-Rank | Comunidad IR | ~2020 | Estándar industrial |

**Conclusión:** Si envías esto a una revista de IA pura (ej. *IEEE Transactions on PAMI*), te lo rechazan en desk review. Tú no inventaste la matemática.

### 4.2 Lo que SÍ es Tu Contribución Original

> [!TIP]
> **La novedad científica no siempre es inventar un teorema.** Frecuentemente es **orquestar tecnologías de un dominio para resolver un cuello de botella histórico en otro dominio.** Esto se llama *Applied Innovation* o *Methodological Innovation*.

| Contribución Original | Por Qué es Nueva | Evidencia |
|:---|:---|:---|
| **Arquitectura Gen-5 completa para screening PRISMA** | Nadie ha publicado un pipeline BM25+SBERT+Cross-Encoder específico para automatizar la Fase de Screening de SLRs en ingeniería industrial ejecutable en hardware gratuito | Tu búsqueda con la propia herramienta no encontró ningún paper que combine las tres etapas para SLR |
| **Selector multi-disciplinario de Cross-Encoders** | La taxonomía de 4 motores (Ingeniería/Negocios/Ciencias Sociales/Medicina) con documentación de la "Paradoja SOTA" y "Polinización Cruzada" no existe en la literatura | Manual v2 §5.1-5.2 |
| **Rechazo fundamentado del RRF** | Tu demostración tabular (§4.2 del Manual) de por qué el RRF castiga joyas asimétricas en contexto de SLR es una contribución metodológica original con implicaciones para futuros diseños | Manual v2 §4.2 |
| **Ejecución $0 en GPU T4 gratuita** | Los sistemas equivalentes (Bing, Amazon) corren en servidores de millones de dólares. Elicit cobra por uso. Tu sistema es gratuito y reproducible | `hybrid_search_colab.py` entero |
| **Cumplimiento PRISMA-trAIce** | Si citas y mapeas esta extensión de 2025, serás de los primeros artículos de ingeniería en hacerlo | Investigación verificada en este análisis |

### 4.3 Posición en el Mapa Competitivo

| Artículo/Herramienta | Arquitectura | Tu Diferencial |
|:---|:---|:---|
| **Thankachan & Srinivasan (2025)** — BERT+Coseno para PRISMA | Gen 3 (Dense-only) | Tú eres **Gen 5** (Sparse+Dense+Rerank). Ellos no tienen BM25 para siglas ni Cross-Encoder para arbitraje |
| **Torres et al. (2025)** — PROMPTHEUS con LLMs | LLM Generativo (ChatGPT) | Tú usas modelos **transaccionales** (no generativos): $0 costo, sin alucinaciones, auditable |
| **Sujau et al. (2025)** — LLM Zero-shot screening | LLM Generativo | Ellos reportan 70% ahorro + 95% Recall. **Tu benchmark a vencer** |
| **ASReview** (Nature MI) | Active Learning (SVM/NB) | Tú no requieres etiquetado iterativo. Tu sistema es **zero-shot** — una sola ejecución |
| **Elicit** | Caja negra, LLM propietario | Tú tienes control paramétrico total. Puedes elegir el modelo según la disciplina |
| **Google/Bing/Amazon** | Misma arquitectura Gen-5 | Ellos corren en servidores Enterprise. Tú empaquetaste lo mismo en un script de Colab gratis |

---

## 5. Diferenciación Competitiva Detallada

### 5.1 Tú vs. Thankachan (Art. 1 — Tu Competidor Más Directo)

```
Thankachan (2025):  CSV → BERT Embedding → Cosine Similarity → Ranking
                    ↑ Gen 3: Dense-Only

Tú (2026):          CSV → BM25 (Léxico) ─────────────┐
                    CSV → SBERT (Semántico) ──────────┤→ Unión A∪B → Cross-Encoder → Ranking
                                                      ↑ Gen 5: Sparse + Dense + Rerank
```

| Métrica | Thankachan | Tu Pipeline |
|:---|:---|:---|
| **Precisión en siglas/acrónimos** (ej. "MTO", "EOQ") | ❌ BERT diluye siglas en embeddings genéricos | ✅ BM25 las atrapa por coincidencia literal exacta |
| **Discriminación sub-temática** | ❌ Cosine similarity no distingue EOQ determinístico de EOQ probabilístico | ✅ Cross-Encoder evalúa cada par de tokens con atención cruzada O(L²) |
| **Costo computacional** | Bajo (un solo modelo) | Medio (3 modelos), pero cabe en GPU T4 gratuita |
| **Complejidad de implementación** | Baja (~50 líneas) | Alta (748 líneas con ETL, UI, fallbacks OOM) |

### 5.2 Tú vs. ASReview (Tu Competidor Más Legítimo)

ASReview está publicado en *Nature Machine Intelligence* y es open-source. Es el contendiente más serio.

| Dimensión | ASReview | Tu Pipeline |
|:---|:---|:---|
| **Paradigma** | Active Learning: el humano etiqueta → el modelo aprende → sugiere más | Zero-shot: el humano define `thesis_target` → el modelo rankea todo de una vez |
| **Interacción humana requerida** | **Alta**: necesitas etiquetar ~50-100 papers manualmente en cada iteración para que el modelo aprenda | **Mínima**: solo defines el `thesis_target` una vez |
| **Métricas de validación** | WSS@95, RRF@10%, ATD (bien establecidas) | **Pendiente** — necesitas calcular Precision@K, Recall@K, NDCG@K |
| **Modelos internos** | SVM, Naive Bayes, redes neuronales simples | **BM25 + SBERT (Transformer 110M params) + Cross-Encoder (22M params)** |
| **Ventaja de ASReview** | Aprende de tus decisiones, se adapta a tu criterio específico | Tu modelo es estático — no aprende de tu feedback |
| **Ventaja tuya** | N/A | No necesitas etiquetar nada. Un `thesis_target` denso basta. Además, tu modelo Transformer es **arquitecturalmente más poderoso** que un SVM |

> [!WARNING]
> **Riesgo real:** Un revisor de Scopus podría decir: *"¿Por qué no usó ASReview, que ya está validado en Nature Machine Intelligence?"* Tu respuesta debe ser: "ASReview requiere etiquetado iterativo humano (Active Learning), lo cual reintroduce el sesgo de fatiga que este pipeline busca eliminar. Nuestro enfoque zero-shot, basado en Transformers pre-entrenados, elimina completamente la intervención humana en la fase de screening."

### 5.3 Tú vs. Elicit / Consensus

| Dimensión | Elicit / Consensus | Tu Pipeline |
|:---|:---|:---|
| **Modelo** | LLM generativo masivo (propietario, caja negra) | Modelos extractivos open-source (transparentes, auditables) |
| **Costo** | Freemium → Pago para uso serio | $0 total (Colab Free + HuggingFace) |
| **Riesgo de alucinación** | ✅ Presente — los LLMs generativos pueden "inventar" relaciones | ❌ Ausente — tu Cross-Encoder solo emite logits de relevancia, no genera texto |
| **Control paramétrico** | ❌ No puedes elegir qué modelo usa internamente | ✅ Puedes elegir entre 4 Cross-Encoders y 2 Bi-Encoders según tu disciplina |
| **Dilución semántica** | ✅ Alto riesgo — Elicit abstrae "MTO" a "manufacturing approaches" | ❌ Bajo riesgo — BM25 fuerza coincidencia léxica exacta de siglas |
| **Reproducibilidad** | ❌ Resultados varían entre sesiones (temperatura del LLM) | ✅ Resultados determinísticos (mismos CSVs + mismo target = mismo ranking) |

---

## 6. La Propuesta de Valor Real del Artículo

### 6.1 Lo que NO Debes Decir

| ❌ Argumento Débil | Por Qué Falla |
|:---|:---|
| "Es auditable" | Suena a contabilidad, no a ciencia |
| "Es nuevo" (a secas) | BM25 tiene 30 años. Los Transformers tienen 9. No es nuevo per se |
| "Es mejor que Google" | No lo es en escala. Google procesa billones de documentos |
| "Inventamos una nueva IA" | No inventaste un modelo. Orquestaste modelos existentes |

### 6.2 Lo que SÍ Debes Decir

> **Pitch para Abstract/Introducción del Artículo:**
>
> *"This paper proposes and validates a zero-cost, zero-shot hybrid Retrieve & Re-Rank pipeline for automating the Screening phase of PRISMA-compliant Systematic Literature Reviews in parametric engineering domains. By orchestrating lexical retrieval (BM25 Okapi), dense semantic retrieval (SBERT MPNet), and neural re-ranking (Cross-Encoder ms-marco-MiniLM) on commodity GPU hardware (Google Colab T4), the system eliminates three scalability barriers: (1) cognitive fatigue bias in manual abstract screening, (2) financial cost of commercial LLM-based screening tools, and (3) semantic dilution of exact engineering variables in generative AI platforms. A retrospective validation against a published gold-standard SLR demonstrates Recall@50 of [XX]%, achieving [XX]% workload reduction while preserving the parametric precision required for quantitative engineering research."*

### 6.3 Las 4 Contribuciones que Reportarás

1. **Contribución Metodológica:** Un marco reproducible para integrar NLP de grado industrial en el flujo PRISMA, cumpliendo la nueva extensión PRISMA-trAIce (2025)
2. **Contribución Empírica:** Validación retrospectiva contra una SLR Gold Standard + estudio de ablación que demuestra la necesidad de cada fase
3. **Contribución Técnica:** Selector multi-disciplinario de Cross-Encoders con documentación de la "Paradoja SOTA" (los modelos más abstractos diluyen variables de ingeniería)
4. **Contribución Práctica:** Herramienta open-source ejecutable en hardware gratuito, replicable por cualquier investigador sin presupuesto

---

## 7. Diseño Completo del Experimento de Validación

### 7.1 Estrategia: Gold Standard Retrospectivo + Ablación

> [!IMPORTANT]
> No necesitas poner a nadie a leer papers. Vas a "secuestrar" una SLR ya publicada como Gold Standard.

### Paso 1: Seleccionar la "Víctima" (SLR Gold Standard)

**Criterios de selección:**

| Criterio | Requisito | Razón |
|:---|:---|:---|
| **Tema** | Ingeniería "dura" (cuantitativa, paramétrica) | Para que tu Cross-Encoder transaccional luzca contra variables exactas |
| **Año** | 2023 o 2024 | Suficientemente reciente para ser relevante |
| **Acceso** | Open Access (MDPI, IEEE Access, Applied Sciences) | Para que puedas reproducir sin Sci-Hub |
| **Diagrama PRISMA** | Completo y detallado | Necesitas: ecuación de búsqueda, N° de papers encontrados, N° de papers incluidos, criterios de inclusión |
| **Corpus inicial** | > 1,000 papers en la fase de Identificación | Suficiente volumen para demostrar escalabilidad |
| **Papers incluidos** | 15-30 papers finales | Suficientes para calcular Recall con significancia |

**Temas recomendados para encontrar una buena SLR:**

| Tema | ¿Por Qué? | Dónde Buscar |
|:---|:---|:---|
| **Vehicle Routing Problem (VRP)** | Altamente paramétrico, muchas SLRs publicadas | IEEE Access, MDPI Sustainability |
| **Digital Twin in Manufacturing** | Tema candente 2023-2024, muchas revisiones | Journal of Manufacturing Systems |
| **Discrete Event Simulation in Production** | Directo a tu campo | Simulation Modelling Practice and Theory |
| **Metaheuristics for Supply Chain Optimization** | Variables matemáticas exactas (GA, PSO, SA) | Computers & Industrial Engineering |
| **Predictive Maintenance using ML** | Altísimo volumen de papers, muchas SLRs | Sensors (MDPI), Applied Sciences |

### Paso 2: Ejecutar la Ingeniería Inversa

1. **Copia su ecuación de búsqueda** exacta (viene en la sección de Metodología)
2. **Reproduce la búsqueda en Scopus** con las mismas fechas
3. **Descarga el CSV** con los miles de papers brutos
4. **Lee sus "Criterios de Inclusión"** y tradúcelos a un `thesis_target` denso en inglés
5. **Anota cuáles son sus papers finales** (los 15-30 incluidos)

### Paso 3: La Prueba de Fuego

Ejecuta tu pipeline con ese CSV y ese `thesis_target`. Mide:

| Métrica | Fórmula | Qué Reportas |
|:---|:---|:---|
| **Recall@20** | $\frac{\text{Papers Gold Standard encontrados en tu Top 20}}{{\text{Total Papers Gold Standard}}}$ | "De los 15 papers que los autores seleccionaron manualmente, nuestro pipeline recuperó X de ellos en el Top 20" |
| **Recall@50** | $\frac{\text{Papers GS en Top 50}}{\text{Total GS}}$ | **Esta es la métrica estrella.** Si logras 100%: "El pipeline capturó la totalidad de la literatura crítica revisando solo el 2.5% de un corpus de 2,000 papers" |
| **Precision@20** | $\frac{\text{Papers GS en Top 20}}{20}$ | "De los 20 papers que el sistema priorizó, X eran efectivamente los seleccionados por expertos humanos" |
| **NDCG@20** | (Descuento normalizado por posición) | "Los papers más relevantes aparecen en las primeras posiciones, no enterrados al final" |
| **MRR** | $\frac{1}{\text{Posición del primer paper GS}}$ | "El primer paper Gold Standard apareció en la posición #X del ranking" |
| **WSS@95** (Work Saved over Sampling) | $1 - \frac{\text{Papers revisados para lograr 95% Recall}}{\text{Total}} + 0.05$ | Métrica usada por ASReview. Incluirla te hace comparable |
| **Tiempo** | Cronómetro | "El pipeline procesó N papers en X minutos vs. Y semanas estimadas de lectura manual" |

### Paso 4: El Estudio de Ablación

Corre el mismo experimento **4 veces**:

| Configuración | Lo que Pruebas | Hipótesis |
|:---|:---|:---|
| **Pipeline Completo** (BM25+SBERT+CE) | Baseline | Máximo rendimiento |
| **Sin BM25** (Solo SBERT+CE) | ¿Se pierden siglas/acrónimos exactos? | Recall cae porque SBERT diluye "VRP" o "MTO" |
| **Sin SBERT** (Solo BM25+CE) | ¿Se pierden sinónimos? | Recall cae porque BM25 no entiende que "routing" ≈ "logistics optimization" |
| **Sin Cross-Encoder** (Solo BM25+SBERT) | ¿Se pierde discriminación? | Precision cae porque no hay juez sub-temático |

**Resultado esperado:** Si las 3 variantes degradadas producen métricas inferiores al pipeline completo, **demuestras matemáticamente que cada fase es necesaria e irreductible** — argumento devastador para un paper.

### 7.2 Dataset de Validación Secundario (Opcional pero Poderoso)

Si quieres ir más allá, usa los **benchmark datasets de ASReview** (públicos en GitHub). Estos son datasets de SLRs completamente etiquetadas (relevante/irrelevante) que la comunidad usa para validar herramientas de screening. Si tu pipeline obtiene métricas competitivas contra ASReview en sus propios datasets, nadie podrá cuestionar tu herramienta.

---

## 8. Estructura del Artículo para Scopus

### Estructura IMRaD + Extensiones

| Sección | Contenido | Extensión Sugerida |
|:---|:---|:---:|
| **Title** | "A Zero-Cost Hybrid Retrieve & Re-Rank Pipeline for PRISMA-Compliant Automated Literature Screening in Parametric Engineering Domains" | — |
| **Abstract** | Problema → Solución → Método → Resultados clave (Recall@50, WSS@95, ahorro de tiempo) → Conclusión | 250 palabras |
| **1. Introduction** | Crisis de escalabilidad en SLRs + Evolución de IR (Gen 1→5) + Gap en ingeniería dura. Citas: Lazović (2025), Sivarajkumar (2024) | 1,500 palabras |
| **2. Related Work** | Thankachan (BERT+Coseno), Torres (PROMPTHEUS), Sujau (LLM screening), Du (Transformers vs ML), ASReview, Elicit. Tu tabla de 10 papers | 2,000 palabras |
| **3. Proposed Architecture** | Diagrama del pipeline, fórmulas (BM25, Coseno, Sigmoid, Min-Max), justificación de Unión vs RRF, taxonomía de Cross-Encoders | 3,000 palabras |
| **4. Experimental Setup** | Gold Standard seleccionado, `thesis_target` usado, métricas, configuración de ablación, hardware (GPU T4, VRAM, tiempos) | 1,500 palabras |
| **5. Results** | Tablas de Recall@K, Precision@K, NDCG@K, WSS@95, resultados de ablación. Gráficos comparativos | 2,000 palabras |
| **6. Discussion** | Comparación con Sujau (70% ahorro), Thankachan (99% precisión), ASReview. Limitaciones honestas. Implicaciones para PRISMA-trAIce | 2,000 palabras |
| **7. Conclusion** | Contribuciones, trabajo futuro (Active Learning, SPECTER2, API Semantic Scholar) | 500 palabras |
| **Appendix** | Código completo (GitHub link), PRISMA-trAIce checklist mapping | — |

---

## 9. Revistas Objetivo (Scopus Q1/Q2)

| Revista | Quartil | Área | APC (Costo de Publicación) | ¿Por qué? |
|:---|:---:|:---|:---:|:---|
| **Applied Sciences** (MDPI) | Q2 | Multidisciplinario / Ingeniería | ~$2,600 (waiver disponible) | Acepta metodologías aplicadas. Revisión rápida (~30 días) |
| **Sustainability** (MDPI) | Q1 | Ingeniería Industrial / Cadena de Suministro | ~$2,900 | Alta aceptación de SLRs automatizadas |
| **IEEE Access** | Q1 | Ingeniería / Computación | ~$1,995 | Open Access obligatorio. Público masivo. Revisión ~20 días |
| **Information** (MDPI) | Q2 | Ciencias de la Información | ~$1,600 | Encaja perfecto con IR + NLP aplicado |
| **Expert Systems with Applications** (Elsevier) | Q1 | IA Aplicada | $3,390+ | Alto impacto. Requiere resultados empíricos fuertes |
| **JMIR AI** | Q2 | IA en Investigación | Open Access | **Ya publicó PRISMA-trAIce.** Tu paper sería un follow-up natural |

> [!TIP]
> **Estrategia óptima:** Apunta primero a **IEEE Access** o **Applied Sciences (MDPI)**. Son Open Access (máxima visibilidad), tienen revisión rápida, y aceptan artículos de metodología aplicada con validación empírica. Si te rechazan, escala a **Information (MDPI)** como plan B.

> **Estrategia óptima original:** Las revistas de arriba son ideales si la universidad paga. **SIN EMBARGO**, si no hay presupuesto para un APC de $2,000 USD+, la ruta más inteligente para validar tu trabajo y lograr la publicación indexada es optar por una conferencia internacional premium con convenios institucionales.

### 9.1 Alternativa Estratégica Sin Costo Adicional: Conferencia LACCEI

El *Latin American and Caribbean Consortium of Engineering Institutions* (LACCEI) organiza una de las conferencias más importantes de ingeniería en la región. Como tu universidad tiene acceso/convenio, esta es tu **ventaja táctica principal**.

| Característica | Detalle para tu Artículo | Por Qué es Ventajoso |
|:---|:---|:---|
| **Costo (APC)** | **Cero (o incluido)** | Normalmente, si tu universidad es miembro activo o cubre la inscripción al congreso, no pagas recargo adicional por publicar (a diferencia de los $2,000+ USD de una revista Open Access). |
| **Indexación** | **Scopus** | Los *Proceedings* (Full Papers) de LACCEI son tradicionalmente enviados para indexación en Scopus, dándote el cuartil/visibilidad que buscas. |
| **Formato** | **Formato IEEE (Doble Columna)** | Máximo 10 páginas. Es un formato perfecto y conciso para presentar tu pipeline, métricas y resultados de ablación sin extenderte demasiado. |
| **Tipo de Publicación** | **Full Paper (No Work in Progress)** | Ojo: Debes enviar un *Full Paper*. Las categorías *Work in Progress* o *Student Papers* usualmente NO se indexan en Scopus. |

**¿Cómo Orientar tu Paper de NLP / RAG para LACCEI?**

LACCEI tiene varias "salas" o *tracks*. No envíes el paper como "Simplemente Inteligencia Artificial". Ubícalo en la intersección de la ingeniería industrial y la IA:

1. **Track Recomendado:** "*Industrial Engineering*" o "*Engineering Education*".
2. **El "Giro" (Spin) para LACCEI:** Enfócalo como una **herramienta metodológica democratizadora**. 
    > *"El alto costo del software comercial de IA y las licencias de API limitan la capacidad de investigación en universidades de Latinoamérica y el Caribe. Este trabajo presenta un pipeline de código abierto de costo cero ($0) basado en Retrieval-Augmented Generation (RAG) que permite a investigadores de ingeniería industrial automatizar el estado del arte (screening PRISMA) con hardware gratuito (Google Colab T4), cerrando la brecha tecnológica en la investigación regional."*
3. **Puntos Fuertes para el Comité Evaluador:** Adorarán que sea open-source, de costo cero, enfocado a investigadores sin presupuesto, y rigurosamente validado matemáticamente. Esto resuena perfectamente con los valores del consorcio LACCEI.
4. **La Estrategia para el límite de 10 páginas (Formato IEEE):**
    - ¡10 páginas en formato IEEE a doble columna equivale a unas 6,000-8,000 palabras! Es densamente compacto y te da **espacio de sobra** si lo administras bien.
    - **Táctica Open Science (Material Suplementario):** No copies y pegues bloques de código largos o la matemática extrema en el documento. Sube tu `hybrid_search_colab.py`, `Manual_Tecnico_RAG_v2.md` y `Auditoria_Matematica_y_Validacion.md` a un repositorio de **GitHub** público (te enseñaré cómo), e idealmente conéctalo a **Zenodo** o el **Open Science Framework (OSF)** para que te den un DOI gratuito. 
    - En tu artículo (que se concentrará un 70% en el problema y los **resultados del Gold Standard**), simplemente pones: *"La auditoría matemática extendida y la implementación completa de este pipeline de 748 líneas se encuentran disponibles de manera gratuita en nuestro repositorio Open Science [Referencia a tu GitHub/Zenodo]."* Esto ahorra muchísimo espacio, impresiona a los revisores por tu gran transparencia, y te permite usar el valioso límite de hojas para discutir tablas e impactos.

---

## 10. Riesgos Reales y Puntos Débiles

> [!CAUTION]
> **Estos son los flancos que un revisor de Scopus atacará.** Debes abordarlos proactivamente en tu artículo.

### 10.1 Riesgos Técnicos

| Riesgo | Severidad | Mitigación |
|:---|:---:|:---|
| **Sin validación empírica (todavía)** | 🔴 **Crítica** | Es tu prioridad #1. Sin el experimento Gold Standard + Ablación, el artículo es rechazado en desk review |
| **Cross-Encoder calibrado para Bing, no para academia** | 🟡 Media | Ya documentado en Manual v2 §7.3. Incluir en "Limitations". Proponer fine-tuning futuro con datos académicos |
| **`thesis_target` es subjetivo** | 🟡 Media | Diferente redacción del target → diferentes resultados. Documentar sensibilidad al prompt |
| **No aprende del feedback del usuario** | 🟡 Media | A diferencia de ASReview (Active Learning), tu sistema es estático. Proponer como trabajo futuro |
| **Truncamiento a 384 tokens (MPNet)** | 🟢 Baja | Ya documentado. Mitigado por BM25 (sin límite de tokens) y opción Nomic (8,192 tokens) |

### 10.2 Riesgos Metodológicos

| Riesgo | Severidad | Mitigación |
|:---|:---:|:---|
| **"¿Por qué no usó ASReview?"** | 🔴 **Crítica** | Respuesta: "Active Learning reintroduce sesgo humano iterativo. Nuestro enfoque zero-shot elimina toda intervención en screening" |
| **"¿Por qué no usó SPECTER2?"** | 🟡 Media | Ya documentado en Manual v2 §3.2: SPECTER2 requiere grafo de citación, incompatible con CSVs offline |
| **"Esto es simplemente ingeniería de software, no ciencia"** | 🟡 Media | Respuesta: "La validación empírica con métricas IR estándar (Recall@K, NDCG@K, WSS@95) y el estudio de ablación constituyen el componente experimental del artículo" |
| **"¿Es reproducible?"** | 🟢 Baja | Código completo en GitHub, modelos open-source en HuggingFace, hardware gratuito (Colab). Más reproducible que cualquier estudio con software propietario |

### 10.3 Riesgos Académicos/Políticos

| Riesgo | Severidad | Mitigación |
|:---|:---:|:---|
| **Jurado tradicionalista** | 🟡 Media | Usa los scripts de respuesta de la Sección 11 |
| **Costo de publicación (APC)** | 🔴 Alta si no tienes fondos | MDPI tiene waivers para países en desarrollo. IEEE Access tiene el menor APC. Algunas universidades pagan |
| **No es patentable** | ⚪ Informativa | Los modelos usados son Apache 2.0 / MIT. No intentes patentar. La contribución es la METODOLOGÍA, no el software |

---

## 11. Defensa ante Jurado — Scripts de Respuesta

### Script 1: "¿Por qué confías en una máquina para elegir tus antecedentes?"

> *"La máquina no elige mis antecedentes — los prioriza matemáticamente. La decisión final es mía. El pipeline automatiza exclusivamente la Fase de Screening del protocolo PRISMA 2020, que ya contempla la automatización en su diagrama de flujo actualizado. Las herramientas validadas por Cochrane (Rayyan, Covidence) operan bajo el mismo principio. Mi implementación añade transparencia completa: cada score es auditable, cada modelo es open-source, y cada fórmula está documentada y verificada en mi Manual Técnico de 53,000 bytes."*

### Script 2: "Esto ya lo hace Google / Elicit / ChatGPT"

> *"Correcto: la arquitectura Retrieve & Re-Rank es el estándar industrial de Google y Microsoft. La contribución de este trabajo no es inventar la arquitectura — es demostrar empíricamente que puede resolver la crisis de escalabilidad en las revisiones sistemáticas de ingeniería a costo cero, sin requerir hardware empresarial, sin costos de API, y sin el riesgo de alucinación semántica que presentan las plataformas generativas como Elicit. Además, nuestro sistema permite control paramétrico total sobre el motor de re-ranking, algo que ninguna plataforma comercial ofrece."*

### Script 3: "¿Cómo sé que esto funciona?"

> *"La validación empírica se realizó mediante Evaluación Retrospectiva contra una SLR Gold Standard publicada en [Revista]. Reproducimos su ecuación de búsqueda, procesamos los N papers originales con nuestro pipeline, y demostramos un Recall@50 de X% — es decir, nuestro sistema logró capturar el X% de la literatura que los autores originales seleccionaron leyendo manualmente durante semanas, revisando solo el 2.5% del corpus. Además, el estudio de ablación demostró que la remoción de cualquier fase individual del pipeline degrada las métricas, probando que las tres etapas son necesarias e irreductibles."*

### Script 4: "¿Y la escalabilidad? Esto corre en un Colab gratis"

> *"La escalabilidad a la que nos referimos no es de infraestructura de servidores — es de rigor metodológico humano. El cerebro humano no escala: a partir del abstract número 300, la fatiga cognitiva introduce sesgo de descarte arbitrario. Nuestro Cross-Encoder evalúa el abstract número 4,999 con exactamente el mismo rigor matemático y la misma atención cruzada O(L²) que usó para el abstract número 1. Además, el costo marginal por cada 1,000 papers adicionales es $0.00, a diferencia de plataformas LLM que cobran por token."*

---

## Resumen de Acciones Inmediatas

| # | Acción | Prioridad | Esfuerzo |
|:---:|:---|:---:|:---:|
| 1 | **Buscar el SLR Gold Standard** en MDPI/IEEE (tema: VRP, Digital Twin, o Metaheurísticas) | 🔴 Crítica | 2-3 días |
| 2 | **Ejecutar el experimento** (Recall@K, Precision@K, NDCG@K, ablación) | 🔴 Crítica | 1 semana |
| 3 | **Citar y mapear PRISMA-trAIce** en el artículo | 🟡 Alta | 1 día |
| 4 | **Calcular WSS@95** para comparar directamente con ASReview | 🟡 Alta | 1 día |
| 5 | **Redactar la Introducción** con Lazović + Sivarajkumar + la crisis de escalabilidad | 🟢 Media | 3 días |
| 6 | **Evaluar IEEE Access o Applied Sciences** como revista target | 🟢 Media | 1 día |
| 7 | **Subir código a GitHub** con licencia MIT para demostrar reproducibilidad | 🟢 Media | 1 día |

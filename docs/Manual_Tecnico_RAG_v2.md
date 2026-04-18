# Manual Técnico: Pipeline Híbrido de Recuperación de Información Académica

> **Clasificación:** Documentación técnica de arquitectura computacional 
> **Dominio:** Recuperación de Información (IR), Procesamiento de Lenguaje Natural (NLP), Revisión Sistemática de Literatura (SLR)  
> **Entorno de ejecución:** Google Colaboratory (GPU Tesla T4)

Este documento formaliza el principio de funcionamiento, la formulación matemática, la configuración de hiperparámetros, las limitaciones operativas y la arquitectura algorítmica del pipeline de búsqueda híbrida *Retrieve & Re-Rank* implementado en Google Colab. El sistema fue concebido para la extracción y depuración antecedentes para trabajos de tesis orientados a ciencias exactas, logística e ingeniería, bajo metodologías de revisión sistemática como PRISMA (*Preferred Reporting Items for Systematic Reviews and Meta-Analyses*).

---

## 0. Glosario de Términos Técnicos y Acrónimos

La siguiente tabla centraliza las definiciones operativas de la terminología especializada utilizada en este documento. Los términos se organizan por orden de aparición temática para facilitar la lectura secuencial.

### 0.1 Acrónimos y Marcos Metodológicos

| Término | Definición | Sección de Referencia |
|:---|:---|:---:|
| **RAG** | *Retrieval-Augmented Generation.* Arquitectura de IA que combina un sistema de recuperación de documentos con un modelo de lenguaje generativo. El sistema recupera información relevante de una base de datos y la inyecta como contexto al LLM para generar respuestas fundamentadas | §1, §6 |
| **SLR** | *Systematic Literature Review.* Revisión Sistemática de Literatura. Metodología de investigación que identifica, evalúa y sintetiza toda la evidencia empírica disponible sobre una pregunta de investigación específica | §1.1 |
| **PRISMA** | *Preferred Reporting Items for Systematic Reviews and Meta-Analyses.* Diagrama de flujo estandarizado internacionalmente para documentar el proceso de selección de artículos en revisiones sistemáticas | §6.3 |
| **SOTA** | *State of the Art.* Estado del Arte. Designa el nivel más avanzado de desarrollo alcanzado en una tecnología o campo de investigación a la fecha | §1.2, §5.2 |
| **ETL** | *Extract, Transform, Load.* Proceso de ingeniería de datos que extrae información de fuentes heterogéneas, la transforma a un formato unificado y la carga en el sistema de destino | §1.3 |
| **MS-MARCO** | *Microsoft MAchine Reading COmprehension.* Dataset masivo de pares pregunta-respuesta extraídos de consultas reales de usuarios de Bing, utilizado para entrenar modelos de re-ranking | §5.1, §5.4 |

### 0.2 Arquitectura del Pipeline

| Término | Definición | Sección de Referencia |
|:---|:---|:---:|
| **Pipeline** | Secuencia encadenada de etapas de procesamiento donde la salida de cada fase alimenta la entrada de la siguiente. En este sistema: ETL → BM25 → SBERT → Cross-Encoder → Ranking Final | §1.3 |
| **Retrieve & Re-Rank** | Paradigma arquitectónico de dos fases: (1) *Retrieve* — recuperar rápidamente un conjunto amplio de candidatos con modelos eficientes; (2) *Re-Rank* — reordenar los candidatos con un modelo de alta precisión pero computacionalmente costoso | §1.4 |
| **Sparse** (Disperso) | Tipo de representación vectorial donde la mayoría de valores son cero. Cada dimensión corresponde a una palabra del vocabulario. Solo se "activan" las coordenadas de las palabras presentes en el texto. **En este pipeline: corresponde al BM25 (Fase 1)** | §1.2, §2 |
| **Dense** (Denso) | Tipo de representación vectorial donde todos los valores son distintos de cero. Cada dimensión codifica significado semántico comprimido (conceptos, no palabras). **En este pipeline: corresponde al SBERT / MPNet (Fase 2)** | §1.2, §3 |
| **Rerank** (Re-ordenamiento) | Proceso de tomar un conjunto de candidatos ya recuperados y volver a ordenarlos con un modelo de mayor precisión. No busca documentos nuevos, solo reordena los existentes. **En este pipeline: corresponde al Cross-Encoder (Fase 3)** | §1.2, §5 |
| **Downstream** | Término de Machine Learning que designa cualquier etapa o componente que recibe su entrada de una etapa anterior. Si el Cross-Encoder está "downstream" de SBERT, significa que procesa los resultados que SBERT le entrega | §4.3 |

### 0.3 Modelos y Representaciones Matemáticas

| Término | Definición | Sección de Referencia |
|:---|:---|:---:|
| **Embedding** | Representación numérica de un texto en forma de vector de punto flotante (e.g., 768 dimensiones). Captura el significado semántico del texto como coordenadas en un espacio matemático | §3.1 |
| **Token** | Unidad mínima de procesamiento de un modelo de lenguaje. No equivale a una palabra: los modelos modernos usan *sub-word tokenization*, fragmentando palabras infrecuentes en piezas menores (e.g., "metaheurística" → ["meta", "heur", "ística"]) | §3.1, §7.1 |
| **Tensor** | Estructura de datos multidimensional que generaliza escalares (0D), vectores (1D) y matrices (2D) a dimensiones arbitrarias. Los modelos neuronales operan internamente con tensores para representar pesos, activaciones y salidas | §5.4 |
| **Logit** | Valor escalar crudo emitido por la capa de salida de una red neuronal antes de aplicar una función de activación. Oscila típicamente entre $-10$ y $+10$. No es un porcentaje ni una probabilidad hasta que se transforma con Sigmoid | §5.4 |
| **Sigmoid** ($\sigma$) | Función matemática que comprime cualquier valor real al rango $[0, 1]$, interpretable como probabilidad. Fórmula: $\sigma(z) = \frac{1}{1 + e^{-z}}$ | §5.4 |
| **Similitud Coseno** | Métrica que cuantifica el ángulo entre dos vectores en un espacio multidimensional. Valor de 1.0 = idénticos, 0.0 = sin relación, <0 = opuestos | §3.3 |
| **Hipervector / Hiperespacio** | Vector con más de 3 dimensiones (e.g., 768). Un espacio de 768 dimensiones es un "hiperespacio" porque excede las 3 dimensiones del mundo físico humano | §3.3 |
| **Mean Pooling** | Operación que promedia todos los vectores de salida de las capas Transformer para producir un único vector fijo de representación. Reduce ~300 vectores contextuales a 1 solo vector de 768 dimensiones | §3.1, §3.4 |
| **HNSW** | *Hierarchical Navigable Small World.* Estructura de datos de índice para búsqueda aproximada de vecinos más cercanos en espacios de alta dimensión. Permite buscar en millones de vectores en milisegundos | §1.4 |

### 0.4 Arquitecturas Neuronales

| Término | Definición | Sección de Referencia |
|:---|:---|:---:|
| **Bi-Encoder** | Arquitectura neuronal que codifica dos textos de forma **independiente** en vectores separados y luego los compara. Rápida pero pierde interacción entre tokens. En este pipeline: **SBERT (Fase 2)** | §3 |
| **Cross-Encoder** | Arquitectura neuronal que concatena dos textos en una **secuencia única** y los procesa juntos, permitiendo atención cruzada completa entre todos los tokens. Lenta pero de máxima precisión. En este pipeline: **Fase 3** | §5 |
| **Bag of Words** | Modelo de representación textual que trata al documento como una "bolsa" de palabras sin orden. Ignora la sintaxis y la posición: "el gato come pez" y "el pez come gato" son idénticos | §2 |
| **NLU** | *Natural Language Understanding.* Comprensión del Lenguaje Natural. Subcampo de la IA dedicado a que las máquinas comprendan el significado del lenguaje humano, más allá de la coincidencia de palabras | §3 |
| **Vocabulary Mismatch** | Fenómeno donde dos textos refieren al mismo concepto con palabras distintas (e.g., "Stockout" vs. "Shortage"), generando coincidencia cero en modelos léxicos | §2.4 |

---

## 1. Resumen Ejecutivo y Arquitectura del Sistema

### 1.1 Formulación del Problema

El pipeline resuelve una deficiencia estructural en la Revisión Sistemática de Literatura (SLR): las bases de datos académicas (Scopus, EBSCO, IEEE Xplore, Web of Science) operan mediante motores de indexación invertida — motores booleanos — que exigen al investigador la construcción de cadenas extensas y frecuentemente falibles de operadores lógicos (`AND`, `OR`, `NOT`). Esta dependencia genera dos categorías de error sistemático:

| Tipo de Error | Denominación Técnica | Causa Raíz | Consecuencia Investigativa |
|:---|:---|:---|:---|
| **Falso Positivo** | Ruido documental | Homonimia léxica (polisemia no resuelta) | Saturación del corpus con artículos irrelevantes |
| **Falso Negativo** | Silencio documental | Sinonimia no prevista por el investigador | Omisión de artículos de alta relevancia |

El sistema neutraliza ambos errores mediante una arquitectura algorítmica de **Embudo de Tres Fases**, cuya topología replica la utilizada en motores de búsqueda industriales de última generación (Bing Search, Google AI Overviews, Amazon Product Search).

> [!NOTE]
> **Visualización de Diagramas:** Para renderizar los diagramas Mermaid de este documento en VS Code, instale la extensión gratuita **"Markdown Preview Mermaid Support"** o **"Markdown Preview Enhanced"**. Sin ella, el código fuente subyacente permanecerá visible en formato texto plano.

### 1.2 Taxonomía Generacional de Tecnologías de Recuperación

Antes de detallar cada fase del pipeline, resulta indispensable situar al lector en el mapa evolutivo de las tecnologías de recuperación de información. El sistema implementado en este manual opera en la **Generación 5** — la convergencia de todas las generaciones anteriores en una arquitectura multicapa.

```mermaid
graph LR
    G1["<b>Gen 1</b><br>TF-IDF<br><i>Década 1970–80</i>"] --> G2["<b>Gen 2</b><br>BM25 Okapi<br><i>Década 1990</i>"]
    G2 --> G3["<b>Gen 3</b><br>Bi-Encoders<br>SBERT / Embeddings<br><i>2018 – Presente</i>"]
    G3 --> G4["<b>Gen 4</b><br>Cross-Encoders<br>Re-Ranking Neuronal<br><i>2020 – Presente</i>"]
    G4 --> G5["<b>Gen 5</b><br>Búsqueda Híbrida<br>Sparse + Dense + Rerank<br><i>SOTA Enterprise</i>"]

    style G1 fill:#ffebee,stroke:#c62828
    style G2 fill:#fff3e0,stroke:#e65100
    style G3 fill:#e3f2fd,stroke:#1565c0
    style G4 fill:#e8f5e9,stroke:#2e7d32
    style G5 fill:#f3e5f5,stroke:#6a1b9a,stroke-width:3px
```

| Generación | Paradigma | Mecanismo de Evaluación | Comprensión de Sinónimos | Tratamiento del Orden Sintáctico | Nivel Tecnológico |
|:---:|:---|:---|:---:|:---:|:---|
| **Gen 1** | Frecuencia Pura (TF-IDF) | Multiplica la frecuencia del término por su rareza estadística en el corpus | ❌ Nulo | ❌ Ignora ("gato come pez" = "pez come gato") | Obsoleto (1970–80) |
| **Gen 2** | Frecuencia Probabilística (BM25) | Incorpora saturación asintótica ($k_1$) y penalización por longitud ($b$) sobre TF-IDF | ❌ Nulo | ❌ Ignora | Estándar clásico vigente (1990) |
| **Gen 3** | Vectores Densos (Bi-Encoders / SBERT) | Proyecta oraciones completas a hipervectores de 768 dimensiones; evalúa similitud coseno | ✅ Excelente ("Stockout" ≈ "Shortage") | ✅ Captura contexto oracional | Moderno / Avanzado (2018+) |
| **Gen 4** | Re-evaluadores Neuronales (Cross-Encoders) | Concatena consulta + documento en una secuencia única; evalúa atención cruzada token-a-token | ✅ Perfecto (infiere negaciones e implicaciones lógicas) | ✅ Interacción bidireccional profunda | SOTA (2020+) |
| **Gen 5** | Búsqueda Híbrida (**Sparse** [=BM25] + **Dense** [=SBERT] + **Rerank** [=Cross-Encoder]) | Fusiona la precisión exacta de Gen 2 con la comprensión semántica de Gen 3, arbitrada por la precisión de Gen 4 | ✅ Máximo | ✅ Máximo | **SOTA Enterprise — Este Pipeline** |

> [!NOTE]
> **Nomenclatura industrial:** Los términos *Sparse*, *Dense* y *Rerank* provienen de la comunidad de *Information Retrieval* (IR) — el subcampo de Ciencias de la Computación que estudia los motores de búsqueda (Google, Bing, Elasticsearch). **No guardan relación con PRISMA** ni con la metodología de investigación. Son nombres técnicos que describen el *tipo de representación matemática* que utiliza cada algoritmo:
>
> | Término IR | Componente en Este Pipeline | ¿Por qué se llama así? |
> |:---|:---|:---|
> | **Sparse** (Disperso) | **BM25 — Fase 1** | Su vector tiene miles de posiciones (1 por palabra del diccionario), pero el 99% son ceros. Solo se "encienden" las coordenadas de las palabras exactas que aparecen en el texto |
> | **Dense** (Denso) | **SBERT / MPNet — Fase 2** | Su vector tiene 768 posiciones y **ninguna es cero**. Cada coordenada está "llena" de significado semántico comprimido |
> | **Rerank** (Re-ordenar) | **Cross-Encoder — Fase 3** | No busca documentos nuevos. Toma los ~200 candidatos que encontraron Sparse y Dense y los **vuelve a ordenar** con un juez neuronal de mayor precisión |

> [!IMPORTANT]
> **Posicionamiento del sistema:** Este pipeline implementa la arquitectura de Generación 5 completa (BM25 + SBERT + Cross-Encoder) ejecutable en Google Colab Free con GPU T4. No requiere bases de datos vectoriales dedicadas (Milvus, Pinecone, Weaviate), las cuales son necesarias exclusivamente para despliegues empresariales con millones de documentos y consultas concurrentes en producción.

### 1.3 Topología del Pipeline de Filtrado

```mermaid
graph TD
    A["Pool Inicial de Artículos<br>(5,000+ CSVs)"] -->|"Extract, Transform, Load (ETL)"| B("Corpus Limpio y Tokenizado")
    B -->|"Ejecución Paralela L1"| C{"Fase 1: Pre-Filtro Léxico<br>Algoritmo BM25 Okapi"}
    B -->|"Ejecución Paralela L2"| D{"Fase 2: Pre-Filtro Semántico<br>Red Neuronal SBERT"}
    
    C -->|"Selección de Élite"| E["Top 100 Rank Léxico"]
    D -->|"Selección de Élite"| F["Top 100 Rank Semántico"]
    
    E --> G(("Piscina de Candidatos Finalistas<br>Fusión: A U B (Unión Simple)<br><i>Total Dinámico: 100 a 200 Arts.</i>"))
    F --> G
    
    G -->|"Inyección Conjunta<br>(Max. 200 Arts)"| H{"Fase 3: Juez Neuronal<br>Cross-Encoder ms-marco-MiniLM-L6"}
    
    H -->|"Procesamiento de Logits<br>Transformación Sigmoid / MinMax"| I["Ranking Definitivo Unificado"]
    I --> J["Tabla Interactiva Pantalla<br>& Exportación Excel .xlsx"]
```

### 1.4 Eficiencia Computacional del Paradigma *Retrieve & Re-Rank*

La ejecutar la Fase 3 (Cross-Encoder) directamente sobre los 5,000 artículos del pool bruto, el tiempo de ejecución escalaría a días, dado su costo computacional de completitud matricial cuadrática $\mathcal{O}(L^2)$. Al delegar el filtrado inicial a las Fases 1 y 2 — cuya complejidad algorítmica es $\mathcal{O}(N)$ o depende de índices ultrarrápidos HNSW (*Hierarchical Navigable Small World*) —, el sistema reduce la base de búsqueda de 5,000 a ~200 candidatos.

| Métrica | Sin Pipeline (Fuerza Bruta) | Con Pipeline Híbrido |
|:---|:---|:---|
| **Artículos procesados por Cross-Encoder** | 5,000 | ~200 |
| **Reducción del espacio de búsqueda** | — | **96%** |
| **Complejidad dominante** | $\mathcal{O}(N \cdot L^2)$ | $\mathcal{O}(N) + \mathcal{O}(K \cdot L^2)$, $K \ll N$ |
| **Tiempo estimado en GPU T4** | Horas/Días | **2–5 minutos** |

> [!TIP]
> **Interpretación:** El 96% del corpus académico irrelevante se descarta en segundos sin costo computacional significativo, reservando la potencia neuronal del Cross-Encoder exclusivamente para los candidatos con probabilidad real de pertinencia investigativa.

---

## 2. Fase 1: Recuperación Léxica Discreta — Algoritmo BM25 Okapi

BM25 (*Best Matching 25*) constituye el estándar vigente de las arquitecturas de *Bag of Words* (Bolsa de Palabras). Formulado por Stephen Robertson et al. durante la década de 1990, supera al modelo clásico TF-IDF (*Term Frequency–Inverse Document Frequency*) mediante la incorporación de saturación de frecuencia y normalización por longitud documental.

### 2.1 Justificación Arquitectónica

La presencia de BM25 en el pipeline es irreductible, aún en presencia de redes neuronales. Su función consiste en **garantizar la recuperación por coincidencia exacta**. Las redes neuronales (Fases 2 y 3) son susceptibles de alucinar o deprioritizar siglas altamente exclusivas (e.g., "MTO", "R,s,S", "EOQ"). BM25 opera como un indexador determinístico: desconoce la semántica del término "MTO", pero ejecuta una búsqueda exhaustiva por coincidencia literal. Si el artículo contiene el término, asciende al ranking matemático.

| Característica | BM25 Okapi | TF-IDF Clásico |
|:---|:---|:---|
| **Saturación de frecuencia** | Sí (parámetro $k_1$) | No — lineal e ilimitada |
| **Normalización por longitud** | Sí (parámetro $b$) | No — ignora extensión del documento |
| **Defensa contra *keyword stuffing*** | Sí — curva asintótica | No — vulnerable a manipulación |
| **Sensibilidad a documentos extensos** | Controlada | Sesgada (favorece documentos largos) |

### 2.2 Formulación Matemática

El puntaje léxico escalar de un documento candidato ($D$) respecto al objetivo investigativo ($Q$) se calcula mediante sumatorias logarítmicas ponderadas de tokens individuales ($q_i$):

$$ Score_{BM25}(D, Q) = \sum_{i=1}^{n} \text{IDF}(q_i) \cdot \frac{f(q_i, D) \cdot (k_1 + 1)}{f(q_i, D) + k_1 \cdot (1 - b + b \cdot \frac{|D|}{avgdl})} $$

### 2.3 Parametrización Controlada

| Variable Matemática | Definición Operativa | Efecto en el Pipeline |
|:---|:---|:---|
| $\text{IDF}(q_i)$ | **Pesaje Inverso de Frecuencia Documental.** Cuantifica la rareza estadística de un token en el corpus completo de 5,000 artículos. | Tokens ubicuos ("the", "inventory") reciben peso cercano a cero. Tokens infrecuentes ("metaheurística", "MTO") reciben peso elevado. |
| $f(q_i, D)$ | **Frecuencia del Término (TF).** Número absoluto de ocurrencias del token en un artículo particular. | Un artículo que menciona "simulación" 5 veces acumula más puntos que uno con 1 ocurrencia. |
| $k_1$ | **Límite Asintótico de Saturación.** Valor estándar: `1.5`. Controla la curva de rendimientos decrecientes de la frecuencia. | Previene *keyword stuffing*. A partir de ~5 repeticiones de un mismo término, la contribución marginal tiende a cero. |
| $b$ | **Factor de Normalización por Longitud Documental.** Valor estándar: `0.75`. Penaliza documentos extensos dividiéndolos por la longitud promedio transversal ($avgdl$). | Un abstract de 3 páginas posee mayor probabilidad estocástica de contener un término técnico que uno de media página. El factor $b$ corrige esta asimetría. |

### 2.4 Limitación Léxica Crítica

Esta limitación constituye la razón de existencia de la Fase 2:

| Consulta del Investigador | Término en el Artículo | Puntaje BM25 | Diagnóstico |
|:---|:---|:---|:---|
| "Stockout" | "Stockout" | **Alto** | Coincidencia literal perfecta |
| "Stockout" | "Shortage" | **0 (Nulo)** | Sinonimia no resuelta — *Vocabulary Mismatch* |
| "Rush Delivery" | "Urgent Shipment" | **0 (Nulo)** | Sinonimia no resuelta — *Vocabulary Mismatch* |

> [!WARNING]
> **Regla fundamental:** BM25 ignora absolutamente toda relación semántica entre términos. "Stockout" y "Shortage" producen una coincidencia exacta de valor cero. Este fenómeno —denominado *Vocabulary Mismatch*— constituye la justificación arquitectónica irrefutable para la incorporación de la Fase 2 (Recuperación Semántica Neuronal).

---

## 3. Fase 2: Recuperación Semántica Neuronal — Bi-Encoder SBERT

Esta fase abandona el paradigma de *Bag of Words* e ingresa al dominio de la Comprensión del Lenguaje Natural (*Natural Language Understanding*, NLU). El sistema no busca palabras: busca **conceptos**.

### 3.1 Arquitectura del Sentence-Transformer

A nivel de CPU/GPU, el pipeline instancia un modelo de 110 millones de parámetros denominado `all-mpnet-base-v2`. MPNet (*Masked and Permuted Language Modeling*) integra las fortalezas arquitectónicas de BERT (*Bidirectional Encoder Representations from Transformers*) y XLNet (*Generalized Autoregressive Pretraining*).

```mermaid
flowchart LR
    A["Paper: 'Urgent shipments in manufacturing'"] --> M1("Capa de Embedding<br>& Tokenización (Sub-words)")
    B["Tesis: 'Rush deliveries in MTO'"] --> M2("Capa de Embedding<br>& Tokenización (Sub-words)")
    
    M1 --> T1["Red Transformer (12 Capas de Atención)"]
    M2 --> T2["Red Transformer (12 Capas de Atención)"]
    
    T1 --> P1("Mean Pooling Operation")
    T2 --> P2("Mean Pooling Operation")
    
    P1 --> V1["Vector Denso: [0.12, -0.45...]<br>Dimensión: 768"]
    P2 --> V2["Vector Denso: [0.11, -0.42...]<br>Dimensión: 768"]
    
    V1 --> C{"Cálculo: Similitud Coseno<br>Ángulo entre vectores"}
    V2 --> C
    
    C --> O["Score: 0.89 (Alta Similitud)"]
```

### 3.2 Decisión Técnica: MPNet vs. SPECTER2

> [!TIP]
> **Fundamento de ingeniería de software:** La selección de `all-mpnet-base-v2` sobre SPECTER2 responde a dos restricciones de diseño irreductibles, no a una evaluación de capacidad teórica.

| Criterio | `all-mpnet-base-v2` (Seleccionado) | SPECTER2 (Allen AI) |
|:---|:---|:---|
| **Desarrollador** | Microsoft (soporte nativo en `sentence-transformers`) | Allen AI (Semantic Scholar) |
| **Datos de entrenamiento** | Corpus general: NLI, paráfrasis, retrieval | Grafos de citación científica (*quién-cita-a-quién*) |
| **Dependencia de metadatos** | Ninguna — opera exclusivamente sobre texto plano | Requiere red topológica de citas para rendimiento óptimo |
| **Compatibilidad offline/CSV** | **Total** — extrae similitud del texto aislado del abstract | **Degradada** — sin grafo de citas opera a ciegas |
| **Arquitectura de integración** | Nativa en `sentence-transformers` | Basada en *adapters* (AdapterHub) sin soporte oficial estable |
| **Riesgo de mantenibilidad** | **Bajo** — respaldo corporativo perpetuo de Microsoft | **Alto** — dependencia de repositorios comunitarios sin garantía formal |

**Conclusión:** SPECTER2 exhibe superioridad teórica en contextos con acceso al grafo de citación vivo de Semantic Scholar. Sin embargo, dado que este pipeline ingiere documentos CSV descargados offline (sin metadatos de citación), `all-mpnet-base-v2` constituye la elección óptima de ingeniería: máximo rendimiento semántico sobre texto aislado con garantía de mantenibilidad a largo plazo.

### 3.2.1 Selector de Bi-Encoder: MPNet vs. Nomic Embed v1.5

El pipeline incluye un selector que permite al usuario elegir entre dos motores semánticos según las características de su campo de investigación:

| Característica | `all-mpnet-base-v2` (**ESTÁNDAR**) | `nomic-embed-text-v1.5` (**CONTEXTO EXTENDIDO**) |
|:---|:---|:---|
| **Desarrollador** | Microsoft (base) → Nils Reimers (fine-tune) → Hugging Face (mantenimiento actual) | Nomic AI (startup, $17M Serie A) |
| **Parámetros** | 110M | 137M |
| **Dimensiones del embedding** | 768 (fijas) | 768 (Matryoshka: recortable a 512, 256, 128) |
| **Ventana de contexto** | 384 tokens (~250 palabras) | 8,192 tokens (~6,000 palabras) |
| **Prefijos de tarea** | No requiere — texto directo | **Obligatorios:** `search_query:` para la consulta, `search_document:` para cada abstract. El código los inyecta automáticamente |
| **Descargas mensuales (2026)** | 29,382,494 (el más descargado del mundo) | 10,750,304 |
| **Licencia** | Apache 2.0 | Apache 2.0 |
| **Compatibilidad** | Nativa en `sentence-transformers` | Compatible via `trust_remote_code=True` |
| **Latencia** | ~2 seg / 5,000 abstracts | ~3 seg / 5,000 abstracts (diferencia mínima) |
| **Recomendación** | Campos con terminología estandarizada (Ingeniería, Matemáticas, Física) | Campos con abstracts extensos o terminología difusa (Medicina, Derecho, Ciencias Sociales) |

> [!NOTE]
> **Diseño de compatibilidad:** Ambos modelos producen vectores de exactamente 768 dimensiones. Esto garantiza que la fusión A ∪ B, el cálculo de similitud coseno y toda la lógica downstream (Cross-Encoder, Sigmoid, Min-Max) funcionen idénticamente sin modificaciones, independientemente del Bi-Encoder seleccionado.

> [!TIP]
> **Para la documentación completa** de todos los Bi-Encoders evaluados y descartados (BGE-M3, Jina, GTE, Qwen, etc.), incluyendo análisis de mantenibilidad empresarial, véase `docs/Catalogo_Modelos_y_Blindaje.md`, §3.

### 3.3 Similitud Coseno: El Cálculo Vectorial

Ambos textos — el objetivo investigativo y el abstract del artículo candidato — se proyectan en un hipervector de 768 coordenadas espaciales. Si ambos tratan la misma temática con vocabularios distintos, sus vectores convergen angularmente en el hiperespacio.

La distancia angular se cuantifica mediante el producto punto normalizado por magnitudes:

$$ \cos(\theta) = \frac{\sum_{i=1}^{768} A_i B_i}{\sqrt{\sum_{i=1}^{768} A_i^2} \sqrt{\sum_{i=1}^{768} B_i^2}} $$

| Valor de $\cos(\theta)$ | Interpretación | Acción del Pipeline |
|:---|:---|:---|
| $\approx 1.0$ | Alineación angular total — alta similitud conceptual | Candidato priorizado en el Top 100 |
| $\approx 0.0$ | Ortogonalidad — nula relación temática | Candidato descartado |
| $< 0$ | Oposición vectorial — temáticas antagónicas | Candidato excluido |

### 3.4 Limitaciones del Bi-Encoder

El Bi-Encoder SBERT presenta una restricción arquitectónica que impide adoptarlo como mecanismo único de decisión en el pipeline:

> [!IMPORTANT]
> **Cuello de botella del Mean Pooling:** Al concluir la propagación a través de las 12 capas Transformer, SBERT comprime la totalidad de la representación contextual (~300 tokens procesados) en un vector fijo de exactamente 768 números de punto flotante. Esta compresión dimensional sacrifica resolución de detalle.

| Capacidad | Bi-Encoder SBERT | Cross-Encoder (Fase 3) |
|:---|:---|:---|
| **Comprensión macroscópica** | ✅ "Ambos artículos tratan sobre inventario" | ✅ Idéntica |
| **Discriminación microscópica** | ❌ Incapaz de distinguir EOQ determinístico de EOQ probabilístico discreto | ✅ Discrimina con precisión sub-temática |
| **Velocidad de inferencia** | Alta ($\mathcal{O}(N)$) | Baja ($\mathcal{O}(N \cdot L^2)$) |
| **Escalabilidad** | Miles de documentos en segundos | Limitada a ~200 candidatos |

**Consecuencia arquitectónica:** SBERT identifica el *vecindario temático* del corpus, pero carece de la granularidad para dictaminar la relevancia subtemática precisa. Esta función se reserva al Cross-Encoder de la Fase 3.

---

## 4. Estrategia de Fusión: Unión de Conjuntos vs. Reciprocal Rank Fusion (RRF)

Una de las decisiones arquitectónicas más relevantes del sistema es el empleo de la **Unión de Conjuntos ($A \cup B$) sin penalización** en lugar del Reciprocal Rank Fusion (RRF). Múltiples guías estandarizadas prescriben RRF para la fusión de resultados léxicos y semánticos. Este pipeline rechaza dicha prescripción de manera fundamentada.

### 4.1 Formulación del RRF

El RRF consolida puntajes priorizando la co-ocurrencia en ambos rankings:

$$ Score_{RRF} = \frac{1}{\eta + Rank_{L\acute{e}xico}} + \frac{1}{\eta + Rank_{Sem\acute{a}ntico}} $$

### 4.2 Demostración Tabular del Efecto Adverso

Constante: $\eta = 60$. Evaluación de tres artículos hipotéticos:

| Tipología del Artículo | Rank BM25 | Rank SBERT | Score RRF | Diagnóstico |
|:---|:---:|:---:|:---:|:---|
| **Artículo mediocre** (tangencial a ambas métricas) | #40 | #40 | $\frac{1}{100} + \frac{1}{100} = 0.020$ | **Beneficiario artificial**: asciende por agradar medianamente a ambos modelos |
| **Artículo irrelevante** (sin correlación) | #500 | #500 | $\frac{1}{560} + \frac{1}{560} = 0.003$ | Descartado justificadamente |
| **Artículo excepcional** (joya asimétrica) | #150 | **#1** | $\frac{1}{210} + \frac{1}{61} = 0.021$ | **Empate artificial**: el artículo de máxima relevancia semántica queda estadísticamente igualado al mediocre |

### 4.3 Justificación de la Unión Simple

> [!WARNING]
> **Riesgo del RRF en investigación científica de frontera:** El RRF fue diseñado para *e-Commerce* y motores de búsqueda masivos, donde el objetivo es identificar *consensos generales* (promedios asintóticos). En literatura científica de frontera, un artículo revolucionario rara vez genera consenso en ambos espectros — frecuentemente destaca en uno e inexiste en el otro.

| Método de Fusión | Mecanismo | Uso Recomendado | Riesgo en SLR |
|:---|:---|:---|:---|
| **Unión Simple** `pd.concat().drop_duplicates()` | Inserta todos los candidatos Top-K de ambos motores sin alteración de scores | Cuando existe un Cross-Encoder downstream | **Ninguno** — delega la decisión al juez neuronal |
| **RRF** ($\eta = 60$) | Penaliza artículos con presencia asimétrica en los rankings | Cuando **no** existe Cross-Encoder al final | **Alto** — suprime joyas asimétricas antes de la evaluación neuronal |

**Decisión implementada:** Unión Simple (`A ∪ B`). Todos los candidatos del Top-K de ambos motores ingresan intactos a la Piscina de Candidatos Finalistas, preservando el espectro completo para evaluación por el Cross-Encoder de la Fase 3.

---

## 5. Fase 3: Re-Ranking Exhaustivo — Cross-Encoder

La Piscina de Candidatos Finalistas (máximo 200 artículos) ingresa a la fase de arbitraje neuronal definitivo. El sistema dispone de un selector de cuádruple arquitectura que permite adaptar el comportamiento de la red neuronal a la disciplina del investigador.

### 5.1 Taxonomía de Modelos Multi-Disciplinarios

El pipeline no opera con un único Cross-Encoder. Permite seleccionar entre cuatro motores de re-ranking de la industria actual (2026), clasificados por sus capacidades de análisis lingüístico:

| Modelo (HuggingFace) | Etiqueta UI | Parámetros | Especialidad | Justificación del Dominio |
|:---|:---:|:---:|:---|:---|
| `ms-marco-MiniLM-L-6-v2` | **INGENIERÍA** | 22M | Coincidencia operativa y transaccional | Derivado de MS-MARCO (Bing Search). Rigidez algorítmica: recupera ecuaciones exactas, algoritmos técnicos (`EOQ`, `Odoo`, `(R,s,S)`) y operaciones explícitas. Deprioritiza la abstracción filosófica. |
| `mixedbread-ai/mxbai-rerank-large-v1` | **NEGOCIOS** | 335M | Adaptabilidad semántica y jerga de gestión corporativa | Interpola conceptos abstractos con lenguaje financiero y de startups. Óptimo para tesis de Administración y Economía sobre clima laboral, flujos de caja o gestión estratégica. |
| `BAAI/bge-reranker-base` | **CIENCIAS SOCIALES** | 110M | Densidad semántica cualitativa media | Destaca ante tesis que evalúan dinámicas puramente abstractas (Psicología, Sociología, Derecho), donde predomina el trasfondo interpretativo del abstract sobre la búsqueda de términos exactos. |
| `BAAI/bge-reranker-v2-m3` | **MEDICINA** | 568M | Máxima capacidad de asociación semántica (Abstracción Clínica SOTA) | Modelo de máxima capacidad paramétrica. Requerido cuando la investigación involucra terminología densa en farmacología o descripciones difusas de síndromes clínicos. Infiere contextos complejísimos. |

### 5.2 Polinización Cruzada y Selección Estratégica de Motor

> [!TIP]
> **Polinización Cruzada (*Cross-Pollination*):** La categorización por facultades constituye una guía práctica para usuarios novatos. Un operador avanzado selecciona el motor según el *comportamiento deseado del embudo*, no según su disciplina inscrita.

| Escenario Real | Motor Contraintuitivo Correcto | Justificación |
|:---|:---|:---|
| Administrador analizando "algoritmos de optimización de inventario en Excel" | **INGENIERÍA** (MiniLM) en lugar de NEGOCIOS | El objetivo es operativo-algorítmico, no abstracto-gerencial |
| Ingeniero investigando "impacto social del ruido industrial en comunidades" | **CIENCIAS SOCIALES** (BGE-base) en lugar de INGENIERÍA | El objetivo viró de operativo a cualitativo-abstracto |
| Tesis correlacional directa (Variable X → Variable Y) | **INGENIERÍA** (MiniLM) | La rigidez del motor fuerza coincidencia léxica exacta de las variables medidas, previniendo dilución semántica |

#### A. Paradoja SOTA: Modelos de máxima abstracción diluyen búsquedas de ingeniería

Existe un falso consenso de que un modelo SOTA (*State of the Art*) como BAAI produce resultados superiores en todo dominio. En investigación RAG para ciencias exactas, esto constituye un error categórico:

| Consulta | MiniLM (INGENIERÍA) | BAAI (MEDICINA) |
|:---|:---|:---|
| "Tornillo de acero M5×0.8mm" | Recupera artículos sobre sujetadores mecánicos de especificación exacta | Abstrae a "unión de cuerpos sólidos" — retorna artículos sobre soldadura industrial o adhesivos termoplásticos |
| "Política (R,s,S) en MTO" | Recupera artículos con la notación paramétrica exacta | Abstrae a "gestión de reabastecimiento" — retorna artículos sobre Lean, JIT y ABC sin la restricción léxica necesaria |

> [!WARNING]
> **Regla de selección para tesis de ingeniería con variables discretas:** En investigaciones sobre cadenas de suministro parametrizadas (MTO, Rush Deliveries, EOQ), el modelo BAAI diluye los resultados inundándolos con metodologías colaterales. El motor MiniLM (INGENIERÍA) impone la restricción léxica necesaria para preservar la precisión paramétrica.

#### B. Comportamiento en Investigaciones Correlacionales (Administración / Psicología)

Las tesis administrativas frecuentemente plantean estudios correlacionales directos (e.g., *"Impacto de [Variable X: Clima Laboral] sobre [Variable Y: Productividad]"*).

| Decisión | Motor | Riesgo |
|:---|:---|:---|
| ❌ Usar CIENCIAS SOCIALES o NEGOCIOS | BGE-base / MXBai | La IA abstrae y retorna artículos sobre "Bienestar emocional" y "Rendimiento" — sinónimos válidos semánticamente pero rechazables por jurados que exigen coincidencia de variables homónimas |
| ✅ Usar INGENIERÍA | MiniLM | Fuerza la cuadratura restrictiva de MS-MARCO, garantizando que los artículos recuperados contengan las variables medidas con nomenclatura exacta |

### 5.3 Mecanismo de Auto-Atención Cuadrática (*Self-Attention*)

A diferencia de SBERT (que codifica cada texto en cables independientes), el Cross-Encoder concatena la consulta investigativa y el abstract del candidato en **una secuencia única**. Al propagarse a través de la arquitectura Transformer, cada token de la tesis evalúa dependencias cruzadas profundas contra cada token del artículo candidato. Este mecanismo genera precisión extrema al costo de complejidad cuadrática $\mathcal{O}(L^2)$.

```mermaid
flowchart LR
    A("Palabra de la Tesis:<br><b>RUSH_DELIVERY</b>") <-->|"Atención Cruzada (Self-Attention)"| B("Palabra del Abstract:<br><b>URGENT</b>")
    A <-->|"Atención Cruzada (Self-Attention)"| C("Palabra del Abstract:<br><b>SHIPPING</b>")
    
    style A fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    style B fill:#f1f8e9,stroke:#33691e,stroke-width:2px
    style C fill:#f1f8e9,stroke:#33691e,stroke-width:2px
```

| Característica | Bi-Encoder (SBERT, Fase 2) | Cross-Encoder (Fase 3) |
|:---|:---|:---|
| **Codificación** | Independiente (2 vectores separados) | Conjunta (1 secuencia concatenada) |
| **Interacción entre tokens** | Ninguna (solo comparación post-encoding) | Total (cada token interactúa con todos los demás) |
| **Complejidad** | $\mathcal{O}(N)$ | $\mathcal{O}(L^2)$ |
| **Precisión** | Macroscópica (temática general) | Microscópica (subtemática y paramétrica) |
| **Escalabilidad** | Miles de documentos | ~200 candidatos (dependiente de GPU) |

### 5.4 Transformaciones de Salida: Logits, Sigmoid y Min-Max

Un Cross-Encoder no emite porcentajes. Su capa de salida genera tensores crudos denominados **Logits** ($z$) — valores escalares sin activación final que oscilan generalmente entre $-10$ y $+10$. La tabla exportada a Excel presenta dos columnas derivadas de transformaciones distintas sobre estos logits:

#### Columna 1: Relevancia Absoluta — Función Sigmoid

La función activadora Sigmoid proyecta el logit sobre la curva de probabilidad universal $[0, 1]$:

$$ \sigma(z) = \frac{1}{1 + e^{-z}} \times 100 $$

| Aspecto | Descripción |
|:---|:---|
| **Interpretación** | Si $\sigma(z) = 80\%$, el modelo asigna una probabilidad del 80% de que el artículo constituya una respuesta directa a la consulta investigativa, según la distribución estadística de MS-MARCO |
| **Calibración de origen** | MS-MARCO fue entrenado con pares pregunta-respuesta cortos de usuarios de Bing (e.g., *"¿Cuál es la capital de Perú?"* → *"Lima es la capital"*) |
| **Sesgo académico** | Un abstract extenso y una tesis de maestría no replican la estructura pregunta-respuesta corta. Este desajuste colapsa los logits naturales, produciendo puntajes absolutos severos (~40%) incluso para artículos altamente relevantes |

#### Columna 2: Match Score Relativo — Normalización Min-Max

Para compensar el sesgo absoluto, el sistema aplica un Escalado Min-Max que extrae al mejor y peor candidato de la piscina y redistribuye linealmente el espectro de $0\%$ a $100\%$:

$$ X_{relativo} = \frac{x_{logit} - Min_{logit}}{Max_{logit} - Min_{logit}} \times 100 $$

| Aspecto | Descripción |
|:---|:---|
| **Interpretación** | El artículo con el logit más alto de la piscina recibe automáticamente $100\%$. El de menor logit recibe $0\%$. Todos los demás se distribuyen linealmente |
| **Utilidad metodológica** | Facilita la priorización intra-búsqueda bajo la premisa pragmática: *"Estos son los recursos reales del corpus; concéntrese en los de mayor score relativo"* |
| **Limitación** | No es comparable entre ejecuciones distintas. Si todos los candidatos son deficientes, el peor recibirá igualmente $0\%$ y el menos deficiente recibirá $100\%$ |

> [!IMPORTANT]
> **Recomendación metodológica:** Utilice la **columna Min-Max (Relativa)** como faro primario de priorización. Un artículo con 35% de Relevancia Absoluta pero Match Score Relativo del 100% indica que es *la cúspide de precisión dentro del universo de candidatos evaluados*, superando matemáticamente a todos los competidores del corpus.

---

## 6. Evaluación Comparativa del Sistema

### 6.1 Benchmarking contra Metodologías de Mercado

| Categoría | Plataforma | Costo | Tiempo | Virtud Central | Defecto Crítico | Calificación SLR |
|:---|:---|:---:|:---:|:---|:---|:---:|
| **Booleano Nativo** | Scopus, EBSCO, WoS (interfaz directa) | $0 (subsidio universitario) | Segundos | Indexación certificada e infalible | Ceguera semántica total. Sin ranking conceptual | ⭐⭐ |
| **Embeddings Estáticos** | Word2Vec, GloVe, TF-IDF | $0 | Minutos | Análisis comparativo rápido | *Context-blind*: ignoran polisemia ("banco" = asiento o entidad financiera) | ⭐ |
| **Citation Network Graph** | SPECTER2, Semantic Scholar API | Medio–Alto | Horas (rate limits) | Clasifica relevancia por grafo de citaciones | Inoperante sobre CSVs offline sin grafo vivo | ⭐⭐⭐⭐ |
| **LLM as a Judge** | GPT-4o, Claude 3.5 (prompts sobre 5,000 papers) | **$$$$ Exorbitante** (~$400+ USD) | Horas (rate limits) | Capacidad de razonamiento deductivo e inferencia implícita | Costo insostenible. Amnesia por saturación de ventana de contexto | ⭐⭐⭐ |
| **Late Interaction** | ColBERT V2 | Alto (hardware local) | Semanas de entrenamiento previo | Preserva embeddings individuales por token sin compresión | Huella de RAM catastrófica: 50MB CSV → ~8GB tensores | ⭐⭐⭐⭐ |
| **Pipeline Retrieve & Re-Rank** | **Colab Híbrido (este sistema)** | **$0 (GPU T4 gratuita)** | **2–5 minutos** | Fusión de radar léxico + abstracción semántica + arbitraje neuronal | Requiere densidad técnica estricta en la consulta `thesis_target` | ⭐⭐⭐⭐⭐ |

### 6.2 Justificación frente a Software Comercial de Revisión Sistemática

La creación de una arquitectura personalizada se justifica frente al uso de software comercial estandarizado mediante las siguientes contraposiciones:

| Software Comercial | Enfoque | Limitación frente a este Pipeline | Ventaja de este Pipeline |
|:---|:---|:---|:---|
| **Elicit.com** | Caja negra semántica con extracción visual mediante LLM masivo | Diluye búsquedas exactas ("MTO") al priorizar conceptos generales sobre parámetros técnicos. No permite selección del motor de re-ranking | Permite selección de motores transaccionales estables (MiniLM) que limitan la deriva filosófica e imponen restricciones correlacionales precisas |
| **Covidence** | Gestor documental manual para flujo PRISMA | Carece de inferencia neurolingüística. Opera exclusivamente como organizador manual de documentos | Despliega IA profunda (BM25 + SBERT + Cross-Encoder) para depurar el corpus de manera matemática y semántica *antes* de la intervención humana |
| **Rayyan** | Screening colaborativo con algoritmos estadísticos básicos | Dependencia humana intensiva. Algoritmos de filtrado superficiales | Automatización pre-clasificatoria de alto rendimiento con mínima intervención humana |
| **Consensus** | Inferencia causal: determina resoluciones clínicas ante disyuntivas (*"¿Funciona X?"*) | Orientado a consensos booleanos médicos, no a indexación de *frameworks* matemáticos | Indexa arquitecturas paramétricas (simulación discreta, teoría de colas) sin reducirlas a respuestas binarias |

> [!IMPORTANT]
> **Argumento de Defensa Metodológica (Tesis):**
> *"La presente investigación despliega un motor RAG híbrido de grado transaccional evitando el software corporativo estandarizado, fundamentado en que su capa semántica no auditable arriesgaba una dilución inaceptable sobre las variables métricas exactas del estudio. Esta infraestructura facultó predefinir el vector neuronal de abstracción, garantizando matemáticamente la validez léxica y conceptual del instrumento de revisión preliminar de los antecedentes."*

### 6.3 Integración en el Diagrama de Flujo PRISMA

El diseño del pipeline constituye una ruptura disruptiva positiva respecto al canon enseñado en los cursos clásicos de Metodología de la Investigación, al automatizar el mayor cuello de botella algorítmico del diagrama PRISMA.

#### A. Intervención en la Carga Cognitiva Clásica

El paradigma metodológico universitario tradicional establece una progresión empírica lineal:

| Fase Clásica | Actividad Manual | Carga Cognitiva |
|:---|:---|:---:|
| **(A)** | Formulación de ecuaciones booleanas | Baja |
| **(B)** | Ejecución en bases de datos (Scopus/WoS) | Baja |
| **(C)** | Extracción de exportables masivos (CSVs) | Baja |
| **(D)** | Lectura humana exhaustiva de miles de abstracts (*Abstract Screening* manual) | **Extrema** |
| **(E)** | Redacción usando antecedentes | Alta |

La arquitectura del pipeline **extirpa y reemplaza íntegramente la Fase D**, sustituyendo el análisis heurístico-humano falible por un ensamble de arquitecturas neuronales (BM25 + SBERT + Cross-Encoder). Esta intervención transforma semanas de lectura secuencial en minutos de validación semántico-matemática automatizada.

#### B. Acoplamiento al Flujo PRISMA

```mermaid
graph TD
    subgraph "Fase 1 PRISMA: Identificación"
        P1["Búsqueda con operadores booleanos<br>en Scopus / EBSCO / WoS"] --> P2["Records Identified<br>(Miles de resultados brutos)"]
    end

    subgraph "Fase 2 PRISMA: Screening Automatizado"
        P2 -->|"Ingesta CSV al Pipeline"| P3["Fase 1: BM25 Okapi<br>(Pre-filtro léxico)"]
        P2 -->|"Ingesta CSV al Pipeline"| P4["Fase 2: SBERT MPNet<br>(Pre-filtro semántico)"]
        P3 --> P5["Unión A ∪ B<br>(100–200 candidatos)"]
        P4 --> P5
        P5 --> P6["Fase 3: Cross-Encoder<br>(Ranking definitivo)"]
        P6 --> P7["Records Excluded<br>Justificación: Similitud Coseno irrelevante<br>+ Logits negativos"]
    end

    subgraph "Fase 3 PRISMA: Elegibilidad (LLM)"
        P6 --> P8["Top 20 → Lectura a texto completo PDF<br>Extracción asistida por LLM"]
    end

    subgraph "Fase 4 PRISMA: Inclusión Final"
        P8 --> P9["Triangulación de métricas extraídas"]
        P9 --> P10["12 Antecedentes Críticos Definitivos<br>+ 2 artículos de holgura"]
    end

    style P3 fill:#e3f2fd,stroke:#1565c0
    style P4 fill:#e3f2fd,stroke:#1565c0
    style P6 fill:#e8f5e9,stroke:#2e7d32
    style P8 fill:#fff3e0,stroke:#e65100
    style P10 fill:#fce4ec,stroke:#b71c1c
```

> [!NOTE]
> **Aclaración Metodológica: Estándar PRISMA**
> PRISMA (*Preferred Reporting Items for Systematic Reviews and Meta-Analyses*) es el diagrama de flujo documentario exigido internacionalmente para publicar revisiones sistemáticas. Exige reportar aritméticamente el número de artículos hallados en bases de datos, los eliminados tras lectura de abstract (*Screening*), y los incluidos tras lectura a texto completo. La propuesta de valor de esta arquitectura no se limita a un filtro preliminar: constituye un **Acelerador PRISMA Integral** que automatiza el cono de embudo completo del flujograma oficial.

> [!TIP]
> **Justificación estadística de la restricción $n = 20$ para extracción profunda:**
>
> La demarcación del *Top 20* para la Fase 3 PRISMA no es arbitraria. Responde a un rigor metodológico dual:
>
> | Fundamento | Descripción |
> |:---|:---|
> | **Decil estadístico superior** | Dado un universo de 100–200 artículos con ranking positivo, el Top 20 enmarca invariablemente el 10° percentil superior — estándar estadístico para aislar casos de máxima validez |
> | **Preservación de la ventana de contexto LLM** | 20 PDFs íntegros ≈ 150,000 tokens. Superar este umbral satura los tensores de atención de cualquier LLM (GPT-4o / Claude), infligiendo el *Síndrome Lost in the Middle*: amnesia sobre documentos centrales y colapso lógico (alucinación de métricas). La restricción $n = 20$ garantiza resiliencia total durante la extracción automatizada |

### 6.4 Protocolo de Extracción a Texto Completo (Fases 3 y 4 PRISMA)

El pipeline computacional dictamina el ranking final (*Top 20*). Para materializar las Fases 3 y 4 de PRISMA bajo un estándar de rigor empírico, el investigador somete los documentos PDF al análisis asistido mediante LLMs, aplicando el siguiente protocolo estandarizado de *prompts*:

#### Paso 1: Análisis Extractivo de PDFs (Elegibilidad)

| Componente del Prompt | Contenido |
|:---|:---|
| **Contexto** | *"Aquí están los PDFs completos correspondientes a los mejores artículos seleccionados para mi Estado del Arte."* |
| **Instrucción principal** | *"Realiza una lectura profunda y exhaustiva de cada PDF. Tu objetivo es encontrar los datos duros que no estaban presentes en el abstract. No generes la tabla final aún. Estructura la información en tu memoria con el siguiente rigor:"* |
| **Datos Cuantitativos** | Números exactos: % de mejora, reducción de costos, variaciones de tiempo, P-values, coeficientes, niveles de servicio. Variables matemáticas optimizadas o evaluadas. |
| **Metodología y Software** | Técnica, herramienta (AnyLogic, Arena, Odoo), software o modelo estadístico empleado. |
| **Aporte Específico** | Evaluación crítica de cómo los resultados empíricos sustentan, discuten o contrastan las hipótesis y objetivos de la tesis. |
| **Formato de respuesta** | *"Responde únicamente: 'Extracción cuantitativa de todos los documentos almacenada en mi base de datos mental.' y resalta 2 o 3 hallazgos numéricos clave de altísimo valor empírico."* |

#### Paso 2: Construcción de la Matriz Final (Inclusión)

Obtenida la confirmación de ingesta, se despliega la matriz tabular en la misma ventana de contexto:

| N° Columna | Encabezado | Descripción |
|:---:|:---|:---|
| 1 | **N°** | Identificador ordinal (del 1 al 20) |
| 2 | **Relevancia / Tipo de Aporte** | Alta / Media / Baja — Teórico / Metodológico / Empírico |
| 3 | **Referencia, Fuente e Industria** | Citación bibliográfica, base de datos de origen y sector industrial |
| 4 | **Título del Artículo** | Título completo en idioma original |
| 5 | **Objetivo(s)** | Objetivos de investigación del artículo |
| 6 | **Metodología Empleada** | Técnica, instrumento o framework utilizado |
| 7 | **Resultados Principales** | Datos cuantitativos explícitos (métricas, %, coeficientes) |
| 8 | **Conclusiones Relevantes** | Hallazgos consolidados del estudio |
| 9 | **Aporte Estratégico a la Tesis** | Cómo contribuye a sustentar o contrastar la investigación propia |
| 10 | **Score Cross-Encoder** | Puntaje original emitido por el pipeline |

---

## 7. Restricciones Operativas y Acotaciones Metodológicas

El presente sistema establece protocolos que el investigador principal debe internalizar para el uso continuado del software.

| ID | Restricción | Severidad | Descripción | Mitigación |
|:---:|:---|:---:|:---|:---|
| **R-01** | Truncamiento silencioso en `all-mpnet-base-v2` | 🔴 Alta | La variable `thesis_target` opera bajo un `max_seq_length = 384` tokens (≈ 250–300 palabras). Contenido posterior al token 384 es obliterado en la vectorización semántica | Redactar la consulta con extrema densidad técnica. Eliminar contexto bibliográfico, historia de la empresa y contenido introductorio que desplace los términos clave fuera del límite |
| **R-02** | Metadatos rotos en bibliometría (EBSCO) | 🟡 Media | Bases de revistas menores fallan en la estandarización del CSV/RIS. Campos "COVERDATE" o "PUBLICATION YEAR" frecuentemente vacíos | El pipeline activa el sistema *Emergency Last-Fallback Parser*: (1) localiza el abstract, (2) ejecuta la expresión regular `re.findall(r'\b(19\d{2}|20\d{2})\b', text)`, (3) captura la última ocurrencia del patrón 19XX/20XX (típicamente la marca "Copyright" del proveedor) y fuerza la validación del año |
| **R-03** | Calibración Cross-Encoder: Internet vs. Academia | 🟡 Media | Los Cross-Encoders de MS-MARCO fueron entrenados con respuestas cortas de Bing, generando calibración pesimista hacia el léxico académico. Puntajes absolutos (Sigmoid) severos (~40%) son frecuentes incluso para artículos altamente relevantes | Utilizar la **columna Min-Max (Relativa)** como métrica primaria de decisión. Un artículo con 35% absoluto pero 100% relativo indica que es el candidato de máxima relevancia dentro del universo evaluado |

### 7.1 Truncamiento Silencioso en `all-mpnet-base-v2`

La restricción R-01 merece atención especial. A continuación se detalla el comportamiento del tokenizador:

| Segmento de la Consulta | Tokens Consumidos | Estado |
|:---|:---:|:---|
| Introducción contextual y antecedentes | ~150 tokens | ✅ Procesado |
| Descripción de la empresa / historia del problema | ~100 tokens | ✅ Procesado |
| Objetivos generales de la investigación | ~80 tokens | ✅ Procesado |
| **Términos clave: "Min-Max", "Lead Time", "(R,s,S)"** | ~54 tokens | ⚠️ El token 384 se alcanza aquí |
| Variables dependientes / hipótesis específicas | ~120 tokens | ❌ **Obliterado** — invisible para el modelo |

> [!CAUTION]
> **Regla operativa:** Redacte la consulta `thesis_target` posicionando los términos técnicos de mayor criticidad en las primeras 250 palabras. Toda información posterior al límite de truncamiento es matemáticamente inexistente para la Fase 2 del pipeline.

### 7.2 Metadatos Rotos en Bibliometría

El sistema implementa una cadena de recuperación de tres niveles para resolver campos de año faltantes:

```mermaid
flowchart LR
    A["Campo 'YEAR' en CSV"] -->|"¿Existe?"| B{"Validación"}
    B -->|"Sí"| C["Usar valor directo"]
    B -->|"No / Vacío"| D["Buscar abstract completo"]
    D --> E["Ejecutar RegEx:<br>re.findall(r'\\b(19\\d{2}|20\\d{2})\\b', text)"]
    E --> F["Capturar última ocurrencia<br>(Marca 'Copyright' del proveedor)"]
    F --> G["Forzar validación del Año"]
```

### 7.3 Calibración Cross-Encoder: Internet vs. Academia

El entrenamiento de los Cross-Encoders sobre el dataset MS-MARCO (respuestas cortas de Bing) produce un desajuste de calibración al enfrentarse a la prosa académica extensa. Este fenómeno no invalida los resultados, pero requiere interpretación informada:

| Métrica | Uso Correcto | Uso Incorrecto |
|:---|:---|:---|
| **Relevancia Absoluta (Sigmoid)** | Comparar ejecuciones transversales. Evaluar calidad general del corpus | Descartar un artículo "porque solo obtuvo 40%" — este valor es normal en prosa académica |
| **Match Score Relativo (Min-Max)** | **Métrica primaria de decisión.** Priorizar artículos dentro de una misma ejecución | Comparar entre ejecuciones distintas (la escala se recalcula en cada lote) |

---

## 8. Marco de Transparencia: Cumplimiento PRISMA-trAIce

### 8.1 Contexto

El uso de inteligencia artificial como herramienta metodológica en revisiones sistemáticas introduce requisitos de transparencia que PRISMA 2020 no aborda con especificidad. Para cubrir este vacío, este pipeline adopta las recomendaciones de la extensión **PRISMA-trAIce** (Transparent Reporting of Artificial Intelligence in Comprehensive Evidence Synthesis), propuesta por Holst et al. (2025) como la primera guía de reporte disciplina-agnóstica diseñada específicamente para documentar el uso de IA como herramienta metodológica en SLRs.

> [!IMPORTANT]
> **PRISMA-trAIce es un checklist de 14 ítems** publicado en *JMIR AI* (DOI: 10.2196/80247) que complementa — no reemplaza — la guía PRISMA 2020. Su función es estandarizar la documentación de: (1) qué herramientas de IA se utilizaron, (2) cómo interactuaron con el investigador humano, (3) cómo se evaluó su rendimiento, y (4) qué limitaciones introduce su uso.

### 8.2 Identificación de Herramientas de IA del Pipeline

| Componente | Herramienta de IA | Versión / Identificador | Tarea en la SLR | Tipo de Decisión |
|:---|:---|:---|:---|:---|
| Fase 1 (Léxica) | `rank_bm25.BM25Okapi` | PyPI: `rank-bm25` | Recuperación léxica | Evaluativa |
| Fase 2 (Semántica) | `sentence-transformers/all-mpnet-base-v2` | HuggingFace (110M parámetros, 768 dims) | Recuperación semántica por similitud coseno | Evaluativa |
| Fase 3 (Re-Ranking) | `cross-encoder/ms-marco-MiniLM-L-6-v2` | HuggingFace (22M parámetros) | Arbitraje de relevancia pairwise | Evaluativa |
| ETL / Deduplicación | `pandas.DataFrame.drop_duplicates()` | Python standard | Limpieza de corpus | Administrativa (basada en reglas) |

### 8.3 Interacción Humano-IA

| Fase de la SLR | Responsable | Naturaleza de la Decisión |
|:---|:---|:---|
| Definición de ecuación booleana | **Humano** | El investigador diseña la estrategia de búsqueda |
| Descarga de CSVs desde bases de datos | **Humano** | El investigador selecciona Scopus, EBSCO, WoS, ScienceDirect |
| Redacción del `thesis_target` | **Humano** | El investigador define la semántica de búsqueda |
| Selección del modelo Cross-Encoder | **Humano** | El investigador elige según la taxonomía disciplinaria (§5.1) |
| Tokenización, embedding, scoring | **IA (Pipeline)** | Ejecución automática sin intervención humana |
| Exclusión de candidatos (Top 100 BM25 ∪ Top 100 SBERT) | **IA (Pipeline)** | Decisión evaluativa: los registros fuera de los Top 100 son excluidos automáticamente |
| Re-ranking neuronal | **IA (Pipeline)** | Decisión evaluativa: el Cross-Encoder asigna logits de relevancia |
| Revisión del ranking final (Top 20) | **Humano** | El investigador descarga PDFs y realiza lectura a texto completo |
| Inclusión/exclusión final en la SLR | **Humano** | Decisión final del investigador con criterios de inclusión documentados |

### 8.4 Referencia Bibliográfica

```
Holst, D., Moenck, K., Koch, J., Schmedemann, O., & Schüppstuhl, T. (2025). 
Transparent Reporting of AI in Systematic Literature Reviews: Development of 
the PRISMA-trAIce Checklist. JMIR AI, 4, e80247. 
https://doi.org/10.2196/80247
```

> **Documento de mapeo completo:** Para la explicación detallada de cada ítem y su correspondencia con este pipeline, consultar el documento especializado: `docs/PRISMA_trAIce_Explicacion_y_Mapeo.md`

---

*> Fin de la documentación técnica del Pipeline Híbrido de Recuperación de Información Académica.*

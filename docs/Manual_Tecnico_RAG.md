# Manual Técnico Exhaustivo: Pipeline Híbrido de Recuperación de Información Académica (State of the Art)

Este documento detalla el principio de funcionamiento, formulación matemática, configuración de hiperparámetros, limitaciones y la arquitectura algorítmica del pipeline de búsqueda híbrida *Retrieve & Re-Rank* implementado en Google Colab. Diseñado inicialmente para la extracción y depuración del "Estado del Arte" en trabajos de tesis orientados a ciencias puras, logísticas e ingenierías (Bajo metodologías como PRISMA).

---

## 1. Resumen Ejecutivo y Arquitectura del Sistema (RAG Básico)

El pipeline aborda un problema crítico en la Revisión Sistemática de Literatura (SLR): las bases de datos académicas (Scopus, EBSCO, IEEE) dependen de motores de indexación invertida (Motores Booleanos) que exigen del investigador la creación de interminables y a menudo falibles cadenas de bloques lógicos (`AND`, `OR`, `NOT`). Esto provoca:
1.  **Falsos Positivos (Ruido):** Artículos irrelevantes atrapados por homonimia.
2.  **Falsos Negativos (Silencio):** Artículos capitales ignorados porque el autor empleó un sinónimo no previsto por el investigador.

Para resolver esto, el sistema utiliza una arquitectura algorítmica de **"Embudo de Tres Fases"**. Esta arquitectura imita la topología utilizada en los motores de búsqueda industriales actuales (ej. Bing Search, Google AI, Amazon Product Search).

> [!NOTE]
> **Sobre los Gráficos:** Para que los diagramas de este archivo se visualicen gráficamente en VS Code, debes instalar la extensión gratuita **"Markdown Preview Mermaid Support"** o **"Markdown Preview Enhanced"**. De lo contrario, solo verás el código fuente subyacente.

### 1.1 Topología de Inteligencia Artificial: Pipeline de Filtrado

```mermaid
graph TD
    A["Pool Inicial de Artículos<br>(5,000+ CSVs)"] -->|"Extract, Transform, Load (ETL)"| B("Corpus Limpio y Tokenizado")
    B -->|"Ejecución Paralela L1"| C{"Fase 1: Pre-Filtro Léxico<br>Algoritmo BM25 Okapi"}
    B -->|"Ejecución Paralela L2"| D{"Fase 2: Pre-Filtro Semántico<br>Red Neuronal SBERT"}
    
    C -->|"Selección de Élite"| E["Top 100 Rank Léxico"]
    D -->|"Selección de Élite"| F["Top 100 Rank Semántico"]
    
    E --> G(("Piscina de Candidatos Finalistas<br>Fusión: A U B (Unión Simple)<br><i>Total Dinámico: 100 a 200 Arts.</i>"))
    F --> G
    
    G -->|"Inyección Conjunta<br>(Max. 200 Arts)"| H{"Fase 3: Juez Cuántico Neuronal<br>Cross-Encoder ms-marco-MiniLM-L6"}
    
    H -->|"Procesamiento de Logits<br>Transformación Sigmoid / MinMax"| I["Ranking Definitivo Unificado"]
    I --> J["Tabla Interactiva Pantalla<br>& Exportación Excel .xlsx"]
```

**Beneficio Económico Computacional (El concepto de Retrieve & Re-Rank):**
Si computáramos la Fase 3 (Cross-Encoder) directamente sobre los 5,000 papers, el tiempo de ejecución tomaría días, debido a su completitud matricial cuadrática $\mathcal{O}(L^2)$. Al delegar el levantamiento pesado a la Fase 1 y 2 (cuya Big O Notation es $\mathcal{O}(N)$ o depende de índices ultra-rápidos HNSW), se reduce la base de búsqueda de 5,000 a solo ~200 candidatos. **El 96% de la "basura" académica es incinerada en segundos sin costo.**

---

## 2. Fase 1: Recuperación Léxica Discreta (Algoritmo BM25 Okapi)

El BM25 (Best Matching 25) es el estado del arte y emperador indiscutido de las arquitecturas de *Bag of Words* (Bolsa de palabras). Creado por Stephen Robertson en la década de 1990, supera drásticamente al anticuado TF-IDF (Term Frequency-Inverse Document Frequency).

### 2.1 Justificación Arquitectónica
Aunque tengamos redes neuronales, el BM25 es imposible de retirar del pipeline. Su trabajo es **garantizar la memoria exacta**. Las redes neuronales (Fase 2 y 3) pueden alucinar o ignorar siglas altamente exclusivas (como "MTO" o "R,s,S"). El BM25 es un sabueso ciego: no sabe qué significa "MTO", solo sabe que usted lo ordenó buscar. Si el paper lo tiene, entra al top matemático.

### 2.2 Modelado Matemático de Penalizaciones y Fricción

El puntaje léxico escalar de un Documento candidato ($D$) respecto al Objetivo Investigativo ($Q$) se cálcula mediante sumatorias logarítmicas de tokens individuales ($q_i$):

$$ Score_{BM25}(D, Q) = \sum_{i=1}^{n} \text{IDF}(q_i) \cdot \frac{f(q_i, D) \cdot (k_1 + 1)}{f(q_i, D) + k_1 \cdot (1 - b + b \cdot \frac{|D|}{avgdl})} $$

### 2.3 Desglose de Parámetros Controlados

| Variable Matemática | Conceptualización Práctica para la Tesis | Efecto en el Pipeline |
| :--- | :--- | :--- |
| $\text{IDF}(q_i)$ | **Pesaje Inverso de Frecuencia:** Calcula qué tan "rara" es una palabra en la base de datos de 5,000 papers. | A la palabra "The" o "Inventory" se le adjudica valor casi 0. A la palabra "metaheurística" o "MTO" se le adjudica valor inmenso. |
| $f(q_i, D)$ | **Frecuencia del Término (TF):** Número absoluto de veces que la jerga técnica aparece en un paper particular. | Si un paper menciona "simulación" 5 veces, sumará más puntos que uno que lo menciona 1 vez. |
| $k_1$ | **Límite Asintótico de Saturación:** Fomenta la curva de saturación. Suele tener un estándar de `1.5`. | Previene el *Keyword Stuffing*. Si alguien repite "Simulación" 50 veces seguidas, matemáticamente los puntos dejan de sumar rápido a partir del impacto 5, evitando trampas. |
| $b$ | **Penalización por Verborrea (Normalización de Longitud):** Estándar de la industria en `0.75`. | Evita injusticias matemáticas. Un abstract de 3 páginas tendrá más chances aleatorias de mencionar una palabra técnica que un abstract directo de media página. El factor divide por el promedio transversal de longitudes ($avgdl$), castigando éticamente textos sobre-extendidos. |

**Limitación Fatal del Léxico (La razón de existir de la Fase 2):**
Su *Mismatch Vocabulario*. `Stockout` vs `Shortage`. Con BM25 el match es nulo (0 rotundo).

---

## 3. Fase 2: Recuperación Semántica Neuronal (Bi-Encoder SBERT)

Esta fase abandona la "Bolsa de Palabras" y entra en la "Era del Comprensión del Lenguaje Natural" (NLU). No busca palabras. Busca **Conceptos**.

### 3.1 Arquitectura del Sentence-Transformer (MPNet vs SPECTER2)

A nivel de CPU/GPU, el pipeline arranca un modelo de 110 millones de parámetros llamado `all-mpnet-base-v2`. MPNet (*Masked Permuted Language Modeling*) heredó lo mejor de BERT y de XLNet. 

> [!TIP]
> **Decisión Técnica (MPNet vs SPECTER2):** El mundo computacional adora el modelo académico puro *SPECTER2* (entrenado estrictamente con papers y citas de Semantic Scholar). Sin embargo, nosotros decidimos implementar `all-mpnet-base-v2`. ¿Las dos razones?
> 1. **El Entorno Offline:** SPECTER2 es brillante porque usa el grafo de *"quién cita a quién"* para entender similitudes. Pero al alimentarse nuestro pipeline de un documento CSV plano descargado offline, SPECTER2 se queda ciego. En cambio, **MPNet es un devorador semántico aislado**: le basta con leer el texto vacío del abstract para destilar la matemática perfecta.
> 2. **Soporte Nativo (Arquitectura vs Adaptadores):** La familia `all-mpnet-base` fue desarrollada directamente por **Microsoft** y tiene soporte nativo e inviolable en la librería `sentence-transformers`. En cambio, SPECTER2 fue diseñado bajo una arquitectura de "adapters" independientes. Para cargarlo en Colab, normalmente se recurre a repositorios de código abierto de terceros sin respaldo formal, lo que genera una pesadilla de mantenibilidad a largo plazo. Elegimos la robustez de Microsoft para evitar que tu código se rompa en el futuro.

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

### 3.2 El Cálculo Vectorial Coseno

Ambos textos (El Target Investigativo y el Paper) son reducidos biológicamente a un hiper-vector con 768 coordenadas espaciales. Si ambos tratan de lo mismo pero usan idiomas o palabras distintas, matemáticamente las coordenadas se traslapan. 

Medimos la distancia angular en la hiperesfera mediante su Producto Punto dividido por sus magnitudes:
$$ \cos(\theta) = \frac{\sum_{i=1}^{768} A_i B_i}{\sqrt{\sum_{i=1}^{768} A_i^2} \sqrt{\sum_{i=1}^{768} B_i^2}} $$

### 3.3 Limitaciones Insuperables del Bi-Encoder
¿Por qué SBERT no puede ser el algoritmo final definitivo si es tan inteligente?
Por el cuello de botella del *Mean Pooling*. Al final de la arquitectura, SBERT "aplasta" las 300 palabras procesadas en una caja pequeña pre-definida de exactamente 768 números flotantes.
Esta asfixia matemática hace que el SBERT pierda detalle profundo. Entiende la temática macroscópica ("Ambos papers son de inventario"), pero se pierde en la minucia ("El paper A es sobre EOQ determinístico, el B es probabilístico discreto"). 

---

## 4. Estrategia de Choque: Por qué se descartó el Reciprocal Rank Fusion (RRF)

Una de las decisiones arquitectónicas más transgresoras de este código en específico es la **Unión de Conjuntos (A ∪ B) Sin Penalidad**. Muchas guías estandarizadas claman que se debe aplicar el método RRF al fusionar vectores y texto léxico. Aquí destrozamos esa idea por ser nociva para Ciencias Duras.

El RRF consolida scores priorizando la co-ocurrencia:
$$ Score_{RRF} = \frac{1}{\eta + Rank_{Léxico}} + \frac{1}{\eta + Rank_{Semántico}} $$

### Análisis Tabular de la Ruina RRF en la Investigación

Supóngase constantes $\eta = 60$. Revisemos 3 papers encontrados:

| Tipo de Paper | Rank Lexical (BM25) | Rank Semántico (SBERT) | Puntaje Final RRF | Diagnóstico RRF |
| :--- | :--- | :--- | :--- | :--- |
| **Paper Mediocre (Genérico)** | \# 40 | \# 40 | $\frac{1}{100} + \frac{1}{100} = 0.020$ | **Vencedor Artificial.** Gana porque agrada medianamente a ambos modelos. |
| **Pila de Basura Literaria** | \# 500 (Ignorado) | \# 500 (Ignorado) | $\frac{1}{560} + \frac{1}{560} = 0.003$ | Vencido Justamente. |
| **Joya Asimétrica ("El Santo Grial")** | \# 150 (Falla por palabras atípicas) | **\# 1 (Match conceptual perfecto)** | $\frac{1}{210} + \frac{1}{61} = 0.021$ | **Empate Técnico.** El RRF ahogó matemáticamente al paper rey por culpa del BM25 ciego. |

> [!WARNING]
> El RRF está diseñado para el comercio electrónico (e-Commerce) para buscar en bases de datos masivas buscando "Consensos Generales" (Promedios asintóticos). En literatura de frontera científica, un paper Revolucionario raramente genera consenso inicial. **Al usar Unión Simple `pd.concat().drop_duplicates()`**, el pipeline inserta a todos en la Piscina Final sin matarlos por un "mal comportamiento" en uno de los dos espectros, pasando el balón entero a la Fase 3.

---

## 5. Fase 3: Re-Ranking Exhaustivo (La Matriz del Cross-Encoder)

Llegamos a la piscina suprema (200 Artículos máximos). Aquí el Juez Supremo arranca. El sistema cuenta con un selector de cuádruple arquitectura iterativa que permite adaptar matemáticamente la red neuronal a la carrera o disciplina del investigador.

### 5.1 Taxonomía de Arquitecturas Multi-Disciplinarias (Cross-Encoders)

El script de Google Colab no opera bajo un solo "Cross-Encoder", sino que permite seleccionar entre cuatro motores de la industria actual (2026), clasificados estrictamente por sus capacidades de análisis de lenguaje:

| Modelo (HuggingFace) | Etiqueta en UI | Especialidad Computacional | Justificación del Dominio de Uso |
| :--- | :--- | :--- | :--- |
| `ms-marco-MiniLM-L-6-v2` | INGENIERÍA | Alta coincidencia operativa y transaccional | Creado a partir de MS-MARCO (Bing Search). Este motor actúa casi como un "Buscador de Google Avanzado". Es implacable buscando ecuaciones exactas, algoritmos técnicos (`EOQ`, `Odoo`, `(R,s,S)`) y operaciones explícitas. Ignora la filosofía cualitativa en favor del resultado numérico/operativo. |
| `mixedbread-ai/mxbai-rerank-large-v1` | NEGOCIOS | Adaptabilidad semántica general y jerga de gestión corporativa | Interpola increíblemente bien tanto conceptos abstractos como lenguaje financiero y de startups, ideal para tesistas de Administración y Economía investigando clima laboral o flujos de caja. |
| `BAAI/bge-reranker-base` | CIENCIAS SOCIALES | Densidad semántica cualitativa media | Destaca ante tesis que evalúan dinámicas puramente abstractas (Psicología Sociología, Derecho), donde lo que importa es el trasfondo interpretativo global del Abstract, no buscar palabras exactas, mitigando el sobre-peso numérico. |
| `BAAI/bge-reranker-v2-m3` | MEDICINA | Máxima capacidad de asociación semántica (Abstracción Clínica SOTA) | La joya de la corona mundial. Requerido cuando la investigación incluye terminología densa en farmacología o descripciones extremadamente difusas de síndromes. Logra relacionar un cuadro general con patologías directas asumiendo contextos complejísimos. |

> [!TIP]
> **Polinización Cruzada (Cross-Pollination):** La categorización por Facultades es eminentemente práctica para guiar a usuarios novatos empíricamente en el Selector UI. Sin embargo, un experto como un Arquitecto de Datos asume la polinización cruzada:
> *   Un Administrador buscando "algoritmos precisos de Excel para gestión" usará el Motor de **Ingeniería** en lugar del suyo.
> *   Un Ingeniero que quiera encontrar papers sobre el "impacto social del ruido de sus máquinas en pueblos" usará el de **Ciencias Sociales**, porque su objetivo viró de operativo a abstracto-cualitativo. Elija la mente de la red según el comportamiento que desee que adquiera su embudo, no estrictamente por el carnet de su facultad.

#### A. La Paradoja de la IA: Por qué los modelos "SOTA" diluyen búsquedas de Ingeniería
Existe un falso consenso de que un modelo SOTA (State of the Art) como BAAI siempre será superior. Esto es un error categórico en investigación RAG.
*   **La Analogía de la Ferretería:** Si le pides a MiniLM (Ingeniería) un *"Tornillo de 5.2mm"*, el modelo es algorítmicamente rígido; te traerá exactamente un clavo de esa medida. Si le pides lo mismo a BAAI, la IA abstrae el significado ("El usuario quiere unir dos bloques sólidos") y podría traerte resultados sobre *"Soldadura industrial"* o *"Pegamento termoplástico"*. En Filosofía, traer soldadura cuando piden tornillos es brillante (capacidad de interrelación). En Ingeniería, es desastroso.
*   Por tanto, en tesis sobre cadenas de suministro discretas (MTO, Rush Deliveries), el uso de BAAI diluye drásticamente el resultado inundándolo con metodologías como "Lean", "JIT" o "ABC", perdiendo la restricción léxica necesaria.

#### B. Comportamiento en Investigaciones Correlacionales (Administración/Psicología)
Las tesis administrativas se enfrentan frecuentemente a estudios correlacionales directos (Ej. *"Impacto de la **[Variable X: Clima Laboral]** sobre la **[Variable Y: Productividad]**"*).
*   En este marco lógico estricto, el alumno **no debe** usar el modelo de Ciencias Sociales ni de Negocios, por muy paradójico que suene. Si lo hace, la IA SOTA intentará traer papers sobre *"Bienestar emocional"* y *"Rendimiento"*. Aunque parezcan sinónimos, los jurados de tesis rechazarán el paper por no medir métricas homónimas exactas. 
*   **Decisión Metodológica:** Para tesis que demandan obligatoriamente la presencia exacta de dos variables, deben rotar la UI a la opción **"INGENIERÍA"** (MiniLM) para forzar la cuadratura restrictiva de la base de datos de Bing, ignorando cualquier derivado filosófico.

### 5.2 Fricción de Auto-Atención Múltiple Cuadrática (Self-Attention)

Mientras SBERT codificaba en 2 cables separados, el Cross-Encoder toma las palabras de la Tesis y el paper y **los une en un solo hilo inmenso**. Al correr a través de la arquitectura Transformer, cada palabra en la tesis se "mira a los ojos" con cada palabra en el artículo candidato, evaluando dependencias cruzadas profundas. Complejidad y precisión masiva y aberrante al costo de requerir inmenso poder GPU.

```mermaid
flowchart LR
    A("Palabra de la Tesis:<br><b>RUSH_DELIVERY</b>") <-->|"Atención Cruzada (Self-Attention)"| B("Palabra del Abstract:<br><b>URGENT</b>")
    A <-->|"Atención Cruzada (Self-Attention)"| C("Palabra del Abstract:<br><b>SHIPPING</b>")
    
    style A fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    style B fill:#f1f8e9,stroke:#33691e,stroke-width:2px
    style C fill:#f1f8e9,stroke:#33691e,stroke-width:2px
```

### 5.3 Topología Matemática de los Thresholds y Transformaciones de Salida

Un Cross-Encoder no da porcentajes, escupe tensores crudos llamados **Logits** ($z$) tras pasar por una neurona lineal sin activación final. Estos orbitan entre `-10` y `+10`.

Las dos ramificaciones que genera tu Excel son producto de conversiones de activaciones logarítmicas:

#### Columna: Relevancia Absoluta (A través de la Función Activadora Sigmoide)
Trata de someter al logit a la curva de saturación de probabilidad universal:

$$ \sigma(z) = \frac{1}{1 + e^{-z}} \times 100 $$
*   *Significado:* Si el output es 80%, la IA cree teóricamente que hay 80% de probabilidades de que, estadísticamente hablando dentro del mundo de Microsoft MARCO (Internet), tu paper sea una redacción exacta para la tesis.
*   *Problema Crítico Académico:* Los modelos MS-MARCO se entrenan para responder preguntas cortas de usuarios de Bing (Ej. *¿Cuál es la capital de Perú? -> Lima es la capital*). Un Abstract y una Tesis de Maestría no están redactados como preguntas y respuestas cortas, son extensos y difusos. Esto colapsa el logit natural, haciendo que papers excelentes reboten con puntuaciones crueles absolutas del `40%`.

#### Columna: Match Score Relativo (Normalización Min-Max Lineal)
Para contrarrestar la crueldad absoluta, se creó el **Escalado Min-Max**. Esta métrica le da anestesia local al sistema: extrae al "Mejor de la clase" dentro de los 200 y al "Peor de la clase", y estira los datos para llenar el vacío de 0% a 100%.

$$ X_{relativo} = \frac{x_{logit} - Min_{logit}}{Max_{logit} - Min_{logit}} \times 100 $$

Si el "Pico Mayor" encontrado fue un paupérrimo logit de `-0.40`, dicho paper se asigna automágicamente como **100.00%**. Esto le facilita al tesista la comparación mental prioritaria bajo la premisa pragmática *"Estos son tus recursos reales, concéntrate en ellos"*.

---

## 6. Benchmarking Exhaustivo contra Metodologías de Mercado

Esta tabla masiva evidencia cómo el código desarrollado opera eficientemente en comparación con monopolios universitarios de la industria.

| Categoría | Plataforma Tecnológica | Costo | Tiempos | Virtud Central | Defecto Catastrófico | Calificación SLR |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Booleano Nativo** | Interfaz directa de **Scopus, EBSCO, WoS**. | \$0 (Si la Universidad paga sub). | Segundos | Indexación certificada e infalible matemáticamente. | Ceguera Semántica. Ausencia de rankings conceptuales. Empates absurdos. | ⭐⭐ (Anticuado) |
| **Embeddings Estáticos** | Modelos viejos (`Word2Vec`, `GloVe`, `TF-IDF`). | \$0 | Minutos | Rápido análisis comparativo temporal en código propio. | Context-blind (Ignoran si "Banco" es un asiento o un ente financiero). Imprecisión colosal. | ⭐ (Obsoleto) |
| **Citation Network Graph** | Semanticscholar `SPECTER2` APIs. | Medio-Alto | Horas (Llamadas API restrictivas). | Entiende quién de la estirpe científica te ha citado para clasificar relevancia. | Si el CSV descargado es propio y no subido a Web, el modelo no opera offline. | ⭐⭐⭐⭐ (Excepcional pero dependiente) |
| **LLM as a Judge** | Pasarle 5,000 papers por Prompts de Ingeniería a **GPT-4o, Claude 3.5**. | **\$\$\$\$ Exorbitante** | Muchísimas horas / Rate Limits continuos. | Capacidad humana cognitiva para razonar deducciones implícitas y abstraer metas. | Bancarrota. El costo es insostenible (~$400+ USD). Ceguera por sobre-sobre-saturación de Ventana de Contexto (Amnesia). | ⭐⭐⭐ (Poco Viable en Fase 1) |
| **Late Interaction** | Topología `ColBERT V2`. | Alto (Hardware Local) | Semanas de Entrenamiento previo. | Preserva los embeddings individuales atados a cada palabra y no los comprime nunca, haciendo búsquedas feroces. | Huella de RAM apocalíptica. Un CSV de 50MB se transforma en tensores de 8 GB. Computadoras de escritorio fallan. | ⭐⭐⭐⭐ (Pesado) |
| **Pipeline Retrieval & Re-rank** | **Colab Híbrido (Nuestro Código)** | **\$0 (GPU Colab Free T4)** | **Minutos (2 a 5 Mins.)** | **Eficiencia Militar.** Combina el radar léxico, la abstracción empática semántica, sin apagar RAM. | La Fase 2 requiere estricto control de que la "Tesis Objetivo" contenga extrema densidad técnica. | ⭐⭐⭐⭐⭐ (Proporción Óptima de Éxito) |

### 6.1. Justificación Arquitectónica: Sistema Híbrido vs. Software Comercial de Revisión (RAG Transaccional)

Durante la evaluación académica de la metodología, es imperativo fundamentar la creación de una arquitectura personalizada frente al uso de software comercial estandarizado (Ej. Elicit, Rayyan, Consensus). El presente sistema (*Retrieve & Re-Rank Híbrido*) posee características de nivel corporativo que justifican su superioridad técnica para investigaciones cuantitativas exactas:

*   **Frente a Elicit.com (Semántica Genérica de Caja Negra):** Elicit opera mediante modelos de lenguaje masivos para extraer información visualmente, actuando como una "Caja Negra" semántica inalterable. Bajo conceptos rigurosos como el enfoque investigativo *"Make to Order (MTO)"*, la malla general de Elicit diluye la búsqueda, priorizando la filosofía manufacturera sobre algoritmos estrictos. La arquitectura aquí propuesta soluciona esta brecha al permitir la selección de motores estables transaccionales (Ej. `ms-marco-MiniLM`), lo cual limita la deriva filosófica e impone restricciones correlacionales precisas. Adicionalmente, la capacidad de procesamiento de este código es ilimitada y libre de costos, franqueando las barreras de pago corporativas.
*   **Frente a Covidence o Rayyan (Flujos Sistemáticos PRISMA):** Aunque son el estándar universitario para gestionar metodologías PRISMA, algorítmicamente carecen de inferencia neurolingüística profunda. Rayyan emplea algoritmos estadísticos básicos con dependencia humana intensiva, mientras que Covidence opera estrictamente como un gestor documental manual. Este pipeline despliega Inteligencia Artificial Profunda (BM25 + SBERT + Cross-Encoder) para depurar de ruido el corpus de manera matemática y semántica de forma *previa* a la intervención humana. Esto representa una automatización pre-clasificatoria de altísimo rendimiento.

> [!NOTE]  
> **Aclaración Metodológica: ¿Qué es el estándar PRISMA?**  
> PRISMA (*Preferred Reporting Items for Systematic Reviews and Meta-Analyses*) es el diagrama de flujo documentario exigido a nivel mundial para publicar revisiones sistemáticas. Exige reportar aritméticamente cuántos artículos se hallaron en bases de datos, cuántos se eliminaron tras leer el *Abstract* (Fase de Screening) y finalmente cuántos se leyeron a texto completo.  
> La propuesta de valor de esta arquitectura no es fungir de filtro preliminar, sino constituirse como un **Acelerador PRISMA Integral**: Evapora algorítmicamente los miles de artículos estériles durante la Fase de Abstract Screening, empalmando directamente con la evaluación final de PDFs, automatizando así el cono de embudo completo del flujograma oficial.
*   **Frente a Consensus (Inferencia Causal y de Hipótesis):** Plataformas como Consensus operan determinando resoluciones clínicas o causales ante disyuntivas (Ej. *"Efectos del paracetamol"*), perfilándose óptimas para Ciencias Médicas. En contraposición, en evaluaciones industriales discretas el objetivo no radica en consensos booleanos, sino en arquitecturas paramétricas (Simulación de secuencias discretas, Teoría de colas). El diseño de este Colab atiende la indexación rigurosa de *frameworks matemáticos*, no a interrogantes causales simples.

> [!IMPORTANT]  
> **Defensa Metodológica (Argumento de Grado):**  
> *"La presente investigación despliega un motor RAG híbrido de grado transaccional evitando el empleo de software enlatado corporativo, fundamentado en que su capa semántica no auditable arriesgaba una dilución inaceptable sobre las variables métricas exactas del estudio. Esta infraestructura facultó predefinir el vector neuronal de abstracción, garantizando matemáticamente la validez léxica y conceptual del instrumento de revisión preliminar de los antecedentes."*

---

### 6.2. Integración en el Flujo de Trabajo PRISMA y la Metodología Clásica

El diseño del presente sistema computacional representa una ruptura disruptiva positiva frente a los cánones enseñados en los cursos clásicos de Metodología de la Investigación, automatizando el mayor cuello de botella algorítmico del diagrama PRISMA.

**1. Intervención en la Carga Cognitiva Clásica**
El paradigma metodológico universitario tradicional establece una progresión empírica lineal: (A) Formulación de Ecuaciones Booleanas, (B) Ejecución en Bases de Datos (Scopus/WoS), (C) Extracción de exportables masivos, (D) Lectura humana exhaustiva de miles de resúmenes (*Abstract Screening manual*) para determinar su grado de utilidad, y (E) Redacción del Estado del Arte.
La arquitectura aquí detallada extirpa y reemplaza íntegramente la **Fase D**. Substituye el análisis heurístico-humano falible por un ensamble de arquitecturas neuronales (BM25 + SBERT + Cross-Encoder). Esto transforma semanas de lectura secuencial de bibliografía estática en minutos de métrica y validación semántico-matemática.

**2. Acoplamiento Exacto al Diagrama de Flujo PRISMA**
La estructura de este software no evade los requisitos de exclusión e inclusión formales dictados por la academia, sino que funge como un "motor de aceleración algorítmica" encajando estrictamente dentro de las fases de PRISMA:
*   **Fase 1 (Identificación PRISMA):** El investigador realiza su búsqueda con operadores lógicos y booleanos nativos en repositorios científicos. Este es *y seguirá siendo* el primer paso axiomático e ineludible del método. Los miles de resultados brutos derivados de dicha interpelación ("Records identified") conforman la ingesta masiva (alimentación prima) del presente código.
*   **Fase 2 (Screening Automatizado):** Corresponde al terreno de operación algorítmica exclusiva de este software. PRISMA exige dictaminar cuántos artículos fueron excluidos y justificar dicho evento (*Records excluded*). El sistema depura la muestra argumentando nula correlación topológica (Ej. Similitud Coseno de valor irrelevante y Tensores Logit negativos) procediendo a la criba automática de miles de "falsos positivos" arrastrados por la rigidez inherente de la búsqueda booleana inicial.
*   **Fases 3 y 4 (Elegibilidad LLM e Inclusión Final):** El pipeline informático finaliza entregando una "Matriz Suprema" ordenada por relevancia (*Ranking*). Para cumplir con los volúmenes académicos estándar, la metodología dicta someter el percentil superior (**Top 20**) a una lectura profunda a texto completo (PDF) asistida vía extracción de Modelos de Lenguaje Grande (LLMs). Posteriormente, tras triangular las métricas extraídas en celdas de discusión, el investigador ejerce el descarte final (*Fase 4*) y consolida los **12 Antecedentes Críticos** definitivos, reservando una holgura técnica de dos artículos como red de seguridad ante posibles objeciones del jurado revisor. Esta conjunción (Código Inteligente + Extracción LLM estructurada) encarna la materialización íntegra del canon PRISMA asistido por IA.

> [!TIP]  
> **Justificación Documental: ¿Por qué la muestra de extracción profunda se restringe a *n=20*?**  
> La demarcación estricta del *Top 20* para la Fase 3 no es arbitraria, sino que responde a un rigor metodológico dual (estadístico e infraestructural):  
> **1. Decil Estadístico Superior:** Dado un universo meta de artículos válidos recuperados del código computacional (típicamente entre 100 y 200 papers de ranking positivo), la selección del Top 20 enmarca invariablemente el **10° percentil superior**. El análisis de la "cabeza de distribución" (Top 10%) es el estándar estadístico para aislar casos de validez suprema.  
> **2. Preservación Cuántica de la Ventana de Contexto LLM:** Ingresar un volumen superior a 20 PDFs íntegros (Aprox. >150,000 tokens) satura los tensores de atención de cualquier Modelo de Lenguaje (ChatGPT/Claude). Superar este límite inflige un fallo arquitectónico reportado internacionalmente como **"Síndrome Lost in The Middle"**, donde la Inteligencia Artificial padece amnesia sobre los documentos centrales o experimenta colapso lógico (alucinación de métricas). La restricción métrica a *n=20* garantiza resiliencia empírica total durante la extracción automatizada.


### 6.3. Protocolo de Extracción a Texto Completo (Fases 3 y 4 PRISMA)

El algoritmo computacional dictamina el ranking final (*Top 20*). Para materializar las iteraciones finales (Fases 3 y 4) bajo un estándar de rigor empírico, el investigador someterá los documentos en su formato original al análisis asistido mediante Modelos de Lenguaje Grande (LLMs) aplicando el siguiente protocolo estandarizado de *Prompts*:

**PASO 1: Análisis Extractivo de PDFs (Fase 3 - Elegibilidad)**
*Instrucción operativa:* Adjuntar los PDFs íntegros al LLM (en lotes perimetrales si existen limitaciones de ingesta) y ejecutar la siguiente sintaxis de comando:
> **Contexto:** Aquí están los PDFs completos correspondientes a los mejores artículos seleccionados para mi estado del arte.
> 
> **Instrucción:** Realiza una lectura profunda y exhaustiva de cada PDF. Tu objetivo es encontrar los datos duros que no estaban presentes en el abstract. No generes la tabla final aún. Estructura la información en tu memoria con el siguiente rigor:
> - **Datos Cuantitativos:** Ubica números exactos (ej. % de mejora, reducción de costos, variaciones de tiempo, P-values, coeficientes, niveles de servicio). Extrae las variables matemáticas optimizadas o evaluadas.
> - **Metodología y Software:** Define con precisión la técnica, herramienta (ej. AnyLogic, Arena, Odoo), software o modelo estadístico empleado en el paper.
> - **Aporte Específico:** Evalúa críticamente cómo los resultados empíricos de estos artículos sirven para sustentar, discutir o contrastar las hipótesis y objetivos de mi tesis.
> 
> **Responde únicamente:** *"Extracción cuantitativa de todos los documentos almacenada en mi base de datos mental."* y resalta 2 o 3 hallazgos numéricos clave de altísimo valor empírico que acabas de descubrir en los textos.

**PASO 2: Construcción de la Matriz Final (Fase 4 - Inclusión)**
*Instrucción operativa:* Obtenida la confirmación de ingesta, despliegue la matriz tabular en la misma ventana de contexto.
> **Instrucción Final:** Construye la tabla comparativa definitiva consolidando la información profunda extraída de los PDFs procesados. Integra los datos empíricos reales encontrados en tus memorias recientes. La columna de "Resultados Principales" debe ser estrictamente empírica/cuantitativa, ideal para la Discusión de mi tesis.
> 
> **Estructura estricta de la tabla (No omitas ni fusiones columnas, usa Markdown riguroso nivel ingeniería):**
> 1. N° (Del 1 al 20) | 2. Relevancia / Tipo de Aporte (Alta/Media/Baja - Teórico/Metodológico/Empírico) | 3. Referencia, Fuente e Industria | 4. Título del Artículo | 5. Objetivo(s) | 6. Metodología Empleada | 7. Resultados Principales (Datos Cuantitativos explícitos) | 8. Conclusiones Relevantes | 9. Aporte Estratégico a la Tesis | 10. Score del Cross-Encoder Inicial.

---

## 7. Acotaciones Metodológicas Limítrofes 

El manual de diseño establece protocolos que el Investigador Principal debe internalizar durante cualquier uso continuado del software.

### 7.1. Truncamiento Silencioso en `all-mpnet-base-v2`
La variable `thesis_target` actúa bajo jurisdicción de un Máximo de Expresión Matemática (`max_seq_length = 384` Tokens Sub-wording). 
*   **Problema Real:** 384 tokens equivalen usualmente entre 250 a 300 palabras anglosajonas.
*   **Complicación:** Inyectar una página de introducción entera, contexto bibliográfico, historia de la compañía o lamentos metodológicos empuja los verdaderos conceptos claves "Min-Max" o "Lead Time" al abismo posterior a la coordenada Word_384. Esos conceptos serán obliterados en la vectorización semántica.

### 7.2. Metadatos Rotos en Bibliometría (EBSCO Fallas)
Bases de revistas menores fallan usualmente en la estandarización del `CSV/RIS`. Cuando las llaves de "COVERDATE" o "PUBLICATION YEAR" están vacías, el Pipeline está armado con el sistema *Emergency Last-Fallback Parser*:
1.  Busca el abstract gigantesco del archivo.
2.  Despliega la macro de Expresión Regular: `re.findall(r'\b(19\d{2}|20\d{2})\b', text)`.
3.  Al detectar históricamente que la marca registrada "Copyright" está anexada al final del texto por el proveedor, captura la última aparición matemática del modelo 19XX-20XX y fuerza mecánicamente la validación del Año.

### 7.3. La Fricción Cross-Encoder de "Internet vs Academia"
Entrenarse el cross-encoder en respuestas de Microsoft provoca una calibración pesimista hacia el léxico árido de la ciencia metodológica. 
*   **Comportamiento Pragmático:** Usted no debe usar Logits como prueba de valía divina ("¡Solo sacó 40% en Sigmoid absoluto, de seguro el artículo es inútil!"). Un artículo con apenas 35% de Relevancia Absoluta pero con `Match Score 100% (Relativo)` implica que *"En los confines de esta búsqueda en específico, esta es la aguja del pajar superando matemáticamente a todo lo demás"*. Use siempre la Columna Relativa como faro metodológico.

---
*> Fin de las Operaciones Algorítmicas de Extracción.*

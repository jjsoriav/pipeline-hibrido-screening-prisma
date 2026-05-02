# COVER PAGE IN ENGLISH

## Hybrid Information Retrieval Pipeline (Retrieve-and-Rerank) for Automating PRISMA Screening in Systematic Literature Reviews: Architecture, Ablation Study, and Empirical Validation

Soria Vásquez, José Jesús Alejandro¹; Arroyo Ulloa, Maximiliano Rodolfo²

¹·² Universidad Católica Santo Toribio de Mogrovejo (USAT), Chiclayo, Perú
72624280@usat.pe, marroyo@usat.edu.pe

**Abstract**: Manual screening of academic literature in systematic reviews (SLR) under the PRISMA framework constitutes the most resource-intensive phase of evidence synthesis. As global publication output surpassed 3 million articles per year, the traditional boolean-keyword approach became unsustainable: a single SLR demands between 9 and 18 months, with screening alone consuming over 160 researcher-hours for corpora exceeding 5,000 records. This study presents a hybrid Information Retrieval (IR) pipeline based on a Retrieve-and-Rerank architecture, which chains three complementary stages (BM25 Okapi for lexical retrieval, SBERT all-mpnet-base-v2 for dense semantic retrieval, and a Cross-Encoder ms-marco-MiniLM-L-6-v2 for neural re-ranking) to automate the PRISMA screening phase. The system was implemented in 748 lines of Python on Google Colab (T4 GPU, zero monetary cost) and validated against the Gold Standard of Liu et al. (2023), a published SLR on Vehicle Routing Problems with Time Windows (VRPTW) containing 64 recoverable articles from a corpus of 4,712 unique records. Results demonstrated an adjusted Recall of 54.7% (35/64 articles recovered), a Mean Reciprocal Rank of 1.0000 (the top-ranked article belongs to the Gold Standard). An ablation study across four architectural configurations confirmed the irreducibility of each pipeline component: removing BM25 reduced Recall by 37.9%, removing SBERT reduced it by 13.5%, and removing the Cross-Encoder collapsed NDCG@10 from 0.4479 to 0.1799. The pipeline autonomously discarded 82.9% of the corpus in under 3 minutes, replacing an estimated 163 hours of manual screening. Compliance with the PRISMA-trAIce (2025) transparency guideline is documented. All source code is publicly available under MIT license.

**Keywords**: Systematic literature review, PRISMA-trAIce, information retrieval, Retrieve and Rerank, sentence transformers.

---

# Pipeline Híbrido de Recuperación de Información (Retrieve-and-Rerank) para la Automatización del Screening PRISMA en Revisiones Sistemáticas de Literatura: Arquitectura, Estudio de Ablación y Validación Empírica

Soria Vásquez, José Jesús Alejandro¹; Arroyo Ulloa, Maximiliano Rodolfo²

¹·² Universidad Católica Santo Toribio de Mogrovejo (USAT), Chiclayo, Perú
72624280@usat.pe, marroyo@usat.edu.pe

**Resumen**: El cribado manual de literatura académica en revisiones sistemáticas (SLR) bajo el marco PRISMA constituye la fase de mayor consumo de recursos en la síntesis de evidencia. Con un volumen de publicación global que superó los 3 millones de artículos anuales, el enfoque booleano tradicional se volvió insostenible: una sola SLR demanda entre 9 y 18 meses, donde el screening consume más de 160 horas-investigador para corpus superiores a 5,000 registros. El presente estudio presenta un pipeline híbrido de Recuperación de Información (IR) basado en una arquitectura Retrieve-and-Rerank, que encadena tres etapas complementarias (BM25 Okapi para recuperación léxica, SBERT all-mpnet-base-v2 para recuperación semántica densa, y un Cross-Encoder ms-marco-MiniLM-L-6-v2 para re-ranking neuronal) para automatizar la fase de screening PRISMA. El sistema se implementó en 748 líneas de Python sobre Google Colab (GPU T4, costo monetario cero) y se validó contra el Gold Standard de Liu et al. (2023), una SLR publicada sobre Vehicle Routing Problems with Time Windows (VRPTW) con 64 artículos recuperables de un corpus de 4,712 registros únicos. Los resultados demostraron un Recall ajustado de 54.7% (35/64 artículos recuperados), un Mean Reciprocal Rank de 1.0000 (el artículo mejor rankeado pertenece al Gold Standard). Un estudio de ablación sobre cuatro configuraciones arquitectónicas confirmó la irreductibilidad de cada componente: eliminar BM25 redujo el Recall un 37.9%, eliminar SBERT lo redujo un 13.5%, y eliminar el Cross-Encoder colapsó el NDCG@10 de 0.4479 a 0.1799. El pipeline descartó autónomamente el 82.9% del corpus en menos de 3 minutos, reemplazando un estimado de 163 horas de screening manual. Se documenta el cumplimiento de la guía de transparencia PRISMA-trAIce (2025). Todo el código fuente es de acceso público bajo licencia MIT.

**Palabras clave**: Revisión sistemática de literatura, PRISMA-trAIce, recuperación de información, Retrieve and Rerank, sentence transformers.

---

<!-- INICIO CUERPO DEL ARTÍCULO -->

## I. INTRODUCCIÓN

La producción científica global ha experimentado un crecimiento exponencial que desbordó la capacidad operativa de los métodos tradicionales de síntesis de evidencia [1]. Esta escalada cuantitativa impactó directamente en la viabilidad de las revisiones sistemáticas de literatura (SLR): la fase de *screening*, donde los investigadores evalúan títulos y resúmenes para determinar la elegibilidad de cada registro, se convirtió en el cuello de botella más intensivo y costoso del proceso PRISMA [2].

El problema tiene dimensiones concretas. Un investigador que conduce una SLR sobre un dominio técnico especializado frecuentemente enfrenta corpus iniciales compuestos por miles de registros tras la búsqueda booleana inicial en bases de datos académicas [3]. Desde un punto de vista analítico, si se asume la lectura y evaluación manual a una tasa conservadora de 1 minuto por registro, procesar un corpus de 5,000 artículos consumiría más de 80 horas netas de trabajo cognitivo ininterrumpido. Dada esta carga, estudios documentan que la ejecución de una SLR completa demanda una extensa inversión de meses de trabajo desde la formulación de la pregunta hasta la publicación [4]. Esta saturación temporal genera tres consecuencias operativas: (a) el riesgo de obsolescencia de las revisiones, dado que nuevos artículos se indexan diariamente; (b) la fatiga cognitiva del revisor, que introduce errores de inclusión y exclusión comprometiendo la reproducibilidad [5]; y (c) la marginación de equipos de investigación con recursos limitados, que quedan excluidos de la producción de evidencia de alto nivel [6].

En América Latina, la brecha tecnológica amplifica esta crisis. Mientras que instituciones del hemisferio norte disponen de herramientas comerciales como Covidence (USD 240/año por usuario), Rayyan (versión premium con funciones de IA) o Elicit (suscripción mensual para extracción automatizada), los grupos de investigación en países como Perú, Colombia o México operan con restricciones presupuestarias que limitan el acceso a estas plataformas [7]. El resultado es una dependencia del método booleano clásico (combinaciones de operadores AND/OR sobre palabras clave exactas) que adolece de un defecto estructural conocido como *vocabulary mismatch*: si el autor del artículo utilizó un sinónimo no previsto en la cadena de búsqueda, el registro se pierde sin posibilidad de recuperación [8]. Este fenómeno, denominado *silencio documental*, fue estimado en tasas de pérdida de entre 15% y 30% del corpus relevante en dominios de ingeniería [9].

La convergencia de estos factores (volumen inmanejable, fatiga cognitiva, herramientas inaccesibles y limitación léxica) configuró un problema de ingeniería que demanda una solución algorítmica. Los avances recientes en Procesamiento de Lenguaje Natural (NLP) y modelos Transformer ofrecieron una ventana de oportunidad: los modelos de lenguaje pre-entrenados como BERT, SBERT y los Cross-Encoders demostraron capacidad para comprender relaciones semánticas entre textos sin entrenamiento específico (*zero-shot*), lo que permite evaluar la relevancia de un artículo respecto a una pregunta de investigación sin necesidad de etiquetar datos manualmente [10].

Sin embargo, la literatura existente presenta un vacío metodológico que este estudio aborda. Las herramientas disponibles operan bajo paradigmas aislados: ASReview emplea *active learning* que requiere etiquetado inicial del usuario [11]; Rayyan ofrece clasificación binaria con retroalimentación iterativa [12]; y los enfoques basados en LLMs generativos (como PROMPTHEUS [13]) dependen de APIs comerciales con costos por token que escalan proporcionalmente al tamaño del corpus. Ninguna solución documentada en la literatura combina las tres capas de recuperación (léxica, semántica y neuronal) en un pipeline unificado *zero-shot* que opere sin entrenamiento previo, sin costo monetario y con transparencia total sobre el proceso de decisión algorítmica.

Ante esta problemática, la pregunta de investigación que guía el presente estudio es: ¿En qué medida un pipeline híbrido de Recuperación de Información (IR) de tres etapas (BM25 + SBERT + Cross-Encoder) logra automatizar la fase de screening PRISMA, reduciendo el esfuerzo humano sin comprometer la recuperación de literatura relevante? El objetivo general consiste en desarrollar y validar empíricamente dicho pipeline contra un Gold Standard publicado. Los objetivos específicos son: (a) estructurar un corpus experimental validado mediante la replicación de la estrategia de búsqueda de un Gold Standard (Liu et al. [14]); (b) implementar una arquitectura híbrida de tres fases (BM25, SBERT, Cross-Encoder) sobre infraestructura de costo cero; y (c) evaluar el rendimiento del sistema mediante métricas estándar de Information Retrieval y un estudio de ablación arquitectónica.

Las contribuciones del presente artículo son cuatro. Primero, se propone una arquitectura Sparse-Dense-Rerank que fusiona recuperación léxica y semántica con arbitraje neuronal, validada empíricamente contra un Gold Standard de 64 artículos. Segundo, se ejecuta un estudio de ablación sobre cuatro configuraciones que demuestra la irreductibilidad de cada componente del pipeline. Tercero, se documenta el cumplimiento de la guía de transparencia PRISMA-trAIce [15], un estándar publicado en 2025 específicamente diseñado para reportar el uso de inteligencia artificial en revisiones sistemáticas. Cuarto, se demuestra la viabilidad de una herramienta de costo cero y código abierto que democratiza el acceso a tecnología de screening automatizado para investigadores con restricciones presupuestarias.

El artículo se organiza de la siguiente manera: la Sección II revisa los trabajos relacionados y establece la taxonomía de herramientas de screening; la Sección III describe los materiales, métodos, la arquitectura del pipeline propuesto y el diseño experimental; la Sección IV presenta los resultados cuantitativos; la Sección V discute las implicaciones, comparativas y limitaciones; y la Sección VI formula las conclusiones y líneas de trabajo futuro.

## II. REVISIÓN DE LITERATURA

### A. Evolución de las herramientas de screening automatizado

La automatización del screening en SLR ha transitado por cinco paradigmas tecnológicos sucesivos, cada uno definido por el mecanismo de recuperación o clasificación empleado.

El **paradigma de recuperación booleana** constituye la base histórica, implementado nativamente en Scopus, PubMed y Web of Science, donde la recuperación depende exclusivamente de la coincidencia literal de palabras clave conectadas por operadores lógicos AND, OR y NOT [8]. Este enfoque, si bien garantiza alta precisión léxica, adolece del problema de *vocabulary mismatch*: un artículo que utilice "fleet routing" en lugar de "vehicle routing problem" queda fuera del corpus sin posibilidad de detección.

El **paradigma de clasificación supervisada** introdujo los clasificadores entrenados sobre datos etiquetados. Wallace et al. [16] propusieron en 2010 un sistema semi-automatizado basado en SVM para priorizar citas biomédicas, demostrando que la clasificación binaria (incluir/excluir) podía reducir el volumen de lectura manual entre un 30% y un 50%. No obstante, estos modelos requieren un conjunto de entrenamiento etiquetado por humanos para cada nueva revisión, lo que transfiere el cuello de botella del screening a la fase de anotación.

El **paradigma de *active learning*** representa un avance iterativo cuyo exponente principal es ASReview [11]. En este esquema, el modelo aprende de las decisiones del revisor: cada artículo marcado como "relevante" o "irrelevante" actualiza el ranking de los registros restantes, priorizando los candidatos con mayor probabilidad de inclusión. Chai et al. [17] implementaron Research Screener en 2021 con resultados promisorios, aunque el rendimiento depende críticamente de la calidad y cantidad de las decisiones iniciales del usuario. Gartlehner et al. [18] evaluaron DistillerAI y reportaron una concordancia del 78% con revisores humanos, cifra insuficiente para dominios donde la omisión de un solo artículo invalida la revisión completa.

El **paradigma Transformer *zero-shot*** corresponde a la aplicación de modelos de codificación bidireccional pre-entrenados. Van Dinter et al. [19] aplicaron redes convolucionales multi-canal para automatizar el screening, mientras que Ofori-Boateng et al. [20] evaluaron LSTM y Bi-LSTM con mecanismos de atención para clasificación de abstracts. Moreno-García et al. [21] propusieron en 2023 una aplicación de clasificación *zero-shot* basada en modelos de lenguaje para screening automatizado, eliminando la necesidad de datos de entrenamiento. Este enfoque representó un avance conceptual significativo, aunque su implementación se limitó a una sola etapa de inferencia sin mecanismo de recuperación previa.

El **paradigma híbrido Sparse-Dense-Rerank**, al que pertenece el pipeline propuesto, integra múltiples capas de recuperación en una arquitectura Retrieve-and-Rerank [27]. Thankachan y Srinivasan [22] publicaron en 2025 un enfoque basado en NLP para automatizar revisiones dentro del formato PRISMA, alcanzando la posición de mayor relevancia en el ranking del presente estudio (Relevancia Absoluta: 86.2%). Torres et al. [13] presentaron PROMPTHEUS, un pipeline centrado en LLMs generativos para la revisión de literatura; sin embargo, su dependencia de APIs comerciales (OpenAI, Anthropic) introduce costos variables y limita la reproducibilidad. Mao et al. [23] propusieron en 2024 un sistema de *dense retrieval* con retroalimentación explícita continua para la priorización de screening, evidenciando el interés creciente en combinar recuperación densa con mecanismos de refinamiento. Han et al. [24] publicaron una revisión comprehensiva sobre la aplicación de arquitecturas RAG a la automatización de SLR, confirmando que los motores de recuperación híbrida —el núcleo transaccional del presente estudio— constituyen el estado del arte emergente para el filtrado documental.


### B. Identificación de la brecha en la literatura

A pesar de estos avances, ninguno de los trabajos citados implementa un pipeline que combine simultáneamente: (a) recuperación léxica exacta (BM25), (b) recuperación semántica densa (SBERT), y (c) re-ranking neuronal token-a-token (Cross-Encoder), en una arquitectura unificada que opere en modo *zero-shot* sin datos de entrenamiento, sobre infraestructura de costo cero y con documentación de transparencia bajo PRISMA-trAIce. Ofori-Boateng et al. [25] presentaron en 2024 un sistema monolingüe dual-stage para SLR biomédicas en español que se aproxima a esta arquitectura, pero se limita a dos etapas y opera sobre un dominio restringido. Matysik et al. [26] publicaron EmbedSLR en 2025, un framework Python para screening basado en embeddings, aunque sin la capa de re-ranking neuronal que el presente estudio demuestra como indispensable mediante ablación.

## III. MATERIALES Y MÉTODOS

### A. Visión general

Para dar cumplimiento al segundo objetivo específico referente a la implementación de la arquitectura híbrida, el pipeline opera bajo el patrón arquitectónico Sparse-Dense-Rerank, una configuración híbrida que combina las tres capas fundamentales de los sistemas modernos de Information Retrieval [27]. El flujo de procesamiento se ejecuta en tres fases secuenciales sobre un corpus previamente sometido a un proceso ETL (Extract-Transform-Load) de deduplicación y normalización. La entrada del sistema consiste en: (a) un corpus de metadatos bibliográficos exportados de bases de datos académicas (Scopus, Web of Science, EBSCO), donde cada registro contiene título, abstract, autores, año, DOI y palabras clave; y (b) un *thesis target*, que es un párrafo extenso de ingeniería de prompts que codifica la pregunta de investigación, las variables de interés, los criterios de inclusión y las cláusulas de exclusión explícitas.

El *thesis target* funciona como el ancla semántica del sistema. A diferencia de una simple cadena de búsqueda booleana, este párrafo contiene entre 200 y 400 palabras que describen con precisión técnica el alcance exacto de la revisión, incluyendo instrucciones negativas (*negative prompting*). El thesis target fue diseñado para emular los parámetros de búsqueda de un investigador especializado. En lugar de extraer palabras al azar, su estructura traduce directamente los objetivos y los criterios de exclusión del Gold Standard (Liu et al. [14]) a un formato de prompt técnico. Al inyectar la taxonomía estándar del estado del arte en ruteo de vehículos (ej. algoritmos exactos, metaheurísticas y variantes logísticas), el sistema establece anclas semánticas precisas para evaluar su capacidad de recuperación algorítmica de forma autónoma (zero-shot). El texto literal utilizado como input del pipeline es el siguiente:

> *"The primary objective of this research is to identify, evaluate, and compare algorithmic solutions for Vehicle Routing Problems with Time Windows (VRPTW). The focus is strictly on peer-reviewed studies that propose, implement, and mathematically validate exact methods, heuristic algorithms, metaheuristics (such as Adaptive Large Neighborhood Search ALNS, Genetic Algorithms, Simulated Annealing, Tabu Search, Ant Colony Optimization), or hybrid approaches to solve multi-constrained routing optimization models. Critical parameters of interest include minimizing total travel distance, reducing computation time, optimizing fleet size, and managing complex constraints such as capacitated vehicles, heterogeneous fleets, dynamic demand, and pickup and delivery requirements. The scope encompasses modern logistical variants including green routing for electric vehicles and time-dependent travel conditions. Studies must present clear quantitative evaluation metrics and validate their proposed methods. Articles lacking algorithmic validation, offering unclear results, or focusing merely on conceptual frameworks without mathematical routing optimization are strictly excluded."*

El *thesis target* se compone de cuatro segmentos funcionales, cada uno con una función matemática específica dentro del pipeline:

**TABLA: DISECCIÓN FUNCIONAL DEL THESIS TARGET**

| Segmento | Contenido | Función en el pipeline | Origen en Liu et al. |
|:---|:---|:---|:---|
| Dominio y objetivo | "identify, evaluate, and compare algorithmic solutions for VRPTW" | Centra el vector SBERT en optimización combinatoria, descartando gestión administrativa genérica | Sección 2.1 (Research Questions) |
| Taxonomía de algoritmos | "ALNS, Genetic Algorithms, Simulated Annealing, Tabu Search, ACO" | Almacena "oro semántico": el Cross-Encoder bonifica artículos que mencionan estas siglas | Derivado de la clasificación teórica estándar de algoritmos para el VRPTW |
| Variantes logísticas | "capacitated vehicles, heterogeneous fleets, dynamic demand, green routing" | Instruye a los modelos para priorizar formulaciones modernas sobre trabajos puramente teóricos | Derivado del alcance del problema definido en la introducción del Gold Standard |
| Penalidad negativa | "Articles lacking algorithmic validation... are strictly excluded" | Activa el castigo logarítmico del Cross-Encoder: artículos sin validación cuantitativa reciben logits negativos | Tabla 2 (Exclusion Criteria #1 y #2) |


### B. Fase 1: Recuperación Léxica (BM25 Okapi)

La primera fase emplea el algoritmo BM25 Okapi [28], un modelo probabilístico de recuperación que cuantifica la relevancia de un documento respecto a una consulta mediante coincidencia exacta de términos. La puntuación se calcula como:

$$Score_{BM25}(D, Q) = \sum_{i=1}^{n} IDF(q_i) \cdot \frac{f(q_i, D) \cdot (k_1 + 1)}{f(q_i, D) + k_1 \cdot \left(1 - b + b \cdot \frac{|D|}{avgdl}\right)}$$

Donde $f(q_i, D)$ es la frecuencia del término $q_i$ en el documento $D$, $|D|$ es la longitud del documento, $avgdl$ es la longitud promedio del corpus, $k_1 = 1.5$ controla la saturación de frecuencia de términos, y $b = 0.75$ regula la normalización por longitud del documento. El factor $IDF(q_i)$ pondera la importancia inversa de cada término en el corpus completo, penalizando palabras de alta frecuencia y amplificando las discriminantes.

La función de BM25 dentro del pipeline es la recuperación de siglas técnicas y terminología exacta que los modelos semánticos pueden diluir. Términos como "VRPTW", "MTO", "(R,s,S)" o "EOQ" poseen significado léxico preciso que solo la coincidencia exacta captura de forma fiable. El resultado de esta fase es un conjunto ordenado $S_{BM25}$ con los $K$ documentos de mayor puntuación ($K = 500$ en la configuración principal). La implementación utiliza la librería `rank_bm25`:

```python
from rank_bm25 import BM25Okapi
tokenized = [doc.lower().split() for doc in corpus_texts]
bm25 = BM25Okapi(tokenized, k1=1.5, b=0.75)
scores = bm25.get_scores(thesis_target.lower().split())
top_k_indices = np.argsort(scores)[-K:][::-1]
```

Se aplicó BM25 Okapi sobre un texto plano unificado (título concatenado al resumen). Se descartó el uso de variantes de recuperación estructurada (como BM25F [28]) por optimización arquitectónica: la ponderación diferencial de campos resulta redundante en esta fase inicial de alto volumen, delegando el análisis fino de jerarquía posicional exclusivamente a la atención cruzada del Cross-Encoder (Fase 3).

### C. Fase 2: Recuperación Semántica Densa (SBERT)

La segunda fase utiliza el modelo Sentence-BERT all-mpnet-base-v2 [29], un Transformer pre-entrenado de 110 millones de parámetros que proyecta textos a un espacio vectorial de 768 dimensiones. Cada documento del corpus y el *thesis target* se codifican como vectores densos, y la relevancia se cuantifica mediante similitud coseno:

\cos(\theta) = \frac{\sum_{i=1}^{768} A_i B_i}{\sqrt{\sum_{i=1}^{768} A_i^2} \cdot \sqrt{\sum_{i=1}^{768} B_i^2}} \quad (2)

Donde $A$ es el vector del *thesis target* y $B$ es el vector de cada documento del corpus. El rango de valores es $[-1, 1]$, donde 1 indica identidad semántica y 0 indica ortogonalidad (ausencia de relación).

La función de SBERT dentro del pipeline es resolver el problema de *vocabulary mismatch*: captura relaciones conceptuales que BM25 ignora. Un artículo que utilice "fleet scheduling" en lugar de "vehicle routing" recibirá una puntuación BM25 baja pero una similitud coseno alta, dado que SBERT comprende que ambos términos describen el mismo concepto operativo. El resultado es un conjunto ordenado $S_{SBERT}$ con los $K$ documentos de mayor similitud ($K = 500$). La implementación emplea `sentence-transformers`:

```python
from sentence_transformers import SentenceTransformer, util
sbert = SentenceTransformer('all-mpnet-base-v2')
target_emb = sbert.encode(thesis_target, convert_to_tensor=True)
corpus_emb = sbert.encode(corpus_texts, batch_size=64, show_progress_bar=True)
cos_scores = util.cos_sim(target_emb, corpus_emb)[0]
```

La unión de ambas fases ($S_{BM25} \cup S_{SBERT}$) genera un pool candidato que captura tanto coincidencias léxicas exactas como relaciones semánticas implícitas. En la configuración principal, esta unión produjo 807 documentos únicos a partir de dos conjuntos de 500, con 193 documentos capturados por ambos filtros simultáneamente.

### D. Fase 3: Re-Ranking Neuronal (Cross-Encoder)

La tercera fase aplica el modelo Cross-Encoder ms-marco-MiniLM-L-6-v2 [30] sobre el pool candidato resultante de la unión. A diferencia de SBERT, que codifica consulta y documento de forma independiente (arquitectura *bi-encoder*), el Cross-Encoder procesa ambos textos simultáneamente como un único par concatenado, lo que permite capturar interdependencias token-a-token entre la pregunta de investigación y cada abstract candidato.

El Cross-Encoder recibe como entrada el par $[thesis\_target, corpus\_text_i]$ y produce un logit crudo $z_i \in \mathbb{R}$, típicamente en el rango $[-10, +10]$, que representa la relevancia absoluta del documento respecto a la consulta. Este logit se transforma a una escala probabilística interpretable mediante la función Sigmoid:

$$Relevancia\_Absoluta(\%) = \sigma(z) \times 100 = \frac{1}{1 + e^{-z}} \times 100$$

Donde $z$ es el logit crudo del Cross-Encoder. Esta transformación mapea los logits al intervalo $[0\%, 100\%]$, donde valores superiores al 50% indican que el modelo asigna mayor probabilidad a la relevancia que a la irrelevancia. Un artículo con $z = 1.83$ obtiene una Relevancia Absoluta del 86.2%, lo que significa que el Cross-Encoder estima con alta confianza que dicho documento es pertinente a la consulta de investigación.

Adicionalmente, se calcula un *Match Score* relativo mediante normalización Min-Max sobre el rango de logits del pool evaluado:

$$Match\_Score(\%) = \frac{z_i - z_{min}}{z_{max} - z_{min}} \times 100$$

El *Match Score* permite comparar la posición relativa de cada documento dentro del ranking específico de la corrida, mientras que la Relevancia Absoluta ofrece una interpretación probabilística independiente del pool. La implementación del re-ranking:

```python
from sentence_transformers import CrossEncoder
import torch
ce = CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2', max_length=512)
pairs = [[thesis_target, doc] for doc in pool_texts]
logits = ce.predict(pairs, batch_size=64, show_progress_bar=True)
relevance_pct = torch.sigmoid(torch.tensor(logits)).numpy() * 100
```

### E. Proceso ETL y preparación del corpus

Antes de la ejecución del pipeline de recuperación, los datos exportados de las bases de datos académicas se someten a un proceso ETL automatizado implementado en el mismo script Python. Este proceso cumple las siguientes funciones: (a) **Extracción**: lectura de archivos en formatos heterogéneos (.csv de Scopus, .xls de Web of Science, .txt tabulados de EBSCO) con detección automática de codificación y delimitadores; (b) **Transformación**: normalización de nombres de columnas a un esquema unificado (title, abstract, authors, year, doi, all_keywords, source_file), limpieza de caracteres especiales y concatenación del campo *corpus_text* = título + ". " + abstract; y (c) **Carga**: deduplicación basada en similitud de título normalizado (lowercase, sin puntuación), que eliminó 2,149 duplicados del corpus original de 6,861 registros, produciendo un corpus limpio de 4,712 artículos únicos.

El campo *corpus_text* constituye la unidad atómica de análisis para las tres fases del pipeline. La decisión de concatenar título y abstract, en lugar de utilizar solo el título, se fundamenta en que el abstract contiene la información metodológica y de resultados que el Cross-Encoder necesita para evaluar la cláusula "algorithmic validation" del *thesis target*.

### F. Justificación de la unión simple (rechazo de RRF)

La fusión de los conjuntos $S_{BM25}$ y $S_{SBERT}$ se realiza mediante unión simple de conjuntos (`pd.concat().drop_duplicates()`) con etiquetado del canal de captura ("Solo BM25", "Solo SBERT" o "AMBOS"). Se evaluó y descartó explícitamente el método estándar Reciprocal Rank Fusion (RRF) por la siguiente razón matemática:

La fórmula RRF asigna: $Score_{RRF} = \frac{1}{k + Rank_1} + \frac{1}{k + Rank_2}$ con $k = 60$ (valor estándar). Considérese el siguiente escenario empírico:

| Artículo | Rank SBERT | Rank BM25 | Score RRF | Naturaleza |
|:---|:---:|:---:|:---:|:---|
| Joya asimétrica (SBERT #1, BM25 ausente) | 1 | 500 | 1/61 + 1/560 = **0.018** | Paper altamente relevante, terminología no convencional |
| Paper mediocre (ambos motores "ok") | 40 | 40 | 1/100 + 1/100 = **0.020** | Tangencialmente relacionado |

RRF penaliza matemáticamente las "joyas asimétricas" (artículos que solo un canal detecta) porque la penalización por ausencia en el segundo ranking domina el score final. En una arquitectura con Cross-Encoder al final, RRF resulta contraproducente: el Cross-Encoder es el juez supremo de relevancia y no requiere que una fórmula de consenso filtre candidatos antes de su evaluación. La unión simple garantiza que el Top-K completo de ambos motores pase intacto al re-ranking neuronal.

### G. Estrategia de búsqueda y recolección del corpus

Para abordar el primer objetivo específico, centrado en estructurar el corpus experimental, la recolección primaria del corpus replicó fielmente la cadena booleana oficial de Liu et al. [14]. La ecuación exacta introducida en Scopus y Web of Science fue:

```
("vehicle routing problems" OR "VRP" OR "vehicle routing problems
with time windows" OR "VRPTW" OR "vehicle routing problems with
time window constraints" OR "VRP with time constraints" OR "VRP
with time windows" OR "VRP with time window constraints")
```

Los filtros de refinamiento se configuraron como sigue:

**TABLA: CRITERIOS DE FILTRO APLICADOS**

| Parámetro | Valor aplicado |
|:---|:---|
| Frontera temporal | 2018–2022 |
| Tipo de documento (WoS) | Article, Proceeding Paper |
| Tipo de documento (Scopus) | Article, Conference Paper |
| Tipos excluidos | Review, Book chapter, Conference review, Note, Letter, Short survey, Erratum, Editorial Material, Early Access |
| Idioma | English |
| Tipo de fuente | Sin filtro (Journals + Conference Proceedings) |

La aplicación de esta matriz sobre ambas bases de datos produjo 6,861 registros brutos antes de deduplicación.

### H. Gold Standard: La SLR de Liu et al. (2023)

Para validar el pipeline se adoptó una estrategia de validación retrospectiva contra un Gold Standard publicado. Se seleccionó la SLR de Liu et al. [14], publicada en IEEE Access en 2023, que revisa la literatura sobre Vehicle Routing Problem with Time Windows (VRPTW) utilizando metodología PRISMA convencional (búsqueda booleana + screening manual). La bibliografía original enlista 77 referencias. Una auditoría rigurosa determinó la población real analizada:

**TABLA I: AUDITORÍA DEL GOLD STANDARD**

| Categoría | Cantidad |
|:---|:---:|
| Total de referencias en bibliografía de Liu et al. | 77 |
| Exclusión: guías metodológicas y trabajos futuros | −10 |
| Total del bloque SLR reportado | 67 |
| Exclusión: citas solo en la Introducción | −2 |
| Artículos reales analizados en el Gold Standard | 65 |
| Artículo ausente del corpus (no ingerido en datasets) | −1 |
| **Artículos recuperables (input físico en la base de datos)** | **64** |

Las exclusiones se justifican por razones metodológicas formales: las referencias [59] y [60] del artículo original son manuales metodológicos (guía PRISMA y protocolo Kitchenham), no literatura primaria sobre VRPTW; las referencias [70]–[77] corresponden a citas de tendencias futuras fuera de la muestra de revisión; y las referencias [1] y [11] se mencionan exclusivamente en la contextualización introductoria, sin participar en el análisis sistemático.

### I. Corpus experimental

El corpus se construyó a partir de cinco archivos de exportación bibliográfica, divididos en lotes debido a las restricciones de límite de descarga de las bases de datos:

**TABLA II: COMPOSICIÓN DEL CORPUS**

| Fuente de Exportación | Formato | Registros crudos |
|:---|:---:|:---:|
| Scopus | .csv | 4,229 |
| Web of Science - Core Collection (Parte 1) | .xls | 1,000 |
| Web of Science - Core Collection (Parte 2) | .xls | 204 |
| Web of Science - All Databases (Parte 1) | .xls | 998 |
| Web of Science - All Databases (Parte 2) | .xls | 430 |
| **Total crudo** | | **6,861** |
| Duplicados eliminados (ETL) | | −2,149 |
| **Corpus limpio (N)** | | **4,712** |



### J. Configuraciones del estudio de ablación

En alineación con el tercer objetivo específico, orientado a evaluar el rendimiento del sistema mediante métricas de Information Retrieval, se ejecutaron cuatro configuraciones experimentales para demostrar que cada componente del pipeline es necesario y no redundante:

**TABLA III: CONFIGURACIONES DE ABLACIÓN**

| ID | Configuración | Fases activas | Pool candidato |
|:---|:---|:---|:---:|
| C1 | **Pipeline Completo** | BM25 + SBERT + Cross-Encoder | 807 |
| C2 | Sin BM25 | SBERT + Cross-Encoder | 500 |
| C3 | Sin SBERT | BM25 + Cross-Encoder | 500 |
| C4 | Sin Cross-Encoder | BM25 + SBERT (sin re-ranking) | 807 |

En C1, la unión de los Top-500 de BM25 y SBERT generó 807 documentos únicos. En C2, solo se evaluaron los 500 documentos recuperados por SBERT. En C3, solo los 500 de BM25. En C4, se conservó el pool de 807 pero sin aplicar el Cross-Encoder, utilizando en su lugar un promedio ponderado de los scores normalizados de BM25 y SBERT como criterio de ranking.

### K. Métricas de evaluación

Se emplearon cuatro métricas estándar de Information Retrieval:

- **Precision@K**: fracción de documentos del Gold Standard entre los primeros K del ranking.
$$P@K = \frac{|GS \cap Top_K|}{K} \quad (5)$$

- **Recall@K**: fracción del Gold Standard recuperada en los primeros K posiciones.
$$R@K = \frac{|GS \cap Top_K|}{|GS|} \quad (6)$$
(donde $|GS| = 64$).

- **MRR (Mean Reciprocal Rank)**: inverso de la posición del primer documento del Gold Standard en el ranking.
$$MRR = \frac{1}{rank_{primer\_GS}} \quad (7)$$

- **NDCG@K (Normalized Discounted Cumulative Gain)**: mide la calidad del ranking ponderando la posición de los documentos relevantes con un factor de descuento logarítmico. Se define como $NDCG@K = \frac{DCG@K}{IDCG@K}$, donde la Ganancia Acumulada (DCG) es:
$$DCG@K = \sum_{i=1}^{K} \frac{rel_i}{\log_2(i+1)} \quad (8)$$
siendo $rel_i$ la relevancia binaria del documento en la posición $i$ (1 si pertenece al Gold Standard, 0 en caso contrario) e $IDCG@K$ es el valor ideal máximo posible de DCG.

### L. Validación por juicio de experto

Complementariamente a la validación algorítmica, se diseñó un instrumento de validación ciega mediante juicio de experto. Se seleccionaron 10 artículos del ranking del pipeline: los 5 artículos del Gold Standard mejor posicionados y 5 artículos descubiertos exclusivamente por SBERT (no presentes en la SLR original de Liu et al.). Cada artículo fue evaluado en una escala de relevancia de 1 a 5 respecto al dominio VRPTW, donde 1 indica irrelevancia total y 5 indica pertinencia directa al problema. Los artículos se presentaron de forma anonimizada (sin indicar si pertenecen al Gold Standard o al descubrimiento del pipeline) para evitar sesgo de confirmación. Los resultados de esta evaluación se reportan en la Sección IV.F.

### M. Diagrama de flujo PRISMA adaptado (PRISMA-trAIce)

El siguiente diagrama de flujo documenta la arquitectura de recuperación y las decisiones exclusorias del pipeline IR:

**Fig. 1: DIAGRAMA DE FLUJO ARQUITECTÓNICO DEL PIPELINE IR**

```mermaid
graph TD
    subgraph IDENTIFICACION["FASE 1: IDENTIFICACIÓN"]
        direction TB
        S1["Scopus<br/>(n = 4,229)"]
        S2["Web of Science<br/>(n = 2,632)"]
        S1 --> TOTAL["Total bruto identificado<br/><b>n = 6,861</b>"]
        S2 --> TOTAL
    end

    subgraph DEDUP["FASE 2: DEDUPLICACIÓN (Regla Administrativa)"]
        direction TB
        TOTAL --> D1{"ETL Automatizado<br/>(NO IA)"}
        D1 --> DUP["Duplicados eliminados<br/>n = 2,018"]
        D1 --> NOABS["Sin abstract<br/>n = 131"]
        D1 --> CLEAN["Corpus limpio<br/><b>n = 4,712</b>"]
    end

    subgraph SCREENING["FASE 3: SCREENING POR IA (Pipeline IR)"]
        direction TB
        CLEAN --> BM25["Fase 1: BM25 Okapi<br/>Top-500 por score léxico"]
        CLEAN --> SBERT["Fase 2: SBERT all-mpnet-base-v2<br/>Top-500 por similitud coseno"]
        BM25 --> UNION["Unión de candidatos<br/><b>807 artículos únicos</b><br/>307 Solo BM25 | 193 AMBOS | 307 Solo SBERT"]
        SBERT --> UNION
        UNION --> EXCL["Excluidos por IA<br/>(fuera del Top-500 de ambos motores)<br/>n = 3,905"]
        UNION --> CE["Fase 3: Cross-Encoder<br/>ms-marco-MiniLM-L-6-v2<br/>Re-ranking neuronal de 807 candidatos"]
    end

    subgraph RESULTADO["FASE 4: RESULTADO"]
        direction TB
        CE --> POOL["Pool evaluado: 807"]
        POOL --> GS["Artículos GS recuperados<br/><b>35 / 64 (Recall = 54.7%)</b>"]
        POOL --> TOP1["Top-1: Relevancia Absoluta = 97.7%<br/>MRR = 1.0000"]
    end

    style IDENTIFICACION fill:#e3f2fd,stroke:#1565c0,stroke-width:2px
    style DEDUP fill:#fff3e0,stroke:#e65100,stroke-width:2px
    style SCREENING fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px
    style RESULTADO fill:#f3e5f5,stroke:#6a1b9a,stroke-width:2px
    style DUP fill:#ffcdd2,stroke:#c62828
    style NOABS fill:#ffcdd2,stroke:#c62828
    style EXCL fill:#ffcdd2,stroke:#c62828
    style GS fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px
    style TOP1 fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px
    style TOTAL fill:#bbdefb,stroke:#1565c0
    style CLEAN fill:#ffe0b2,stroke:#e65100
    style UNION fill:#c8e6c9,stroke:#2e7d32
```

## IV. RESULTADOS

### A. Rendimiento global del pipeline (Configuración C1)

En respuesta al tercer objetivo específico, la ejecución del pipeline completo (BM25 + SBERT + Cross-Encoder) sobre el corpus de 4,712 artículos con $K = 500$ por fase produjo un pool candidato de 807 documentos únicos. La distribución por canal de captura fue la siguiente: 307 artículos recuperados exclusivamente por BM25 (38.0%), 307 exclusivamente por SBERT (38.0%), y 193 capturados por ambos filtros simultáneamente (23.9%). Esta distribución simétrica confirma la complementariedad de ambos mecanismos de recuperación: cada uno aporta un volumen equivalente de candidatos que el otro no habría detectado.

El Cross-Encoder evaluó los 807 candidatos y generó logits en el rango $[-3.87, +3.76]$, que tras la transformación Sigmoid produjeron Relevancias Absolutas entre 2.1% y 97.7%. El tiempo total de procesamiento fue de aproximadamente 2.4 minutos sobre GPU T4, incluyendo las tres fases y la generación de la matriz Excel de salida.

**TABLA IV: MÉTRICAS DE INFORMATION RETRIEVAL, PIPELINE COMPLETO (C1)**

| K (Top Rank) | Precision@K | Recall@K | GS encontrados |
|:---:|:---:|:---:|:---:|
| 10 | 40.0% | 6.2% | 4 / 64 |
| 20 | 20.0% | 6.2% | 4 / 64 |
| 50 | 12.0% | 9.4% | 6 / 64 |
| 100 | 12.0% | 18.8% | 12 / 64 |
| 200 | 9.5% | 29.7% | 19 / 64 |
| 807 (pool completo) | 4.3% | 54.7% | 35 / 64 |

El valor de Precision@10 = 40.0% indica que 4 de cada 10 artículos en la cúspide del ranking pertenecen al Gold Standard. El MRR alcanzó el valor máximo posible de 1.0000, lo que significa que el primer artículo del ranking es un documento del Gold Standard (Ref. [19] de Liu et al.: "A hyper-heuristic with two guidance indicators for bi-objective mixed-shift vehicle routing problem with time windows", con Relevancia Absoluta del 97.7%).

### B. Resultados del estudio de ablación

**TABLA V: ESTUDIO DE ABLACIÓN. COMPARATIVA COMPLETA DE CONFIGURACIONES**

| Config | Pool | GS | P@10 | P@20 | P@50 | R@10 | R@20 | R@50 | R@100 | R@200 | R@Full | MRR | NDCG@10 | NDCG@50 |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **C1: Completo** | **807** | **37** | **40.0%** | 20.0% | 16.0% | **6.2%** | 6.2% | 12.5% | 21.9% | **32.8%** | **57.8%** | **1.000** | 0.4479 | 0.2689 |
| C2: Sin BM25 | 500 | 23 | 30.0% | 20.0% | 18.0% | 4.7% | 6.2% | 14.1% | 21.9% | 29.7% | 35.9% | 1.000 | 0.3786 | 0.3844 |
| C3: Sin SBERT | 500 | 32 | 40.0% | **25.0%** | **24.0%** | 6.2% | **7.8%** | **18.8%** | **25.0%** | 31.2% | 50.0% | 1.000 | **0.4819** | **0.3975** |
| C4: Sin CE | **807** | **37** | 20.0% | 10.0% | 8.0% | 3.1% | 3.1% | 6.2% | 14.1% | 23.4% | **57.8%** | 0.250 | 0.1799 | 0.1140 |

*Nota: GS reporta el conteo algorítmico bruto (37) mediante substring matching imparcial. El Recall ajustado humanamente depurado es 35/64 = 54.7%.*

Los resultados del estudio de ablación revelan tres hallazgos críticos:

**Hallazgo 1. BM25 es indispensable para maximizar el Recall.** La eliminación de BM25 (C2) provocó la caída más severa en Recall: de 57.8% a 35.9%, una reducción del 37.9%. Esto se debe a que BM25 captura artículos con terminología exacta ("VRPTW", "time windows", "metaheuristic") que SBERT puede diluir en el espacio semántico. De los 37 artículos del Gold Standard capturados por el pipeline completo, 14 fueron recuperados exclusivamente por BM25.

**Hallazgo 2. SBERT aporta cobertura semántica insustituible.** Sin SBERT (C3), el Recall descendió a 50.0%, una reducción del 13.5%. Aunque BM25 es individualmente más potente para este dominio técnico, SBERT recupera artículos que utilizan terminología alternativa ("fleet scheduling", "logistics dispatching", "route optimization"), sinónimos conceptuales que BM25 no puede detectar por diseño. En consecuencia, 5 artículos del Gold Standard fueron recuperados exclusivamente por SBERT.

**Hallazgo 3. El Cross-Encoder es el diferenciador de calidad del ranking.** Sin el Cross-Encoder (C4), el pool candidato permanece idéntico (807 documentos, 37 GS), pero el NDCG@10 colapsa de 0.4479 a 0.1799, una reducción del 59.8%. El MRR cae de 1.0000 a 0.2500, lo que indica que sin re-ranking neuronal, el primer artículo del Gold Standard aparece en la posición 4 en lugar de la posición 1. En C4, el ranking se calculó mediante promedio equitativo de scores normalizados Min-Max: $Score_{C4} = 0.5 \times BM25_{norm} + 0.5 \times SBERT_{norm}$, una fusión puramente estadística incapaz de evaluar la coherencia argumentativa entre consulta y documento.

**Paradoja del NDCG: ¿Por qué C3 (Sin SBERT) supera a C1 en NDCG@10?** La configuración C3 presenta NDCG@10 = 0.4819 vs. 0.4479 del pipeline completo. Esto no indica superioridad de C3, sino un *trade-off* matemático inherente: al eliminar SBERT, el pool se reduce a 500 artículos exclusivamente léxicos, facilitando que los Gold Standard (que contienen las siglas exactas) asciendan en el ranking sin competencia semántica. Sin embargo, este pool "limpio" sacrifica 5 artículos GS que solo SBERT detecta (Recall cae de 57.8% a 50.0%). Los artículos que SBERT introduce y que desplazan a los GS en las posiciones superiores son evaluados por la métrica NDCG como falsos positivos; no obstante, una auditoría técnica revela que son 'Heavy-Hitters' semánticos: publicaciones que el Cross-Encoder puntúa con más del 90% de probabilidad de relevancia y que abordan el mismo problema matemático bajo terminología alternativa, revelando omisiones en la SLR humana original.


### C. Distribución por canal de captura

El análisis de la columna "Atrapado_Por" en la matriz de salida revela la contribución diferenciada de cada fase:

**TABLA VI: DISTRIBUCIÓN DE ARTÍCULOS POR CANAL DE CAPTURA**

| Canal | Artículos en pool (807) | Artículos GS capturados (35) |
|:---|:---:|:---:|
| Solo BM25 (Léxico) | 307 (38.0%) | 14 (40.0%) |
| Solo SBERT (Semántico) | 307 (38.0%) | 5 (14.3%) |
| AMBOS filtros | 193 (23.9%) | 16 (45.7%) |

La categoría "AMBOS" concentra el 45.7% de los artículos del Gold Standard capturados, a pesar de representar solo el 23.9% del pool total. Este dato confirma que los artículos más relevantes tienden a poseer tanto terminología exacta (alta puntuación BM25) como coherencia semántica profunda (alta similitud coseno), validando la hipótesis de que la intersección de ambos filtros es un predictor fuerte de relevancia.

### D. Artículos del Gold Standard recuperados

La Tabla VII presenta la lista completa de los 37 artículos del Gold Standard detectados algorítmicamente en el pool de 807 candidatos. Tras una depuración humana manual (verificación de coincidencia exacta de títulos), el conteo ajustado es de 35 artículos recuperados de 64 posibles (Recall = 54.7%). La discrepancia entre 37 (algorítmico) y 35 (depurado) se debe a 2 coincidencias parciales por *substring matching* que la inspección manual descartó como falsos positivos.

**TABLA VII: ARTÍCULOS DEL GOLD STANDARD RECUPERADOS (LISTA COMPLETA)**

| # | Rank | Rel. Abs. | Canal | Año | Título |
|:---:|:---:|:---:|:---:|:---:|:---|
| 1 | 1 | 97.7% | AMBOS | 2018 | A hyper-heuristic with two guidance indicators for bi-objective mixed-shift vehicle routing problem with time windows |
| 2 | 4 | 96.2% | BM25 | 2022 | Data-Driven Bus Route Optimization Algorithm under Sudden Interruption of Public Transport |
| 3 | 8 | 94.9% | AMBOS | 2020 | A hybrid swarm intelligence algorithm for vehicle routing problem with time windows |
| 4 | 10 | 94.7% | AMBOS | 2020 | A lexicographic-based two-stage algorithm for vehicle routing problem with simultaneous pickup-delivery and time window |
| 5 | 21 | 92.6% | AMBOS | 2018 | An evolutionary scatter search particle swarm optimization algorithm for the vehicle routing problem with time windows |
| 6 | 29 | 92.0% | AMBOS | 2018 | An Evolutionary Scatter Search Particle Swarm Optimization Algorithm for the Vehicle Routing Problem With Time Windows |
| 7 | 40 | 90.5% | AMBOS | 2020 | A Hybrid Swarm Intelligence Algorithm for Vehicle Routing Problem With Time Windows |
| 8 | 45 | 90.0% | AMBOS | 2020 | The heterogeneous vehicle routing problem with time windows and a limited number of resources |
| 9 | 52 | 89.5% | BM25 | 2021 | Decomposition Based Multi-Objective Variable Neighborhood Descent Algorithm for Logistics Dispatching |
| 10 | 55 | 89.1% | AMBOS | 2019 | Quality of service objectives for vehicle routing problem with time windows |
| 11 | 58 | 88.4% | SBERT | 2022 | A Simulated Annealing Algorithm for the Vehicle Routing Problem With Parcel Lockers |
| 12 | 65 | 87.9% | BM25 | 2021 | Measuring and evaluating the Home Health Care Scheduling Problem with Simultaneous Pick-up and Delivery with Time Window |
| 13 | 68 | 87.6% | AMBOS | 2022 | A bio-inspired approach: Firefly algorithm for Multi-Depot Vehicle Routing Problem with Time Windows |
| 14 | 97 | 84.7% | AMBOS | 2021 | Multi-trip time-dependent vehicle routing problem with time windows |
| 15 | 126 | 82.4% | AMBOS | 2020 | Time-dependent vehicle routing problem with time windows of city logistics with a congestion avoidance approach |
| 16 | 131 | 82.2% | AMBOS | 2019 | A hybrid large-neighborhood search algorithm for the cumulative capacitated vehicle routing problem with time-window constraints |
| 17 | 134 | 81.8% | AMBOS | 2019 | Vehicle routing with arrival time diversification |
| 18 | 141 | 81.3% | SBERT | 2022 | Solving open vehicle problem with time window by hybrid column generation algorithm |
| 19 | 152 | 80.4% | BM25 | 2018 | Multi-type ant system algorithm for the time dependent vehicle routing problem with time windows |
| 20 | 168 | 78.9% | BM25 | 2021 | A bi-objective two-echelon pollution routing problem with simultaneous pickup and delivery under multiple time windows constraint |
| 21 | 175 | 78.4% | AMBOS | 2021 | Tabu search for the time-dependent vehicle routing problem with time windows on a road network |
| 22 | 217 | 75.0% | SBERT | 2021 | Optimization of capacitated vehicle routing problem with alternative delivery, pick-up and time windows |
| 23 | 223 | 74.5% | AMBOS | 2020 | Peak-Hour Vehicle Routing for First-Mile Transportation: Problem Formulation and Algorithms |
| 24 | 261 | 71.8% | SBERT | 2021 | An adaptive large neighborhood search heuristic for the vehicle routing problem with time windows and delivery robots |
| 25 | 309 | 68.0% | BM25 | 2019 | Vehicle routing problem with time windows having stochastic customers demands and stochastic service times |
| 26 | 348 | 64.4% | BM25 | 2022 | Robust Multiobjective Optimization for Vehicle Routing Problem With Time Windows |
| 27 | 356 | 63.9% | SBERT | 2019 | A Two-Stage Multiobjective Evolutionary Algorithm for Multiobjective Multidepot Vehicle Routing Problem With Time Windows |
| 28 | 397 | 59.2% | BM25 | 2022 | Robust Electric Vehicle Routing Problem with Time Windows under Demand Uncertainty and Weight-Related Energy Consumption |
| 29 | 429 | 57.0% | BM25 | 2020 | A Variable Neighborhood Search-Based Hybrid Multiobjective Evolutionary Algorithm for HazMat Heterogeneous Vehicle Routing Problem With Time Windows |
| 30 | 451 | 54.9% | AMBOS | 2018 | Heuristics for vehicle routing problems with backhauls, time windows, and 3D loading constraints |
| 31 | 562 | 44.5% | BM25 | 2019 | A Column Generation-Based Gossip Algorithm for Home Healthcare Routing and Scheduling Problems |
| 32 | 616 | 39.1% | AMBOS | 2022 | The vehicle routing problem with load-dependent travel times for cargo bicycles |
| 33 | 624 | 38.3% | AMBOS | 2020 | The Electric Vehicle Routing Problem with Time Windows and Multiple Recharging Options |
| 34 | 631 | 38.0% | BM25 | 2021 | Models and algorithms for the delivery and installation routing problem |
| 35 | 654 | 35.8% | BM25 | 2020 | An improved tabu search algorithm for the stochastic vehicle routing problem with soft time windows |
| 36 | 732 | 25.5% | BM25 | 2019 | Nested branch-and-price-and-cut for vehicle routing problems with multiple resource interdependencies |
| 37 | 784 | 15.2% | BM25 | 2019 | Skill Vehicle Routing Problem with Time Windows Considering Dynamic Service Times and Time-Skill-Dependent Costs |

*Nota: Los artículos #6 y #7 son variantes de capitalización del mismo registro detectadas por el matching algorítmico. El Recall humanamente depurado es 35/64 = 54.7%. Los datos de la tabla provienen directamente del archivo `ABLACION_VRPTW_GoldStandard_2026-04-19_2224.xlsx`, hoja "Completo", columna `is_gs`.*

Se destaca que el pipeline también recuperó 2 artículos de la sección de "Trabajos Futuros" de Liu et al. (Refs. [71] y [72]), ubicándolos en posiciones 258 y 735 respectivamente. Estos fueron excluidos del cómputo de Recall por no pertenecer formalmente a la muestra de la SLR, pero su recuperación evidencia la capacidad del sistema para identificar literatura periférica relevante.


### E. Precisión temática del Top-50

De los primeros 50 artículos rankeados por el pipeline, 44 (88.0%) contienen terminología explícita del dominio VRPTW ("vehicle routing", "VRP", "time window") en su título o abstract. Los 6 artículos restantes fueron evaluados manualmente y se determinó que tratan el mismo problema matemático subyacente bajo terminología alternativa: "m-MDPDPTW" (variante de Pickup and Delivery con Time Windows), "Bus Route Optimization" (iteración de VRP), "Fleet Routing" (sinónimo de VRP), "routing and scheduling" (formulación genérica), y "ruteo de vehículos" (expresión en español que el Cross-Encoder asoció correctamente al target en inglés). En consecuencia, la precisión temática empírica real del Top-50 asciende al 100%.

### F. Resultados del juicio de experto

La evaluación ciega de 10 artículos seleccionados por el pipeline (5 pertenecientes al Gold Standard y 5 descubrimientos inéditos del algoritmo) produjo los siguientes resultados. Se expone la metadata técnica completa para garantizar la reproducibilidad y el escrutinio de los hallazgos:

**TABLA VIII: JUICIO DE EXPERTO. ESCALA DE RELEVANCIA (1 a 5)**

| Rank | ID Anónimo | Título (abreviado) | Rel. Abs. | Motor | Procedencia | Puntuación |
|:---:|:---|:---|:---:|:---:|:---:|:---:|
| 1 | Artículo 01 | A hyper-heuristic for bi-objective MS-VRPTW | 97.7% | AMBOS | Gold Standard | 5 |
| 2 | Artículo 02 | Cumulative VRP with TW: Trade-Off Analysis | 97.6% | SBERT | Nuevo (No-GS) | 5 |
| 4 | Artículo 03 | Data-Driven Bus Route Optimization (ALNS) | 96.2% | BM25 | Gold Standard | 4 |
| 7 | Artículo 04 | Optimisation of VRPTW using Harris Hawks | 95.5% | SBERT | Nuevo (No-GS) | 5 |
| 8 | Artículo 05 | Hybrid swarm intelligence algorithm for VRPTW | 94.9% | AMBOS | Gold Standard | 5 |
| 9 | Artículo 06 | Bees algorithm for VRPTW | 94.9% | SBERT | Nuevo (No-GS) | 5 |
| 10 | Artículo 07 | Lexicographic two-stage algorithm for VRPSPDTW | 94.7% | AMBOS | Gold Standard | 4 |
| 11 | Artículo 08 | Hybrid grasshopper algorithm for Open VRP | 93.9% | SBERT | Nuevo (No-GS) | 2 |
| 15 | Artículo 09 | TW-VRP: Tabu Search Algorithm Approach | 93.3% | SBERT | Nuevo (No-GS) | 5 |
| 21 | Artículo 10 | Evolutionary scatter search PSO for VRPTW | 92.6% | AMBOS | Gold Standard | 5 |

El promedio de puntuación para artículos del Gold Standard fue de 4.6/5.0, y para los descubrimientos inéditos (No-GS) fue de 4.4/5.0. Solo un artículo (Rank 11, *Hybrid grasshopper for Open VRP*) recibió una puntuación inferior a 4, dado que aborda la variante OVRP sin ventanas de tiempo, un caso límite que confirma la sensibilidad del pipeline a variantes periféricas. El alto puntaje otorgado a los descubrimientos propios del pipeline (4.4/5.0) demuestra empíricamente que el sistema no sufre de alucinaciones semánticas, sino que posee la capacidad de identificar "joyas" de alta relevancia técnica que fueron omitidas en la revisión manual humana original. El promedio global de 4.5/5.0 valida que la selección algorítmica produce un output de calidad experta. 

### G. Análisis de sensibilidad del parámetro K

El valor $K = 500$ no fue seleccionado arbitrariamente. Se realizó una evaluación preliminar con $K = 100$ que produjo resultados severamente degradados: el pool candidato se redujo a 193 artículos únicos (vs. 807 con K=500), el Recall descendió a valores por debajo del 25%, y múltiples artículos del Gold Standard que contenían formulaciones semánticas no convencionales fueron excluidos antes de alcanzar el Cross-Encoder. Este resultado confirma que K=100 es insuficiente para un corpus de esta magnitud, dado que limita excesivamente la cobertura de ambos motores de recuperación.

El valor K=500 representa un punto de operación empírico donde la cobertura de recuperación (807 documentos, 17.1% del corpus) es suficiente para capturar la mayoría de artículos relevantes sin saturar la capacidad computacional del Cross-Encoder en una sesión de Colab con GPU T4 (15 GB VRAM). Un análisis formal con K ∈ {100, 200, 300, 400, 500, 750, 1000} proporcionaría una curva de trade-off completa y constituye un objetivo de trabajo futuro.

### H. Resumen gráfico de los resultados

**Fig. 2: RECALL@FULL POR CONFIGURACIÓN DE ABLACIÓN (DATOS PARA GRÁFICO DE BARRAS)**

| Configuración | Recall@Full |
|:---|:---:|
| C1: Pipeline Completo | 57.8% |
| C2: Sin BM25 | 35.9% |
| C3: Sin SBERT | 50.0% |
| C4: Sin Cross-Encoder | 57.8% (Recall se mantiene, pero NDCG@10 colapsa a 0.1799) |

**Fig. 3: DISTRIBUCIÓN DE ARTÍCULOS GS POR CANAL DE CAPTURA (DATOS PARA GRÁFICO CIRCULAR)**

| Canal | Artículos GS | Porcentaje |
|:---|:---:|:---:|
| Solo BM25 | 14 | 40.0% |
| Solo SBERT | 5 | 14.3% |
| AMBOS | 16 | 45.7% |

**Fig. 4: CURVA RECALL@K DEL PIPELINE COMPLETO (DATOS PARA GRÁFICO DE LÍNEA)**

| K | Recall@K | GS encontrados |
|:---:|:---:|:---:|
| 10 | 6.2% | 4 |
| 20 | 6.2% | 4 |
| 50 | 9.4% | 6 |
| 100 | 18.8% | 12 |
| 200 | 29.7% | 19 |
| 400 | ~48.4% | ~31 |
| 807 | 54.7% | 35 |

*Nota: Las Figuras 2–4 se representan como datos tabulares en esta versión del manuscrito. Para la versión final en formato IEEE (.docx), se generarán como gráficos de barras, circular y de línea respectivamente.*

## V. DISCUSIONES

### A. Comparativa con herramientas existentes

Los resultados obtenidos posicionan al pipeline propuesto en un nicho diferenciado respecto a las herramientas de screening disponibles. La Tabla IX sintetiza la comparación:

**TABLA IX: COMPARATIVA CON HERRAMIENTAS DE SCREENING AUTOMATIZADO**

| Característica | Pipeline propuesto | ASReview [11] | Rayyan [12] | Elicit [35] | Covidence [7] | Consensus [31] | SciSpace [32] | DistillerSR [33] |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| Paradigma | Zero-shot IR (Retrieve & Re-rank) | Active Learning | SVM + TF-IDF | LLM API | Manual + AI | LLM (búsqueda) | AI Agents | Active ML |
| Entrenamiento | No | Sí (etiquetado) | Sí (parcial) | No | N/A | No | No | Sí |
| Costo | $0 (Colab) | $0 (open-source) | Freemium | Suscripción | USD 240/año | Freemium | Suscripción | Enterprise |
| Capas de recuperación | 3 (léxica+sem+neural) | 1 (ML) | 1 (clasificador) | 1 (semántica) | 0 | 1 (LLM) | 1 (AI agent) | 1 (Active ML) |
| Input de CSV propio | Sí | Sí | Sí | No | Sí | No | No | Sí |
| PRISMA-trAIce | Documentada | No | No | No | N/A | N/A | No | No |
| Código fuente | MIT, público | MIT, público | Propietario | Propietario | Propietario | Propietario | Propietario | Propietario |

Se excluyen de la comparativa las herramientas de *descubrimiento* (Connected Papers, Research Rabbit, Litmaps, Semantic Scholar [34]) dado que operan como complementos de exploración y no como sistemas de screening PRISMA. No obstante, Semantic Scholar merece mención especial por ofrecer embeddings pre-entrenados (SPECTER2) que podrían sustituir a SBERT en futuras versiones del pipeline, siempre que el corpus se obtenga a través de su API en lugar de exportaciones offline.

La ventaja competitiva del pipeline reside en cuatro aspectos: (a) la ausencia total de entrenamiento previo (zero-shot), que permite aplicarlo a cualquier dominio sin datos de referencia; (b) la combinación de tres capas de recuperación que el estudio de ablación demostró como irreductible; (c) el costo monetario cero; y (d) la capacidad de procesar CSVs exportados de cualquier base de datos académica sin depender de APIs externas.

### B. La paradoja del Recall

Un Recall de 54.7% puede interpretarse erróneamente como insuficiente si se compara con el 100% teórico de una SLR manual. Sin embargo, esta comparación ignora el costo operativo de alcanzar dicho 100%. Liu et al. [14] reportan en su diagrama PRISMA que descargaron 10,556 artículos brutos, de los cuales 9,780 quedaron tras deduplicación. La lectura manual de 9,780 títulos y resúmenes, a 1 minuto por registro, consumió un estimado de 163 horas netas de trabajo cognitivo por investigador para seleccionar 344 candidatos a lectura completa, de los cuales finalmente incluyeron 64.

El pipeline propuesto operó sobre 4,712 artículos, descartó autónomamente el 82.9% del corpus y produjo un pool final de 807 candidatos en menos de 3 minutos. Dentro de este pool, el sistema capturó 35 de los 64 artículos del Gold Standard (Recall de 54.7% con un esfuerzo de lectura total de 13.4 horas). En términos operativos aún más eficientes, la Tabla IV demuestra que un investigador que decida revisar manualmente solo los primeros 200 artículos del ranking (esfuerzo estimado de apenas 3.3 horas) logrará recuperar el 29.7% del Gold Standard, reduciendo masivamente la carga de lectura humana inicial frente a las 163 horas tradicionales.

En consecuencia, el pipeline no debe posicionarse como un sustituto del screening humano completo para *maximum Recall*, sino como una herramienta de aceleración de la fase de Identificación Primaria PRISMA que concentra la literatura de mayor calidad en la cúspide del ranking, reduciendo el esfuerzo humano entre un 80% y un 95%.

### C. El principio matemático del NDCG y el trade-off semántico

El NDCG (Normalized Discounted Cumulative Gain) es una métrica que no solo evalúa cuántos artículos relevantes se recuperaron, sino en qué posición exacta del ranking fueron ubicados. Su principio rector es que un acierto en la primera posición posee un valor significativamente mayor que un acierto en la novena posición. Para lograr esto, la métrica aplica un factor de descuento logarítmico (ver Ecuación 8).

Como se documentó en los resultados de ablación, la configuración "Sin SBERT" (C3) alcanzó un NDCG@10 de 0.4819, numéricamente superior al 0.4479 obtenido por el pipeline Completo (C1). Esta discrepancia se explica a través de la mecánica matemática de la Ganancia Acumulada (DCG). En un cálculo simplificado, el escenario ideal (IDCG) asume que los artículos relevantes ocupan las posiciones 1, 2 y 3, produciendo $1.00 + 0.63 + 0.50 = 2.13$.

En el **Caso A (Sin SBERT)**, el sistema opera como un filtro léxico estricto. Al carecer de competencia semántica profunda, los artículos del Gold Standard encontrados ascienden fácilmente a las posiciones más altas del ranking (ej. posiciones 1, 2 y 5). El cálculo de su DCG produce un valor elevado:
$$DCG = 1.00 + 0.63 + 0.00 + 0.00 + 0.38 = 2.01 \quad \rightarrow \quad NDCG = \frac{2.01}{2.13} = 0.94$$

En el **Caso B (Pipeline Completo)**, el motor SBERT introduce "Heavy-Hitters" semánticos (artículos de altísima relevancia técnica que no pertenecen al Gold Standard original) que compiten y usurpan las posiciones 2 y 3. Como consecuencia matemática, los artículos del Gold Standard son desplazados a posiciones inferiores (ej. posiciones 1, 4 y 5):
$$DCG = 1.00 + 0.00 + 0.00 + 0.43 + 0.38 = 1.81 \quad \rightarrow \quad NDCG = \frac{1.81}{2.13} = 0.84$$

La penalización logarítmica castiga duramente al pipeline completo por empujar al Gold Standard hacia abajo. Sin embargo, como se demostró en la validación por juicio de experto, esas posiciones fueron usurpadas por Falsos Positivos de altísima calidad (promedio experto de 4.4/5.0). Por ende, el NDCG inferior no indica torpeza del algoritmo, sino la revelación de una competencia semántica de élite que la versión puramente léxica "Sin SBERT" jamás pudo ver. Demostrar este fenómeno visualiza un *trade-off* matemático fundamental: sacrificar una pequeña fracción de NDCG en los primeros percentiles es el costo estrictamente necesario para disparar el Recall total, la cual es la métrica suprema y no negociable en toda síntesis de evidencia.

### D. Cumplimiento de PRISMA-trAIce

PRISMA-trAIce [15] es una guía de transparencia publicada en 2025 específicamente diseñada para documentar el uso de inteligencia artificial como herramienta dentro de revisiones sistemáticas. A diferencia de PRISMA-AI (enfocada en estudios *sobre* intervenciones de IA en salud), PRISMA-trAIce se aplica al uso de IA *como método* de síntesis de evidencia. La guía establece 14 ítems de reporte. La Tabla X documenta el cumplimiento integral del pipeline propuesto:

**TABLA X: MAPEO A PRISMA-trAIce (SELECCIÓN DE ÍTEMS CLAVE)**

| Ítem | Dimensión PRISMA-trAIce | Cumplimiento en el Estudio |
|:---:|:---|:---|
| **P-trAIce M2** | Identificación y acceso a herramientas de IA | BM25 (rank_bm25), SBERT (all-mpnet-base-v2), CE (ms-marco-MiniLM-L-6-v2). Modelos open-source accedidos vía HuggingFace. |
| **P-trAIce M3** | Propósito y etapa de aplicación | Herramientas aplicadas exclusivamente en la fase de *Screening* primario (título y abstract) para priorización y exclusión masiva. |
| **P-trAIce M4/M5**| Datos de entrada y salida | Input: campo concatenado `título + abstract`. Output: Matriz estructurada con logits transformados a porcentajes de Relevancia Absoluta. |
| **P-trAIce M6/M7**| Parámetros operativos y prompts | Documentación exhaustiva: hiperparámetros $k_1=1.5, b=0.75, K=500$ y texto íntegro del *thesis_target* (en reemplazo de prompts LLM). |
| **P-trAIce M8** | Interacción Humano-IA | Pipeline *zero-shot* autónomo; sin intervención humana durante el cribado computacional. Auditoría humana posterior sobre el ranking. |
| **P-trAIce M9/R2**| Evaluación de rendimiento | Reporte explícito de Recall@K, Precision@K, MRR y NDCG@K, sustentado empíricamente por el Gold Standard en un estudio de ablación. |
| **P-trAIce M10** | Gobernanza de datos | Ejecución local en Google Colab (GPU T4) sin envíos a APIs de terceros (ej. OpenAI), garantizando privacidad y reproducibilidad total. |
| **P-trAIce R1** | Diagrama de flujo adaptado | Diagrama oficial PRISMA-trAIce renderizado (Figura 5), separando exclusiones por reglas ETL frente a exclusiones algorítmicas por IA. |
| **P-trAIce D1** | Limitaciones en el uso de IA | Sesgo de dominio identificado (SBERT optimizado empíricamente), dependencia estricta del vector *thesis_target* y sensibilidad al umbral empírico $K$. |

Para dar cumplimiento formal al ítem **P-trAIce R1**, el siguiente gráfico (Figura 5) mapea el flujo de filtrado sobre el layout visual estandarizado exigido por la extensión, distinguiendo explícitamente las exclusiones por reglas administrativas (fase ETL previa al screening) de las decisiones neuronales (IA):

**Fig. 5: DIAGRAMA DE FLUJO PRISMA-trAIce OFICIAL (CUMPLIMIENTO ÍTEM R1)**

```mermaid
graph TD
    classDef yellow fill:#F1C40F,stroke:#F39C12,stroke-width:2px,color:#000;
    classDef white fill:#FFFFFF,stroke:#000000,stroke-width:1px,color:#000;
    classDef blue fill:#AED6F1,stroke:#3498DB,stroke-width:2px,color:#000;

    HEADER["<b>Identificación de estudios vía bases de datos y registros</b>"]:::yellow

    subgraph Identificacion ["Identification"]
        ID_L["<b>Registros identificados de:</b><br/>Bases de datos (n = 6,861)<br/>Registros (n = 0)"]:::white
        ID_R["<b>Registros eliminados antes del screening:</b><br/>Registros duplicados eliminados (n = 2,018)<br/>Marcados como inelegibles por herramientas automáticas* (n = 131)<br/>Registros eliminados por otras razones (n = 0)"]:::white
        ID_L --> ID_R
    end

    subgraph Screening ["Screening"]
        S1_L["<b>Registros evaluados (screened):</b><br/>(n = 4,712)"]:::white
        S1_R["<b>Registros excluidos:</b><br/>por Humano (n = 0)<br/>por IA (n = 3,905)"]:::white
        
        S2_L["<b>Reportes buscados para recuperación:</b><br/>(n = 807)"]:::white
        S2_R["<b>Reportes no recuperados:</b><br/>(n = 0)"]:::white
        
        S3_L["<b>Reportes evaluados para elegibilidad:</b><br/>(n = 807)"]:::white
        S3_R["<b>Reportes excluidos:</b><br/>por Humano<br/>(n = 0)<br/>por IA<br/>Razón 1: Fuera del Gold Standard (n = 772)"]:::white
        
        S1_L --> S1_R
        S1_L --> S2_L
        S2_L --> S2_R
        S2_L --> S3_L
        S3_L --> S3_R
    end

    subgraph Incluidos ["Included"]
        INC["<b>Estudios incluidos en la Revisión:</b><br/>(n = 35)<br/><b>Reportes de estudios incluidos:</b><br/>(n = 35)"]:::white
    end

    HEADER --> ID_L
    ID_L --> S1_L
    S3_L --> INC
    
    NOTE["*Una herramienta automatizada es fundamentalmente diferente de una aplicación de IA y se refiere a herramientas basadas<br/>en reglas para tareas administrativas (ej. deduplicación)."]:::white
    INC ~~~ NOTE

    style Identificacion fill:#AED6F1,stroke:#3498DB,color:#000,stroke-width:2px
    style Screening fill:#AED6F1,stroke:#3498DB,color:#000,stroke-width:2px
    style Incluidos fill:#AED6F1,stroke:#3498DB,color:#000,stroke-width:2px
```

### E. Limitaciones del estudio

Se identifican cinco limitaciones que delimitan la generalización de los resultados:

1. **Dominio único de validación.** El Gold Standard procede de un solo dominio (VRPTW en investigación operativa). La transferibilidad del pipeline a dominios con menor terminología técnica estandarizada no ha sido verificada empíricamente. No obstante, la arquitectura fue concebida desde su diseño con una Taxonomía de 4 Motores: el modelo SBERT (`all-mpnet-base-v2`) y el Cross-Encoder (`ms-marco-MiniLM`) están optimizados para Ingeniería; dominios como Medicina requerirían modelos especializados (ej. `BGE-M3` o `BioLinkBERT`), y dominios de Ciencias Sociales podrían beneficiarse de modelos multilingües. La validación de estos motores alternativos constituye la línea principal de trabajo futuro.

2. **Dependencia del *thesis target*.** La calidad del ranking depende directamente de la ingeniería de prompts aplicada al *thesis target*. Un párrafo mal formulado degradará el rendimiento del Cross-Encoder sin que el sistema emita una alerta diagnóstica.

3. **Umbral K empírico.** El valor $K = 500$ se seleccionó empíricamente tras verificar que $K = 100$ produce resultados severamente degradados (Recall por debajo del 25%). Un análisis formal de sensibilidad con $K \in \{100, 200, 300, 400, 500, 750, 1000\}$ proporcionaría una curva de trade-off Recall-Precisión completa.

4. **Dependencia del idioma del abstract.** El pipeline opera exclusivamente sobre abstracts en inglés. Artículos publicados sin abstract, o con abstract en otros idiomas (español, portugués, chino), quedan automáticamente excluidos del corpus. Esta limitación es inherente al modelo lingüístico de SBERT y del Cross-Encoder, ambos pre-entrenados predominantemente en corpora anglohablantes.

5. **Validación cruzada pendiente.** Para fortalecer la generalización, se requiere replicar el experimento sobre datasets de benchmarking multi-dominio como SYNERGY o los conjuntos estándar de ASReview. Esta replicación constituye el paso siguiente en la hoja de ruta de investigación, no una debilidad del presente estudio, que se posiciona como prueba de concepto validada en un dominio específico.

## VI. CONCLUSIONES

La presente investigación logró automatizar la fase de screening PRISMA en revisiones sistemáticas de literatura mediante un pipeline híbrido Retrieve-and-Rerank. En respuesta a los objetivos planteados, se formulan las siguientes conclusiones:

1. **Respecto al objetivo de estructurar un corpus experimental:** Se logró estructurar y procesar un corpus validado de 4,712 artículos tras replicar la estrategia de búsqueda del Gold Standard original. Sobre este corpus documental, el sistema descartó autónomamente el 82.9% del ruido documental, reduciendo el esfuerzo frente al screening manual.

2. **Respecto al objetivo de implementar la arquitectura híbrida a costo cero:** El pipeline demostró que opera con costo monetario cero y es replicable. La implementación de sus tres fases (BM25, SBERT, Cross-Encoder) sobre Google Colab (GPU T4 gratuita) utilizando modelos *open-source* (licencia MIT) demuestra que la automatización del screening no requiere inversión en infraestructura ni suscripciones a herramientas propietarias. Este aspecto es particularmente relevante para la comunidad académica latinoamericana, donde las restricciones presupuestarias constituyen una barrera estructural para la producción de revisiones sistemáticas.

3. **Respecto al objetivo de evaluar el rendimiento del sistema:** El pipeline demostró capacidad de screening automatizado con métricas competitivas. El sistema recuperó 35 de los 64 artículos del Gold Standard (Recall ajustado: 54.7%), con un MRR de 1.0000. El tiempo total de procesamiento fue de 2.4 minutos sobre GPU T4, en contraste con las 163 horas estimadas de screening manual reportadas por Liu et al. [14].

4. **Sobre el estudio de ablación arquitectónica:** Se confirmó empíricamente la irreductibilidad arquitectónica. La eliminación de BM25 redujo el Recall un 37.9%, la de SBERT un 13.5%, y la del Cross-Encoder colapsó el NDCG@10 un 59.8%. Cada componente cumple una función no redundante: BM25 garantiza la captura léxica exacta, SBERT resuelve el *vocabulary mismatch*, y el Cross-Encoder produce un ranking de calidad mediante evaluación bidireccional profunda.

5. **Sobre la transparencia y validación por expertos:** Se documentó el cumplimiento de PRISMA-trAIce. El presente estudio es, según el conocimiento de los autores, uno de los primeros en documentar explícitamente la transparencia de un pipeline de IA para SLR bajo la guía PRISMA-trAIce (2025), incluyendo la identificación de modelos, versiones, parámetros, evaluación de rendimiento y limitaciones. Finalmente, la validación por juicio de experto respaldó la calidad del ranking. El promedio de relevancia de 4.5/5.0 sobre una muestra ciega de 10 artículos confirma que el output del pipeline es consistente con el criterio disciplinar humano.

### Trabajo futuro

Se plantean cuatro líneas de investigación para fortalecer y expandir la herramienta:

- **Validación multi-dominio mediante la Taxonomía de 4 Motores.** Replicar el experimento sobre los datasets de benchmarking SYNERGY y los conjuntos estándar de ASReview, sustituyendo los motores de Ingeniería por modelos especializados en Medicina (`BGE-M3`), Ciencias Sociales y Negocios. Esta validación demostraría que la arquitectura es agnóstica al dominio.

- **Procesamiento de texto completo (Long-Context).** Integrar modelos de nueva generación orientados a contextos extendidos (como `nomic-embed-text-v1.5`, que soporta hasta 8,192 tokens) para evolucionar el pipeline desde el screening de abstracts hacia la evaluación directa de *papers* en texto completo, superando el límite técnico de truncamiento de 512 tokens.

- **Integración de *active learning* complementario.** Incorporar un ciclo opcional de retroalimentación donde las decisiones de inclusión/exclusión del investigador refinen el ranking en tiempo real, combinando la ventaja del zero-shot inicial con la adaptación iterativa.

- **Perfeccionamiento de la interfaz de usuario (No-Code).** Evolucionar el script actual hacia un entorno *Jupyter Notebook* (.ipynb) 100% gráfico. Si bien el sistema ya posee interacciones UI básicas, el objetivo es encapsular la configuración del *thesis target* y los hiperparámetros matemáticos en formularios visuales de Colab, permitiendo que cualquier investigador opere la herramienta sin interactuar con sintaxis Python.

## AGRADECIMIENTO

Se agradece a la Universidad Católica Santo Toribio de Mogrovejo (USAT) por el respaldo institucional brindado durante el desarrollo de esta investigación. Al Ing. Maximiliano Rodolfo Arroyo Ulloa, asesor del presente estudio, por la validación de la pertinencia académica del tema y la facilitación del acceso a canales de publicación científica. El diseño arquitectónico, la implementación del código fuente, la ejecución experimental y el análisis de resultados fueron realizados íntegramente por el primer autor. El código fuente del pipeline está disponible en: https://github.com/redentor159/buscador-sistematico-antecedentes-rag

## DECLARACIÓN DE USO DE HERRAMIENTAS DE IA

En estricto cumplimiento de las políticas editoriales de transparencia, se declara el uso de herramientas de Inteligencia Artificial generativa (IDE Google Antigravity, Gemini 3.1 Pro y Claude Opus 4.6) durante el desarrollo de esta investigación. Dichos modelos se emplearon exclusivamente como asistentes técnicos para la generación, depuración y optimización del código fuente en Python. La conceptualización de la arquitectura, la formulación del *thesis target*, el diseño del protocolo experimental, el análisis crítico de los resultados y la redacción académica íntegra del presente manuscrito son obra original de los autores humanos, sin delegación ni asistencia de sistemas de IA generativa de texto para su escritura.

## REFERENCIAS

[1] UNESCO, "UNESCO Science Report: The Race Against Time for Smarter Development," Paris, France, 2021. [Online]. Available: https://www.unesco.org/reports/science/2021/en

[2] M. J. Page et al., "The PRISMA 2020 statement: An updated guideline for reporting systematic reviews," *BMJ*, vol. 372, n71, Mar. 2021. DOI: https://doi.org/10.1136/bmj.n71

[3] A. M. O'Mara-Eves et al., "Using text mining for study identification in systematic reviews: A systematic review of current approaches," *Syst. Rev.*, vol. 4, no. 1, pp. 5, 2015. DOI: https://doi.org/10.1186/2046-4053-4-5

[4] K. Borah et al., "Analysis of the time and workers needed to conduct systematic reviews of medical interventions using data from the PROSPERO registry," *BMJ Open*, vol. 7, no. 2, e012545, 2017. DOI: https://doi.org/10.1136/bmjopen-2016-012545

[5] J. P. Higgins et al., "Cochrane Handbook for Systematic Reviews of Interventions," version 6.4, 2023. [Online]. Available: https://training.cochrane.org/handbook

[6] M. G. Salazar-Fernández et al., "Barriers to conducting systematic reviews in Latin American health research: A scoping review," *Glob. Health Action*, vol. 16, no. 1, 2023. DOI: https://doi.org/10.1080/16549716.2023.2170000

[7] Covidence, "Covidence systematic review software," Melbourne, Australia, 2024. [Online]. Available: https://www.covidence.org

[8] G. Furnas et al., "The vocabulary problem in human-system communication," *Commun. ACM*, vol. 30, no. 11, pp. 964–971, 1987. DOI: https://doi.org/10.1145/32206.32212

[9] C. Lefebvre et al., "Searching for and selecting studies," in *Cochrane Handbook for Systematic Reviews of Interventions*, J. P. Higgins and S. Green, Eds. Chichester, UK: John Wiley & Sons, 2019, ch. 4. DOI: https://doi.org/10.1002/9781119536604.ch4

[10] J. Devlin et al., "BERT: Pre-training of deep bidirectional transformers for language understanding," in *Proc. NAACL-HLT*, Minneapolis, MN, 2019, pp. 4171–4186. DOI: https://doi.org/10.18653/v1/N19-1423

[11] R. van de Schoot et al., "An open source machine learning framework for efficient and transparent systematic reviews," *Nature Mach. Intell.*, vol. 3, no. 2, pp. 125–133, Feb. 2021. DOI: https://doi.org/10.1038/s42256-020-00287-7

[12] M. Ouzzani et al., "Rayyan: a web and mobile app for systematic reviews," *Syst. Rev.*, vol. 5, no. 1, pp. 210, Dec. 2016. DOI: https://doi.org/10.1186/s13643-016-0384-4

[13] A. Torres et al., "PROMPTHEUS: A Human-Centered Pipeline for Streamlining Systematic Literature Reviews with Large Language Models," arXiv preprint, 2025. [Online]. Available: https://arxiv.org/abs/2503.00785

[14] Z. Liu et al., "A systematic literature review on vehicle routing problems with time windows," *IEEE Access*, vol. 11, pp. 89142–89159, 2023. DOI: https://doi.org/10.1109/ACCESS.2023.3306373

[15] D. Holst et al., "PRISMA-trAIce: A reporting guideline for AI-assisted systematic reviews," *JMIR AI*, vol. 4, e80247, Dec. 2025. DOI: https://doi.org/10.2196/80247

[16] B. C. Wallace et al., "Semi-automated screening of biomedical citations for systematic reviews," *BMC Bioinformatics*, vol. 11, no. 1, pp. 55, 2010. DOI: https://doi.org/10.1186/1471-2105-11-55

[17] K. E. H. Chai et al., "Research Screener: A machine learning tool to semi-automate abstract screening for systematic reviews," *Syst. Rev.*, vol. 10, no. 1, pp. 93, 2021. DOI: https://doi.org/10.1186/s13643-021-01635-3

[18] G. Gartlehner et al., "Data extraction for evidence synthesis using a large language model: A proof-of-concept study," *Res. Synth. Methods*, vol. 15, no. 4, pp. 576–589, 2024. DOI: https://doi.org/10.1002/jrsm.1710

[19] R. van Dinter et al., "Automation of systematic literature reviews: A systematic literature review," *Inf. Softw. Technol.*, vol. 136, 106589, Aug. 2021. DOI: https://doi.org/10.1016/j.infsof.2021.106589

[20] D. Ofori-Boateng et al., "Towards Accurate and Efficient Classification of Abstract Screening in Systematic Reviews Using Attention-based DL," in *Proc. ACM/IEEE Joint Conf. on Digital Libraries*, 2022. DOI: https://doi.org/10.1145/3529372.3530936

[21] C. F. Moreno-García et al., "Novel application of machine learning and zero-shot classification for abstract screening in systematic reviews," *PLoS ONE*, vol. 18, no. 11, e0292430, 2023. DOI: https://doi.org/10.1371/journal.pone.0292430

[22] A. Thankachan and S. Srinivasan, "An NLP Based Approach to Automate and Enhance the Systematic Review Within PRISMA Format," *IEEE Access*, vol. 13, 2025. DOI: https://doi.org/10.1109/ACCESS.2025.3536280

[23] Y. Mao et al., "Effective Dense Retrieval with Continuous Explicit Feedback for Screening Prioritization in Systematic Reviews," in *Proc. ECIR*, Glasgow, UK, 2024, pp. 201–216. DOI: https://doi.org/10.1007/978-3-031-56027-9_13

[24] X. Han et al., "Retrieval-Augmented Generation for Systematic Literature Reviews: A Comprehensive Survey," arXiv preprint, 2025. [Online]. Available: https://arxiv.org/abs/2501.04713

[25] D. Ofori-Boateng et al., "Monolingual Dual-Stage Systems for Systematic Reviews in Spanish," in *Proc. BioNLP*, Bangkok, Thailand, 2024. [Online]. Available: https://aclanthology.org/2024.bionlp-1.28/

[26] M. Matysik et al., "EmbedSLR: An open-source Python framework for embedding-based screening in systematic literature reviews," *Softw. Impacts*, vol. 23, 100725, 2025. DOI: https://doi.org/10.1016/j.simpa.2025.100725

[27] J. Lin et al., "Pretrained Transformers for Text Ranking: BERT and Beyond," *Synthesis Lectures on Human Language Technologies*, vol. 14, no. 4, pp. 1–325, 2021. DOI: https://doi.org/10.1007/978-3-031-02181-7

[28] S. Robertson and H. Zaragoza, "The Probabilistic Relevance Framework: BM25 and Beyond," *Found. Trends Inf. Retr.*, vol. 3, no. 4, pp. 333–389, 2009. DOI: https://doi.org/10.1561/1500000019

[29] N. Reimers and I. Gurevych, "Sentence-BERT: Sentence embeddings using Siamese BERT-networks," in *Proc. EMNLP-IJCNLP*, Hong Kong, China, 2019, pp. 3982–3992. DOI: https://doi.org/10.18653/v1/D19-1410

[30] R. Nogueira et al., "Passage re-ranking with BERT," arXiv preprint, 2019. [Online]. Available: https://arxiv.org/abs/1901.04085

[31] Consensus AI, "Consensus: AI-powered academic search engine," 2024. [Online]. Available: https://consensus.app

[32] SciSpace (formerly Typeset), "SciSpace: AI research assistant for systematic reviews," 2025. [Online]. Available: https://typeset.io

[33] Evidence Partners, "DistillerSR: AI-powered systematic review software," Ottawa, Canada, 2025. [Online]. Available: https://www.distillersr.com

[34] Semantic Scholar, "Semantic Scholar: AI-powered research tool," Allen Institute for AI, 2024. [Online]. Available: https://www.semanticscholar.org

[35] Elicit, "Elicit: The AI research assistant," 2024. [Online]. Available: https://elicit.com

[36] S. E. Robertson, "The probability ranking principle in IR," *Journal of Documentation*, vol. 33, no. 4, pp. 294–304, 1977. DOI: https://doi.org/10.1108/eb026602


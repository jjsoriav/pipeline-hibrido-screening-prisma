# 🎓 Pipeline Híbrido de Recuperación de Información para Screening PRISMA

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/drive/1HtOkZc1HA6B6NM8WnpwahqkBsPXKivIv?usp=sharing)
![Google Colab](https://img.shields.io/badge/Google%20Colab-T4%20GPU-F9AB00.svg)
![Cost](https://img.shields.io/badge/Cost-$0_(Colab)-success)
![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![Methodology](https://img.shields.io/badge/Methodology-PRISMA_Aligned-blue)
![Architecture](https://img.shields.io/badge/Architecture-Retrieve_%26_Re--Rank-purple)
![License](https://img.shields.io/badge/License-MIT-lightgrey.svg)
![Version](https://img.shields.io/badge/Version-v3.0-blue)
![Models](https://img.shields.io/badge/Models-6_verified-brightgreen)
![Status](https://img.shields.io/badge/Status-Production_Ready-success)

🚀 **Demo en vivo (1 clic)**: Ejecuta el pipeline completo de inmediato en Google Colab con GPU T4 gratuita:  
👉 [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/drive/1HtOkZc1HA6B6NM8WnpwahqkBsPXKivIv?usp=sharing)

> **Tagline**: Motor de búsqueda académica híbrida para optimizar y priorizar el screening PRISMA. Ejecutable en Google Colab con GPU T4 gratuita, sin APIs comerciales, con taxonomía de 4 arquitecturas discipline-aware orientadas a mitigar la deriva semántica.

---

## 📋 Tabla de Contenidos

- [Resumen Ejecutivo](#-resumen-ejecutivo)
- [¿Qué problema resuelve?](#-qué-problema-resuelve)
- [Características principales](#-características-principales)
- [Demo en vivo](#-demo-en-vivo)
- [Instalación rápida](#-instalación-rápida)
- [Uso paso a paso](#-uso-paso-a-paso)
- [Catálogo de modelos](#-catálogo-de-modelos)
- [Arquitectura](#arquitectura)
- [Casos de uso y validaciones](#-casos-de-uso-y-aplicaciones-verificadas)
- [Validación y benchmarks](#-validación-y-benchmarks)
- [Diferenciación vs herramientas existentes](#-diferenciación-vs-herramientas-existentes)
- [Documentación completa](#-documentación-completa)
- [Cómo citar](#-cómo-citar)
- [Estado del Proyecto y Decisiones](#estado-del-proyecto-y-decisiones)
- [Licencia](#-licencia)
- [Autor y contacto](#autor-y-contacto)


---

## 🎯 Resumen Ejecutivo

El **Pipeline Híbrido de Recuperación de Información para Screening PRISMA** es un motor de búsqueda académica implementado en Python sobre Google Colab (GPU T4, costo monetario cero*), diseñado para asistir y acelerar la priorización de registros durante la fase de **screening PRISMA** en revisiones sistemáticas de literatura (SLR).

*\*El costo cero depende del uso bajo la capa gratuita estándar de Google Colab.*

El pipeline encadena tres etapas complementarias de *Information Retrieval* — **BM25 Okapi** (recuperación léxica), **SBERT all-mpnet-base-v2** (recuperación semántica densa, con soporte alternativo para `nomic-embed-text-v1.5`) y **Cross-Encoder ms-marco-MiniLM-L-6-v2** (re-ranking neuronal) — en una arquitectura **Sparse → Dense → Rerank** que opera en modo **zero-shot**: no requiere datos de entrenamiento ni etiquetado humano previo.

### Contribución original

El sistema introduce una **taxonomía de 4 arquitecturas de cross-encoder discipline-aware** (Ingeniería, Negocios, Ciencias Sociales y un perfil exploratorio de alta abstracción para Medicina) orientada a mitigar la **Deriva Semántica**: un modelo más nuevo o con mayor cantidad de parámetros no es universalmente superior para tareas de extracción técnica. Para dominios con terminología estandarizada (como ingeniería industrial: MTO, EOQ, (R,s,S), ALNS), un reranker directo y calibrado prioriza las palabras clave y relaciones funcionales exactas sin desviarse hacia conceptos abstractos.

### ⚖️ Alineación Normativa (Compliance)

El pipeline genera automáticamente el diagrama PRISMA 2020 con formato PRISMA-trAIce (diferenciando fases *by Human* / *by AI*), facilitando la transparencia algorítmica y la reproducibilidad científica.

Sin embargo, **el cumplimiento metodológico requiere trabajo humano ineludible**. Esta herramienta actúa como un priorizador asistencial, no como un sustituto del rigor o juicio científico:

- 📄 **PRISMA 2020:** El investigador debe documentar las cadenas de búsqueda por cada base de datos (Scopus, WoS, etc.) y justificar los criterios finales de inclusión y exclusión.
- 🤖 **PRISMA-trAIce / Supervisión Humana:** El investigador debe mantener supervisión activa (*human-in-the-loop*). El pipeline genera el ranking y recomendaciones Top-N, pero **no toma la decisión final de inclusión**.


### 🤝 Casos de Uso

- ✅ **Revisiones Sistemáticas de Literatura (SLR)** bajo metodología PRISMA / PRISMA-trAIce
- ✅ **Mapeos Sistemáticos** y estudios bibliométricos
- ✅ **Estado del Arte** para tesis de Pregrado, Maestría y Doctorado
- ✅ **Screening masivo reproducible** de metadatos bibliométricos (sin dependencias de APIs comerciales)
- ✅ **Flexibilidad temática**: Configuraciones adaptadas para dominios estructurados (Ingeniería, Negocios, Ciencias Sociales) y perfiles exploratorios de alta abstracción (Medicina).

---

## ❓ ¿Qué problema resuelve?

Un investigador que conduce una SLR enfrenta corpus de miles de registros exportados de bases de datos académicas. Estas bases operan con lógica booleana, lo que genera dos limitaciones estructurales identificadas en la literatura:

| Problema | Causa raíz | Impacto documentado en literatura |
|---|---|---|
| **Silencio Documental** | El autor del paper usó sinónimos no previstos en la cadena booleana (*Vocabulary Mismatch*) | Omisión potencial de registros relevantes que no coinciden textualmente con la consulta |
| **Fatiga Cognitiva** | Lectura y tamizaje manual de miles de abstracts en la fase de *Screening* | Decenas de horas de lectura manual propensas a inconsistencias y sesgos humanos |

### La Solución

Un pipeline *Retrieve & Re-Rank* de tres capas que:

- **Mitiga el silencio documental** combinando búsqueda léxica exacta (BM25) con comprensión semántica contextual (SBERT)
- **Reduce la fatiga cognitiva** ordenando el corpus mediante un clasificador de relevancia profunda (Cross-Encoder)
- **Opera en zero-shot** — no requiere que el usuario etiquete previamente artículos como "relevante/irrelevante"
- **Costo $0*** — ejecutable en Google Colab con GPU T4 gratuita (sujeto a las cuotas y límites de inactividad de la plataforma)
- **Alineado con PRISMA-trAIce** — diseñado nativamente para documentar el cumplimiento de los 14 ítems de transparencia en uso de IA para revisiones sistemáticas (Holst et al., 2025)

---

## ✨ Características principales

### Arquitectura de búsqueda e Interfaz
- 🔄 **ETL universal multi-fuente** (Scopus, WoS, EBSCO, OpenAlex, Lens.org, Europe PMC, +9 fuentes)
- 🔍 **BM25 Okapi** léxico (k₁=1.5, b=0.75) sin límite de tokens
- 🧠 **SBERT bi-encoder** (MPNet por defecto o Nomic v1.5 con prefijos de tarea) con cache de embeddings MD5
- ⚖️ **Cross-encoder re-ranking** con taxonomía de 4 arquitecturas discipline-aware
- 📋 **Validador de thesis_target**: 6 checks de calidad no bloqueantes antes de ejecutar
- 📝 **Asistente thesis_target opcional**: formulario ipywidgets con 4 campos de guía en inglés
- 🎛️ **Selector central v3.0**: perfiles por disciplina y exportación, HUD ejecutivo en tiempo real, guardia de GPU T4 y respaldo opcional en Google Drive propio

### Salidas, Visualización y Screening
- 📊 **Tabla Pódium Final** con CSS scoped, links clicables y scroll horizontal
- 🎛️ **Búsqueda interactiva en tiempo real**: panel ipywidgets con sliders (año, % relevancia) para explorar resultados
- ☁️ **Word Cloud (Nube de palabras)**: visualización automática de los términos clave más frecuentes del corpus
- 📊 **Hoja Screening_Manual en Excel**: 17 columnas con dropdowns de decisión humana (dual screening PRISMA) y 19 razones de exclusión
- 📤 **Export Top-N unificado**: 8 opciones (Todo, Top-10/20/50/100/200, Solo PDF, Solo AMBOS) + n_custom
- 🐰 **Seed Pack para snowballing visual**: CSV Top-20 compatible con Research Rabbit, Local Citation Network y Litmaps
- 📄 **PDFs gratis** (Unpaywall) con descarga bulk concurrente
- 📈 **Diagrama PRISMA-trAIce 2025** automático (formato oficial, 100% español)
- 🎯 **Export ASReview**: CSV compatible para import directo a ASReview (active learning screening)
- 📋 **Hoja Metadata** en Excel con 11 secciones para reproductibilidad
- 📤 **Exportación multi-formato**: Excel, CSV, BibTeX, RIS

### Calidad y reproducibilidad
- 🎯 **Auditoría de calidad del corpus** (semáforo visual de completitud)
- 📝 **Cache de embeddings** con hash MD5 (muestreo equidistante + modelo + tamaño corpus)
- 🔄 **5 prompts secuenciales** para síntesis bibliométrica post-recuperación
- ⚡ **Descarga y cache local de modelos** desde HuggingFace Hub
- 🛡️ **Fallback OOM de GPU** (conmutación automática a CPU si la memoria de GPU se satura)

### Compliance y Metodología
- ✅ **PRISMA 2020**: Automatiza el diagrama de flujo y extracción de metadatos de exclusión
- ✅ **PRISMA-trAIce**: Formato oficial de IA transparente (diferenciación *by Human / by AI*)
- ⚖️ **Supervisión Humana**: Diseñado para asistencia zero-shot sin delegar la decisión final humana


---

## 🎬 Demo en vivo

El pipeline se ejecuta de forma interactiva directamente en Google Colab. No requiere instalación local ni servidores externos:

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/drive/1HtOkZc1HA6B6NM8WnpwahqkBsPXKivIv?usp=sharing)

> 💡 **Decisión de diseño**: En lugar de desplegar una app web externa en servidores con recursos limitados o de pago, el notebook de Google Colab cumple nativamente la función de demo interactiva y entorno productivo, garantizando acceso a GPU T4 gratuita y total privacidad de los datos al investigador (ver [docs/architecture.md](docs/architecture.md#11-decisiones-de-diseño-y-features-descartados-fuera-de-alcance)).

---

## 🚀 Instalación rápida

### Opción 1: Google Colab (RECOMENDADO, $0)

1. **Abre el notebook en Colab**: clic en el badge superior ☝️ (o sube el archivo único [`hybrid_search_colab_v3.ipynb`](hybrid_search_colab_v3.ipynb))
2. **Activa GPU T4**: `Entorno de ejecución → Cambiar tipo → T4 GPU` (el Paso 1 verifica la GPU automáticamente)
3. **Sube tus CSVs** exportados de Scopus, WoS, EBSCO, OpenAlex, Lens o Europe PMC
4. **Ejecuta los pasos 1 al 9** secuencialmente (también disponible como script fuente único en [`src/hybrid_search_colab_v3.py`](src/hybrid_search_colab_v3.py))

### Opción 2: Local (Python 3.10+)

Para entornos locales con soporte para scripts o automatización en lote, utiliza el motor modular [pipeline_hibrido_prisma.py](pipeline_hibrido_prisma.py):

```bash
git clone https://github.com/redentor159/pipeline-hibrido-screening-prisma.git
cd pipeline-hibrido-screening-prisma
pip install -r requirements.txt
python pipeline_hibrido_prisma.py
```

O integralo directamente en tu propio flujo de análisis en Python:

```python
from pipeline_hibrido_prisma import cargar_y_limpiar_datos, ejecutar_pipeline_hibrido

# Ingestar y unificar archivos de bases de datos académicas
df_corpus = cargar_y_limpiar_datos("data/")

# Ejecutar pipeline de 3 capas
df_final, df_pool, metadatos = ejecutar_pipeline_hibrido(
    df_corpus,
    query="Make-to-order production scheduling and inventory control"
)

# Inspeccionar el Top-10 priorizado
print(df_final[['Rank', 'title', 'Score_Definitivo_CE', 'Relevancia_Absoluta (%)']].head(10))
```

### Opción 3: Docker — DESCARTADO

> **Nota**: Docker fue evaluado y descartado. El caso de uso principal es Google Colab (gratis, GPU T4). Para uso local, la Opción 2 (Python local) es suficiente. Ver [docs/architecture.md](docs/architecture.md#11-decisiones-de-diseño-y-features-descartados-fuera-de-alcance) para la justificación técnica de descartes.


---

## 📖 Uso paso a paso

### Paso 1: Preparar tus CSVs

Exporta tus búsquedas desde las bases de datos académicas:

| Fuente | Formato | Notas |
|--------|---------|-------|
| Scopus | CSV | Export → "Citations Only" (máx 20,000) |
| Web of Science | XLS o TXT (tab-separated) | Hasta 5,000 por descarga |
| EBSCO | CSV | Bulk Export (hasta 25,000) |
| OpenAlex | CSV o XLSX | Web export con columnas normalizadas |
| Lens.org | CSV | Hasta 50,000 con cuenta académica |
| Europe PMC | CSV | Hasta 50,000 |

### Paso 2: Subir a Colab

Arrastra tus archivos al panel lateral 📁 de Colab, o usa el botón de subida al inicio del notebook.

### Paso 3: Configurar `thesis_target`

El `thesis_target` es el **alma del sistema**: un párrafo denso de 50-250 palabras con la esencia técnica de tu investigación. Se recomienda generarlo con un LLM a partir de tu protocolo de tesis.

**Reglas de oro**:
1. **Longitud óptima**: 100-250 palabras (MPNet trunca a 384 tokens ≈ 300 palabras)
2. **Estructura de 4 segmentos**:
   - (a) Dominio y objetivo
   - (b) Taxonomía de métodos (siglas exactas: ALNS, EOQ, MTO, (R,s,S))
   - (c) Variantes y contexto
   - (d) Cláusula negativa
3. **Densidad técnica**: solo variables medibles, nombres de metodologías, contexto industrial
4. **Idioma inglés**: recomendado (los modelos están entrenados en inglés)

### Paso 4: Seleccionar cross-encoder según disciplina

| Disciplina | Cross-Encoder | Cuándo usarlo |
|------------|---------------|---------------|
| ⚙️ **INGENIERÍA** (default) | `ms-marco-MiniLM-L-6-v2` | Tesis con variables exactas (EOQ, MTO, (R,s,S), ALNS). Validado empíricamente en Gold Standard. |
| 💼 **NEGOCIOS** | `mxbai-rerank-large-v1` | Administración, management, supply chain corporativo |
| 🧠 **CIENCIAS SOCIALES** | `bge-reranker-base` | Psicología, sociología, dinámicas abstractas y cualitativas |
| ⚕️ **MEDICINA** (exploratorio)* | `bge-reranker-v2-m3` | Perfil para alta abstracción conceptual y síntesis amplia |

*\*Nota: El perfil de Medicina se incluye como configuración arquitectónica de alta capacidad de contexto (8,192 tokens) basada en pruebas empíricas preliminares del autor; no constituye una certificación clínica ni ha sido validado en un Gold Standard médico abierto.*

> 💡 **Polinización cruzada**: el dominio se elige por *comportamiento deseado*, no por carrera. Un administrador buscando modelos matemáticos usará Ingeniería; un ingeniero investigando estrés laboral usará Ciencias Sociales.

### Paso 5: Ejecutar pipeline

Ejecuta las celdas secuencialmente. El pipeline mostrará:
1. 📤 Carga de archivos y ETL (1-2 min)
2. 🟠 BM25 léxico (~6 seg para 20k papers)
3. 🔵 SBERT semántico (~9 min para 20k papers con MPNet, ~31 min con Nomic)
4. ⚖️ Cross-Encoder re-ranking (~2 seg para 200 candidatos)
5. 📊 Resultados + Excel + PDFs

### Paso 6: Interpretar resultados

La tabla Pódium Final muestra:

| Columna | Significado |
|---------|-------------|
| `Rank` | Posición en el ranking final (1 = mejor) |
| `Relevancia_Absoluta (%)` | Probabilidad absoluta de relevancia (sigmoid del logit del CE) |
| `Match_Score (%)` | Score relativo normalizado Min-Max (UX, no métrica científica) |
| `Score_BM25` | Score léxico bruto |
| `Score_SBERT` | Similitud coseno con thesis_target |
| `Score_Definitivo_CE` | Logit crudo del Cross-Encoder (-10 a +10) |
| `Términos Match (BM25)` | Palabras del thesis_target que aparecen en el paper |
| `PDF Gratis` | Link a PDF open-access (Unpaywall) |

### Paso 7: Exportar

- **Excel** con 3 hojas: `Metadata` (reproducibilidad) + `Resultados IR Híbrido` (Pódium Final) + `Screening_Manual` (17 columnas con listas desplegables)
- **CSV** plano para análisis posterior
- **BibTeX/RIS** para importar a Zotero/Mendeley
- **PDFs** descargados (ZIP)
- **Diagrama PRISMA-trAIce** (PNG)

> 📖 Para tutorial completo con screenshots, ver [docs/usage.md](docs/usage.md).

---

## 🧠 Catálogo de modelos

### Bi-Encoders (Fase 2)

| Modelo | Params | Contexto | Dim | Licencia | Cuándo usar |
|--------|--------|----------|-----|----------|-------------|
| `all-mpnet-base-v2` (default) | 110M | 384 tok | 768 | Apache 2.0 | Default, abstracts estándar (~250 palabras) |
| `nomic-embed-text-v1.5` | 137M | 8,192 tok | 768 | Apache 2.0 | Abstracts largos o terminología difusa |

### Cross-Encoders (Fase 3) — Taxonomía Discipline-Aware

| Disciplina | Modelo | Params | Contexto | Especialidad / Estado |
|------------|--------|--------|----------|-----------------------|
| ⚙️ **INGENIERÍA** | `ms-marco-MiniLM-L-6-v2` | 22M | 512 tok | Variables exactas (EOQ, MTO, (R,s,S), ALNS). Validado empíricamente (Gold Standard). |
| 💼 **NEGOCIOS** | `mxbai-rerank-large-v1` | 435M | 512 tok | Jerga corporativa y financiera |
| 🧠 **CIENCIAS SOCIALES** | `bge-reranker-base` | 278M | 512 tok | Densidad cualitativa media |
| ⚕️ **MEDICINA** (exploratorio)* | `bge-reranker-v2-m3` | 568M | 8,192 tok | Perfil de máxima abstracción conceptual y contexto extendido |

*\*Nota metodológica sobre Medicina: Esta configuración responde a una hipótesis de diseño arquitectónico y a pruebas exploratorias preliminares del autor sobre requerimientos de alta abstracción conceptual en marcos PICO. A diferencia de Ingeniería, este perfil no ha sido sometido a validación formal contra un Gold Standard clínico de dominio abierto en este repositorio. Cualquier aplicación en el área médica debe considerarse experimental y exige estricta supervisión humana.*

### Deriva Semántica y Flexibilidad

> **El riesgo de "pensar de más" (Deriva Semántica):** Es un error asumir que el modelo de IA con mayor número de parámetros siempre genera un mejor ranking. Si buscas variables técnicas muy exactas (como las fórmulas "EOQ", "MTO" o algoritmos específicos), un modelo sobredimensionado o entrenado en tareas abstractas tiende a dispersar la atención: prioriza conceptos generales y puede relegar la terminología formal exacta. Para temas con lenguaje técnico estandarizado, un reranker ágil y directo asegura priorizar las palabras clave sin desviarse.

El sistema implementa esta filosofía: el cross-encoder se elige según el **comportamiento deseado** para la investigación, no según el nombre de la facultad del usuario.

### Verificación de modelos

Los 6 modelos fueron verificados el 16 Julio 2026 contra HuggingFace Hub:
- ✅ Todos existen y son accesibles públicamente
- ✅ Las arquitecturas declaradas coinciden con las reales
- ✅ Las licencias son las esperadas (Apache 2.0, MIT)
- ✅ Los contextos máximos cumplen los esperados

> 📖 Para catálogo completo con benchmarks, ver [docs/models.md](docs/models.md).

---

<a id="arquitectura"></a>
## 🏗️ Arquitectura

### Diagrama de flujo

```mermaid
---
config:
  layout: elk
---
flowchart LR
 subgraph INPUT["ENTRADA"]
    direction TB
        SCOPUS["Scopus<br>(CSV)"]
        WOS["Web of Science<br>(XLS · TXT)"]
        EBSCO["EBSCO<br>(CSV)"]
        CORPUS["Corpus limpio<br>(N artículos)"]
  end

 subgraph RETRIEVE["ETAPA I — RECUPERACIÓN"]
    direction TB
        BM25["BM25 Okapi<br>k₁=1.5 · b=0.75<br>Recuperación Léxica<br>(Top-K)"]
        SBERT["SBERT · all-mpnet-base-v2<br>768 dims · 384 tokens<br>Recuperación Semántica<br>(Top-K)"]
        UNION["Fusión A ∪ B<br>Pool unificado<br>(deduplicado)"]
  end

 subgraph RERANK["ETAPA II — RE-RANKING"]
    direction TB
        CE["Cross-Encoder<br>ms-marco-MiniLM-L-6-v2<br>Evaluación token-a-token<br>Relevancia Absoluta (%) vía Sigmoid"]
  end

 subgraph OUTPUT["SALIDA"]
    direction TB
        RANK["Ranking Final<br>ordenado por<br>Relevancia Absoluta (%)"]
        EXPORT["Exportación<br>Excel (.xlsx) + CSV"]
  end

    SCOPUS --> CORPUS
    WOS    --> CORPUS
    EBSCO  --> CORPUS
    CORPUS ==> BM25
    CORPUS ==> SBERT
    BM25   ==> UNION
    SBERT  ==> UNION
    UNION  ==> CE
    CE     ==> RANK
    RANK   --> EXPORT

     SCOPUS:::source
     WOS:::source
     EBSCO:::source
     CORPUS:::mainFlow
     BM25:::process
     SBERT:::process
     UNION:::mainFlow
     CE:::mainFlow
     RANK:::mainFlow
     EXPORT:::process
    classDef mainFlow fill:#ffffff,stroke:#000000,stroke-width:2px,color:#000000,font-family:Arial,font-weight:bold
    classDef process  fill:#ffffff,stroke:#000000,stroke-width:1px,color:#000000,font-family:Arial
    classDef source   fill:#f8f9fa,stroke:#444444,stroke-width:1px,color:#444444,font-family:Arial
```

### Fases y fortalezas

| Fase | Componente | Función | Fortaleza |
|:---:|:---|:---|:---|
| 1 | **BM25 Okapi** (k₁=1.5, b=0.75) | Recuperación léxica | Captura siglas y terminología exacta (`VRPTW`, `EOQ`, `(R,s,S)`) |
| 2 | **SBERT** (all-mpnet-base-v2 / Nomic v1.5) | Recuperación semántica densa | Resuelve *vocabulary mismatch*: entiende que *"fleet scheduling"* ≈ *"vehicle routing"* |
| 3 | **Cross-Encoder** (ms-marco-MiniLM-L-6-v2) | Re-ranking neuronal bidireccional | Evaluación token-a-token consulta↔abstract. Produce Relevancia Absoluta (%) vía Sigmoid |

### Escudo A∪B: por qué el truncamiento de SBERT no causa pérdida

El gap más visible entre este pipeline y alternativas como BGE-M3 es que SBERT trunca a 384 tokens. Sin embargo, el pipeline tiene una red de seguridad estructural:

| Fase | ¿Qué pasa con un abstract de 500 tokens donde la variable clave está en posición 420? |
|------|----------------------------------------------------------------------------------------|
| BM25 | Lee TODO el abstract (sin límite). ✅ Encuentra la variable |
| SBERT | Solo lee hasta token 384. ❌ No ve la variable |
| Fusión A∪B | Une AMBOS Top-100. ✅ El paper sobrevive vía BM25 |
| Cross-Encoder | Lee texto COMPLETO. ✅ Confirma relevancia |

**Probabilidad de pérdida**: P(truncado) × P(sin keywords) × P(sin tangencia BM25) ≈ 0.10 × 0.05 × 0.02 = **0.01%***  
*\*Ejemplo teórico de mitigación probabilística asumiendo independencia estadística. No representa un benchmark empírico.*

> 📖 Para arquitectura detallada con auditoría matemática, ver [docs/architecture.md](docs/architecture.md).

---

## 📊 Casos de Uso y Aplicaciones Verificadas

### Caso 1: Validación con Benchmark Gold Standard (VRPTW - Liu et al., 2023)

Evaluación formal y controlada de la capacidad de recuperación y ranking del pipeline:
- **Corpus**: 6,861 registros brutos de Scopus y Web of Science → 4,712 artículos únicos tras deduplicación y filtrado.
- **Objetivo**: Recuperar los 64 artículos incluidos en la SLR publicada de Liu et al. (2023) sobre *Vehicle Routing Problem with Time Windows* (VRPTW).
- **Configuración**: BM25 Okapi + SBERT (`all-mpnet-base-v2`) + Cross-Encoder (`ms-marco-MiniLM-L-6-v2`).
- **Resultados obtenidos**: Recall ajustado de 54.7% (35/64 capturados en el pool de 807 candidatos), MRR = 1.0000 (el primer resultado es relevante) y reducción del 82.9% del corpus irrelevante (3,905 papers filtrados automáticamente).

### Caso 2: Screening de Antecedentes en Manufactura Make-To-Order (MTO)

Aplicación práctica en tesis de ingeniería industrial (optimización de inventarios en pymes metalmecánicas):
- **Corpus**: Registros focalizados de Scopus sobre políticas de inventario estocástico (archivos de muestra disponibles en `data/`).
- **Query de tesis**: Requerimientos con términos técnicos de alta especificidad (`MTO`, `EOQ`, `lead time variability`, `safety stock`).
- **Desempeño**: Localización directa de literatura metodológica con preservación de acrónimos industriales exactos mediante la fase léxica BM25 combinada con re-ranking de baja deriva semántica.

### Caso 3: Recuperación Técnica en Inteligencia Artificial (RAG y LLMs)

Prueba de concepto tecnológica con el dataset `data/RAG_primary_objective_research_identify_evaluate_...xlsx`:
- **Objetivo**: Identificación de objetivos primarios en arquitecturas de Retrieval-Augmented Generation.
- **Resultado**: Agrupamiento preciso y ranking de artículos que integran bases vectoriales y re-ranking en el Top-10.

---

## 📈 Validación y benchmarks

### Diagrama de flujo de la validación PRISMA

```mermaid
---
config:
  layout: elk
---
flowchart LR
 subgraph PHASE1["FASE 1: IDENTIFICACIÓN"]
    direction TB
        S1["Scopus<br>(n = 4,229)"]
        S2["Web of <br> Science<br>(n = 2,632)"]
        TOTAL["Total bruto <br> identificado<br>(n = 6,861)"]
  end
 subgraph PHASE2["FASE 2: PREPROCESAMIENTO"]
    direction TB
        ETL["Filtrado <br> Algorítmico<br>(Basado <br> en reglas)"]
        DUP["Duplicados <br> eliminados<br>(n = 2,018)"]
        NOABS["Sin abstract<br>(n = 131)"]
        CLEAN["Corpus limpio<br>(n = 4,712)"]
  end
 subgraph PHASE3["FASE 3: SCREENING POR IA (Pipeline IR)"]
    direction TB
        BM25["Modelo <br> Léxico <br> BM25 Okapi<br>(Top-500)"]
        SBERT["Modelo <br> Semántico <br> SBERT<br>(Top-500)"]
        UNION["Unión de <br> candidatos<br>(n = 807 <br> artículos únicos)<br> 307 Solo BM25<br>193 AMBOS<br>307 Solo SBERT"]
        EXCL["Excluidos <br> por IA<br>(Fuera del Top-500)<br>(n = 3,905)"]
        CE["Re-ranking <br> Neuronal <br>(Cross-Encoder)<br>ms-marco-MiniLM-L-6-v2"]
  end
 subgraph PHASE4["FASE 4: RESULTADOS"]
    direction TB
        METRICS["Métricas de <br> Evaluación<br>Relevancia Absoluta <br>(Top-1) = 97.7% <br> MRR = 1.000"]
        GS["Artículos GS <br> recuperados<br>35 / 64 <br>(Recall = 54.7%)"]
  end
    S1 --> TOTAL
    S2 --> TOTAL
    TOTAL ==> ETL
    ETL -.-> DUP & NOABS
    ETL ==> CLEAN
    CLEAN ==> BM25 & SBERT
    BM25 ==> UNION
    SBERT ==> UNION
    CLEAN -.-> EXCL
    UNION ==> CE
    CE ==> METRICS & GS

     S1:::process
     S2:::process
     TOTAL:::mainFlow
     ETL:::process
     DUP:::discard
     NOABS:::discard
     CLEAN:::mainFlow
     BM25:::process
     SBERT:::process
     UNION:::mainFlow
     EXCL:::discard
     CE:::process
     METRICS:::mainFlow
     GS:::mainFlow
    classDef mainFlow fill:#ffffff,stroke:#000000,stroke-width:2px,color:#000000,font-family:Arial,font-weight:bold
    classDef process fill:#ffffff,stroke:#000000,stroke-width:1px,color:#000000,font-family:Arial
    classDef discard fill:#f8f9fa,stroke:#666666,stroke-width:1px,stroke-dasharray: 5 5,color:#666666,font-family:Arial
```

### Resultados empíricos (Gold Standard Liu et al. 2023)

Validado contra SLR publicada sobre VRPTW con 64 artículos recuperables de un corpus de 4,712 registros:

| Métrica | Valor | Interpretación |
|:---|:---:|:---|
| **Recall ajustado** | 54.7% (35/64) | Más de la mitad del Gold Standard recuperado en el pool de 807 candidatos |
| **MRR** | 1.0000 | El primer resultado del ranking final es un artículo del Gold Standard (#1) |
| **Precision@10** | 40.0% | 4 de los 10 primeros artículos pertenecen al Gold Standard |
| **NDCG@10** | 0.4479 | Calidad de ordenamiento inicial significativamente superior a métodos individuales |
| **Corpus descartado** | 82.9% | El pipeline filtró de forma autónoma 3,905 de 4,712 artículos fuera del pool de re-ranking |
| **Tiempo total** | ~2.7 min (161.9 s) | Procesamiento completo de extremo a extremo en GPU T4 de Google Colab |

### Estudio de Ablación (Irreductibilidad Arquitectónica)

Se evaluaron experimentalmente 4 configuraciones arquitectónicas para verificar el aporte específico de cada etapa:

| Configuración | Pool | GS Recuperados | Precision@10 | Recall (R@Full) | NDCG@10 | MRR | Hallazgo |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---|
| **C1: Pipeline completo** (BM25 + SBERT + CE) | 807 | 37 (54.7%*) | 40.0% | 57.8% | 0.4479 | 1.00 | Configuración base óptima |
| **C2: Sin BM25** (solo SBERT + CE) | 500 | 23 | 30.0% | 35.9% | 0.3786 | 1.00 | Recall cae −37.9% → BM25 es indispensable para capturar siglas exactas |
| **C3: Sin SBERT** (solo BM25 + CE) | 500 | 32 | 40.0% | 50.0% | 0.4819 | 1.00 | Reduce la cobertura semántica de conceptos afines |
| **C4: Sin Cross-Encoder** (BM25 + SBERT) | 807 | 37 | 20.0% | 57.8% | 0.1799 | 0.25 | NDCG@10 colapsa −59.8% y MRR cae a 0.25 → El CE es el factor crítico de ordenamiento |

*\*Nota metodológica: El 54.7% (35/64) representa el Recall ajustado estricto (tras filtrar homónimos identificados por substring matching en la Ficha Técnica de `data/ABLACION_VRPTW_GoldStandard_2026-04-19_2224.xlsx`). El 57.8% (37/64) representa el conteo bruto de registros en el pool.*

> **Conclusión**: Ningún componente puede eliminarse sin degradar la cobertura o la calidad del ranking. La arquitectura Sparse → Dense → Rerank demuestra ser complementaria e irreductible.

### Benchmarks en T4 Colab

| Fase | Tiempo (20k papers) | Throughput |
|------|---------------------|------------|
| ETL | 1-2 min | ~20k filas/seg |
| BM25 | ~6 seg | ~3,400 docs/seg |
| SBERT (MPNet) | ~9 min | ~43 docs/seg |
| SBERT (Nomic) | ~31 min | ~11 docs/seg |
| Cross-Encoder | ~2 seg | ~133 pares/seg |

> 📖 Para benchmarks completos, ver [docs/benchmarks.md](docs/benchmarks.md) y [docs/validation.md](docs/validation.md).

---

## 🆚 Diferenciación vs herramientas existentes

| Característica | Este Pipeline | ASReview | Rayyan | Elicit | Covidence |
|:---|:---:|:---:|:---:|:---:|:---:|
| Paradigma | Zero-shot IR | Active Learning | SVM | LLM API | Manual + AL |
| Entrenamiento requerido | No | Sí | Sí | No | N/A |
| Costo | **$0** | $0 | Freemium | Freemium | Suscripción |
| Capas de recuperación | **3** (BM25+SBERT+CE) | 1 | 1 | 1 | 0 |
| Cross-encoder re-ranking | **Sí** | No | No | No | No |
| Selector discipline-aware | **Sí** (4 arquitecturas) | No | No | No | No |
| PRISMA-trAIce documentado | **Sí** | No | No | No | N/A |
| Auditabilidad 3 scores | **Sí** | Limitada | No | No | No |
| Código fuente | MIT | Apache 2.0 | Propietario | Propietario | Propietario |

---

## 📚 Documentación completa

| Documento | Propósito |
|-----------|-----------|
| [docs/architecture.md](docs/architecture.md) | Arquitectura técnica, auditoría matemática, decisiones de diseño (ADR) y seguridad |
| [docs/models.md](docs/models.md) | Catálogo de 6 modelos y mitigación de deriva semántica |
| [docs/prisma.md](docs/prisma.md) | Compliance PRISMA 2020 + PRISMA-trAIce |
| [docs/asreview_integration.md](docs/asreview_integration.md) | Integración con ASReview (active learning screening) |
| [docs/validation.md](docs/validation.md) | Metodología de validación empírica + estudio de ablation |
| [CHANGELOG.md](CHANGELOG.md) | Historial fáctico de versiones (v1.0 → v2.4) |
| [tests/README.md](tests/README.md) | Metodología e infraestructura de pruebas (Tiers 1-4) |
| [CITATION.cff](CITATION.cff) | Metadatos para citar este software |



---

## 📝 Cómo citar

Si usas este pipeline en tu investigación, por favor cita:

### BibTeX (software)

```bibtex
@software{soria_vasquez_2026_hybrid_search,
  author       = {Soria Vásquez, José Jesús Alejandro},
  title        = {Pipeline Híbrido de Recuperación de Información para Screening PRISMA},
  month        = dec,
  year         = 2026,
  publisher    = {Zenodo},
  version      = {v3.0},
  doi          = {10.5281/zenodo.TU-DOI-AQUÍ},
  url          = {https://github.com/redentor159/pipeline-hibrido-screening-prisma}
}
```

### BibTeX (Artículo presentado en conferencia LACCEI LEIRD 2026 — en trámite de indexación Scopus)

```bibtex
@inproceedings{soria_vasquez_2026_hybrid_ir_prisma,
  title        = {Hybrid IR Pipeline (Retrieve and Rerank) for PRISMA Screening Automation in Systematic Literature Reviews},
  author       = {Soria V{\'a}squez, Jos{\'e} Jes{\'u}s Alejandro and Arroyo Ulloa, Maximiliano Rodolfo and Peche Cieza, Diana},
  booktitle    = {Proceedings of the 6th LACCEI International Multiconference on Entrepreneurship, Innovation and Regional Development (LEIRD 2026)},
  series       = {LACCEI International Multi-Conference},
  year         = {2026},
  month        = dec,
  note         = {Presented and published in open-access LACCEI Proceedings (ISSN 2414-6390, Paper ID: 433); scheduled for Scopus indexing}
}
```

### APA 7ª edición

- **Software**:
  > Soria Vásquez, J. J. A. (2026). *Pipeline Híbrido de Recuperación de Información para Screening PRISMA* (Versión v3.0) [Software]. Zenodo. https://doi.org/10.5281/zenodo.TU-DOI-AQUÍ
- **Artículo de Conferencia (LACCEI LEIRD 2026)**:
  > Soria Vásquez, J. J. A., Arroyo Ulloa, M. R., & Peche Cieza, D. (2026). *Hybrid IR Pipeline (Retrieve and Rerank) for PRISMA Screening Automation in Systematic Literature Reviews*. En *Proceedings of the 6th LACCEI International Multiconference on Entrepreneurship, Innovation and Regional Development (LEIRD 2026)*. LACCEI. [Publicado en actas LACCEI, ISSN 2414-6390].

> 📖 Para más formatos (Chicago, IEEE), ver [CITATION.cff](CITATION.cff). GitHub mostrará automáticamente el botón "Cite this repository" cuando el archivo exista.

---

<a id="estado-del-proyecto-y-decisiones"></a>
## 🎯 Estado del Proyecto y Decisiones de Diseño

El proyecto se encuentra en estado **Feature-Complete** (versión actual **v3.0**), completamente operativo y validado para su ejecución en Google Colab con GPU T4 gratuita.

> 📖 Para consultar la arquitectura técnica completa, los registros de decisiones arquitectónicas (ADR), la justificación de las 14 características descartadas por diseño y la matriz de riesgos de dependencias externas, consulta [docs/architecture.md](docs/architecture.md).

---

## 📄 Licencia


Este proyecto está licenciado bajo la [Licencia MIT](LICENSE).

## 🙏 Agradecimientos

### Modelos de HuggingFace utilizados

- `sentence-transformers/all-mpnet-base-v2` (Hugging Face, Apache 2.0)
- `nomic-ai/nomic-embed-text-v1.5` (Nomic AI, Apache 2.0)
- `cross-encoder/ms-marco-MiniLM-L-6-v2` (sentence-transformers, Apache 2.0)
- `mixedbread-ai/mxbai-rerank-large-v1` (Mixedbread.ai, Apache 2.0)
- `BAAI/bge-reranker-base` (BAAI, MIT)
- `BAAI/bge-reranker-v2-m3` (BAAI, Apache 2.0)

### Librerías principales

- `sentence-transformers` (Hugging Face)
- `rank_bm25` (Dinghai Hu)
- `pandas`, `numpy`, `torch`, `tqdm`, `itables`, `openpyxl`, `wordcloud`

### Papers clave que inspiraron este trabajo

- Page MJ et al. *PRISMA 2020 statement*. BMJ 2021;372:n71
- Holst D et al. *PRISMA-trAIce checklist*. JMIR AI 2025;4:e80247
- van de Schoot R et al. *ASReview*. Nat Mach Intell 2021;3:125-133
- Reimers N, Gurevych I. *Sentence-BERT*. EMNLP 2019
- Song K et al. *MPNet*. NeurIPS 2020
- Wang W et al. *MiniLM*. arXiv 2020
- Nogueira R, Cho K. *Passage Re-ranking with BERT*. arXiv 2020
- Robertson S, Zaragoza H. *BM25 and Beyond*. Found Trends IR 2009
- Liu X et al. *SLR of VRPTW*. Sustainability 2023 (Gold Standard)

---

<a id="autor-y-contacto"></a>
## 👨‍🎓 Equipo de investigación y contacto

### Autor y Desarrollador Principal
**José Jesús Alejandro Soria Vásquez**  
Estudiante de décimo ciclo de Ingeniería Industrial (décimo superior de su promoción).  
Universidad Católica Santo Toribio de Mogrovejo (USAT), Chiclayo, Perú.  
- 🎓 **ORCID**: [0009-0000-0688-2399](https://orcid.org/0009-0000-0688-2399)  
- 📧 **Correo**: 72624280@usat.pe | josesoria554@gmail.com  
- 📱 **Móvil**: +51 936 646 755  
- 🐙 **GitHub**: [@redentor159](https://github.com/redentor159)  

### Asesor de Investigación y Coautor
**Ing. Maximiliano Rodolfo Arroyo Ulloa, Mgtr.**  
Decano de la Facultad de Ingeniería, Universidad Católica Santo Toribio de Mogrovejo (USAT).  
Docente ordinario del Departamento de Ingeniería.  
- 🎓 **ORCID**: [0000-0002-6066-6299](https://orcid.org/0000-0002-6066-6299)  
- 📧 **Correo institucional**: marroyo@usat.pe  

### Coautora e Investigadora Colaboradora
**Ing. Diana Peche Cieza, Mgtr.**  
Docente del Departamento de Ingeniería, Universidad Católica Santo Toribio de Mogrovejo (USAT).  
- 🎓 **ORCID**: [0000-0002-1787-9758](https://orcid.org/0000-0002-1787-9758)  
- 📧 **Correo institucional**: dpeche@usat.pe  

### Citaciones académicas

Si usas este pipeline en tu tesis o paper, por favor:
1. Cita el software (BibTeX arriba)
2. Cita el artículo de conferencia aceptado en LEIRD 2026 (LACCEI / Scopus)
3. Abre un Issue compartiendo tu caso de uso (nos ayuda a mejorar)

---

## 📊 Estado del proyecto

![GitHub stars](https://img.shields.io/github/stars/redentor159/pipeline-hibrido-screening-prisma.svg?style=social)
![GitHub forks](https://img.shields.io/github/forks/redentor159/pipeline-hibrido-screening-prisma.svg?style=social)
![GitHub issues](https://img.shields.io/github/issues/redentor159/pipeline-hibrido-screening-prisma.svg)
![GitHub last commit](https://img.shields.io/github/last-commit/redentor159/pipeline-hibrido-screening-prisma.svg)
![GitHub repo size](https://img.shields.io/github/repo-size/redentor159/pipeline-hibrido-screening-prisma.svg)

---

**Si este proyecto te resulta útil, considera darle una ⭐ en GitHub. ¡Gracias!**


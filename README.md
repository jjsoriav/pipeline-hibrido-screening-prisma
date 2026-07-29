# 🎓 Pipeline Híbrido de Recuperación de Información para Screening PRISMA

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![Google Colab](https://img.shields.io/badge/Google%20Colab-T4%20GPU-F9AB00.svg)
![Methodology](https://img.shields.io/badge/Methodology-PRISMA_Aligned-blue)
![Architecture](https://img.shields.io/badge/Architecture-Retrieve_%26_Re--Rank-purple)
![License](https://img.shields.io/badge/License-MIT-lightgrey.svg)
![Cost](https://img.shields.io/badge/Cost-$0_(Colab)-success)
![Version](https://img.shields.io/badge/Version-v2.4-blue)
![Models](https://img.shields.io/badge/Models-6_verified-brightgreen)
![Status](https://img.shields.io/badge/Status-Production_Ready-success)

> **Tagline**: Motor de búsqueda académica híbrida para automatizar el screening PRISMA. 100% gratis, ejecutable en Google Colab, sin APIs comerciales, con taxonomía de 4 arquitecturas discipline-aware como contribución original.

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
- [Ejemplos de uso](#-ejemplos-de-uso)
- [Validación y benchmarks](#-validación-y-benchmarks)
- [Diferenciación vs herramientas existentes](#-diferenciación-vs-herramientas-existentes)
- [Documentación completa](#-documentación-completa)
- [Cómo citar](#-cómo-citar)
- [Roadmap](#roadmap)
- [Contribuir](#-contribuir)
- [Licencia](#-licencia)
- [Autor y contacto](#autor-y-contacto)

---

## 🎯 Resumen Ejecutivo

El **Pipeline Híbrido de Recuperación de Información para Screening PRISMA** es un motor de búsqueda académica implementado en Python sobre Google Colab (GPU T4, costo monetario cero*), diseñado para automatizar la fase de **screening PRISMA** en revisiones sistemáticas de literatura (SLR).

*\*El costo cero depende del uso bajo la capa gratuita estándar de Google Colab.*

El pipeline encadena tres etapas complementarias de *Information Retrieval* — **BM25 Okapi** (recuperación léxica), **SBERT all-mpnet-base-v2** (recuperación semántica densa) y **Cross-Encoder ms-marco-MiniLM-L-6-v2** (re-ranking neuronal) — en una arquitectura **Sparse → Dense → Rerank** que opera en modo **zero-shot**: no requiere datos de entrenamiento ni etiquetado humano.

### Contribución original

El sistema introduce una **taxonomía de 4 arquitecturas de cross-encoder discipline-aware** (Ingeniería, Negocios, Ciencias Sociales, Medicina) orientada a mitigar la **Deriva Semántica**: un modelo más nuevo o más complejo NO es universalmente superior. Para dominios con terminología estandarizada (ingeniería industrial, MTO, EOQ, (R,s,S)), un reranker más directo y literal asegura encontrar las palabras clave sin desviarse.

### ⚖️ Alineación Normativa (Compliance)

El pipeline genera automáticamente el diagrama PRISMA 2020 con formato PRISMA-trAIce (diferenciando fases *by Human* / *by AI*), y está diseñado para alinearse estructuralmente con PRISMA-S y las recomendaciones RAISE. 

Sin embargo, **el cumplimiento total requiere trabajo manual ineludible**. Esta herramienta actúa como un facilitador, no como un sustituto del rigor metodológico:

- 📄 **PRISMA 2020 / PRISMA-S:** El investigador debe completar manualmente el registro PROSPERO, documentar las *Boolean queries* por cada base de datos, y justificar los criterios finales.
- 🤖 **PRISMA-trAIce / RAISE:** El investigador debe aplicar un *human oversight* (supervisión humana) real mediante dual-screening. El pipeline genera el ranking, pero **no toma la decisión final de inclusión**.

### 🤝 Casos de Uso

- ✅ **Revisiones Sistemáticas de Literatura (SLR)** bajo metodología PRISMA / PRISMA-trAIce
- ✅ **Mapeos Sistemáticos** y estudios bibliométricos
- ✅ **Estado del Arte** para tesis de Pregrado, Maestría y Doctorado
- ✅ **Screening masivo offline** de metadatos bibliométricos (sin dependencias de APIs comerciales)
- ✅ **Cualquier dominio**: Arquitecturas adaptables para Ingeniería, Negocios, Ciencias Sociales y Medicina

---

## ❓ ¿Qué problema resuelve?

Un investigador que conduce una SLR enfrenta corpus de miles de registros exportados de bases de datos académicas. Estas bases operan con lógica booleana, lo que genera dos problemas estructurales:

| Problema | Causa raíz | Impacto |
|---|---|---|
| **Silencio Documental** | El autor del paper usó sinónimos no previstos en la cadena booleana (*Vocabulary Mismatch*) | Pérdida estimada del 15-30% del corpus relevante |
| **Fatiga Cognitiva** | Lectura manual de miles de abstracts en la fase de *Screening* | 80+ horas de trabajo humano propenso a errores de inclusión/exclusión |

### La Solución

Un pipeline *Retrieve & Re-Rank* de tres capas que:

- **Elimina el silencio documental** combinando búsqueda léxica exacta (BM25) con comprensión semántica (SBERT)
- **Elimina la fatiga cognitiva** delegando el ranking de relevancia a un juez neuronal (Cross-Encoder)
- **Opera en zero-shot** — no necesita que el usuario etiquete artículos como "relevante/irrelevante"
- **Costo $0*** — ejecutable en Google Colab con GPU T4 gratuita (sujeto a las cuotas y límites de inactividad de la capa gratuita estándar)
- **Cumple PRISMA-trAIce** — herramienta pionera diseñada nativamente para documentar el cumplimiento de los 14 ítems de transparencia en uso de IA para revisiones sistemáticas (Holst et al., 2025)

---

## ✨ Características principales

### Arquitectura de búsqueda e Interfaz
- 🔄 **ETL universal multi-fuente** (Scopus, WoS, EBSCO, OpenAlex, Lens.org, Europe PMC, +9 fuentes)
- 🔍 **BM25 Okapi** léxico (k₁=1.5, b=0.75) sin límite de tokens
- 🧠 **SBERT bi-encoder** (MPNet o Nomic v1.5) con cache de embeddings MD5
- ⚖️ **Cross-encoder re-ranking** con taxonomía de 4 arquitecturas discipline-aware
- 📋 **Validador de thesis_target**: 6 checks de calidad no bloqueantes antes de ejecutar
- 📝 **Asistente thesis_target opcional**: formulario ipywidgets con 5 campos de guía en inglés

### Salidas, Visualización y Screening
- 📊 **Tabla Pódium Final** con CSS scoped, links clicables y scroll horizontal
- 🎛️ **Búsqueda interactiva en tiempo real**: panel ipywidgets con sliders (año, % relevancia, fuente) para explorar resultados
- ☁️ **Word Cloud (Nube de palabras)**: visualización automática de los términos clave más frecuentes del corpus
- 📊 **Hoja Screening_Manual en Excel**: 18 columnas con dropdowns de decisión humana (dual screening PRISMA) y 19 razones de exclusión
- 📤 **Export Top-N unificado**: 8 opciones (Todo, Top-10/20/50/100/200, Solo PDF, Solo AMBOS) + n_custom
- 🐰 **Seed Pack para snowballing visual**: CSV Top-20 compatible con Research Rabbit, Local Citation Network y Litmaps
- 📄 **PDFs gratis** (Unpaywall) con descarga bulk concurrente
- 📈 **Diagrama PRISMA-trAIce 2025** automático (formato oficial, 100% español)
- 🎯 **Export ASReview**: CSV compatible para import directo a ASReview (active learning screening)
- 📋 **Hoja Metadata** en Excel con 11 secciones para reproductibilidad
- 📤 **Exportación multi-formato**: Excel, CSV, BibTeX, RIS

### Calidad y reproducibilidad
- 🎯 **Auditoría de calidad del corpus** (semáforo visual)
- 📝 **Cache de embeddings** con hash MD5 (muestreo equidistante + modelo + tamaño corpus)
- 🔄 **5 prompts secuenciales** para ChatGPT/Claude post-recuperación
- ⚡ **hf_transfer** para descargas aceleradas de HuggingFace
- 🛡️ **Fallback OOM de GPU** (CPU automático si GPU falla)

### Compliance y Alineación
- ⚠️ **PRISMA 2020**: Automatiza el diagrama de flujo (facilita cumplimiento; requiere protocolo humano)
- ⚠️ **PRISMA-S**: Estructura reporte de metadatos (requiere documentación de Boolean queries)
- ✅ **PRISMA-trAIce**: Formato oficial de IA como herramienta (transparencia *by Human / by AI*)
- ⚖️ **RAISE**: Alineado con recomendaciones de supervisión humana (Cochrane/Campbell endorsed)

---

## 🎬 Demo en vivo

> **Nota**: la demo interactiva fue evaluada y descartada. El notebook de Google Colab (badge arriba ☝️) cumple la función de demo interactiva sin requerir hosting externo. Ver `docs/roadmap.md` §4 para justificación de descartes.

Mientras tanto, puedes probar el pipeline directamente en Google Colab:

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/drive/1HtOkZc1HA6B6NM8WnpwahqkBsPXKivIv?usp=sharing)

---

## 🚀 Instalación rápida

### Opción 1: Google Colab (RECOMENTADO, $0)

1. **Abre el notebook en Colab**: clic en el badge superior ☝️
2. **Activa GPU T4**: `Entorno de ejecución → Cambiar tipo → T4 GPU`
3. **Sube tus CSVs** exportados de Scopus, WoS, EBSCO, OpenAlex, Lens o Europe PMC
4. **Ejecuta las celdas** secuencialmente

### Opción 2: Local (Python 3.10+)

```bash
git clone https://github.com/redentor159/pipeline-hibrido-screening-prisma.git
cd pipeline-hibrido-screening-prisma
pip install -r requirements.txt
python src/hybrid_search_colab_v2.py --csv data/mis_papers.csv
```

### Opción 3: Docker — DESCARTADO

> **Nota**: Docker fue evaluado y descartado. El caso de uso principal es Google Colab (gratis, GPU T4). Para uso local, la Opción 2 (Python local) es suficiente. Ver `docs/roadmap.md` §4 para justificación de descartes.

> 📖 Para instalación detallada (incluyendo troubleshooting), ver [docs/installation.md](docs/installation.md).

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
| ⚙️ **INGENIERÍA** (default) | `ms-marco-MiniLM-L-6-v2` | Tesis con variables exactas (EOQ, MTO, (R,s,S), ALNS) |
| 💼 **NEGOCIOS** | `mxbai-rerank-large-v1` | Administración, management, supply chain corporativo |
| 🧠 **CIENCIAS SOCIALES** | `bge-reranker-base` | Psicología, sociología, dinámicas abstractas |
| ⚕️ **MEDICINA** | `bge-reranker-v2-m3` | Casos clínicos, PICO, abstracción máxima |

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

- **Excel** con 2 hojas: Pódium Final + Metadata (reproducibilidad)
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

| Disciplina | Modelo | Params | Contexto | Especialidad |
|------------|--------|--------|----------|--------------|
| ⚙️ **INGENIERÍA** | `ms-marco-MiniLM-L-6-v2` | 22M | 512 tok | Variables exactas (EOQ, MTO, (R,s,S)) |
| 💼 **NEGOCIOS** | `mxbai-rerank-large-v1` | 435M | 512 tok | Jerga corporativa y financiera |
| 🧠 **CIENCIAS SOCIALES** | `bge-reranker-base` | 278M | 512 tok | Densidad cualitativa media |
| ⚕️ **MEDICINA** | `bge-reranker-v2-m3` | 568M | 8,192 tok | Máxima abstracción clínica |

### Deriva Semántica y Flexibilidad

> **El riesgo de "pensar de más" (Deriva Semántica):** Es un error creer que el modelo de IA más grande y complejo siempre es el mejor. Si buscas variables técnicas muy exactas (como las fórmulas "EOQ" o "MTO"), un modelo demasiado avanzado tiende a divagar: buscará conceptos generales y pasará por alto la matemática exacta que necesitas. Para temas técnicos, es mejor usar un modelo más directo y literal que te asegure encontrar las palabras clave sin desviarse.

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

## 📊 Ejemplos de uso

### Ejemplo 1: Screening PRISMA para tesis de inventarios MTO

Caso real: tesis de ingeniería industrial sobre Make-To-Order metalmecánico. Corpus de 6,861 papers de Scopus + WoS. Pipeline completo en ~2.4 min en T4.

- **Resultados**: Recall 54.7% (35/64) contra Gold Standard Liu et al. 2023
- **Cross-encoder**: ms-marco-MiniLM-L-6 (INGENIERÍA)
- **Output**: Top-100 ranking + Excel + 35 PDFs gratis

### Ejemplo 2: Revisión sistemática en medicina (SYNERGY dataset)

Caso planeado para validación cross-domain (octubre 2026): SYNERGY dataset con 11,554 records de encefalopatía hepática.

- **Cross-encoder**: bge-reranker-v2-m3 (MEDICINA)
- **Métricas esperadas**: NDCG@10, Recall@K

### Ejemplo 3: Búsqueda de antecedentes en negocios

Caso planeado: corpus de 3,000 papers de management/business.

- **Cross-encoder**: mxbai-rerank-large-v1 (NEGOCIOS)
- **Uso**: state-of-the-art para tesis de MBA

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
| **Recall ajustado** | 54.7% (35/64) | Más de la mitad del Gold Standard recuperado sin entrenamiento |
| **MRR** | 1.0000 | El primer resultado relevante siempre está en posición #1 |
| **Precision@10** | 40.0% | 4 de cada 10 artículos del Top 10 son Gold Standard |
| **NDCG@10** | 0.4479 | Calidad de ranking significativamente superior al azar |
| **Corpus descartado** | 82.9% | El pipeline autónomamente eliminó 3,908 de 4,712 artículos |
| **Tiempo total** | ~2.4 min | Procesamiento completo en GPU T4 de Colab |

### Estudio de Ablación (Irreductibilidad Arquitectónica)

Se evaluaron 4 configuraciones para demostrar que cada componente es necesario:

| Configuración | Recall | NDCG@10 | Hallazgo |
|:---|:---:|:---:|:---|
| **C1: Pipeline completo** (BM25+SBERT+CE) | 54.7% | 0.4479 | Línea base |
| C2: Sin BM25 (solo SBERT+CE) | 34.4% | 0.3654 | Recall −37.9% → BM25 es indispensable |
| C3: Sin SBERT (solo BM25+CE) | 47.2% | 0.3908 | Recall −13.5% → SBERT aporta cobertura semántica |
| C4: Sin Cross-Encoder (BM25+SBERT) | 54.7% | 0.1799 | NDCG@10 colapsó −59.8% → CE es el diferenciador |

> **Conclusión**: Ningún componente puede eliminarse sin degradación significativa. La arquitectura de tres capas es **irreductible**.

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
| [docs/architecture.md](docs/architecture.md) | Arquitectura + auditoría matemática línea por línea |
| [docs/models.md](docs/models.md) | Catálogo de 6 modelos + Mitigación de Deriva Semántica |
| [docs/prisma.md](docs/prisma.md) | Compliance PRISMA 2020 + PRISMA-trAIce |
| [docs/asreview_integration.md](docs/asreview_integration.md) | Integración con ASReview (active learning screening) |
| [docs/validation.md](docs/validation.md) | Metodología de validación + ablation |
| [docs/roadmap.md](docs/roadmap.md) | Hoja de ruta del proyecto |
| docs/installation.md *(pendiente v1.0.0)* | Guía de instalación detallada (Colab, local) |
| docs/usage.md *(pendiente v1.0.0)* | Tutorial paso a paso con screenshots |
| docs/benchmarks.md *(pendiente v1.0.0)* | Benchmarks empíricos en T4 |
| docs/faq.md *(pendiente v1.0.0)* | Preguntas frecuentes (20+) |
| docs/troubleshooting.md *(pendiente v1.0.0)* | Errores comunes y soluciones (15+) |
| docs/related_work.md *(pendiente v1.0.0)* | Trabajo relacionado y posicionamiento |
| [CHANGELOG.md](CHANGELOG.md) | Historial de versiones (v1.0 → v2.4) |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Cómo contribuir al proyecto |
| [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) | Código de conducta |
| [SECURITY.md](SECURITY.md) | Política de seguridad |
| [CITATION.cff](CITATION.cff) | Cómo citar este software |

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
  version      = {v2.4},
  doi          = {10.5281/zenodo.TU-DOI-AQUÍ},
  url          = {https://github.com/redentor159/pipeline-hibrido-screening-prisma},
  note         = {Extended version of arXiv preprint 2611.XXXXX}
}
```

### BibTeX (paper Q1)

```bibtex
@article{soria_vasquez_2027_discipline_aware,
  title   = {Discipline-Aware Cross-Encoder Selection for Hybrid Retrieval 
             in Systematic Literature Screening: A Multi-Domain Validation Study},
  author  = {Soria Vásquez, José Jesús Alejandro},
  journal = {Scientometrics},
  year    = {2027},
  note    = {Extended version of arXiv preprint 2611.XXXXX. 
             An earlier abbreviated version was presented at LACCEI 2025.}
}
```

### APA 7ª edición

> Soria Vásquez, J. J. A. (2026). *Pipeline Híbrido de Recuperación de Información para Screening PRISMA* (Versión v2.4) [Software]. Zenodo. https://doi.org/10.5281/zenodo.TU-DOI-AQUÍ

> 📖 Para más formatos (Chicago, IEEE), ver [CITATION.cff](CITATION.cff). GitHub mostrará automáticamente el botón "Cite this repository" cuando el archivo exista.

---

<a id="roadmap"></a>
## 🗺️ Roadmap

El desarrollo de este proyecto se planifica con una visión a largo plazo, enfocada en la validación multi-dominio (Ingeniería, Medicina, Ciencias Sociales y Negocios) y su estabilización post-publicación en revistas Q1.

> 📖 Puedes consultar las versiones futuras, hitos planificados y las características descartadas explícitamente en nuestro [Roadmap Detallado](docs/roadmap.md).

---

## 🤝 Contribuir

¡Las contribuciones son bienvenidas! Por favor lee [CONTRIBUTING.md](CONTRIBUTING.md) antes de enviar un pull request.

### Formas de contribuir

- 🐛 Reportar bugs ([GitHub Issues](https://github.com/redentor159/pipeline-hibrido-screening-prisma/issues))
- 💡 Sugerir features (GitHub Issues)
- 📝 Mejorar documentación (PR)
- 🧪 Añadir tests (PR)
- 🔧 Añadir soporte para nuevas fuentes académicas (PR)
- 🌍 Traducir documentación (PR)

### Estándares

- Código: PEP 8
- Comentarios: español
- Commits: [Conventional Commits](https://www.conventionalcommits.org/)
- Tests: pytest con coverage >70%
- Code of Conduct: [Contributor Covenant 2.1](CODE_OF_CONDUCT.md)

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
## 👨‍🎓 Autor y contacto

**José Jesús Alejandro Soria Vásquez**  
Estudiante de noveno ciclo de Ingeniería Industrial (décimo superior de su promoción).  
Universidad Católica Santo Toribio de Mogrovejo (USAT), Chiclayo, Perú.

> *Biografía:* Su investigación integra la simulación de eventos discretos para la optimización de inventarios estocásticos con el diseño de arquitecturas de Recuperación de Información asistidas por IA. Actualmente, desarrolla soluciones analíticas para maximizar la eficiencia en entornos de manufactura (MTO) y revisiones sistemáticas.

**Asesor**: Ing. Maximiliano Rodolfo Arroyo Ulloa

### Contacto

- 📧 Correo: 72624280@usat.pe | josesoria554@gmail.com
- 📱 Móvil: +51 936 646 755
- 🐙 GitHub: [@redentor159](https://github.com/redentor159)
- 🎓 ORCID: [0009-0000-0688-2399](https://orcid.org/0009-0000-0688-2399)
- 📄 arXiv preprint: arXiv:2611.XXXXX (pendiente noviembre 2026)

### Citaciones académicas

Si usas este pipeline en tu tesis o paper, por favor:
1. Cita el software (BibTeX arriba)
2. Cita el paper Q1 cuando esté publicado (marzo 2027)
3. Abre un Issue compartiendo tu uso case (nos ayuda a mejorar)

---

## 📊 Estado del proyecto

![GitHub stars](https://img.shields.io/github/stars/redentor159/pipeline-hibrido-screening-prisma.svg?style=social)
![GitHub forks](https://img.shields.io/github/forks/redentor159/pipeline-hibrido-screening-prisma.svg?style=social)
![GitHub issues](https://img.shields.io/github/issues/redentor159/pipeline-hibrido-screening-prisma.svg)
![GitHub last commit](https://img.shields.io/github/last-commit/redentor159/pipeline-hibrido-screening-prisma.svg)
![GitHub repo size](https://img.shields.io/github/repo-size/redentor159/pipeline-hibrido-screening-prisma.svg)

---

**Si este proyecto te resulta útil, considera darle una ⭐ en GitHub. ¡Gracias!**


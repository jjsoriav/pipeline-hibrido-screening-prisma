# 🎓 Pipeline Híbrido de Recuperación de Información para Screening PRISMA

![Python](https://img.shields.io/badge/Python-3.10-blue.svg)
![Google Colab](https://img.shields.io/badge/Google%20Colab-T4%20GPU-F9AB00.svg)
![Standard](https://img.shields.io/badge/Methodology-PRISMA--trAIce-brightgreen)
![AI](https://img.shields.io/badge/Architecture-Retrieve_%26_Re--Rank-purple)
![License](https://img.shields.io/badge/License-MIT-lightgrey.svg)
![Cost](https://img.shields.io/badge/Cost-$0_(Colab)-success)

Motor de búsqueda académica híbrida implementado en Python sobre Google Colab (GPU T4, costo monetario cero), diseñado para automatizar la fase de **screening PRISMA** en revisiones sistemáticas de literatura (SLR).

El pipeline encadena tres etapas complementarias de *Information Retrieval* — **BM25 Okapi** (recuperación léxica), **SBERT all-mpnet-base-v2** (recuperación semántica densa) y **Cross-Encoder ms-marco-MiniLM-L-6-v2** (re-ranking neuronal) — en una arquitectura **Sparse → Dense → Rerank** que opera en modo **zero-shot**: no requiere datos de entrenamiento ni etiquetado humano.

> 📄 **Artículo asociado:** *"Pipeline Híbrido de Recuperación de Información (Retrieve-and-Rerank) para la Automatización del Screening PRISMA en Revisiones Sistemáticas de Literatura: Arquitectura, Estudio de Ablación y Validación Empírica"* — Presentado a **LACCEI 2025**.

---

## 🎯 ¿Qué problema resuelve?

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
- **Costo $0** — ejecutable en Google Colab con GPU T4 gratuita
- **Cumple PRISMA-trAIce** — primera herramienta en documentar el cumplimiento de los 14 ítems de transparencia en uso de IA para revisiones sistemáticas (Holst et al., 2025)

---

## 📊 Arquitectura del Pipeline

```mermaid
flowchart TD
    CORPUS["CORPUS DE ENTRADA\n─────────────────────\nScopus · Web of Science · EBSCO\nFormatos: CSV · XLS · TXT\nN registros bibliográficos"]

    subgraph RETRIEVE["  ETAPA I — RECUPERACIÓN  "]
        direction LR
        BM25["BM25 Okapi\n─────────────────────\nk₁ = 1.5  ·  b = 0.75\nRecuperación Léxica\nTop-K candidatos"]
        SBERT["SBERT  ·  all-mpnet-base-v2\n─────────────────────\n768 dimensiones  ·  384 tokens\nRecuperación Semántica Densa\nSimilitud Coseno  ·  Top-K candidatos"]
        UNION["FUSIÓN  A ∪ B\n─────────────────────\nPool unificado de candidatos\n(deduplicado por título)"]
    end

    subgraph RERANK["  ETAPA II — RE-RANKING  "]
        CE["Cross-Encoder  ·  ms-marco-MiniLM-L-6-v2\n─────────────────────\nEvaluación bidireccional token-a-token\nLogits → Relevancia Absoluta (%) vía Sigmoid\nArquitectura: BERT fine-tuned sobre MS-MARCO"]
    end

    OUTPUT["RANKING FINAL\n─────────────────────\nOrdenado por Relevancia Absoluta (%)\nExportación → Matriz Excel (.xlsx) + CSV"]

    CORPUS --> BM25
    CORPUS --> SBERT
    BM25   --> UNION
    SBERT  --> UNION
    UNION  --> CE
    CE     --> OUTPUT

    style CORPUS  fill:#0D1B2A,stroke:#4A90D9,stroke-width:2px,color:#E8F4FD,font-weight:bold
    style BM25    fill:#112233,stroke:#4A90D9,stroke-width:1px,color:#B8D4F0
    style SBERT   fill:#112233,stroke:#4A90D9,stroke-width:1px,color:#B8D4F0
    style UNION   fill:#0D1B2A,stroke:#7BB3D8,stroke-width:2px,color:#E8F4FD,font-weight:bold
    style CE      fill:#0A1A0A,stroke:#4CAF50,stroke-width:2px,color:#C8E6C9,font-weight:bold
    style OUTPUT  fill:#1A0D00,stroke:#FFA726,stroke-width:2px,color:#FFE0B2,font-weight:bold
    style RETRIEVE fill:#080F18,stroke:#2E5F8A,stroke-width:1px,color:#5A8FB5
    style RERANK   fill:#050D05,stroke:#1B5E20,stroke-width:1px,color:#4CAF50
```

| Fase | Componente | Función | Fortaleza |
|:---:|:---|:---|:---|
| 1 | **BM25 Okapi** (k₁=1.5, b=0.75) | Recuperación léxica | Captura siglas y terminología exacta (`VRPTW`, `EOQ`, `(R,s,S)`) |
| 2 | **SBERT** (all-mpnet-base-v2 / Nomic v1.5) | Recuperación semántica densa | Resuelve *vocabulary mismatch*: entiende que *"fleet scheduling"* ≈ *"vehicle routing"* |
| 3 | **Cross-Encoder** (ms-marco-MiniLM-L-6-v2) | Re-ranking neuronal bidireccional | Evaluación token-a-token consulta↔abstract. Produce Relevancia Absoluta (%) vía Sigmoid |

### Selector Multi-Disciplinar de Cross-Encoders

El sistema incluye 4 arquitecturas de re-ranking optimizadas por dominio académico:

| Motor | Dominio | Comportamiento |
|:---|:---|:---|
| `ms-marco-MiniLM` | ⚙️ Ingeniería | Coincidencia operativa exacta — busca ecuaciones y algoritmos literales |
| `mxbai-rerank-large` | 💼 Negocios | Adaptabilidad semántica general — interpola lenguaje corporativo |
| `bge-reranker-base` | 🧠 Ciencias Sociales | Densidad cualitativa — maneja dinámicas abstractas sin sobre-peso numérico |
| `bge-reranker-v2-m3` | ⚕️ Medicina | Máxima asociación semántica — relaciona cuadros clínicos complejos |

> 💡 **Polinización cruzada:** El dominio se elige por *comportamiento deseado*, no por carrera. Un administrador buscando modelos matemáticos usará Ingeniería; un ingeniero investigando estrés laboral usará Ciencias Sociales.

---

## 🔄 Diagrama De Flujo Arquitectónico Del Pipeline IR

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
        UNION["Unión de <br> candidatos<br>(n = 807 <br> artículos únicos)<br> 307 Solo BM25
193 AMBOS 
307 Solo SBERT"]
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

---

## 📈 Resultados Empíricos

Validado contra el **Gold Standard de Liu et al. (2023)**, una SLR publicada sobre VRPTW con 64 artículos recuperables de un corpus de 4,712 registros:

| Métrica | Valor | Interpretación |
|:---|:---:|:---|
| **Recall ajustado** | 54.7% (35/64) | Más de la mitad del Gold Standard recuperado sin entrenamiento |
| **MRR** | 1.0000 | El primer resultado relevante siempre está en posición #1 |
| **Precision@10** | 40.0% | 4 de cada 10 artículos del Top 10 son Gold Standard |
| **NDCG@10** | 0.4479 | Calidad de ranking significativamente superior al azar |
| **Corpus descartado** | 82.9% | El pipeline autónomamente eliminó 3,908 de 4,712 artículos |
| **Tiempo total** | ~2.4 min | Procesamiento completo en GPU T4 de Colab |

### Estudio de Ablación (Irreductibilidad Arquitectónica)

Se evaluaron 4 configuraciones para demostrar que **cada componente es necesario**:

| Configuración | Recall | NDCG@10 | Hallazgo |
|:---|:---:|:---:|:---|
| **C1: Pipeline completo** (BM25+SBERT+CE) | 54.7% | 0.4479 | Línea base |
| C2: Sin BM25 (solo SBERT+CE) | 34.4% | 0.3654 | Recall −37.9% → BM25 es indispensable |
| C3: Sin SBERT (solo BM25+CE) | 47.2% | 0.3908 | Recall −13.5% → SBERT aporta cobertura semántica |
| C4: Sin Cross-Encoder (BM25+SBERT) | 54.7% | 0.1799 | NDCG@10 colapsó −59.8% → CE es el diferenciador |

> **Conclusión:** Ningún componente puede eliminarse sin degradación significativa del rendimiento. La arquitectura de tres capas es **irreductible**.

---

## 🚀 Cómo empezar

1. **Abre el Notebook en Google Colab:**  
   [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/drive/1HtOkZc1HA6B6NM8WnpwahqkBsPXKivIv?usp=sharing)

2. **Activa la GPU T4:** `Entorno de ejecución → Cambiar tipo → T4 GPU`

3. **Sube tus archivos** exportados de:
   - Scopus → `.csv`
   - Web of Science → `.xls` o `.txt` (tab-separated)
   - EBSCO → `.csv`

4. **Define tu `thesis_target`** — un párrafo denso de 50-250 palabras con la esencia técnica de tu investigación. Se recomienda generarlo con un LLM a partir de tu protocolo de tesis.

5. **Ejecuta las celdas** secuencialmente y exporta la **Matriz Excel con el ranking final**.

> ⚡ **Capacidad:** Hasta ~50,000 artículos con MPNet (~19 min) o ~20,000 con Nomic (~31 min) en una sesión T4.

---

## 🤝 Casos de Uso

- ✅ **Revisiones Sistemáticas de Literatura (SLR)** bajo metodología PRISMA / PRISMA-trAIce
- ✅ **Mapeos Sistemáticos** y estudios bibliométricos
- ✅ **Estado del Arte** para tesis de Pregrado, Maestría y Doctorado
- ✅ **Screening masivo offline** de metadatos bibliométricos (sin APIs externas)
- ✅ **Cualquier dominio:** Ingeniería, Logística, Ciencias Sociales, Administración, Medicina

---

## 🔬 Diferenciación frente a herramientas existentes

| Característica | Este Pipeline | ASReview | Rayyan | Elicit | Covidence |
|:---|:---:|:---:|:---:|:---:|:---:|
| Paradigma | Zero-shot IR | Active Learning | SVM | LLM API | Manual + AL |
| Entrenamiento requerido | No | Sí | Sí | No | N/A |
| Costo | **$0** | $0 | Freemium | Freemium | Suscripción |
| Capas de recuperación | **3** | 1 | 1 | 1 | 0 |
| PRISMA-trAIce documentado | **Sí** | No | No | No | N/A |
| Código fuente | MIT | Apache 2.0 | Propietario | Propietario | Propietario |

---

## 📝 Autor

**José Jesús Alejandro Soria Vásquez**  
Ingeniería Industrial — Universidad Católica Santo Toribio de Mogrovejo (USAT), Chiclayo, Perú.

**Asesor:** Ing. Maximiliano Rodolfo Arroyo Ulloa

> Se aceptan *Pull Requests*, *Issues* y sugerencias de mejora.

---

## 📄 Licencia

Este proyecto está licenciado bajo la [Licencia MIT](LICENSE).

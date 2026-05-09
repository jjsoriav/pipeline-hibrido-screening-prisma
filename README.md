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

```
 ┌────────────────────────────────────────────────────────────────┐
 │  CORPUS (N artículos desde Scopus, WoS, EBSCO)                │
 │                                                                │
 │  ┌──────────────────┐       ┌──────────────────┐              │
 │  │  Fase 1: BM25    │       │  Fase 2: SBERT   │              │
 │  │  Top-K léxico    │       │  Top-K semántico  │              │
 │  └────────┬─────────┘       └────────┬─────────┘              │
 │           │          A ∪ B           │                         │
 │           └───────────┬──────────────┘                         │
 │                       ▼                                        │
 │            ┌──────────────────┐                                │
 │            │  Fase 3: Cross-  │                                │
 │            │  Encoder (Juez)  │                                │
 │            └────────┬─────────┘                                │
 │                     ▼                                          │
 │            Ranking Final → Excel                               │
 └────────────────────────────────────────────────────────────────┘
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

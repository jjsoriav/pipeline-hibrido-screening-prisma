# 🎓 Pipeline Híbrido de Recuperación de Información (Retrieve & Re-Rank) para Screening PRISMA

![Python](https://img.shields.io/badge/Python-3.10-blue.svg)
![Google Colab](https://img.shields.io/badge/Google%20Colab-T4%20GPU-F9AB00.svg)
![Standard](https://img.shields.io/badge/Methodology-PRISMA--trAIce-brightgreen)
![AI](https://img.shields.io/badge/Architecture-Retrieve_%26_Re--Rank-purple)
![License](https://img.shields.io/badge/License-MIT-lightgrey.svg)
![Cost](https://img.shields.io/badge/Cost-$0_(Colab)-success)

Motor de búsqueda académica híbrida implementado en 848 líneas de Python sobre Google Colab (GPU T4, costo monetario cero), diseñado para automatizar la fase de **screening PRISMA** en revisiones sistemáticas de literatura.

El pipeline encadena tres etapas complementarias de Information Retrieval — **BM25 Okapi** (recuperación léxica), **SBERT all-mpnet-base-v2** (recuperación semántica densa) y **Cross-Encoder ms-marco-MiniLM-L-6-v2** (re-ranking neuronal) — en una arquitectura **Sparse-Dense-Rerank** que opera en modo **zero-shot** sin datos de entrenamiento.

---

## 🎯 ¿Qué problema resuelve?

Las bases de datos académicas (Scopus, EBSCO, WoS) operan con lógica booleana, lo que genera dos problemas estructurales:

| Tipo de Error | Causa | Consecuencia |
|---|---|---|
| **Silencio Documental** | El autor usó un sinónimo no previsto (*Vocabulary Mismatch*) | Artículos clave quedan fuera del corpus |
| **Fatiga Cognitiva** | Lectura manual de miles de abstracts (*Screening* PRISMA) | 163+ horas de trabajo humano propenso a error |

**La Solución:** Un pipeline *Retrieve & Re-Rank* de tres capas que fusiona coincidencia léxica exacta, comprensión semántica de conceptos y arbitraje neuronal token-a-token — todo en **menos de 3 minutos** y sin costo monetario.

---

## 📊 Arquitectura del Pipeline

El sistema funciona en 3 fases encadenadas (patrón *Sparse → Dense → Rerank*):

```
┌──────────────────────────────────────────────────────────────────┐
│  CORPUS (N artículos)                                            │
│                                                                  │
│  ┌─────────────────┐    ┌─────────────────┐                     │
│  │ Fase 1: BM25    │    │ Fase 2: SBERT   │                     │
│  │ Top-K léxico    │    │ Top-K semántico  │                     │
│  └────────┬────────┘    └────────┬────────┘                     │
│           │         A ∪ B        │                               │
│           └──────────┬───────────┘                               │
│                      ▼                                           │
│           ┌─────────────────┐                                    │
│           │ Fase 3: Cross-  │                                    │
│           │ Encoder (Rerank)│                                    │
│           └────────┬────────┘                                    │
│                    ▼                                             │
│           Ranking Final Ordenado                                 │
└──────────────────────────────────────────────────────────────────┘
```

1. **Fase 1 — Recuperación Léxica:** `BM25 Okapi` (k₁=1.5, b=0.75) — Captura siglas y terminología exacta (`VRPTW`, `EOQ`, `MTO`, `(R,s,S)`).
2. **Fase 2 — Recuperación Semántica:** `SBERT (all-mpnet-base-v2)` — Resuelve *vocabulary mismatch*; entiende que *"fleet scheduling"* y *"vehicle routing"* son el mismo concepto.
3. **Fase 3 — Juez Neuronal:** `Cross-Encoder (ms-marco-MiniLM-L-6-v2)` — Evaluación bidireccional token-a-token entre la consulta y cada abstract. Produce logits transformados a Relevancia Absoluta (%) via Sigmoid.

### Taxonomía Multi-Disciplinar de Cross-Encoders

El sistema incluye un selector de 4 arquitecturas de re-ranking optimizadas por dominio:

| Motor | Dominio | Comportamiento |
|---|---|---|
| `ms-marco-MiniLM` | ⚙️ Ingeniería | Coincidencia operativa exacta (ecuaciones, algoritmos) |
| `mxbai-rerank-large` | 💼 Negocios | Adaptabilidad semántica general |
| `bge-reranker-base` | 🧠 Ciencias Sociales | Densidad cualitativa media |
| `bge-reranker-v2-m3` | ⚕️ Medicina | Máxima asociación semántica |

---

## 📈 Resultados Empíricos

Validado contra el Gold Standard de Liu et al. (2023), una SLR publicada sobre VRPTW con 64 artículos recuperables de un corpus de 4,712 registros:

| Métrica | Valor |
|---|---|
| Recall ajustado | 54.7% (35/64) |
| MRR | 1.0000 |
| Precision@10 | 40.0% |
| NDCG@10 | 0.4479 |
| Corpus descartado autónomamente | 82.9% |
| Tiempo total de procesamiento | ~2.4 min (GPU T4) |

Un estudio de ablación sobre 4 configuraciones confirmó la irreductibilidad de cada componente:
- Sin BM25: Recall −37.9%
- Sin SBERT: Recall −13.5%
- Sin Cross-Encoder: NDCG@10 colapsó un 59.8%

---

## 🚀 Cómo empezar

1. **Abre el Notebook en Google Colab:**  
   [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/drive/1HtOkZc1HA6B6NM8WnpwahqkBsPXKivIv?usp=sharing)
2. Activa la aceleración **GPU T4**: `Entorno de ejecución → Cambiar tipo → GPU T4`.
3. Sube tus archivos exportados de Scopus (`.csv`), Web of Science (`.xls`, `.txt`) o EBSCO (`.csv`).
4. Define tu `thesis_target` — un párrafo denso de 50-250 palabras que codifica tu pregunta de investigación.
5. Ejecuta las celdas secuencialmente y exporta la **Matriz Excel con el ranking final**.

---

## 📁 Estructura del Proyecto

```text
pipeline-hibrido-screening-prisma/
│
├── src/
│   ├── hybrid_search_colab.py              # Motor principal del pipeline (848 líneas)
│   ├── ablation_study_colab.py             # Estudio de ablación (4 configuraciones)
│   └── verificar_gold_standard.py          # Verificador de población Gold Standard en datasets
│
├── docs/
│   ├── Manual_Tecnico_Pipeline_v2.md       # Manual técnico principal (glosario, matemática, PRISMA)
│   ├── 0_Parametrizacion_Busqueda_y_Target.md
│   ├── 1_Metodologia_Verificacion_Gold_Standard.md
│   ├── 2_Validacion_Paso3_Prueba_de_Fuego_K500.md
│   ├── 3_Estudio_Ablacion_Arquitectura.md
│   ├── Auditoria_Matematica_y_Validacion.md
│   ├── Catalogo_Modelos_y_Blindaje.md
│   ├── PRISMA_trAIce_Explicacion_y_Mapeo.md
│   ├── Analisis_Articulo_Scopus.md
│   ├── Opciones_Gold_Standard.md
│   ├── Research_Analisis_Pipeline.md
│   └── Hoja_de_Ruta_Q1.md
│
├── data/
│   ├── GOLD SCOPUS.csv                     # Exportación Scopus del Gold Standard (Liu et al. 2023)
│   ├── GOLD WOS *.xls / *.txt             # Exportaciones Web of Science del Gold Standard
│   ├── ABLACION_VRPTW_GoldStandard_*.xlsx  # Resultados del estudio de ablación
│   ├── mto inventario*.csv                 # Datasets de ejemplo (caso MTO)
│   └── scopus*.csv, normal.csv             # Datasets complementarios
│
├── .gitignore
└── README.md
```

---

## 🤝 Casos de Uso

- ✅ Revisiones Sistemáticas de Literatura (SLR) bajo metodología PRISMA / PRISMA-trAIce.
- ✅ Mapeos Sistemáticos y Bibliometrías.
- ✅ Construcción del *Estado del Arte* para Tesis de Pregrado, Maestría y Doctorado.
- ✅ *Screening* masivo de metadatos bibliométricos offline (sin APIs externas).
- ✅ Cualquier dominio: Ingeniería, Logística, Ciencias Sociales, Administración, Medicina.

---

## 📝 Autor

**José Jesús Alejandro Soria Vásquez**  
Estudiante de Ingeniería Industrial — Universidad Católica Santo Toribio de Mogrovejo (USAT), Chiclayo, Perú.

**Asesor:** Ing. Maximiliano Rodolfo Arroyo Ulloa

> **Artículo asociado:** *"Pipeline Híbrido de Recuperación de Información (Retrieve-and-Rerank) para la Automatización del Screening PRISMA en Revisiones Sistemáticas de Literatura: Arquitectura, Estudio de Ablación y Validación Empírica"* — Presentado a LACCEI 2025.

**Repositorio:** [github.com/redentor159/pipeline-hibrido-screening-prisma](https://github.com/redentor159/pipeline-hibrido-screening-prisma)

> Se aceptan *Pull Requests*, *Issues* y sugerencias de mejora para el pipeline.

---

## 📄 Licencia

Este proyecto está licenciado bajo la [Licencia MIT](LICENSE).

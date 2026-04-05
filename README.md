# 🎓 Sistema Híbrido RAG para Revisión Sistemática de Literatura (PRISMA)

![Python](https://img.shields.io/badge/Python-3.10-blue.svg)
![Google Colab](https://img.shields.io/badge/Google%20Colab-T4%20GPU-F9AB00.svg)
![Standard](https://img.shields.io/badge/Methodology-PRISMA-brightgreen)
![AI](https://img.shields.io/badge/AI_Architecture-Retrieve_&_Re--Rank-purple)
![License](https://img.shields.io/badge/License-MIT-lightgrey.svg)

Motor de búsqueda académica híbrida implementado en Python (Google Colaboratory), diseñado para solucionar el mayor cuello de botella en las revisiones sistemáticas de literatura: el **cribado manual de miles de artículos**.

Al integrar **BM25 (Recuperación Léxica)**, **SBERT/MPNet (Vectores Semánticos Densos)** y **Cross-Encoders (Re-ordenamiento Neuronal)**, el sistema reduce una base de 5,000+ candidatos a un **Top 20 de alta precisión en menos de 5 minutos**, listo para extracción asistida por LLMs.

---

## 🎯 ¿Qué problema resuelve?

Las bases de datos académicas (Scopus, EBSCO, WoS) operan con lógica booleana, lo que genera dos problemas estructurales para los investigadores:

| Tipo de Error | Causa | Consecuencia |
|---|---|---|
| **Silencio Documental** | El autor del paper usó un sinónimo no previsto (*Vocabulary Mismatch*) | Artículos clave quedan fuera del corpus |
| **Fatiga Cognitiva** | Lectura manual de miles de abstracts (*Screening* PRISMA) | Semanas de trabajo humano propenso a error |

**La Solución:** Un pipeline *Retrieve & Re-Rank* de Generación 5 que funde coincidencia exacta léxica, comprensión semántica de conceptos y arbitraje neuronal token-a-token.

---

## 📊 Arquitectura del Pipeline

El sistema funciona en 3 fases encadenadas (patrón *Sparse → Dense → Rerank*):

1. **Fase 1 — Recuperación Léxica:** `BM25 Okapi` — Búsqueda literal exacta, garantiza recuperar siglas y variables técnicas duras (`EOQ`, `MTO`, `(R,s,S)`).
2. **Fase 2 — Recuperación Semántica:** `SBERT (all-mpnet-base-v2)` — Comprensión de lenguaje natural; entiende que *"Stockout"* y *"Shortage"* son el mismo concepto.
3. **Fase 3 — Juez Neuronal:** `Cross-Encoder (ms-marco-MiniLM / mxbai / BGE)` — Evalúa la interdependencia profunda entre tu pregunta de tesis y cada abstract candidato, generando un ranking decisivo.

> 📚 **Fundamentación matemática y metodológica completa:**
> Consulta el **[Manual Técnico v2](./docs/Manual_Tecnico_RAG_v2.md)** — incluye glosario, formulaciones matemáticas, diagramas Mermaid, benchmarking contra Elicit/Covidence y protocolos de extracción PRISMA.

---

## 🚀 Cómo empezar

1. **Abre el Notebook en Google Colab:**  
   [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/drive/1HtOkZc1HA6B6NM8WnpwahqkBsPXKivIv?usp=sharing)
2. Activa la aceleración **GPU T4** en Colab: `Entorno de ejecución → Cambiar tipo → GPU T4`.
3. Sube tus archivos `.csv` exportados de Scopus, EBSCO, IEEE Xplore o Web of Science.
4. Define tu `thesis_target` (objetivos de investigación y variables clave de tu tesis).
5. Ejecuta las celdas secuencialmente y exporta la **Matriz Excel con el Top rankeado**.

---

## 📁 Estructura del Proyecto

```text
buscador-sistematico-antecedentes-rag/
│
├── docs/
│   ├── Manual_Tecnico_RAG_v2.md       # Manual técnico principal (glosario, matemática, PRISMA)
│   ├── Manual_Tecnico_RAG.md          # Versión anterior del manual
│   └── Research_Analisis_Pipeline.md  # Análisis comparativo del pipeline
│
├── src/
│   └── hybrid_search_colab.py         # Código fuente del motor de búsqueda híbrida
│
├── data/
│   └── *.csv                          # Exportaciones de ejemplo de bases de datos académicas
│
├── .gitignore
└── README.md
```

---

## 🤝 Casos de Uso

- ✅ Revisiones Sistemáticas de Literatura (SLR) bajo metodología PRISMA.
- ✅ Mapeos Sistemáticos y Bibliometrías.
- ✅ Construcción del *Estado del Arte* para Tesis de Pregrado, Maestría y Doctorado.
- ✅ *Screening* masivo de metadatos bibliométricos offline.
- ✅ Investigaciones en Ingeniería Industrial, Logística, Ciencias Exactas y Administración.

---

## 📝 Autor

**José Jesús Alejandro Soria Vásquez**  
Estudiante de Ingeniería Industrial — Universidad Católica Santo Toribio de Mogrovejo (USAT), Chiclayo, Perú.

Este sistema fue desarrollado como herramienta de apoyo para la búsqueda y selección de **antecedentes** de la siguiente investigación de tesis **[en curso]**:

> **"Propuesta de Mejora en Gestión de Inventarios para Reducir Compras Urgentes en una MYPE Metalmecánica Make To Order en Chiclayo"**
>
> *Pregunta de investigación:* ¿De qué manera una propuesta de mejora en la gestión de inventarios reducirá los costos por compras urgentes en la empresa?

El pipeline fue concebido inicialmente para buscar literatura especializada en variables como *Rush Deliveries*, políticas de inventario MTO, modelos `(R,s,S)` y simulación en PyMEs metalmecánicas — y luego generalizado para cualquier investigador que necesite automatizar su revisión de antecedentes bajo PRISMA.

**Repositorio:** [github.com/redentor159/buscador-sistematico-antecedentes-rag](https://github.com/redentor159/buscador-sistematico-antecedentes-rag)

> Se aceptan *Pull Requests*, *Issues* y sugerencias de mejora para el pipeline.

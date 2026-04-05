# 🎓 Sistema Híbrido RAG para Revisión Sistemática de Literatura (PRISMA)

![Python](https://img.shields.io/badge/Python-3.10-blue.svg)
![Google Colab](https://img.shields.io/badge/Google%20Colab-T4%20GPU-F9AB00.svg)
![Standard](https://img.shields.io/badge/Methodology-PRISMA-brightgreen)
![AI](https://img.shields.io/badge/AI_Architecture-Retrieve_&_Re--Rank-purple)

Este repositorio contiene una **arquitectura algorítmica de Embudo de Tres Fases (Generación 5 en IR)** implementada en Python (Google Colaboratory). Fue diseñada para solucionar el mayor cuello de botella en las revisiones sistemáticas de literatura científica: el cribado manual de miles de artículos.

Al integrar **BM25 (Bolsa de Palabras)**, **SBERT (Vectores Densos)** y **Cross-Encoders (Re-ordenamiento Neuronal)**, el sistema permite reducir la base de búsqueda de 5,000+ candidatos a un "Top 20" de alta precisión en menos de 5 minutos, listo para la extracción automatizada asistida por LLMs.

---

## 🎯 ¿Qué problema resuelve?
Las bases de datos académicas (Scopus, WoS) operan con lógica booleana, lo que genera dos problemas graves para los investigadores:
1. **Silencio Documental:** Perder artículos fundamentales porque el autor usó un sinónimo no previsto (*Vocabulary Mismatch*).
2. **Fatiga Cognitiva:** El investigador debe leer manualmente miles de abstracts (Fase de *Screening* en PRISMA).

**Nuestra Solución:** Un pipeline *Retrieve & Re-Rank* que evalúa coincidencia exacta (Léxica), similitud de conceptos (Semántica) y realiza un arbitraje de lectura cruzada (Atención Token-a-Token).

## 📊 Arquitectura del Pipeline

El sistema se divide en 3 fases secuenciales:

1. **Fase 1 (Recuperación Léxica):** `BM25 Okapi` - Búsqueda por coincidencia literal exacta, ideal para siglas y variables duras (ej. "EOQ", "MTO").
2. **Fase 2 (Recuperación Semántica):** `SBERT (all-mpnet-base-v2)` - Comprensión del lenguaje natural, capaz de entender que "Stockout" y "Shortage" significan lo mismo.
3. **Fase 3 (Juez Neuronal / Re-Ranking):** `Cross-Encoder` - La élite de ambas fases anteriores se fusiona (Unión Simple) y un potente modelo neuronal evalúa la interdependencia entre tu pregunta de tesis y los abstracts seleccionados.

> 📚 **Profundiza en la matemática y justificación técnica:**
> Te invitamos a leer el **[Manual Técnico Completo](./docs/Manual_Tecnico_RAG_v2.md)** incluido en este repositorio.

## 🚀 Cómo empezar

1. Abre el Notebook en Google Colab: [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/) *(Añade aquí tu link)*
2. Asegúrate de habilitar la aceleración **GPU (Tesla T4)** en Colab (`Entorno de ejecución > Cambiar tipo de entorno de ejecución > GPU T4`).
3. Sube tus archivos `.csv` exportados directamente de bases de datos como Scopus, EBSCO, IEEE o WoS.
4. Define tu `thesis_target` (Pregunta investigativa o variables clave).
5. Ejecuta las celdas y obtén tu matriz Excel con el Top seleccionado.

## 📁 Estructura del Proyecto

```text
├── docs/
│   └── Manual_Tecnico_RAG_v2.md  # Fundamentación teórica y operativa detallada
├── notebooks/
│   └── Pipeline_Hibrido_RAG_PRISMA.ipynb # Código fuente ejecutable en Google Colab
├── README.md                     # Portada del proyecto
```

## 🤝 Casos de Uso Recomendados
* Revisiones Sistemáticas de Literatura (SLR).
* Mapeos Sistemáticos.
* Construcción del *Estado del Arte* para Tesis de Pregrado, Maestría y Doctorado.
* *Screening* masivo de metadatos bibliométricos offline.

## 📝 Autor y Contribuciones
Creado para optimizar la investigación en ciencias exactas, logística e ingeniería. Se aceptan Pull Requests y sugerencias para mejorar el pipeline.

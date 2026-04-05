# 🔍 Buscador Sistemático de Antecedentes — RAG Híbrido

![Python](https://img.shields.io/badge/Python-3.10-blue.svg)
![Google Colab](https://img.shields.io/badge/Google%20Colab-T4%20GPU-F9AB00.svg)
![PRISMA](https://img.shields.io/badge/Methodology-PRISMA-brightgreen)
![License](https://img.shields.io/badge/License-MIT-lightgrey.svg)

Una **herramienta de apoyo metodológico** que lee miles de artículos académicos por ti y te entrega solo los que realmente sirven para tu tesis. Corre gratis en Google Colab y tarda menos de 5 minutos.

---

## ¿Qué hace exactamente?

Cuando buscas papers en Scopus, EBSCO o Web of Science, esas bases de datos te devuelven miles de resultados. Leer todos manualmente es el mayor cuello de botella de cualquier revisión sistemática, y si usas mal las palabras clave, pierdes artículos importantes.

Esta herramienta lo soluciona con una **arquitectura algorítmica de Embudo de Tres Fases**:

1. **BM25** — busca los artículos que contienen exactamente las palabras que escribiste (siglas, términos técnicos como `EOQ`, `MTO`).
2. **SBERT** — busca artículos que hablan del mismo tema aunque usen palabras distintas (ej: entiende que *"Stockout"* y *"Shortage"* significan lo mismo).
3. **Cross-Encoder** — actúa como un juez: toma los mejores resultados de los dos pasos anteriores y los ordena del más al menos útil para tu investigación.

Al final te entrega una tabla Excel lista para revisar, con los artículos rankeados por relevancia.

> 📖 ¿Quieres entender la matemática y la arquitectura detrás? Lee el **[Manual Técnico completo](./docs/Manual_Tecnico_RAG_v2.md)**

---

## 🚀 Cómo usarlo

1. Abre el notebook en Google Colab:  
   [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/drive/1HtOkZc1HA6B6NM8WnpwahqkBsPXKivIv?usp=sharing)

2. Activa la GPU gratuita en Colab: `Entorno de ejecución → Cambiar tipo de entorno → GPU T4`
3. Sube tus archivos `.csv` exportados de Scopus, EBSCO, IEEE o Web of Science
4. Escribe tu `thesis_target` — los objetivos y variables clave de tu tesis
5. Ejecuta las celdas y descarga tu tabla Excel con los artículos más relevantes

---

## 📁 Qué hay en este repositorio

```
├── docs/
│   ├── Manual_Tecnico_RAG_v2.md       # Manual técnico con toda la explicación matemática
│   └── Research_Analisis_Pipeline.md  # Análisis comparativo del sistema
├── src/
│   └── hybrid_search_colab.py         # El código fuente de la herramienta
├── data/
│   └── *.csv                          # Archivos de ejemplo para probar
└── README.md
```

---

## ¿Para quién sirve?

- Estudiantes de pregrado, maestría o doctorado que necesitan encontrar antecedentes de investigación
- Investigadores que hacen revisiones sistemáticas bajo la metodología PRISMA
- Cualquiera que quiera ahorrar horas de lectura manual de abstracts

---

## Autor

**José Jesús Alejandro Soria Vásquez**  
Ingeniería Industrial — USAT, Chiclayo, Perú

Creé esta herramienta de apoyo metodológico para buscar los antecedentes de mi tesis sobre gestión de inventarios en empresas metalmecánicas Make To Order. Fue concebida inicialmente para ese caso específico y luego generalizada para cualquier investigador que necesite automatizar su revisión de antecedentes bajo PRISMA.

> Cualquier sugerencia o mejora es bienvenida — puedes abrir un *Issue* en este repositorio.

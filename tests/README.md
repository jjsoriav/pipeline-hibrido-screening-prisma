# Infraestructura de Pruebas E2E: Pipeline PRISMA IR Híbrido (v2.4)

## Filosofía de Pruebas
- **Pruebas de caja opaca basadas en requerimientos**: Pruebas unitarias y de extremo a extremo (E2E) sin acoplamiento a detalles internos de implementación privada.
- **Diseño sistemático en 4 niveles (Tiers)**: Partición de Categorías + Análisis de Valores Límite + Combinatoria por Pares + Cargas de Trabajo Reales de Revisiones Sistemáticas (SLR).

## Inventario de Funcionalidades Evaluadas

| # | Funcionalidad | Requerimiento base | Nivel 1 | Nivel 2 | Nivel 3 | Nivel 4 |
|---|---------------|-------------------|:-------:|:-------:|:-------:|:-------:|
| 1 | Parámetros `@param` en celda única de Colab y banners en español | SPEC v2.4 §4 | 5 | 5 | ✓ | ✓ |
| 2 | Ingesta multi-base de datos ETL y cascada de encodings | SPEC v2.4 §5 | 5 | 5 | ✓ | ✓ |
| 3 | Etapa de recuperación léxica BM25 Okapi | SPEC v2.4 §6 | 5 | 5 | ✓ | ✓ |
| 4 | Etapa de recuperación semántica vectorial SBERT | SPEC v2.4 §6 | 5 | 5 | ✓ | ✓ |
| 5 | Fusión de candidatos en pool unificado $A \cup B$ | SPEC v2.4 §6 | 5 | 5 | ✓ | ✓ |
| 6 | Re-ranking neuronal Cross-Encoder discipline-aware (4 modelos) | SPEC v2.4 §6, §7 | 5 | 5 | ✓ | ✓ |
| 7 | Esquema de tolerancia a fallos GPU OOM de 3 niveles | SPEC v2.4 §16 | 5 | 5 | ✓ | ✓ |
| 8 | Exportador Excel de 3 hojas (`Screening_Manual` de 18 columnas / 19 listas desplegables) | SPEC v2.4 §12 | 5 | 5 | ✓ | ✓ |
| 9 | Exportadores de citación adicionales (BibTeX, RIS, ASReview, Seed Pack) | SPEC v2.4 §13 | 5 | 5 | ✓ | ✓ |
| 10 | Generadores de diagrama de flujo PRISMA-trAIce y nube de palabras | SPEC v2.4 §14, §15 | 5 | 5 | ✓ | ✓ |

## Objetivos de Cobertura
- **Nivel 1 (Tier 1)**: 50 casos de prueba (5 por funcionalidad).
- **Nivel 2 (Tier 2)**: 50 casos de prueba (5 por funcionalidad).
- **Nivel 3 (Tier 3)**: 15 casos de prueba de combinaciones cruzadas por pares.
- **Nivel 4 (Tier 4)**: 5 casos de prueba de benchmarks reales de revisiones sistemáticas.
- **Total Mínimo de Casos de Prueba**: 120 casos de prueba diseñados (167 ejecutados en la suite).

## Arquitectura de la Suite de Pruebas
- **Ubicación de archivos**: Directorio `tests/`
  - `test_pipeline_e2e.py`: Pruebas de integración completa y benchmarks de datasets reales.
  - `test_etl.py`: Pruebas exhaustivas de carga multi-fuente, encoding y detección de esquemas.
  - `test_ir_stages.py`: Pruebas de las etapas BM25, SBERT, fusión A∪B y Cross-Encoders.
  - `test_exporters.py`: Pruebas de generación de Excel, BibTeX, RIS, ASReview y diagramas PRISMA.
- **Ejecutor de pruebas**: `pytest` / módulo estándar `unittest` de Python.

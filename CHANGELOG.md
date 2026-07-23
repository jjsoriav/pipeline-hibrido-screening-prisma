# Changelog

Todos los cambios notables de este proyecto se documentan en este archivo.

El formato está basado en [Keep a Changelog](https://keepachangelog.com/es/1.1.0/),
y este proyecto se adhiere a [Semantic Versioning](https://semver.org/lang/es/).

---

## [v2.4] - 2026-07-23

### Added — 5 funciones nuevas

#### F1: Validador de thesis_target (no bloqueante)
- Función `_validar_thesis_target(target)` con 6 checks de calidad
- Verifica: longitud óptima (50-250 palabras), siglas técnicas, cláusula negativa, idioma, densidad técnica, tokens MPNet
- **NO bloquea ejecución**: solo muestra alertas y espera 5 segundos (interrumpible con Ctrl+C)
- Retorna `(reporte, n_alertas_críticas)` para uso programático
- Ubicación: Bloque 3.7 (antes del BM25)

#### F2: Export Top-N unificado con n_custom
- Nuevo `@param export_top_n` con 8 opciones: Todo, Top-10, Top-20, Top-50, Top-100, Top-200, Solo con PDF, Solo BM25+SBERT ambos
- Nuevo `@param n_custom_screening` (integer, default 100) controla cuántos papers van a hoja Screening_Manual
- Lógica unificada: un solo `@param` controla Excel + CSV + BibTeX + RIS + ASReview + Seed Pack + Hoja Screening
- Reutiliza columna `Atrapado_Por` existente (no crea columna nueva)
- Sufijo dinámico en nombres de archivo: `_TOP10`, `_TOP20`, `_SOLO_PDF`, `_SOLO_AMBOS`, `_TODO`

#### F3: Hoja de decisión manual en Excel (Screening_Manual)
- Nueva hoja "Screening_Manual" en Excel exportado
- 18 columnas: 12 locked (datos del pipeline) + 6 editables (decisión humana)
- 3 dropdowns (DataValidation): Decisión, Razón_Exclusión, Sección_Tesis
- Columnas editables: Decisión, Razón_Exclusión, Notas, Sección_Tesis, Reviewer_1, Reviewer_2
- Razones de exclusión alineadas con PRISMA 2020 item 16
- Freeze panes (fila 1 + columnas Rank/Title) + auto-filter + wrap text
- Usa `_n_screening` (unificado con export_top_n)

#### F4: Seed Pack para snowballing visual externo
- CSV con Top-20 papers + columnas estándar (Rank, Title, DOI, Year, Authors, Source, Relevancia_%, PDF_Gratis)
- Compatible con 3 herramientas verificadas que cierran ciclo import→export:
  - Research Rabbit (researchrabbit.ai) — discovery visual por similitud
  - Local Citation Network (localcitationnetwork.github.io) ⭐ RECOMENDADO — snowballing técnico con DOIs directos
  - Litmaps (litmaps.com) — monitoreo temporal
- Inciteful DESCARTADO (verificado: NO exporta CSV, solo BibTeX)
- Genera SIEMPRE (no es opcional, es contribución original publicable)

#### F5: Asistente de thesis_target (formulario opcional)
- Nuevo `@param usar_asistente_target` (checkbox, default False)
- Si se marca: aparece formulario ipywidgets con 5 campos en inglés
- **NO traduce**: el usuario escribe en inglés en los campos
- Concatena los 5 campos en estructura de 4 segmentos (dominio + contexto + métodos + variables + exclusiones)
- Actualiza `thesis_target` global vía `globals()['thesis_target']`
- Botones: "Concatenar en thesis_target" + "Limpiar campos"
- Si NO se marca (default): no aparece, el textarea original se mantiene sin fricción

### Changed
- Excel/CSV/BibTeX/RIS/ASReview ahora usan `df_export` (subset Top-N) en lugar de `df_final` completo
- Archivos de salida llevan sufijo dinámico (`_TOP10`, `_SOLO_PDF`, etc.) para identificar subset
- Mensaje de descarga automática ahora incluye Seed Pack además de BibTeX/RIS/ASReview

### Tests
- 8/8 tests funcionales PASS (T1-T8)
- T2 corregido: target fuerte de 82 palabras da 0 alertas críticas (solo warning "CORTO")
- Sintaxis Python válida (ast.parse OK)
- 25 funciones definidas (3 más que v2.3.2: `_validar_thesis_target`, `_generar_target`, `_limpiar_campos`)

### Documentation
- CHANGELOG.md actualizado (este archivo)
- TRAZABILIDAD_COMPLETA actualizada con Sección §16 (v2.4)
- README.md actualizado con las 5 nuevas funciones en sección Características
- docs/roadmap.md actualizado: 5 funciones marcadas como ✅ Completadas en v2.4
- docs/asreview_integration.md actualizado con mención a Seed Pack

---

## [v2.3.2] - 2026-07-21

### Added
- **Export ASReview compatible**: nuevo `@param exportar_asreview` que genera CSV con columnas estándar ASReview (`record_id`, `title`, `abstract`, `authors`, `doi`, `year`, `keywords`) para import directo a ASReview. Permite que el pipeline alimente ASReview para screening formal con active learning.
- **Guard de división por cero en Match_Score (%)**: si todos los logits del Cross-Encoder son idénticos (caso edge: corpus de 1 paper o todos idénticos), se asigna `Match_Score = 100.0` en lugar de causar `ZeroDivisionError`.
- Documentación `docs/asreview_integration.md` con instrucciones de uso paso a paso.

### Changed
- `@markdown` de sección Exportación actualizado para mencionar ASReview CSV.
- Comentarios de bloque Match_Score actualizados con nota del guard v2.3.2.

### Fixed
- **Bug crítico no detectado en v2.3.1**: el archivo físico `hybrid_search_colab_v2.py` NO tenía aplicadas las optimizaciones v2.3 documentadas (regex precompilados, función `_leer_con_encoding_cascada`, fix del cache hash con `np.linspace`, eliminación de `except:` desnudos, etc.). La documentación describía v2.3.1 pero el archivo real era v2.2 FINAL. En v2.3.2 se aplicaron TODAS las optimizaciones faltantes:
  - ✅ Fix crítico del cache hash (muestreo equidistante con `np.linspace`)
  - ✅ 4 patrones Regex precompilados (`_RE_WORD`, `_RE_WORDS_3PLUS`, `_RE_WORDS_4PLUS`, `_RE_YEAR`)
  - ✅ Función `_leer_con_encoding_cascada()` unificando 2 cascadas duplicadas (DRY)
  - ✅ Timestamp maestro Perú UTC-5 consolidado en Bloque 1 (eliminados 2 recálculos posteriores)
  - ✅ 3 instancias `except:` → `except Exception:`
  - ✅ Eliminadas 4 variables fantasma en bloque PRISMA
  - ✅ Eliminados imports duplicados (`os`, `time`)
  - ✅ Eliminado recálculo redundante de `corpus_text`
  - ✅ 21 f-strings sin interpolación → `print("...")` directo

### Tests
- Re-corrida suite de tests funcionales: **7/7 PASS** (T1-T7) sobre funciones críticas:
  - T1: `_leer_con_encoding_cascada()` funciona correctamente
  - T2: Fix hash v2.3 (muestreo equidistante de 100 papers)
  - T3: Determinismo del hash (mismo corpus → mismo hash)
  - T4: Distinción por contenido (valida fix del bug v2.2)
  - T5: Guard Match_Score división por cero (no crashea)
  - T6: Detección fuente Scopus
  - T7: Regex precompilados funcionan

### Documentation
- README.md actualizado con mención a export ASReview
- CHANGELOG.md actualizado (este archivo)
- TRAZABILIDAD_COMPLETA actualizada con Sección §15 (v2.3.2)
- docs/architecture.md actualizado con sección sobre guard Match_Score
- docs/roadmap.md actualizado: ASReview export movido de "Febrero 2027" a "v2.3.2 ✅ Completado"

---

## [v2.3.1] - 2026-07-16

### Added
- Verificación exhaustiva de los 6 modelos del pipeline (6/6 OK)
- Documento `INFORME_Verificacion_6_Modelos_Pipeline_v2.3.1.md` (286 líneas)
- Documento `ADDENDUM_Correccion_Informe_SOTA.md` (421 líneas)
- Documento `INFORME_SOTA_Modelos_SBERT_CrossEncoder_2026.md` (871 líneas, 6 sub-agentes en paralelo)
- Sección §14 en TRAZABILIDAD con consolidación post-sesión para paper Q1

### Changed
- `@markdown` de línea 250 actualizado: ahora describe correctamente cache y concurrent downloads
  - Antes: "Cache acelera la 2da corrida. Detector verifica que tus conceptos clave aparezcan en el Top-50."
  - Ahora: "Cache acelera la 2da corrida. Concurrent downloads controla paralelismo en descarga de PDFs."

### Removed
- **Funcionalidad fantasma `detector_conceptos`** (líneas 252-253 de v2.3)
  - Eliminados `activar_detector_conceptos` y `conceptos_esperados`
  - Razón: UI presente desde v2.1 pero lógica AUSENTE (nunca implementada)
  - Ver TRAZABILIDAD §13.8 para análisis detallado
  - Solo la columna `Términos Match (BM25)` del Excel cumple función superset

### Documentation
- TRAZABILIDAD actualizado hasta §14 (1,137 líneas, +135 vs v2.3)
- Plan maestro de documentación GitHub creado (`PLAN_MAESTRO_Documentacion_GitHub.md`)
- Estructura paper Q1 documentada (`ESTRUCTURA_PAPER_Q1_Plan_Paso_a_Paso.md`)

---

## [v2.3] - 2026-07-15

### Added — FASE 1: Cirugía de código muerto
- Imports duplicados eliminados (`os`, `time` ya no se importan 2 veces)
- Recálculo redundante de `corpus_text` eliminado (línea 500-502 de v2.2)
- 4 variables fantasma en bloque PRISMA eliminadas (`n_excluidos_idioma_v`, `n_excluidos_tipo_v`, `pdfs_count_prisma`, `top_k_prisma`)
- 3 instancias `except:` → `except Exception:` (líneas 1118, 2000, 2102)
- 4 patrones Regex precompilados a nivel módulo:
  - `_RE_WORD = re.compile(r'\w+')`
  - `_RE_WORDS_3PLUS = re.compile(r'[a-zA-Z]{3,}')`
  - `_RE_WORDS_4PLUS = re.compile(r'[a-zA-Z]{4,}')`
  - `_RE_YEAR = re.compile(r'\b(19\d{2}|20\d{2})\b')`

### Added — FASE 2: Consolidación DRY
- Función `_leer_con_encoding_cascada(content, sep=None)` unificando 2 cascadas duplicadas (TSV y CSV)
- Timestamp maestro Perú UTC-5 en Bloque 1 (`PERU_TZ`, `now_peru`), eliminando 2 recálculos posteriores
- 21 f-strings sin interpolación → `print("...")` directo (optimización CPU)

### Added — FASE 3: Fix crítico de integridad científica del cache hash
- **Bug crítico v2.2**: cache hash solo usaba las primeras 5000 filas del corpus
  - Dos corpus con mismas primeras 5000 filas pero contenido diferente en 5001+ recibían mismo hash
  - Cache inválido se reutilizaba como válido → resultados no reproducibles
- **Fix v2.3**: muestreo equidistante de 100 papers representativos
  - `np.linspace(0, len(df_master) - 1, min(100, len(df_master)), dtype=int)`
  - Captura todo el espectro del corpus (inicio, medio, final)
- Payload del hash ahora incluye:
  - `biencoder_id` (modelo SBERT) → evita reutilización cruzada entre MPNet y Nomic
  - `len(df_master)` (tamaño corpus) → corpus de diferente tamaño siempre producen hash diferente
  - 100 papers equidistantes → representatividad garantizada
- Velocidad preservada: 100 muestras vs 5000 → hash ~50x más rápido de calcular

### Changed
- Cascada de encodings (utf-8 → utf-8-sig → latin-1 → cp1252) ahora en función única reutilizable
- Timestamp Perú UTC-5 consolidado en un solo lugar (Bloque 1)

### Documentation
- Sección §13 añadida a TRAZABILIDAD (130 líneas, 7 subsecciones):
  - §13.1 Motivación (auditoría externa Google+Claude)
  - §13.2 Plan ejecutado (3 fases)
  - §13.3 Validación funcional (20/20 tests PASS)
  - §13.4 Zona intocable preservada (9 ítems)
  - §13.5 Métricas finales v2.2 → v2.3
  - §13.6 Comprobación de no-regresión (diff 210 líneas)
  - §13.7 Gap conocido API cruda (para v2.4)
  - §13.8 Hallazgo funcionalidad fantasma detector_conceptos
  - §13.9 Registro minucioso de la sesión (16 comprobaciones en orden cronológico)

### Tests
- `test_funcional_v23.py` creado: 8 tests (T1-T8) sobre funciones críticas
  - T1: lectura UTF-8 de 5 CSVs (5/5 PASS)
  - T2: detección automática de fuente (5/5 PASS)
  - T3: mapeo de columnas (5/5 PASS)
  - T4: determinismo del hash (1/1 PASS)
  - T5: distinción por tamaño de corpus (1/1 PASS)
  - T6: distinción por modelo SBERT (1/1 PASS)
  - T7: distinción por contenido (1/1 PASS) — valida fix bug v2.2
  - T8: muestreo equidistante representativo (1/1 PASS)
- 5 CSVs sintéticos generados (`test_csvs_v23/`): Scopus, WoS, Lens, OpenAlex, EuropePMC

---

## [v2.2] - 2026-07-14

### Added
- ETL universal multi-fuente expandido (14+ fuentes: Scopus, WoS, EBSCO, OpenAlex, Lens.org, Europe PMC, Dimensions, NASA ADS, Semantic Scholar, SSRN, OSF, bioRxiv, Zenodo, etc.)
- Detección automática de fuente académica por heurística de columnas (`_detectar_fuente_v2`)
- Cache de embeddings SBERT con hash MD5 (muestreo de primeras 5000 filas — bug que se arregló en v2.3)
- Enriquecimiento con Unpaywall (Top-50 PDFs gratis)
- Bulk PDF Downloader con 3 estrategias de reintento (DOI directo, Unpaywall, Google Scholar)
- Tabla Pódium Final con CSS scoped, links clicables, scroll horizontal
- Diagrama PRISMA-trAIce 2025 (formato oficial, 100% español)
- Hoja "Metadata" en Excel con 11 secciones para reproducibilidad
- Auditoría de calidad del corpus (semáforo visual)
- Word Cloud de keywords
- Búsqueda interactiva con ipywidgets
- Exportación BibTeX/RIS (opcional)
- Términos Match (BM25) para explicabilidad léxica
- 5 prompts secuenciales para ChatGPT/Claude
- `hf_transfer` para descargas aceleradas de HuggingFace
- Thesis target como @param textarea (no-code para usuarios)
- Nomenclatura corregida: "IR Híbrido" (no RAG)

### Removed
- Filtros de idioma (langdetect) — se filtra en la fuente académica
- Filtros de tipo de paper — se filtra en la fuente académica
- Lookup de cuartil OpenAlex — siempre vacío, tardaba 22s
- Timeline con plotly — no renderizaba en Colab

### Changed
- Arquitectura consolidada: 3 etapas (BM25 → SBERT → Cross-Encoder) + fusión A∪B
- Selector de 4 cross-encoders discipline-aware (INGENIERÍA/NEGOCIOS/CC.SS./MEDICINA)
- Paradoja de la Ferretería como marco conceptual documentado

---

## [v2.1] - 2026-07-13

### Added
- PRISMA 2020 oficial (formato trAIce con by Human/by AI)
- Detector de conceptos esperados ausentes [OBSOLETO en v2.3.1 — ver §13.8]
- Auditoría de calidad del corpus
- Hoja Metadata en Excel
- 5 prompts secuenciales para ChatGPT/Claude
- Banner renombrado a "Pódium Final"
- CSS scoped para tabla compacta

### Changed
- Eliminados filtros de idioma y tipo de paper (se filtra en fuente)
- Eliminado lookup de cuartil OpenAlex (siempre vacío)

---

## [v2.0] - 2026-07-12

### Added
- Refactor completo desde v1.0 (748 → ~1,500 líneas)
- Soporte multi-fuente (3 fuentes iniciales: Scopus, WoS, EBSCO)
- Función `_detectar_fuente_v2` con heurística de columnas
- Cache de embeddings básico
- Fallback OOM de GPU (CPU automático si GPU falla)
- Imports diferidos en try/except (lazy loading de wordcloud, ipywidgets)
- Lógica de reintentos de PDF (3 estrategias)
- `time.sleep(0.1)` en llamadas a Unpaywall (rate limiting)
- Bloque de 5 prompts secuenciales

---

## [v1.0] - 2026-07-12

### Added
- Pipeline inicial (748 líneas)
- Arquitectura básica BM25 + SBERT MPNet + Cross-Encoder MiniLM-L-6
- Soporte Scopus CSV únicamente
- Exportación Excel básica
- Diagrama PRISMA simple (matplotlib)
- Validación contra Gold Standard Liu et al. 2023 (64 papers, 4,712 corpus)
- Resultados: Recall 54.7%, MRR 1.0, NDCG@10 0.4479
- Estudio de ablation (4 configuraciones, irreductibilidad demostrada)
- Base del paper LACCEI 2026 enviado

---

## Versiones futuras planificadas

### [v1.0.0] - Diciembre 2026
- 5 CSVs sintéticos de ejemplo (Scopus, WoS, OpenAlex, Lens, EuropePMC)
- Notebook demo limpio (sin código de desarrollo)
- docs/installation.md, docs/usage.md, docs/benchmarks.md, docs/faq.md, docs/troubleshooting.md
- Repo GitHub público
- Preprint en arXiv (cs.IR)
- DOI Zenodo

### [v1.1.0] - Enero 2027
- Tests pytest básicos (coverage >70% sobre funciones críticas: ETL, hashing, fusión)
- CI/CD básico con GitHub Actions (solo smoke test de sintaxis)
- Aplicar configuración RoPE a Nomic v1.5 para 8192 tokens reales (solo si se identifica necesidad real)

### [v1.2.0] - Marzo 2027
- Validación cross-domain completa (4 dominios × 4 cross-encoders)
- Paper Q1 enviado (Scientometrics/JOI/IPM)
- Anotar gold standard (20-50 queries × 30 candidatos)
- Calcular NDCG@10, Recall@K, MRR con bootstrap 95% CI

### [v2.0.0] - Julio 2027
- Estabilización post peer review del paper Q1
- Aplicar correcciones solicitadas por reviewers (si las hay)
- Migrar cache pickle a `.npy` (solo si hay reportes de seguridad)

---

## Features descartados explícitamente (NO se implementarán)

Tras evaluación rigurosa contra el caso de uso específico (Google Colab + GPU T4 + tesis de pregrado + paper Q1), los siguientes features se descartan por no aportar valor:

### Por romper el principio "single-click Colab"
- ❌ Refactor modular (etl.py, models.py, etc.)
- ❌ PyPI package (`pip install hybrid-search-colab`)
- ❌ Docker image oficial
- ❌ Plugin system para fuentes custom

### Por no aplicar a GPU T4 de Colab
- ❌ Soporte multi-GPU
- ❌ Long-context 32k tokens (colapsa VRAM T4)
- ❌ ONNX Runtime optimization (no hay cuello de botella)

### Por romper el paradigma zero-shot
- ❌ Active learning loop estilo ASReview integrado (mejor: export a ASReview ya implementado en v2.3.2)
- ❌ Fine-tuning domain-specific (es trabajo de maestría, no pregrado)

### Por redundancia con arquitectura actual
- ❌ Multi-vector retrieval (ColBERTv2) — redundante con BM25
- ❌ Instruction-tuned retrieval (FollowIR) — requiere modelo 7B que no cabe en T4
- ❌ 8+ disciplinas (4 es suficiente para 80% de casos)

### Por no necesarios para el caso de uso
- ❌ Multilingual (dominio ingeniería está en inglés)
- ❌ RoPE para Nomic 8192 tokens (abstracts académicos no lo necesitan)
- ❌ Web UI con Gradio (notebook Colab es suficiente)
- ❌ Migrar cache pickle a .safetensors (pickle con hash MD5 + validación doble es suficiente)

**Total features descartados**: 14

Ver `docs/roadmap.md` §4 para detalle completo de razones de descarte.

---

## Notas de versionamiento

- **Versionado semántico**: `MAJOR.MINOR.PATCH`
  - MAJOR: cambios que rompen compatibilidad
  - MINOR: nuevas funcionalidades backward-compatible
  - PATCH: bug fixes backward-compatible
- **Tags git**: cada release tiene tag `vX.Y.Z`
- **Backups**: cada versión tiene backup en `hybrid_search_colab_vX.Y_BACKUP_*.py`
- **Trazabilidad**: ver `TRAZABILIDAD_COMPLETA_v1_a_v2.2.md` para detalle exhaustivo

---

## Enlaces

- [Keep a Changelog](https://keepachangelog.com/es/1.1.0/)
- [Semantic Versioning](https://semver.org/lang/es/)
- [TRAZABILIDAD completa](TRAZABILIDAD_COMPLETA_v1_a_v2.2.md)
- [Issues abiertos](https://github.com/redentor159/pipeline-hibrido-screening-prisma/issues)

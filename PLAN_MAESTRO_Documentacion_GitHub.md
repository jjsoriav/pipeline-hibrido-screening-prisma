# Plan Maestro de Documentación del Repositorio GitHub

> **Fecha**: 16 Julio 2026 (Perú, UTC-5)
> **Propósito**: Guiar la creación completa de documentación profesional para el repositorio GitHub del pipeline IR Híbrido, lista para publicación en diciembre 2026
> **Idioma**: 100% español
> **Audiencia**: José Jesús Alejandro Soria Vásquez (autor del pipeline)

---

## Tabla de Contenidos

1. [Inventario actual: qué ya tienes](#1-inventario-actual-qué-ya-tienes)
2. [Mapa objetivo: qué necesitas tener](#2-mapa-objetivo-qué-necesitas-tener)
3. [Documento por documento: justificación y contenido](#3-documento-por-documento-justificación-y-contenido)
4. [Plan de redacción: qué hacer AHORA vs después](#4-plan-de-redacción-qué-hacer-ahora-vs-después)
5. [Estándares de calidad a cumplir](#5-estándares-de-calidad-a-cumplir)

---

## 1. Inventario actual: qué ya tienes

### 1.1 Documentos técnicos ya existentes (en tu carpeta `docs/`)

Tras revisar tu árbol de archivos, ya tienes **17 documentos markdown** muy valiosos:

| Documento | Líneas aprox. | Calidad | Reutilizable para |
|-----------|---------------|---------|-------------------|
| `README.md` | ~200 | ✅ Muy bueno | Base del README profesional |
| `Manual_Tecnico_Pipeline_v2.md` | Desconocido | ✅ Crítico | `docs/architecture.md` |
| `Catalogo_Modelos_y_Blindaje.md` | 605 | ✅ Excelente | `docs/models.md` |
| `INFORME_SOTA_Modelos_SBERT_CrossEncoder_2026.md` | 871 | ✅ Excelente | `docs/models.md` |
| `INFORME_Verificacion_6_Modelos_Pipeline_v2.3.1.md` | 286 | ✅ Excelente | `docs/models.md` |
| `ADDENDUM_Correccion_Informe_SOTA.md` | 421 | ✅ Excelente | `docs/models.md` |
| `Auditoria_Matematica_y_Validacion.md` | Desconocido | ⚠️ Revisar | `docs/architecture.md` |
| `PRISMA_trAlce_Explicacion_y_Mapeo.md` | Desconocido | ✅ Crítico | `docs/prisma.md` |
| `Hoja_de_Ruta_Q1.md` | Desconocido | ✅ Útil | `docs/roadmap.md` |
| `Checklist_Publicacion_LACCEI.md` | Desconocido | ✅ Útil | Referencia histórica |
| `Lista_Verificacion_LACCEI.md` | Desconocido | ✅ Útil | Referencia histórica |
| `articulo_LACCEI_RAG_PRISMA.md` | Desconocido | ✅ Crítico | El paper LACCEI mismo |
| `0_Parametrizacion_Busqueda_y_Target.md` | Desconocido | ✅ Crítico | `docs/usage.md` |
| `1_Metodologia_Verificacion_Gold_Standard.md` | Desconocido | ✅ Crítico | `docs/validation.md` |
| `2_Validacion_Paso3_Prueba_de_Fuego_K500.md` | Desconocido | ✅ Crítico | `docs/validation.md` |
| `3_Estudio_Ablacion_Arquitetura.md` | Desconocido | ✅ Crítico | `docs/validation.md` |
| `Opciones_Gold_Standard.md` | Desconocido | ✅ Útil | `docs/validation.md` |
| `Analisis_Articulo_Scopus.md` | Desconocido | ⚠️ Revisar | `docs/benchmarks.md` |
| `Research_Analisis_Pipeline.md` | Desconocido | ⚠️ Revisar | `docs/related_work.md` |
| `analisis_competencia.md` | Desconocido | ✅ Útil | README (tabla comparativa) |

### 1.2 Código fuente disponible

| Archivo | Rol |
|---------|-----|
| `src/hybrid_search_colab_v2.py` | Pipeline v2.3.1 (2,292 líneas) — script principal |
| `src/hybrid_search_colab.py` | Versión anterior (legacy) |
| `src/ablation_study_colab.py` | Estudio de ablation |
| `src/generar_muestra_validacion.py` | Genera muestras para validación |
| `src/verificar_gold_standard.py` | Verifica contra gold standard |
| `extract.py`, `get_authors.py`, `get_cols.py`, `fix_emdash.py` | Scripts utilitarios |
| `output.json` | Output de ejemplo |

### 1.3 Otros archivos

- `.gitignore` ✅
- `LICENSE` ✅ (verificar que sea MIT)
- `README.md` ✅ (actual, base buena)

### 1.4 Conclusión del inventario

**Ya tienes ~80% del contenido técnico necesario**. Lo que falta es:

1. **Reorganizar y consolidar** los 17 documentos en una estructura profesional
2. **Crear los archivos faltantes** (CITATION.cff, CHANGELOG.md, CONTRIBUTING.md, etc.)
3. **Mejorar el README.md actual** a estándar profesional (5,000-10,000 palabras)
4. **Crear 3-5 CSVs sintéticos de ejemplo**
5. **Crear notebook demo limpio** (sin código de desarrollo)

---

## 2. Mapa objetivo: qué necesitas tener

### 2.1 Estructura final recomendada del repo

```
hybrid-search-colab/
│
├── 📄 README.md                              [MEJORAR: de 200 → 5,000+ palabras]
├── 📄 LICENSE                                [VERIFICAR: MIT]
├── 📄 CITATION.cff                           [CREAR: nuevo]
├── 📄 CHANGELOG.md                           [CREAR: nuevo, basado en TRAZABILIDAD]
├── 📄 CONTRIBUTING.md                        [CREAR: nuevo]
├── 📄 CODE_OF_CONDUCT.md                     [CREAR: Contributor Covenant 2.1]
├── 📄 SECURITY.md                            [CREAR: nuevo]
├── 📄 .gitignore                             [VERIFICAR: completo]
│
├── 📁 .github/
│   ├── 📁 ISSUES_TEMPLATE/
│   │   ├── bug_report.md                     [CREAR]
│   │   ├── feature_request.md                [CREAR]
│   │   └── question.md                       [CREAR]
│   ├── PULL_REQUEST_TEMPLATE.md              [CREAR]
│   └── 📁 workflows/
│       └── ci.yml                            [POSPONER: requiere repo público]
│
├── 📁 src/
│   ├── hybrid_search_colab_v2.py             [MOVER desde raíz]
│   ├── ablation_study_colab.py               [MOVER desde raíz]
│   ├── generar_muestra_validacion.py         [MOVER desde raíz]
│   └── verificar_gold_standard.py            [MOVER desde raíz]
│
├── 📁 docs/                                  [CONSOLIDAR los 17 archivos existentes]
│   ├── README.md                             [CREAR: índice de docs]
│   ├── installation.md                       [CREAR: nuevo]
│   ├── usage.md                              [CREAR: basado en 0_Parametrizacion]
│   ├── architecture.md                       [CREAR: basado en Manual_Tecnico + Auditoria_Matematica]
│   ├── models.md                             [CREAR: consolidar 4 docs de modelos existentes]
│   ├── prisma.md                             [CREAR: basado en PRISMA_trAlce_Explicacion]
│   ├── validation.md                         [CREAR: consolidar 4 docs de validación]
│   ├── benchmarks.md                         [CREAR: basado en Analisis_Articulo_Scopus]
│   ├── faq.md                                [CREAR: nuevo, 20+ preguntas]
│   ├── troubleshooting.md                    [CREAR: nuevo, 15+ errores]
│   ├── roadmap.md                            [CREAR: basado en Hoja_de_Ruta_Q1]
│   └── related_work.md                       [CREAR: basado en Research_Analisis_Pipeline]
│
├── 📁 examples/                              [CREAR: nuevo]
│   ├── scopus_sample.csv                     [CREAR: 10 papers sintéticos]
│   ├── wos_sample.csv                        [CREAR]
│   ├── openalex_sample.csv                   [CREAR]
│   ├── lens_sample.csv                       [CREAR]
│   └── europepmc_sample.csv                  [CREAR]
│
├── 📁 notebooks/                             [CREAR: nuevo]
│   ├── colab_pipeline.ipynb                  [CREAR: notebook limpio para Colab]
│   └── analysis_examples.ipynb               [CREAR: ejemplos de análisis]
│
├── 📁 papers/                                [CREAR: nuevo]
│   ├── LACCEI_2026_preprint.pdf              [MOVER: paper LACCEI enviado]
│   └── Q1_extended_v2.pdf                    [PENDIENTE: paper Q1 marzo 2027]
│
├── 📁 tests/                                 [POSPONER: requiere congelar pipeline]
│   ├── test_etl.py                           [POSPONER]
│   ├── test_retrieval.py                     [POSPONER]
│   └── conftest.py                           [POSPONER]
│
├── extract.py, get_authors.py, get_cols.py, fix_emdash.py  [MOVER a scripts/utils/]
├── output.json                               [ELIMINAR o mover a examples/]
├── .zenodo.json                              [CREAR en diciembre, requiere DOI]
└── pyproject.toml                            [OPCIONAL: solo si liberas como librería]
```

### 2.2 Cobertura de documentación por audiencia

| Audiencia | Documentos que lee | Propósito |
|-----------|--------------------|-----------|-----------|
| **Usuario novato** | README.md (sección "Cómo empezar") | Empezar a usar el pipeline en 10 min |
| **Usuario intermedio** | README.md + docs/usage.md + docs/faq.md | Entender el flujo completo |
| **Usuario avanzado** | docs/architecture.md + docs/models.md | Entender el diseño |
| **Investigador que quiere validar** | docs/validation.md + docs/benchmarks.md | Verificar resultados |
| **Reviewer de paper Q1** | docs/prisma.md + docs/architecture.md + papers/ | Auditar reproducibilidad |
| **Contribuidor** | CONTRIBUTING.md + docs/architecture.md | Enviar PR |
| **Reportante de bug** | .github/ISSUES_TEMPLATE/bug_report.md | Reportar problema |
| **Citant** | CITATION.cff + LICENSE | Citar correctamente |

---

## 3. Documento por documento: justificación y contenido

### 3.1 README.md (5,000-10,000 palabras)

#### Justificación
Es la **cara pública del repo**. 90% de visitantes solo leen esto. Determina si alguien usa tu herramienta o la ignora.

#### Estructura obligatoria

```markdown
# Título + badges + tagline (100 palabras)
# Tabla de contenidos
# Resumen ejecutivo (300 palabras)
# Características principales (500 palabras)
# Demo en vivo (link o screenshots)
# Instalación rápida (500 palabras)
  - Opción 1: Google Colab (recomendado)
  - Opción 2: Local (Python 3.10+)
  - Opción 3: Docker (opcional)
# Uso paso a paso (1,500 palabras)
  - Paso 1: Preparar CSVs
  - Paso 2: Subir a Colab
  - Paso 3: Configurar thesis_target
  - Paso 4: Seleccionar cross-encoder según disciplina
  - Paso 5: Ejecutar pipeline
  - Paso 6: Interpretar resultados
  - Paso 7: Exportar Excel + PDFs
# Catálogo de modelos (700 palabras)
  - Bi-Encoders (2 opciones)
  - Cross-Encoders (4 arquitecturas discipline-aware)
  - Paradoja de la Ferretería
# Arquitectura (800 palabras con diagrama Mermaid)
# Ejemplos (500 palabras, 3 casos de uso reales)
# Validación y benchmarks (500 palabras)
  - Resultados single-domain (MTO)
  - Resultados cross-domain (4x4)
  - Comparación con SOTA
# Diferenciación vs herramientas existentes (300 palabras)
# Documentación completa (links a docs/)
# Cómo citar (BibTeX + CITATION.cff)
# Roadmap (300 palabras)
# Contribuir (200 palabras)
# Licencia
# Citas y reconocimiento
# Autor y contacto
```

#### Qué parte del código justifica cada sección

| Sección README | Parte del código fuente |
|----------------|-------------------------|
| Características principales | Líneas 1-100 (comentarios de cabecera) |
| Instalación rápida | Línea 76 (`!pip install`) |
| Uso paso a paso | Líneas 132-254 (configuración @param) |
| Catálogo de modelos | Líneas 196-200 (selectores modelo_biencoder, modelo_ranking) |
| Arquitectura | Líneas 580-950 (BM25, SBERT, CE blocks) |
| Validación | src/ablation_study_colab.py + src/verificar_gold_standard.py |
| Cómo citar | papers/ folder |

#### Estado actual vs objetivo

| Aspecto | README actual | README profesional |
|---------|---------------|--------------------|
| Longitud | ~200 líneas | 300-500 líneas (5,000-10,000 palabras) |
| Badges | 6 ✅ | 10-12 (añadir DOI, arXiv, stars, issues) |
| Tabla de contenidos | ❌ Falta | ✅ Obligatorio |
| Demo en vivo | ❌ Falta | ✅ Link a HuggingFace Spaces |
| Instalación | Solo Colab | 3 opciones (Colab, local, Docker) |
| Tutorial paso a paso | Breve (5 puntos) | Detallado (7 pasos con screenshots) |
| Catálogo de modelos | ✅ Buena tabla | ✅ + Paradoja Ferretería expandida |
| Arquitectura | ✅ Diagrama Mermaid | ✅ + explicación más detallada |
| Validación | ✅ Resultados | ✅ + tabla comparativa con SOTA |
| Cómo citar | ❌ Falta | ✅ BibTeX + CITATION.cff |
| Roadmap | ❌ Falta | ✅ v1.0, v1.1, v1.2, v2.0 |
| Contributing | ❌ Falta | ✅ Link a CONTRIBUTING.md |

### 3.2 CHANGELOG.md

#### Justificación
Permite a usuarios y contribuidores saber **qué cambió entre versiones**. Estándar "Keep a Changelog". Requerido para Zenodo DOI.

#### Formato estándar

```markdown
# Changelog

Todos los cambios notables de este proyecto se documentan en este archivo.
Formato basado en [Keep a Changelog](https://keepachangelog.com/es/1.1.0/),
versionado según [Semantic Versioning](https://semver.org/lang/es/).

## [v2.3.1] - 2026-07-16

### Added
- Verificación de 6 modelos del pipeline (6/6 OK)
- Documento ADDENDUM_Correccion_Informe_SOTA.md

### Changed  
- @markdown de línea 250 actualizado (eliminada mención a detector inexistente)

### Removed
- Funcionalidad fantasma detector_conceptos (L252-253)
  - Eliminados `activar_detector_conceptos` y `conceptos_esperados`
  - Razón: UI presente pero lógica AUSENTE desde v2.1 (ver TRAZABILIDAD §13.8)

## [v2.3] - 2026-07-15

### Added
- Fix crítico de integridad científica del cache hash (§13.2 FASE 3)
  - Muestreo equidistante (100 papers) reemplaza primeras 5000 filas
  - Payload incluye biencoder_id + len(df_master)
- Función `_leer_con_encoding_cascada()` unificando cascada DRY
- Timestamp maestro Perú UTC-5 (elimina 2 recálculos)
- 4 patrones Regex precompilados (_RE_WORD, _RE_WORDS_3PLUS, _RE_WORDS_4PLUS, _RE_YEAR)

### Changed
- 3 instancias `except:` → `except Exception:`
- 21 f-strings sin interpolación → `print("...")` directo

### Removed
- Imports duplicados (os, time)
- Recálculo redundante de corpus_text (L500-502 v2.2)
- 4 variables fantasma en bloque PRISMA

## [v2.2] - 2026-07-14

### Added
- ETL universal multi-fuente (Scopus, WoS, EBSCO, OpenAlex, Lens, Europe PMC, +9)
- Detección automática de fuente académica
- Cache de embeddings SBERT con hash MD5
- ...

## [v2.1] - 2026-07-13

### Added
- PRISMA 2020 oficial (formato trAIce)
- Detector de conceptos esperados ausentes [OBSOLETO en v2.3.1]
- ...

## [v1.0] - 2026-07-12
### Added
- Pipeline inicial (748 líneas)
- BM25 + SBERT + Cross-Encoder básico
- ...
```

#### Fuente de datos
Ya tienes todo en `TRAZABILIDAD_COMPLETA_v1_a_v2.2.md` Secciones 2-14. Solo necesitas **extraer y reformatear**.

### 3.3 CITATION.cff

#### Justificación
Permite que otros te citen correctamente. GitHub muestra automáticamente un botón "Cite this repository" cuando existe este archivo. Genera BibTeX, APA, Chicago automáticamente.

#### Contenido

```yaml
cff-version: 1.2.0
message: "If you use this software, please cite it as below."
title: >-
  Pipeline Híbrido de Recuperación de Información 
  para Screening PRISMA
abstract: >-
  Motor de búsqueda académica híbrida (BM25 + SBERT + Cross-Encoder) 
  para automatizar la fase de screening PRISMA en revisiones sistemáticas 
  de literatura. Ejecutable en Google Colab con GPU T4 gratuita.
authors:
  - family-names: "Soria Vásquez"
    given-names: "José Jesús Alejandro"
    orcid: "https://orcid.org/TU-ORCID-AQUÍ"
    affiliation: "Universidad Católica Santo Toribio de Mogrovejo (USAT)"
type: software
version: "v2.3.1"
date-released: "2026-07-16"
url: "https://github.com/TU-USUARIO/hybrid-search-colab"
repository-code: "https://github.com/TU-USUARIO/hybrid-search-colab"
keywords:
  - systematic literature review
  - hybrid retrieval
  - cross-encoder
  - PRISMA-trAIce
  - information retrieval
  - PRISMA
  - systematic review
  - reranking
license: MIT
preferred-citation:
  type: article
  title: >-
    Discipline-Aware Cross-Encoder Selection for Hybrid Retrieval 
    in Systematic Literature Screening
  authors:
    - family-names: "Soria Vásquez"
      given-names: "José Jesús Alejandro"
  journal: "Scientometrics"
  year: 2027
  notes: "Extended version of arXiv preprint 2611.XXXXX"
identifiers:
  - type: doi
    value: "10.5281/zenodo.TU-DOI-AQUÍ"
    description: "Zenodo DOI for this software version"
```

#### Datos que necesitas obtener
- ORCID (gratis en orcid.org)
- DOI Zenodo (se genera automáticamente cuando subes a Zenodo, en diciembre)
- GitHub username definitivo

### 3.4 CONTRIBUTING.md

#### Justificación
Estandariza cómo contribuir. Evita PRs malos, establece expectativas, fomenta contribuciones de calidad.

#### Contenido

```markdown
# Contribuir al Pipeline IR Híbrido

¡Gracias por tu interés en contribuir! Este documento describe 
el proceso para colaborar con el proyecto.

## 📋 Tabla de contenidos

- [Código de conducta](#código-de-conducta)
- [Cómo reportar bugs](#cómo-reportar-bugs)
- [Cómo sugerir mejoras](#cómo-sugerir-mejoras)
- [Cómo enviar un Pull Request](#cómo-enviar-un-pull-request)
- [Estilo de código](#estilo-de-código)
- [Setup de desarrollo](#setup-de-desarrollo)
- [Convención de commits](#convención-de-commits)

## Código de conducta

Al participar, aceptas cumplir nuestro [Código de Conducta](CODE_OF_CONDUCT.md).

## Cómo reportar bugs

1. Verifica que el bug no esté ya reportado en [Issues](../../issues)
2. Abre un nuevo issue usando la plantilla "Bug Report"
3. Incluye:
   - Versión del pipeline (v2.3.1, v2.3, v2.2, etc.)
   - Versión de Python
   - Tipo de GPU (T4, V100, CPU)
   - Pasos para reproducir
   - Comportamiento esperado vs actual
   - Logs de error completos
   - CSV de entrada (si es posible, anonimizado)

## Cómo sugerir mejoras

1. Abre un issue usando la plantilla "Feature Request"
2. Describe:
   - Problema que resuelve
   - Solución propuesta
   - Alternativas consideradas
   - Impacto esperado

## Cómo enviar un Pull Request

1. Fork el repositorio
2. Crea una rama: `git checkout -b feature/mi-mejora`
3. Haz tus cambios siguiendo el [estilo de código](#estilo-de-código)
4. Verifica: `python src/hybrid_search_colab_v2.py --smoke-test`
5. Commit: `git commit -m "feat: añade soporte para fuente X"`
6. Push: `git push origin feature/mi-mejora`
7. Abre PR usando la plantilla

## Estilo de código

- **Python**: PEP 8 (usar `black` y `flake8`)
- **Comentarios**: en español
- **Docstrings**: en español, formato Google
- **Línea máxima**: 100 caracteres
- **Imports**: al inicio, agrupados (stdlib, third-party, local)
- **Type hints**: recomendado en funciones nuevas
- **Prints**: usar `print()` simple (no logging en Colab)

## Setup de desarrollo

```bash
git clone https://github.com/TU-USUARIO/hybrid-search-colab.git
cd hybrid-search-colab
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

## Convención de commits

Usamos [Conventional Commits](https://www.conventionalcommits.org/):

- `feat:` nueva funcionalidad
- `fix:` corrección de bug
- `docs:` solo documentación
- `style:` formato, no afecta código
- `refactor:` refactorización
- `test:` tests
- `chore:` tareas de mantenimiento

Ejemplos:
```
feat: añade soporte para exportación a RIS
fix: corrige división por cero en Match_Score
docs: actualiza README con sección de validación
```
```

### 3.5 CODE_OF_CONDUCT.md

#### Justificación
Estándar de industria. Requerido por GitHub Community Standards. Genera badge.

#### Contenido
Usar **Contributor Covenant 2.1** (estándar de facto):
https://www.contributor-covenant.org/version/2/1/code_of_conduct/code_of_conduct.md

Solo copiar y pegar la versión en español. No requiere modificación.

### 3.6 SECURITY.md

#### Justificación
Indica cómo reportar vulnerabilidades de seguridad. GitHub muestra warning si no existe.

#### Contenido

```markdown
# Política de Seguridad

## Versiones soportadas

| Versión | Soportada |
|---------|-----------|
| v2.3.1  | ✅ Sí |
| v2.3    | ✅ Sí |
| < v2.3  | ❌ No |

## Reportar una vulnerabilidad

Si descubres una vulnerabilidad de seguridad, por favor 
**NO abras un issue público**.

En su lugar, envía un email a: jose.soria@usat.edu.pe

Incluye:
- Descripción del problema
- Pasos para reproducir
- Impacto potencial
- Solución propuesta (si tienes)

### Tiempo de respuesta

- **Confirmación de recepción**: 48 horas
- **Evaluación inicial**: 7 días
- **Fix o mitigation**: 30 días (según severidad)

## Consideraciones de seguridad específicas

### Datos del usuario
- El pipeline NO envía datos a servidores externos (excepto Unpaywall API)
- Unpaywall recibe solo DOIs (no abstracts ni títulos completos)
- Recomendamos anonimizar CSVs antes de compartir en Issues

### Modelos de HuggingFace
- Los modelos se descargan de HuggingFace Hub (verificado)
- No se ejecuta código remoto de fuentes no confiables
- `trust_remote_code=True` solo se usa para modelos verificados (Nomic, mxbai)

### Pickle cache
- El cache usa pickle (formato con riesgos teóricos)
- Solo se cargan caches generados por el propio pipeline
- No cargues caches de fuentes externas

## Agradecimientos

Los reportes de seguridad responsables serán agradecidos 
públicamente (con permiso del reportante) en los release notes.
```

### 3.7 docs/installation.md

#### Justificación
Guía detallada de instalación. Reduce Issues tipo "no me funciona".

#### Estructura

```markdown
# Guía de Instalación

## Requisitos mínimos

### Hardware
- CPU: 4+ cores, 8GB RAM (mínimo para <5k papers)
- GPU: NVIDIA con 8GB+ VRAM (recomendado)
- Disco: 5GB libres

### Software
- Python 3.10 o superior
- Navegador web moderno (Chrome, Firefox, Edge)
- Cuenta de Google (para Colab)

## Opción 1: Google Colab (RECOMENDADO)

### Paso 1: Abrir notebook en Colab
[Botón "Open in Colab"]

### Paso 2: Activar GPU T4
Entorno de ejecución → Cambiar tipo → T4 GPU

### Paso 3: Verificar GPU
Ejecutar primera celda. Debe mostrar:
```
✅ GPU DETECTADA: Tesla T4 (14.6 GB VRAM)
```

### Paso 4: Instalar dependencias
La primera celda instala automáticamente:
- sentence-transformers
- pandas, numpy
- rank_bm25
- itables, tqdm
- openpyxl, xlrd
- wordcloud
- hf_transfer

[Continuar con troubleshooting de instalación...]

## Opción 2: Local (Python 3.10+)

### Linux/macOS
```bash
git clone https://github.com/...
cd hybrid-search-colab
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Windows
```powershell
git clone https://github.com/...
cd hybrid-search-colab
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

## Opción 3: Docker (avanzado)

```bash
docker pull tuusuario/hybrid-search-colab:latest
docker run -v $PWD/data:/data tuusuario/hybrid-search-colab
```

## Verificación de instalación

```bash
python src/hybrid_search_colab_v2.py --smoke-test
```

Debe mostrar:
```
✅ Smoke test OK
```

## Troubleshooting de instalación

### Error: "CUDA out of memory"
- Causa: GPU con poca VRAM
- Solución: reducir batch_size en línea X

### Error: "ModuleNotFoundError: sentence_transformers"
- Causa: instalación incompleta
- Solución: `pip install --force-reinstall sentence-transformers`

[+ 10 errores comunes más]
```

### 3.8 docs/usage.md

#### Justificación
Tutorial paso a paso. Reduce curva de aprendizaje. **Ya tienes base en `0_Parametrizacion_Busqueda_y_Target.md`**.

#### Estructura (1,500-2,000 palabras)

1. **Flujo general** (diagrama)
2. **Paso 1: Preparar CSVs** (plantillas por fuente)
3. **Paso 2: Subir archivos a Colab**
4. **Paso 3: Redactar thesis_target** (con ejemplos buenos y malos)
5. **Paso 4: Seleccionar cross-encoder según disciplina**
6. **Paso 5: Ejecutar pipeline**
7. **Paso 6: Interpretar resultados** (qué significa cada score)
8. **Paso 7: Exportar Excel/PDFs**
9. **Ejemplos de 3 casos de uso reales**
10. **FAQ rápido** (10 preguntas)

### 3.9 docs/architecture.md

#### Justificación
Para usuarios avanzados y reviewers Q1. **Ya tienes base en `Manual_Tecnico_Pipeline_v2.md` + `Auditoria_Matematica_y_Validacion.md`**.

#### Estructura

1. **Visión general** (diagrama)
2. **Etapa 1: ETL multi-fuente**
3. **Etapa 2: BM25 léxico**
4. **Etapa 3: SBERT semántico**
5. **Fusión A∪B** (con cálculo probabilístico de pérdida)
6. **Etapa 4: Cross-encoder reranking**
7. **Sigmoid vs Min-Max** (diferencia técnica)
8. **Cache de embeddings** (cómo funciona el hash MD5)
9. **Selector de 4 arquitecturas**
10. **Limitaciones técnicas conocidas**

### 3.10 docs/models.md

#### Justificación
Catálogo detallado de modelos. **Ya tienes 4 documentos que consolidar**:
- `Catalogo_Modelos_y_Blindaje.md`
- `INFORME_SOTA_Modelos_SBERT_CrossEncoder_2026.md`
- `INFORME_Verificacion_6_Modelos_Pipeline_v2.3.1.md`
- `ADDENDUM_Correccion_Informe_SOTA.md`

#### Estructura

1. **Visión general** (6 modelos, 2 bi-encoders + 4 cross-encoders)
2. **Bi-Encoders** (MPNet, Nomic) — tabla comparativa
3. **Cross-Encoders** (4 arquitecturas discipline-aware) — tabla
4. **Paradoja de la Ferretería** (marco conceptual, 500 palabras)
5. **Verificación técnica** (6/6 modelos OK)
6. **Advertencias técnicas** (Nomic RoPE, mxbai DeBERTa)
7. **Justificación de no migración a BGE-M3**
8. **Comparación con SOTA 2026** (BGE-M3, NV-Embed, RankGPT, etc.)
9. **Rank-DistiLLM y small CE vs LLM reranker**
10. **Tabla de benchmarks** (MTEB, BEIR, MS MARCO)

### 3.11 docs/prisma.md

#### Justificación
Para reviewers Q1 que audititud compliance PRISMA. **Ya tienes base en `PRISMA_trAlce_Explicacion_y_Mapeo.md`**.

#### Estructura

1. **PRISMA 2020 compliance** (Page et al. 2021)
2. **PRISMA-S** (Rethlefsen et al. 2021) — search reporting
3. **PRISMA-trAIce** (Holst et al. 2025) — AI-as-tool
4. **Mapeo ítem por ítem** (M2-M10, D1, R1)
5. **Diagrama PRISMA-trAIce** (Figura 4 del paper)
6. **RAISE recommendations** (Thomas et al. 2025)
7. **Cochrane Position Statement 2025**
8. **Limitaciones de compliance**

### 3.12 docs/validation.md

#### Justificación
Para reviewers Q1 que validan reproducibilidad. **Ya tienes 4 documentos que consolidar**:
- `1_Metodologia_Verificacion_Gold_Standard.md`
- `2_Validacion_Paso3_Prueba_de_Fuego_K500.md`
- `3_Estudio_Ablacion_Arquitetura.md`
- `Opciones_Gold_Standard.md`

#### Estructura

1. **Metodología de validación**
2. **Gold Standard Liu et al. 2023** (64 papers, 4,712 corpus)
3. **Métricas IR** (NDCG@10, Recall@K, MRR, Precision@K)
4. **Resultados principales** (Recall 54.7%, MRR 1.0, NDCG 0.4479)
5. **Estudio de ablation** (4 configuraciones)
6. **Irreductibilidad arquitectónica**
7. **Validación cross-domain** (4 dominios × 4 cross-encoders, pendiente octubre)
8. **Significancia estadística** (bootstrap CI, paired t-test)

### 3.13 docs/benchmarks.md

#### Justificación
Para mostrar resultados cuantitativos. **Ya tienes base en `Analisis_Articulo_Scopus.md`**.

#### Estructura

1. **Setup experimental** (T4 Colab, parámetros)
2. **Tiempos por fase** (ETL, BM25, SBERT, CE)
3. **VRAM usage** (por modelo)
4. **Throughput** (docs/seg)
5. **Capacidad máxima** (20k, 50k, 100k papers)
6. **Comparación con SOTA** (BGE-M3, ASReview, Cohere, etc.)
7. **Limitaciones del benchmark**

### 3.14 docs/faq.md

#### Justificación
Reduce Issues repetitivas. Mejora UX. **Crear nuevo, 20+ preguntas**.

#### 20 preguntas mínimas

1. ¿Cómo empiezo?
2. ¿Qué CSVs acepta?
3. ¿Necesito GPU?
4. ¿Cuánto tarda con 20,000 papers?
5. ¿Puedo usarlo sin internet?
6. ¿Cómo cambio el cross-encoder?
7. ¿Qué hago si Colab desconecta?
8. ¿Cómo reporto un bug?
9. ¿Puedo usarlo para mi tesis?
10. ¿Es válido para PRISMA 2020?
11. ¿Cómo cito este pipeline?
12. ¿Puedo contribuir?
13. ¿Por qué MPNet y no BGE-M3?
14. ¿Por qué ms-marco y no bge-reranker?
15. ¿Qué hace el cache?
16. ¿Cómo limpio el cache?
17. ¿Puedo añadir mi propia fuente?
18. ¿Qué pasa si mi abstract es muy largo?
19. ¿Cómo interpreto los scores?
20. ¿Puedo exportar a Zotero/Mendeley?

### 3.15 docs/troubleshooting.md

#### Justificación
Reduce Issues de errores comunes. **Crear nuevo, 15+ errores**.

#### 15 errores mínimos

1. "CUDA out of memory"
2. "UnicodeDecodeError al leer CSV"
3. "Modelo no descarga de HuggingFace"
4. "Colab desconecta durante encoding"
5. "Cross-encoder muy lento"
6. "Resultados no reproducibles"
7. "PDFs no descargan"
8. "Excel no genera"
9. "WordCloud no renderiza"
10. "Error al cargar XLSX"
11. "Rate limit Unpaywall"
12. "hf_transfer no funciona"
13. "Tabla Pódium no se ve"
14. "Diagrama PRISMA con números raros"
15. "Error de codificación en autores"

### 3.16 docs/roadmap.md

#### Justificación
Muestra que el proyecto está vivo. **Ya tienes base en `Hoja_de_Ruta_Q1.md`**.

#### Estructura

```markdown
# Roadmap

## v1.0.0 — Diciembre 2026 ✅ (lanzado)
- Pipeline v2.3.2 congelado
- Documentación profesional completa
- README profesional
- 5 CSVs sintéticos de ejemplo
- Notebook demo limpio
- Repo GitHub público + DOI Zenodo + preprint arXiv

## v1.1.0 — Enero 2027
- Tests pytest básicos (coverage >70% sobre funciones críticas)
- CI/CD básico con GitHub Actions (smoke test de sintaxis)
- RoPE para Nomic 8192 tokens (solo si se identifica necesidad real)

## v1.2.0 — Marzo 2027
- Validación cross-domain completa (4 dominios × 4 cross-encoders)
- Paper Q1 enviado (Scientometrics/JOI/IPM)
- Anotar gold standard (20-50 queries × 30 candidatos)

## v2.0.0 — Julio 2027
- Estabilización post peer review del paper Q1
- Aplicar correcciones solicitadas por reviewers (si las hay)
- Migrar cache pickle a `.npy` (solo si hay reportes de seguridad)

## Features descartados explícitamente (NO se implementarán)
- ❌ Refactor modular (rompe single-click Colab)
- ❌ PyPI package / Docker image / Plugin system
- ❌ Multi-GPU / Long-context 32k / ONNX Runtime
- ❌ Active learning loop integrado (mejor: export a ASReview ya en v2.3.2)
- ❌ Fine-tuning domain-specific (es trabajo de maestría)
- ❌ ColBERTv2 / FollowIR / 8+ disciplinas
- ❌ Multilingual / Gradio Web UI / .safetensors cache
```

### 3.17 docs/related_work.md

#### Justificación
Para reviewers Q1 que comparan con literatura. **Ya tienes base en `Research_Analisis_Pipeline.md`**.

#### Estructura

1. **Hybrid retrieval architectures** (MDPI 2026, Weaviate, Pinecone)
2. **Cross-encoders for re-ranking** (Rank-DistiLLM, RankGPT, ColBERTv2)
3. **ML for SLR screening** (ASReview, Covidence, DistillerSR, EPPI-Reviewer)
4. **Embedding benchmarks** (MTEB, MMTEB, BEIR, LongEmbed, FollowIR)
5. **Production systems** (Google, Bing, Amazon)
6. **Positioning of this work** (gap que llena tu pipeline)

### 3.18 .github/ISSUES_TEMPLATE/

#### Justificación
Estandariza reports. Reduce Issues incompletos.

#### 3 templates

**bug_report.md**:
```markdown
---
name: Bug Report
about: Reporta un error en el pipeline
title: '[BUG] '
labels: bug
assignees: ''
---

## Descripción del bug
[Descripción clara]

## Comportamiento esperado
[Qué esperabas que pasara]

## Comportamiento actual
[Qué pasó realmente]

## Pasos para reproducir
1. 
2. 
3. 

## Información del entorno
- Versión del pipeline: [v2.3.1]
- Python: [3.10]
- GPU: [T4, V100, CPU]
- OS: [Linux, Windows, macOS]

## Logs de error
```
[Pegar logs aquí]
```

## CSV de entrada (anonimizado)
[Adjuntar o pegar muestra]
```

**feature_request.md**: similar structure
**question.md**: similar structure

### 3.19 .github/PULL_REQUEST_TEMPLATE.md

#### Justificación
Estandariza PRs.

#### Contenido

```markdown
## Descripción
[Describe qué hace este PR]

## Tipo de cambio
- [ ] Bug fix (cambio que no rompe nada)
- [ ] Nueva funcionalidad
- [ ] Breaking change
- [ ] Documentación
- [ ] Refactor

## Checklist
- [ ] Mi código sigue el estilo del proyecto
- [ ] He añadido tests para mis cambios
- [ ] Todos los tests pasan
- [ ] He actualizado la documentación
- [ ] He verificado que no rompe funcionalidad existente

## Issues cerrados
Closes #[issue_number]

## Screenshots (si aplica)
[Adjuntar]
```

### 3.20 examples/ (5 CSVs sintéticos)

#### Justificación
Permiten a nuevos usuarios probar el pipeline sin tener CSVs propios.

#### Crear 5 CSVs con 10 papers cada uno
- `scopus_sample.csv` (columnas EID, Authors, Title, Year, Abstract, Author Keywords, DOI)
- `wos_sample.csv` (columnas UT, Authors, Article Title, Publication Year, etc.)
- `openalex_sample.csv` (columnas openalex_id, author, title, publication_year, etc.)
- `lens_sample.csv` (columnas lens_id, authors, title, publication year, etc.)
- `europepmc_sample.csv` (columnas PMID, Author, Title, Year, Abstract, etc.)

**Fuente**: ya tienes un generador de CSVs sintéticos en `/home/z/my-project/scripts/generar_csvs_sinteticos.py`. Solo necesitas adaptarlo para que los CSVs sean realistas.

### 3.21 notebooks/colab_pipeline.ipynb

#### Justificación
Notebook limpio para que usuarios ejecuten sin fricción. Versión "producción" del script.

#### Contenido

```python
# Celda 1: Instalación (1 línea)
!pip install -q sentence-transformers ...

# Celda 2: Imports + carga del pipeline (1 línea)
!wget https://raw.githubusercontent.com/.../hybrid_search_colab_v2.py

# Celda 3: Subir CSVs (1 widget)
from google.colab import files
uploaded = files.upload()

# Celda 4: Configurar parámetros (formulario @param)
thesis_target = "..." # @param {type:"string"}
modelo_ranking = "..." # @param [...]

# Celda 5: Ejecutar pipeline (1 línea)
exec(open('hybrid_search_colab_v2.py').read())
```

---

## 4. Plan de redacción: qué hacer AHORA vs después

### 4.1 Lo que PUEDES redactar AHORA (agosto-septiembre, 15 horas)

| Documento | Esfuerzo | Fuente de datos |
|-----------|----------|-----------------|
| **CHANGELOG.md** | 2 horas | TRAZABILIDAD §2-14 (ya existe, solo reformatear) |
| **CITATION.cff** | 30 min | Datos del autor (tú) |
| **CODE_OF_CONDUCT.md** | 30 min | Contributor Covenant 2.1 (copiar/pegar) |
| **SECURITY.md** | 1 hora | Genérico + específico del pipeline |
| **CONTRIBUTING.md** | 2 horas | Genérico + específico |
| **docs/models.md** | 3 horas | Consolidar 4 docs existentes |
| **docs/architecture.md** | 2 horas | Manual_Tecnico + Auditoria_Matematica |
| **docs/validation.md** | 2 horas | Consolidar 4 docs de validación |
| **docs/prisma.md** | 1.5 horas | PRISMA_trAlce_Explicacion |
| **docs/roadmap.md** | 30 min | Hoja_de_Ruta_Q1 |

**Subtotal**: 15 horas distribuidas en 6 semanas (2.5 horas/semana)

### 4.2 Lo que PUEDES redactar en octubre (después de validación, 15 horas)

| Documento | Esfuerzo | Requiere |
|-----------|----------|----------|
| **README.md profesional** | 8 horas | Resultados validación octubre |
| **docs/usage.md** | 6 horas | Tutorial completo con screenshots |
| **docs/benchmarks.md** | 4 horas | Resultados experimentales octubre |
| **docs/faq.md** | 4 horas | Crear 20+ preguntas |
| **docs/troubleshooting.md** | 4 horas | Crear 15+ errores |

**Subtotal**: 26 horas

### 4.3 Lo que DEBES esperar a diciembre (después de sustentación)

| Documento | Esfuerzo | Requiere |
|-----------|----------|----------|
| **LICENSE** | 5 min | Confirmar MIT |
| **.gitignore** | 30 min | Confirmar completo |
| **Issues templates** (3) | 1 hora | Repo público |
| **PR template** | 30 min | Repo público |
| **5 CSVs sintéticos** | 2 horas | Adaptar generador existente |
| **Notebook demo limpio** | 4 horas | Script estable |
| **.zenodo.json** | 30 min | Repo público |
| **DOI Zenodo** | 30 min | Repo público |
| **CI/CD GitHub Actions** | 4 horas | Repo público (opcional) |
| **Tests pytest** | 8 horas | Pipeline congelado (opcional) |

**Subtotal**: 21 horas

### 4.4 Lo que SE POSPONE a 2027

- **Demo HuggingFace Spaces**: requiere repo público + tiempo de setup
- **Video tutorial YouTube**: requiere preparación
- **CI/CD completo**: requiere repo público estable
- **Modularización**: opcional, solo si liberas como librería
- **Docker**: opcional
- **Wiki GitHub**: opcional

### 4.5 Cronograma total

```
Agosto 2026 (4 horas)
├── CHANGELOG.md (2h)
├── CITATION.cff (30min)
├── CODE_OF_CONDUCT.md (30min)
└── SECURITY.md (1h)

Septiembre 2026 (11 horas)
├── CONTRIBUTING.md (2h)
├── docs/models.md (3h) ← consolidar 4 docs
├── docs/architecture.md (2h)
├── docs/validation.md (2h)
├── docs/prisma.md (1.5h)
└── docs/roadmap.md (30min)

Octubre 2026 (26 horas, paralelo a tesis)
├── README.md profesional (8h)
├── docs/usage.md (6h)
├── docs/benchmarks.md (4h)
├── docs/faq.md (4h)
└── docs/troubleshooting.md (4h)

Noviembre 2026 (paper Q1, no docs)

Diciembre 2026 (21 horas, post-sustentación)
├── LICENSE + .gitignore (35min)
├── Issues templates + PR template (1.5h)
├── 5 CSVs sintéticos (2h)
├── Notebook demo (4h)
├── .zenodo.json + DOI (1h)
├── Repo público + publicación (12h)
└── (Opcional) CI/CD + tests (12h)

TOTAL: 62 horas de documentación
```

---

## 5. Estándares de calidad a cumplir

### 5.1 Estándar GitHub Community Standards

GitHub evalúa 5 categorías. Tu repo debe cumplir las 5 para badge "Community":

- [ ] README (tienes, mejorar)
- [ ] LICENSE (tienes, verificar)
- [ ] CODE_OF_CONDUCT (crear)
- [ ] CONTRIBUTING (crear)
- [ ] Issue templates (crear)

### 5.2 Estándar FAIR para software

Findable, Accessible, Interoperable, Reusable:

- [ ] **Findable**: DOI Zenodo + ORCID + keywords
- [ ] **Accessible**: repo público + GitHub + gratis
- [ ] **Interoperable**: formatos estándar (CSV, JSON, MD)
- [ ] **Reusable**: licencia clara + documentación + ejemplos

### 5.3 Estándar reproducibilidad paper Q1

Para que tu paper Q1 sea reproducible:

- [ ] Código fuente disponible (GitHub público)
- [ ] Datos disponibles (datasets públicos + tu corpus bajo request)
- [ ] Versión pinneada (git tag v2.3.1 + modelo revisions)
- [ ] Documentación suficiente (cualquiera puede replicar)
- [ ] Tiempo de ejecución reportado
- [ ] Hardware especificado
- [ ] Random seed fijada

### 5.4 Métricas de éxito a diciembre 2026

| Métrica | Objetivo |
|---------|----------|
| Documentos markdown | 15+ archivos |
| README.md | 5,000+ palabras |
| Líneas de documentación total | 8,000+ líneas |
| CSVs de ejemplo | 5 archivos |
| Badges en README | 10+ |
| GitHub stars (meta 6 meses) | 50+ |
| Issues templates | 3 |
| Cumplimiento Community Standards | 5/5 |

---

## Cierre

**Tienes 80% del contenido técnico ya hecho**. Lo que falta es:

1. **Reorganizar 17 docs existentes** en estructura profesional
2. **Crear 8-10 archivos nuevos** (CHANGELOG, CITATION, CONTRIBUTING, etc.)
3. **Mejorar README actual** de 200 → 5,000+ palabras
4. **Crear 5 CSVs sintéticos** (ya tienes generador)
5. **Crear notebook demo limpio** (en diciembre)

**Esfuerzo real total**: 62 horas distribuidas en 5 meses (agosto-diciembre 2026).

**Lo que PUEDES empezar AHORA mismo** (agosto): 4 documentos críticos que no requieren validación experimental:
- CHANGELOG.md (2h, ya tienes todo en TRAZABILIDAD)
- CITATION.cff (30min, solo tus datos)
- CODE_OF_CONDUCT.md (30min, copiar/pegar)
- SECURITY.md (1h)

**Total arranque**: 4 horas que puedes hacer en una sola tarde de agosto.

---

**Fin del documento maestro.**

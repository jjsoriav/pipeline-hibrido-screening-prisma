# Contribuir al Pipeline IR Híbrido

¡Gracias por tu interés en contribuir! Este documento describe el proceso para colaborar con el proyecto.

## 📋 Tabla de contenidos

- [Código de conducta](#código-de-conducta)
- [Cómo reportar bugs](#cómo-reportar-bugs)
- [Cómo sugerir mejoras](#cómo-sugerir-mejoras)
- [Cómo enviar un Pull Request](#cómo-enviar-un-pull-request)
- [Estilo de código](#estilo-de-código)
- [Setup de desarrollo](#setup-de-desarrollo)
- [Convención de commits](#convención-de-commits)
- [Proceso de review](#proceso-de-review)
- [Reconocimiento de contribuidores](#reconocimiento-de-contribuidores)

---

## Código de conducta

Al participar en este proyecto, aceptas cumplir nuestro [Código de Conducta](CODE_OF_CONDUCT.md). Por favor léelo antes de contribuir.

---

## Cómo reportar bugs

Antes de reportar un bug, verifica que:

1. ✅ Estás usando la última versión estable (v2.3.1 o superior)
2. ✅ El bug no está ya reportado en [Issues](https://github.com/redentor159/pipeline-hibrido-screening-prisma/issues)
3. ✅ El bug es reproducible

### Proceso de reporte

1. Abre un nuevo issue usando la plantilla **"Bug Report"**
2. Completa todos los campos solicitados:
   - Descripción clara del problema
   - Pasos para reproducir
   - Comportamiento esperado vs actual
   - Información del entorno (versión, Python, GPU, OS)
   - Logs de error completos
   - CSV de entrada (anonimizado si es posible)

### Información mínima requerida

```markdown
- Versión del pipeline: v2.3.1
- Python: 3.10.12
- GPU: Tesla T4 (14.6 GB VRAM)
- OS: Linux (Google Colab)
- Tamaño del corpus: 4,712 papers
- Fuente académica: Scopus CSV
```

### Tiempo de respuesta

- **Confirmación de recepción**: 48 horas
- **Evaluación inicial**: 7 días
- **Fix o workaround**: 14-30 días (según severidad)

---

## Cómo sugerir mejoras

1. Abre un issue usando la plantilla **"Feature Request"**
2. Describe:
   - Problema que resuelve
   - Solución propuesta
   - Alternativas consideradas
   - Impacto esperado

### Criterios de aceptación

Las mejoras se aceptan si cumplen al menos uno:

- ✅ Resuelven un bug confirmado
- ✅ Añaden soporte para nueva fuente académica
- ✅ Mejoran performance significativamente (>20%)
- ✅ Mejoran reproducibilidad o auditabilidad
- ✅ Añaden tests o documentación
- ✅ Corrigen issues de seguridad

### Lo que NO se acepta

- ❌ Refactors que no añaden valor funcional
- ❌ Cambios que rompen compatibilidad backward
- ❌ Features que requieren APIs comerciales pagas
- ❌ Dependencias pesadas innecesarias
- ❌ Cambios de estilo sin justificación

---

## Cómo enviar un Pull Request

### Flujo de trabajo

1. **Fork** el repositorio
2. **Clona** tu fork localmente:
   ```bash
   git clone https://github.com/redentor159/pipeline-hibrido-screening-prisma.git
   cd pipeline-hibrido-screening-prisma
   ```
3. **Crea una rama** descriptiva:
   ```bash
   git checkout -b feature/soporte-dimensions
   # o
   git checkout -b fix/division-por-cero-match-score
   ```
4. **Haz tus cambios** siguiendo el [estilo de código](#estilo-de-código)
5. **Verifica** que todo funciona:
   ```bash
   python src/hybrid_search_colab_v2.py --smoke-test
   # o si tienes CSVs de prueba:
   python src/hybrid_search_colab_v2.py --csv examples/scopus_sample.csv
   ```
6. **Commit** siguiendo [Conventional Commits](#convención-de-commits):
   ```bash
   git commit -m "feat: añade soporte para fuente Dimensions"
   ```
7. **Push** a tu fork:
   ```bash
   git push origin feature/soporte-dimensions
   ```
8. **Abre PR** usando la plantilla de Pull Request

### Checklist del PR

Tu PR debe cumplir:

- [ ] Mi código sigue el estilo del proyecto (PEP 8)
- [ ] He añadido tests para mis cambios (si aplica)
- [ ] Todos los tests pasan
- [ ] He actualizado la documentación (si aplica)
- [ ] He verificado que no rompe funcionalidad existente
- [ ] Mis commits siguen Conventional Commits
- [ ] He firmado mis commits (opcional pero recomendado)

---

## Estilo de código

### Python

- **Estándar**: PEP 8
- **Herramientas**: `black` (formato), `flake8` (linting)
- **Línea máxima**: 100 caracteres
- **Indentación**: 4 espacios (no tabs)

```bash
# Formatear
black src/

# Linting
flake8 src/ --max-line-length=100
```

### Comentarios

- **Idioma**: español
- **Estilo**: claro y conciso
- **Cuándo comentar**: cuando el código no es auto-explicativo
- **Cuándo NO comentar**: para lo obvio

```python
# ✅ Buen comentario
# [v2.3] FIX CRÍTICO: muestreo equidistante representativo (antes solo 5000 filas, bug de integridad)
_sample_indices = np.linspace(0, len(df_master) - 1, min(100, len(df_master)), dtype=int)

# ❌ Mal comentario
# calcula sample indices
_sample_indices = np.linspace(...)
```

### Docstrings

- **Formato**: Google style
- **Idioma**: español
- **Obligatorio en**: funciones públicas

```python
def _detectar_fuente_v2(df_temp):
    """
    Detecta la fuente académica de un DataFrame analizando los nombres de columnas.
    Heurística basada en columnas 'signature' únicas de cada plataforma.

    Args:
        df_temp: DataFrame con columnas ya lowerizadas.

    Returns:
        str: Nombre legible de la fuente detectada.
    """
```

### Type hints

Recomendado en funciones nuevas:

```python
def _leer_con_encoding_cascada(content: bytes, sep: str = None) -> tuple:
    ...
```

### Imports

Al inicio del archivo, agrupados:

```python
# Stdlib
import os
import re
import time
from datetime import datetime, timezone, timedelta

# Third-party
import pandas as pd
import numpy as np
import torch

# Local
from .etl import detectar_fuente
```

### Prints

Usar `print()` simple (no `logging` en Colab). Los prints deben ser informativos y empezar con emoji para UX:

```python
print(f"   ✅ {filename} procesado correctamente")
print(f"   ⚠️ Sin columna de Abstract — los artículos de {filename} no tendrán score SBERT")
print(f"   ❌ Error al procesar {filename}: {e}")
```

---

## Setup de desarrollo

### Requisitos

- Python 3.10 o superior
- Git 2.20+
- Cuenta de GitHub
- Google Colab (para testing con GPU)

### Instalación

```bash
# Clonar tu fork
git clone https://github.com/redentor159/pipeline-hibrido-screening-prisma.git
cd pipeline-hibrido-screening-prisma

# Crear entorno virtual
python -m venv venv
source venv/bin/activate  # Linux/macOS
# o
.\venv\Scripts\activate   # Windows

# Instalar dependencias
pip install -r requirements.txt

# Instalar dependencias de desarrollo
pip install -r requirements-dev.txt
```

### requirements-dev.txt

```text
pytest>=7.0
pytest-cov>=4.0
pytest-mock>=3.0
black>=23.0
flake8>=6.0
mypy>=1.0
pre-commit>=3.0
```

### Verificación

```bash
# Test smoke
python src/hybrid_search_colab_v2.py --smoke-test

# Tests unitarios (cuando existan)
pytest tests/ -v --cov=src

# Verificar formato
black --check src/

# Verificar linting
flake8 src/ --max-line-length=100
```

---

## Convención de commits

Usamos [Conventional Commits](https://www.conventionalcommits.org/) para mantener un historial limpio y generar CHANGELOG automáticamente.

### Tipos de commit

| Tipo | Descripción | Ejemplo |
|------|-------------|---------|
| `feat:` | Nueva funcionalidad | `feat: añade soporte para fuente Dimensions` |
| `fix:` | Corrección de bug | `fix: corrige división por cero en Match_Score` |
| `docs:` | Solo documentación | `docs: actualiza README con sección de validación` |
| `style:` | Formato, no afecta código | `style: aplica black a src/` |
| `refactor:` | Refactorización | `refactor: extrae función _leer_con_encoding_cascada` |
| `test:` | Tests | `test: añade test para _detectar_fuente_v2` |
| `chore:` | Tareas de mantenimiento | `chore: actualiza dependencias` |
| `ci:` | CI/CD | `ci: añade GitHub Actions workflow` |
| `perf:` | Performance | `perf: precompila regex para BM25` |

### Scope opcional

```
feat(etl): añade soporte para Semantic Scholar
fix(sbert): corrige bug en cache hash
docs(readme): actualiza badges
```

### Breaking changes

```
feat!: cambia API de _leer_con_encoding_cascada

BREAKING CHANGE: la función ahora requiere parámetro sep explícito
```

### Ejemplos completos

```bash
git commit -m "feat: añade soporte para exportación a RIS

Añade bloque de exportación RIS para compatibilidad con Zotero/Mendeley.
Incluye manejo de caracteres especiales y campos opcionales."

git commit -m "fix: corrige división por cero en Match_Score (%) cuando todos los logits son iguales

Añade guard: if max_sc > min_sc antes de la división.
Caso edge: corpus con 1 solo paper.
Reportado en #45."

git commit -m "docs: añade docs/troubleshooting.md con 15 errores comunes"
```

---

## Proceso de review

### Criterios de aceptación

Tu PR será revisado según:

1. ✅ **Funcionalidad**: hace lo que dice
2. ✅ **Calidad de código**: sigue PEP 8 y estilo del proyecto
3. ✅ **Tests**: si añade funcionalidad, debe añadir tests
4. ✅ **Documentación**: si cambia comportamiento, debe actualizar docs
5. ✅ **Performance**: no degrada performance significativamente
6. ✅ **Seguridad**: no introduce vulnerabilidades
7. ✅ **Compatibilidad**: no rompe funcionalidad existente

### Tiempos

- **Review inicial**: 7 días
- **Feedback**: 14 días
- **Aprobación final**: 30 días
- **Merge**: 48 horas post-aprobación

### Reviewers

Los PRs son revisados por:
- José Jesús Alejandro Soria Vásquez (maintainer principal)
- (Próximamente: comunidad de contribuidores)

---

## Reconocimiento de contribuidores

Todos los contribuidores serán reconocidos en:

- 📋 Lista de contribuidores en README
- 📄 Release notes del primer release que incluya su contribución
- 🐙 Avatar en la sección "Contributors" de GitHub

### Niveles de contribución

| Nivel | Requisito | Beneficio |
|-------|-----------|-----------|
| 🥉 Contributor | 1 PR merged | Avatar en README |
| 🥈 Active Contributor | 5 PRs merged | Acceso a issues privados |
| 🥇 Core Contributor | 10 PRs merged + review regular | Acceso de escritura al repo |

---

## Preguntas frecuentes

### ¿Puedo contribuir si soy principiante?

¡Sí! Las contribuciones de principiantes son bienvenidas. Etiqueta tu PR con `good first issue` o pide ayuda en los issues.

### ¿Necesito GPU para contribuir?

No necesariamente. Para cambios en ETL, documentación, o tests unitarios, basta con CPU. Para cambios en SBERT o Cross-Encoder, necesitarás GPU (Colab gratuita funciona).

### ¿Puedo añadir una nueva fuente académica?

¡Sí! Es una de las contribuciones más valiosas. Pasos:

1. Verifica que la fuente no esté ya soportada
2. Estudia el formato CSV/XLSX de la fuente
3. Añade las columnas a `COL_SYNONYMS` en el código
4. Añade la heurística de detección en `_detectar_fuente_v2`
5. Crea un CSV de ejemplo en `examples/`
6. Actualiza la documentación

### ¿Cómo se decide qué features se aceptan?

Las features se discuten en issues antes de implementar. Abre un issue con `feature request` describiendo la propuesta. Si hay consenso, se implementa.

---

## Contacto

- 📧 Email: jose.soria@usat.edu.pe
- 🐙 GitHub Issues: [issues del repositorio](https://github.com/redentor159/pipeline-hibrido-screening-prisma/issues)
- 💬 Discussions: [GitHub Discussions](https://github.com/redentor159/pipeline-hibrido-screening-prisma/discussions) (para preguntas generales)

---

¡Gracias por contribuir al Pipeline IR Híbrido! 🚀

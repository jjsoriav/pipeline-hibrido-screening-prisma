# Integración con ASReview

> **Documento**: `docs/asreview_integration.md`
> **Propósito**: Documentar la integración del pipeline IR Híbrido con ASReview para screening formal con active learning
> **Disponibilidad**: v2.3.2+ (parámetro `exportar_asreview = True`)
> **Audiencia**: Investigadores que necesitan screening formal SLR con dual human review

---

## Tabla de Contenidos

1. [¿Qué es ASReview?](#1-qué-es-asreview)
2. [¿Por qué integrar con ASReview?](#2-por-qué-integrar-con-asreview)
3. [Cómo funciona la integración](#3-cómo-funciona-la-integración)
4. [Uso paso a paso](#4-uso-paso-a-paso)
5. [Formato del CSV exportado](#5-formato-del-csv-exportado)
6. [Limitaciones](#6-limitaciones)
7. [Cumplimiento RAISE / Cochrane](#7-cumplimiento-raise--cochrane)

---

## 1. ¿Qué es ASReview?

**ASReview** (van de Schoot et al., *Nature Machine Intelligence* 2021) es la herramienta open-source de referencia para **screening de literatura sistemática con active learning**.

### Diferencia clave con este pipeline

| Aspecto | Este pipeline (IR Híbrido) | ASReview |
|---------|----------------------------|----------|
| **Paradigma** | Zero-shot ranking | Active learning |
| **Requiere etiquetado** | No | Sí (iterativo) |
| **Métrica principal** | NDCG@10, Recall@K | WSS@95% (Work Saved over Sampling) |
| **Output** | Ranking top-K ordenado | Cola priorizada para screening humano |
| **Caso de uso** | Búsqueda de antecedentes | SLR formal Q1 con dual review |

### Complementariedad

Las herramientas son **complementarias, no competidoras**:

1. **Tu pipeline** → ranking zero-shot del corpus completo (top-200)
2. **ASReview** → active learning loop sobre ese top-200 para screening formal

---

## 2. ¿Por qué integrar con ASReview?

### Razón 1: Cumplir Cochrane Position Statement 2025

Cochrane/Campbell/JBI/CEE (2025) endosan el uso de IA en SLR **solo bajo supervisión humana** (RAISE recommendations). ASReview implementa exactamente este paradigma.

### Razón 2: Reducir effort de screening hasta 70%

ASReview demuestra reducción de 70-95% del effort humano en screening, manteniendo recall >95%.

### Razón 3: Validar tu pipeline en SLR formal

Tu pipeline produce ranking zero-shot. ASReview evalúa con métricas de SLR formal (WSS@95%). La combinación da evidencia completa para paper Q1.

### Razón 4: Diferenciación vs ASReview puro

ASReview solo no usa cross-encoder. Tu pipeline SÍ. Esto es contribución original publicable.

---

## 3. Cómo funciona la integración

### Flujo end-to-end

```
[1] CSVs académicos (Scopus, WoS, etc.)
         ↓
[2] Tu pipeline IR Híbrido (zero-shot)
         ↓
[3] Top-K ranking + ASReview CSV exportado
         ↓
[4] ASReview LAB (active learning loop)
         ↓
[5] Screening formal con dual human review
         ↓
[6] SLR final con diagrama PRISMA-trAIce
```

### Ventaja del CSV pre-ranqueado

El CSV exportado por tu pipeline viene **ordenado por relevancia** (top del pipeline primero). Esto ayuda a ASReview a converger más rápido en su active learning loop, porque los primeros papers que ASReview presenta al usuario ya son los más prometedores.

---

## 4. Uso paso a paso

### Paso 1: Activar export ASReview en tu pipeline

En la celda de configuración `@param`, marca:

```python
exportar_asreview = True  # @param {type:"boolean"}
```

### Paso 2: Ejecutar pipeline normalmente

El pipeline generará, además del Excel/CSV/BibTeX habituales, un archivo:

```
IR_Hybrid_<tema>_<timestamp>_asreview.csv
```

### Paso 3: Instalar ASReview localmente

```bash
pip install asreview
```

### Paso 4: Cargar el CSV en ASReview LAB

```bash
asreview lab IR_Hybrid_mto_inventory_2026-07-21_1530_asreview.csv
```

Se abrirá ASReview en tu navegador (http://localhost:5000).

### Paso 5: Configurar ASReview

- **Modelo**: ELAS u4 (default, TF-IDF + SVM) o ELAS l2 (multilingual-e5-large + SVM) si tu corpus es multilingüe
- **Querier**: Maximum (default)
- **Balancer**: Balanced (default)

### Paso 6: Iniciar screening

ASReview presentará papers uno por uno. Etiqueta cada uno:
- ✅ Included
- ❌ Excluded
- ⚠️ Maybe (optional)

### Paso 7: Aplicar stopping rule

Cuando ASReview muestre N papers consecutivos irrelevantes (N típicamente = 50-100), puedes parar. Esto se llama "stopping rule" y garantiza recall >95%.

---

## 5. Formato del CSV exportado

El CSV generado cumple con el formato estándar ASReview (referencia: https://asreview.readthedocs.io/en/latest/data_preparation.html):

| Columna | Tipo | Descripción |
|---------|------|-------------|
| `record_id` | int | ID secuencial (1, 2, 3, ...) |
| `title` | str | Título del paper |
| `abstract` | str | Abstract completo |
| `authors` | str | Autores separados por `; ` |
| `doi` | str | DOI limpio (sin URL prefix) |
| `year` | str | Año de publicación |
| `keywords` | str | Keywords concatenadas |

### Ejemplo de fila

```csv
record_id,title,abstract,authors,doi,year,keywords
1,"Adaptive Large Neighborhood Search for MTO inventory routing","We propose an ALNS heuristic...","Smith J; Doe A",10.1016/j.ejor.2023.01.015,2023,ALNS; MTO; inventory routing
```

### Limpieza aplicada

- **DOI**: se eliminan prefijos `https://doi.org/` y `http://doi.org/`
- **Autores**: se normaliza separador a `; ` (ASReview prefiere este formato)
- **Encoding**: UTF-8 (ASReview recomienda UTF-8 o UTF-8-BOM)
- **Orden**: papers ordenados por relevancia descendente (top del pipeline primero)

---

## 6. Limitaciones

### Limitación 1: Sin labels pre-cargados

El CSV exportado NO incluye labels de relevancia. ASReview los pedirá interactivamente durante el screening.

### Limitación 2: Sin abstracts invertidos (OpenAlex)

Si tu CSV original viene de OpenAlex API con `abstract_inverted_index`, el pipeline ya lo reconstruye a texto plano antes de exportar.

### Limitación 3: Solo top-K, no corpus completo

El CSV exportado contiene solo el top-K del pipeline (típicamente 100-200 papers). Si quieres screening formal sobre TODO el corpus, exporta el Excel completo y conviértelo manualmente al formato ASReview.

### Limitación 4: Sin integración bidireccional

Actualmente la integración es **unidireccional**: pipeline → ASReview. No hay feedback automático de ASReview al pipeline. Para v1.2.0 (febrero 2027) se planea integración bidireccional con labels exportados.

---

## 7. Cumplimiento RAISE / Cochrane

### RAISE recommendations (Thomas et al., 2025)

| Recomendación | Cumplimiento |
|---------------|--------------|
| Human oversight | ✅ ASReview requiere etiquetado humano iterativo |
| Transparent reporting | ✅ PRISMA-trAIce diagram documentado |
| No fully autonomous judgement | ✅ Pipeline es herramienta de apoyo, no reemplazo |
| Pre-registration | ⚠️ Pendiente (PROSPERO antes de screening formal) |

### Cochrane Position Statement 2025

> *"AI/automation may be used as long as methodological rigor/integrity is not compromised, with human oversight, fully transparent reporting, and adherence to RAISE recommendations."*

**Cumplimiento**: ✅ La combinación pipeline + ASReview cumple exactamente este principio.

---

## Bibliografía

1. van de Schoot R, de Bruin J, Gorgun O, et al. *An open source machine learning framework for efficient and transparent systematic reviews with active learning.* **Nature Machine Intelligence** 2021;3:125-133.
2. ASReview documentation: https://asreview.readthedocs.io/
3. ASReview GitHub: https://github.com/asreview/asreview
4. SYNERGY dataset (benchmark ASReview): https://github.com/asreview/synergy-dataset
5. Thomas J, Flemyng E, Noel-Storr A, et al. *RAISE 1/2/3* (2025). OSF: 10.17605/OSF.IO/FWAUD
6. Flemyng E, et al. *Joint Cochrane/Campbell/JBI/CEE Position Statement.* Campbell Syst Rev 2025;21(4):e70074.

---

**Fin del documento.**


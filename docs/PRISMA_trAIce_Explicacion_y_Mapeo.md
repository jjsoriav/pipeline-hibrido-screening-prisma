# PRISMA-trAIce: Explicación Exhaustiva y Mapeo Contra Este Pipeline

> **Documento de Referencia Académica**  
> **Fecha:** 2026-04-12  
> **Fuente Primaria Verificada:** Holst, D., Moenck, K., Koch, J., Schmedemann, O., & Schüppstuhl, T. (2025). *Transparent Reporting of AI in Systematic Literature Reviews: Development of the PRISMA-trAIce Checklist.* JMIR AI, 4:e80247. DOI: [10.2196/80247](https://doi.org/10.2196/80247)  
> **Repositorio Oficial:** [github.com/cqh4046/PRISMA-trAIce](https://github.com/cqh4046/PRISMA-trAIce)

---

## 1. ¿Qué es EXACTAMENTE PRISMA-trAIce?

### La Respuesta Corta

**PRISMA-trAIce es un ARTÍCULO CIENTÍFICO** publicado en la revista *JMIR AI* el 10 de diciembre de 2025. Dentro de ese artículo, los autores proponen un **checklist de 14 ítems** (una lista de verificación) que extiende la guía PRISMA 2020.

**NO es:**
- ❌ Una extensión de navegador
- ❌ Un software que descargas
- ❌ Una herramienta automática
- ❌ Un estándar oficial aprobado (todavía)
- ❌ Una metodología nueva

**SÍ es:**
- ✅ Un paper académico publicado con revisión por pares
- ✅ Una PROPUESTA de checklist (guía de reporte) de 14 ítems
- ✅ Una extensión propuesta de PRISMA 2020, específica para cuando usas IA como HERRAMIENTA en tu SLR
- ✅ Un repositorio de GitHub con el checklist versionado (MIT License)
- ✅ Una "guía viva" (living guideline) que invita a la comunidad a refinarla

---

## 2. ¿Qué Problema Resuelve? (El "Gap" que Encontraron)

### El Problema que Los Autores Identificaron

Ya existían guías para reportar trabajos de IA en investigación:

| Guía Existente | Enfoque | ¿Sirve para tu caso? |
|:---|:---|:---:|
| **PRISMA 2020** | Cómo reportar una revisión sistemática | ✅ Parcialmente, pero no dice nada sobre IA |
| **PRISMA-AI** (anunciada en 2022, **NO publicada aún**) | IA como **OBJETO** de estudio (ej. "estudiamos si un algoritmo diagnostica cáncer") | ❌ No — tu IA no es el objeto, es la herramienta |
| **CONSORT-AI** (2020) | Ensayos clínicos QUE INVOLUCRAN IA | ❌ No aplica — tú no haces ensayos clínicos |
| **TRIPOD-AI** (2024) | Modelos de predicción con IA | ❌ No aplica — tú no predices diagnósticos |
| **GAMER** (2025) | IA generativa en investigación médica | ⚠️ Parcial — solo medicina, tú eres de ingeniería |

**El hueco que encontraron:** NINGUNA guía existente cubría el escenario de:
> *"Soy investigador y uso IA como HERRAMIENTA METODOLÓGICA para hacer mi revisión sistemática más rápido"*

**Ese es EXACTAMENTE tu escenario.** Tú usas BM25 + SBERT + Cross-Encoder como herramienta para automatizar la Fase de Screening de PRISMA. Tú no estudias la IA — la USAS.

---

## 3. ¿Quiénes Son los Autores?

| Dato | Información |
|:---|:---|
| **Autores principales** | Dirk Holst (MSc), Keno Moenck (MSc), Julian Koch (MSc) — contribución igualitaria |
| **Co-autores** | Ole Schmedemann (MSc), Prof. Dr. Thorsten Schüppstuhl |
| **Institución** | Institute of Aircraft Production Technology, **Hamburg University of Technology** (Alemania) |
| **Campo** | Tecnología de Producción Aeronáutica — **¡Son ingenieros, como tú!** |
| **Revista** | *JMIR AI* (Journal of Medical Internet Research — AI) |
| **Fecha de publicación** | 10 de diciembre de 2025 |
| **DOI** | 10.2196/80247 |
| **PMID** | 41370833 |
| **Licencia** | Creative Commons Attribution 4.0 (Open Access) |
| **Revisores** | Eon Ting, Hassaporn Thongdaeng, Manan Wason, Nicolas Bievre |

> **Dato clave:** Los autores son de **Ingeniería de Producción Aeronáutica**, no de medicina. Esto es extremadamente relevante porque demuestra que la comunidad de INGENIERÍA reconoce la necesidad de estandarizar el uso de IA en SLRs. Tu trabajo está perfectamente alineado con esta visión.

---

## 4. ¿Cómo Lo Desarrollaron? (Metodología del Paper)

Los autores NO inventaron reglas de la nada. Siguieron un proceso de 3 pasos:

### Paso 1: Búsqueda Sistemática de Guías Existentes
Buscaron en la red EQUATOR (Enhancing the Quality and Transparency of Health Research) — la autoridad global en guías de reporte — todas las guías de IA existentes.

### Paso 2: Extracción y Análisis
De cada guía (CONSORT-AI, SPIRIT-AI, TRIPOD-AI, DECIDE-AI, GAMER), extrajeron cada ítem individual y se preguntaron:
> *"¿Este principio de reporte es relevante y aplicable cuando la IA se usa como HERRAMIENTA en una SLR?"*

Los ítems irrelevantes (ej. "seguridad del paciente") fueron excluidos.

### Paso 3: Síntesis Temática y Mapeo a PRISMA 2020
Los ítems seleccionados fueron agrupados temáticamente y mapeados a la estructura existente de PRISMA 2020 (Título, Abstract, Métodos, Resultados, Discusión) para que la integración sea natural para investigadores que ya conocen PRISMA.

---

## 5. Los 14 Ítems del Checklist PRISMA-trAIce

> **NOTA:** Al momento de esta escritura, la tabla exacta está sólo en el PDF completo del artículo (Tabla 1) y en el Multimedia Appendix 1 del paper. Los ítems se organizan así según el artículo y el README del repositorio:

### Estructura del Checklist por Sección de la SLR

| Sección de la SLR | Tipo de Ítems | Importancia |
|:---|:---|:---|
| **Título** | Declarar el uso de IA | Obligatorio |
| **Abstract** | Mencionar qué herramientas de IA se usaron | Obligatorio |
| **Introducción** | Justificar por qué se eligió usar IA | Muy Recomendado |
| **Métodos** | Identificar herramientas de IA, describir interacción humano-IA, documentar la configuración | Obligatorio |
| **Resultados** | Reportar evaluación de rendimiento de la IA | Muy Recomendado |
| **Discusión** | Discutir limitaciones de la IA | Obligatorio |

### Las Categorías de Reporte Clave

Según el artículo (Abstract, líneas 377-378 y sección de Resultados), los 14 ítems cubren:

1. **Identificación de herramientas de IA** — ¿Qué modelos/software usaste?
2. **Descripción de la interacción humano-IA** — ¿Quién decide qué? ¿El humano supervisa o la IA decide sola?
3. **Reporte de evaluación de rendimiento** — ¿Cómo sabes que la IA funcionó bien?
4. **Discusión de limitaciones** — ¿Qué no puede hacer la IA? ¿Qué riesgos introduce?

### Clasificación de Importancia por Ítem

El repositorio de GitHub indica que los ítems se clasifican en 4 niveles:

| Nivel | Significado |
|:---|:---|
| **Mandatory** (Obligatorio) | Debes incluirlo siempre si usas IA en tu SLR |
| **Highly Recommended** (Muy Recomendado) | Debería incluirse salvo justificación explícita |
| **Recommended** (Recomendado) | Buena práctica que mejora la transparencia |
| **Optional** (Opcional) | Útil pero no crítico |

---

## 6. El Diagrama de Flujo Adaptado

Además del checklist, los autores proponen una **adaptación del diagrama de flujo PRISMA 2020** que añade campos específicos para:

- Distinguir entre herramientas administrativas basadas en reglas (ej. deduplicación automática) y **sistemas de IA que realizan tareas evaluativas** (ej. tu Cross-Encoder que decide la relevancia)
- Reportar por separado cuántos registros fueron cribados por IA vs. por revisores humanos
- Incluir razones de exclusión diferenciadas (excluido por humano vs. excluido por IA)

> **Esto es exactamente lo que tu pipeline necesita en el diagrama PRISMA.** En tu caso, los "records excluded by AI system" serían los ~3,844 artículos que tu pipeline descartó porque no entraron en el Top 100 de BM25 ni en el Top 100 de SBERT.

---

## 7. Estado Actual: ¿Es Oficial o Es una Propuesta?

### Es una PROPUESTA FUNDACIONAL, NO un estándar aprobado

Los autores son transparentes sobre esto. Cito textualmente del artículo:

> *"We present this work as a foundational proposal, explicitly inviting the scientific community to join an open science process of consensus building."*

### Hoja de Ruta hacia la Oficialización

| Fase | Estado | Descripción |
|:---|:---:|:---|
| **Fase 1: Publicación** | ✅ Completada | Paper publicado en JMIR AI (Dic 2025), revisado por pares |
| **Fase 2: Movilización Comunitaria** | 🔄 En progreso | GitHub repo + Discord para feedback |
| **Fase 3: Registro en EQUATOR Network** | ⏳ Pendiente | Requisito previo para ser reconocido como extensión oficial de PRISMA |
| **Fase 4: Estudio Delphi** | ⏳ Pendiente | Validación formal con panel de expertos |
| **Fase 5: Publicación Final** | ⏳ Pendiente | Meta: publicar en revista de alto impacto (ej. Nature Medicine) |

### Lo que Esto Significa Para Ti

| Lo que algunos podrían decir | La realidad |
|:---|:---|
| "No es oficial, no sirve" | Es un paper PUBLICADO con PEER REVIEW en una revista indexada. Es citable y legítimo |
| "No tiene validación Delphi" | Correcto, pero eso no invalida que sea la PRIMERA propuesta disciplina-agnóstica publicada. Citarla demuestra que estás al frente de la vanguardia |
| "Solo tiene 3 estrellas en GitHub" | Es de diciembre 2025 — tiene apenas ~4 meses de vida. Las guías PRISMA originales tardaron años en ganar tracción |

---

## 8. ¿Por Qué Es EXTREMADAMENTE Relevante Para Tu Pipeline?

### Razón 1: Los Autores son INGENIEROS, No Médicos

PRISMA nació en medicina (Cochrane Collaboration). Casi toda la literatura sobre PRISMA es de medicina. Que un grupo de ingenieros de la **Hamburg University of Technology** publique esta extensión significa que reconocen que los ingenieros también necesitan estandarizar el uso de IA en sus SLRs.

Tu pipeline es para **ingeniería industrial** (inventarios MTO, metalurgia, PYME). Citar este paper es natural y coherente con tu dominio.

### Razón 2: Llena Exactamente el Vacío que tu Artículo Necesita

Tu artículo propone una herramienta de IA para hacer SLRs. Sin PRISMA-trAIce, tendrías que inventar tu propia justificación de transparencia. Con PRISMA-trAIce, dices:

> *"La transparencia del uso de IA en este pipeline se reporta siguiendo la propuesta PRISMA-trAIce (Holst et al., 2025), la primera extensión disciplina-agnóstica de PRISMA 2020 diseñada para el reporte de IA como herramienta metodológica en SLRs."*

### Razón 3: Te Diferencia de TODA la Competencia

- **Thankachan (2025):** No cita PRISMA-trAIce
- **Torres / PROMPTHEUS (2025):** No cita PRISMA-trAIce
- **Sujau (2025):** No cita PRISMA-trAIce
- **ASReview:** Pre-fecha a PRISMA-trAIce

**Si tú lo citas y ellos no, demuestras un nivel de rigor metodológico superior.**

### Razón 4: Demuestra que tu Pipeline NO es "Solo Software"

El argumento más peligroso que un jurado puede hacer es: *"Esto es ingeniería de software, no ciencia."* Al cumplir PRISMA-trAIce, tu respuesta es devastadora:

> *"Este pipeline sigue la guía de reporte más reciente publicada para IA en SLRs (PRISMA-trAIce, JMIR AI 2025), cumpliendo con estándares de transparencia superiores a los de herramientas comerciales como Elicit o Covidence, que no publican sus modelos internos."*

---

## 9. Mapeo de tu Pipeline contra los Requisitos de PRISMA-trAIce

### 9.1 Identificación de Herramientas de IA

| Requisito PRISMA-trAIce | ¿Tu pipeline lo cumple? | Evidencia en tu código/docs |
|:---|:---:|:---|
| Nombre de cada herramienta de IA | ✅ Sí | `rank_bm25.BM25Okapi`, `sentence-transformers/all-mpnet-base-v2`, `cross-encoder/ms-marco-MiniLM-L-6-v2` |
| Versión del modelo/software | ⚠️ Parcial | Los modelos HuggingFace son versionados por commit hash, pero no lo registras explícitamente en tu script. **Acción: agregar un print con las versiones al inicio de la ejecución** |
| Proveedor/desarrollador | ✅ Sí | Microsoft Research (MPNet), HuggingFace (infraestructura), rank_bm25 (librería Python) — documentado en Manual v2 |

### 9.2 Descripción de la Interacción Humano-IA

| Requisito PRISMA-trAIce | ¿Tu pipeline lo cumple? | Evidencia |
|:---|:---:|:---|
| ¿Qué tareas realiza la IA? | ✅ Sí | La IA realiza exclusivamente la Fase de Screening: tokenización, cálculo de scores BM25, embedding semántico, re-ranking neuronal |
| ¿Qué tareas realiza el humano? | ✅ Sí | El humano define: ecuación booleana de búsqueda, `thesis_target`, selección del Cross-Encoder, decisión final sobre Top 20 (lectura a texto completo) |
| ¿Hay supervisión humana? | ✅ Sí | El humano revisa el ranking final (Excel exportado), decide el umbral de corte, y lee los PDFs del Top 20 antes de incluir papers en la SLR |
| ¿La IA toma decisiones autónomas? | ✅ Documentable | La IA excluye automáticamente los papers que no entran en el Top 100 de BM25 ni Top 100 de SBERT. Esto es una "decisión evaluativa" del sistema, no del humano |

### 9.3 Evaluación de Rendimiento de la IA

| Requisito PRISMA-trAIce | ¿Tu pipeline lo cumple? | Estado |
|:---|:---:|:---|
| ¿Se evaluó el rendimiento? | ⚠️ **PENDIENTE** | Necesitas el experimento Gold Standard (Recall@K, Precision@K, NDCG@K) |
| ¿Se comparó con un baseline? | ⚠️ **PENDIENTE** | El estudio de ablación (sin BM25, sin SBERT, sin CE) servirá como comparación interna |
| ¿Se usó dataset de validación? | ⚠️ **PENDIENTE** | La SLR "víctima" Gold Standard será tu dataset |

### 9.4 Discusión de Limitaciones

| Requisito PRISMA-trAIce | ¿Tu pipeline lo cumple? | Evidencia |
|:---|:---:|:---|
| Limitaciones técnicas de la IA | ✅ Sí | Manual v2 §7: Truncamiento 384 tokens, calibración MS-MARCO.  Research Analysis: Punto ciego Min-Max |
| Riesgos introducidos por la IA | ✅ Sí | Dilución semántica, falsos negativos, dependencia del `thesis_target` |
| Transparencia del modelo | ✅ Sí | Todos los modelos son open-source, con pesos públicos en HuggingFace. No hay "caja negra" |

### 9.5 Diagrama de Flujo Adaptado

| Requisito PRISMA-trAIce | ¿Tu pipeline lo cumple? | Estado |
|:---|:---:|:---|
| Distinguir exclusiones por IA vs. humano | ⚠️ Parcial | Tu pipeline puede reportar: "N records excluidos por pipeline NLP (IA)". Necesitas agregar esta distinción al diagrama PRISMA de tu artículo |
| Distinguir herramientas administrativas vs. evaluativas | ✅ Conceptualmente | Deduplicación = administrativa (reglas). BM25/SBERT/CE = evaluativa (IA). Solo falta formalizarlo en el diagrama |

---

## 10. Cómo Citar PRISMA-trAIce en tu Artículo

### En la Sección de Métodos

> *"The transparency and reporting of AI integration in this systematic review follows the PRISMA-trAIce checklist (Holst et al., 2025), an extension of the PRISMA 2020 statement specifically designed for transparent reporting of AI as a methodological tool in systematic literature reviews."*

### En la Bibliografía (Formato APA)

```
Holst, D., Moenck, K., Koch, J., Schmedemann, O., & Schüppstuhl, T. (2025). 
Transparent Reporting of AI in Systematic Literature Reviews: Development of 
the PRISMA-trAIce Checklist. JMIR AI, 4, e80247. 
https://doi.org/10.2196/80247
```

### En la Bibliografía (Formato BibTeX)

```bibtex
@Article{Holst2025PRISMAtrAIce,
  author  = {Holst, Dirk and Moenck, Keno and Koch, Julian and 
             Schmedemann, Ole and Sch{\"u}ppstuhl, Thorsten},
  title   = {Transparent Reporting of AI in Systematic Literature Reviews: 
             Development of the PRISMA-trAIce Checklist},
  journal = {JMIR AI},
  year    = {2025},
  month   = {Dec},
  day     = {10},
  volume  = {4},
  pages   = {e80247},
  doi     = {10.2196/80247},
  url     = {https://doi.org/10.2196/80247}
}
```

---

## 11. Resumen Visual: La Jerarquía Completa de PRISMA

Para que entiendas dónde encaja PRISMA-trAIce en el ecosistema:

```
PRISMA 2020 (Guía Madre — Page et al., 2021)
├── PRISMA-ScR      → Para Scoping Reviews
├── PRISMA-S        → Para Reportar Estrategias de Búsqueda
├── PRISMA-P        → Para Protocolos de Revisión
├── PRISMA-NMA      → Para Meta-Análisis en Red
├── PRISMA-DTA      → Para Exactitud de Test Diagnóstico
├── PRISMA-IPD      → Para Datos de Participantes Individuales
├── PRISMA-AI       → Para IA como OBJETO de estudio (⚠️ NO publicada aún)
└── PRISMA-trAIce   → Para IA como HERRAMIENTA en la SLR ← TÚ ESTÁS AQUÍ
                       (Holst et al., 2025 — JMIR AI)
```

**Conclusión:** PRISMA-trAIce NO reemplaza a PRISMA 2020. Es un **complemento** que añade ítems específicos para cuando usas IA. Tú cumples PRISMA 2020 (diagrama de flujo, criterios, etc.) Y ADEMÁS cumples PRISMA-trAIce (transparencia de la IA utilizada).

# Selección del Gold Standard: SLR "Víctima" para Validación (v2 — Revisión Exhaustiva)

> **Objetivo:** Auditar y elegir una Revisión Sistemática de Literatura (SLR) publicada por humanos, para extraer su corpus inicial y medir matemáticamente cuántos de sus papers finales es capaz de recuperar automáticamente nuestro Pipeline Híbrido RAG.  
> **Fecha de Análisis:** 12 de Abril, 2026  
> **Versión:** 2.0 (Segunda ronda de investigación ampliada)

---

## Criterios Obligatorios (Extraídos de `Analisis_Articulo_Scopus.md` §7.1)

| # | Criterio | Requisito Mínimo | Razón |
|:---:|:---|:---|:---|
| 1 | **Tema** | Ingeniería "dura" (cuantitativa, paramétrica) | Para que tu Cross-Encoder transaccional luzca contra variables exactas |
| 2 | **Año** | 2023 o 2024 (máx. 2025) | Suficientemente reciente para ser relevante |
| 3 | **Acceso** | Open Access (MDPI, IEEE Access) | Para que puedas reproducir sin Sci-Hub |
| 4 | **Diagrama PRISMA** | Completo y detallado | Necesitas: ecuación de búsqueda, N° papers encontrados, N° papers incluidos, criterios de inclusión |
| 5 | **Corpus inicial** | **> 1,000 papers** en la fase de Identificación | Suficiente volumen para demostrar escalabilidad |
| 6 | **Papers incluidos** | 15-30 papers finales (idealmente 20-70) | Suficientes para calcular Recall con significancia estadística |

---

## 🏆 Ranking Definitivo de Candidatos

### 🥇 OPCIÓN 1 — EL CANDIDATO PERFECTO (VRP con Ventanas de Tiempo)

> [!IMPORTANT]
> **Esta es la opción que recomiendo sin reservas.** Cumple TODOS los criterios al 100%.

| Campo | Valor |
|:---|:---|
| **Título** | A Systematic Literature Review of Vehicle Routing Problems with Time Windows |
| **Autores** | Xiaobo Liu, Yen-Lin Chen, Lip Yee Por, Chin Soon Ku |
| **Año** | Agosto 2023 |
| **Revista** | *Sustainability* (MDPI) — Q1 |
| **DOI** | [10.3390/su151512004](https://doi.org/10.3390/su151512004) |
| **Corpus inicial** | **10,556 papers identificados** ← ¡Masivo! |
| **Después de dedup** | 9,780 papers |
| **Después de screening** | 344 papers |
| **Papers incluidos finales** | **64 papers** |
| **Acceso** | ✅ Open Access (MDPI — CC BY 4.0) |
| **PRISMA** | ✅ Completo con diagrama de flujo (Figura 2) |
| **Ecuación de búsqueda** | ✅ Documentada en sección de Metodología |

**¿Por qué es el mejor de todos? — Justificación Técnica**

1. **Volumen descomunal (10,556 → 64):** Esto significa que los autores humanos eliminaron manualmente el **99.4%** de los artículos. Si tu pipeline logra aislar aunque sea 50 de esos 64 papers finales a partir de un CSV de 10,000+, la historia es demoledora: *"El pipeline procesó 10,556 abstracts en ~8 minutos y recuperó el 78% de la selección que un equipo humano tardó semanas en curar"*.

2. **Tema altamente paramétrico:** El VRP (Vehicle Routing Problem) con "Time Windows" involucra variables matemáticas exactas: funciones objetivo, restricciones de capacidad, ventanas temporales, distancias euclidianas, algoritmos genéticos, simulated annealing... Tu BM25 brillará encontrando siglas exactas ("VRPTW", "GA", "PSO") y tu SBERT brillará encontrando sinónimos semánticos ("routing optimization" ≈ "delivery scheduling"). Y tu Cross-Encoder será el juez que separe un paper sobre VRP general de uno sobre VRP CON Time Windows. Exactamente la ablación perfecta.

3. **MDPI Sustainability Q1:** Si publicas tu artículo demostrando que tu pipeline reproduce la calidad de una SLR de *Sustainability* (Q1), estás validando tu herramienta contra el estándar más alto de MDPI.

4. **Open Access total:** Puedes descargarlo, leerlo, copiar su ecuación booleana y reproducir todo sin ninguna barrera de acceso.

5. **Alineación con tu campo:** El VRP está en la intersección de Ingeniería Industrial, Logística y Cadena de Suministro. Es un dominio hermano al de tu tesis (inventarios MTO en PYME metalmecánicas). El comité evaluador verá inmediatamente la coherencia temática.

---

### 🥈 OPCIÓN 2 — Transfer Learning para Mantenimiento Predictivo (IEEE)

| Campo | Valor |
|:---|:---|
| **Título** | A Systematic Literature Review on Transfer Learning for Predictive Maintenance in Industry 4.0 |
| **Autores** | M. Saman Azari, Francesco Flammini, Stefano Santini, Mauro Caporuscio |
| **Año** | Enero 2023 |
| **Revista** | *IEEE Access* — Q1 |
| **DOI** | [10.1109/ACCESS.2023.3239784](https://doi.org/10.1109/ACCESS.2023.3239784) |
| **Corpus inicial** | ⚠️ **No confirmado exactamente** (necesita lectura del PDF para extraer PRISMA) |
| **Papers incluidos finales** | ~24 páginas de revisión (estimable ~40-80 artículos incluidos) |
| **Acceso** | ✅ Open Access (IEEE Access) |
| **PRISMA** | ✅ Declarado en metodología |
| **Ecuación de búsqueda** | ✅ Documentada |

**¿Por qué es el #2?**

1. **Nicho dentro del nicho:** No buscan "Mantenimiento Predictivo" genérico — buscan *Transfer Learning* aplicado a PdM. Esto es una trampa sofisticadísima para tu pipeline: debe rankear alto un paper de Transfer Learning en turbinas, pero NO un paper de Random Forest en turbinas. Si tu Cross-Encoder logra eso, pruebas la capacidad de discriminación sub-temática.

2. **IEEE Access Q1:** Si terminas enviando tu artículo a IEEE Access, atacar a un paper de su propia revista es un movimiento perfecto de validación.

3. **Riesgo:** No pude verificar por web el número exacto de papers inicialmente identificados. Necesitarás descargar el PDF y confirmar que el PRISMA flow diagram muestra > 1,000 papers iniciales. Si el corpus inicial es bajo (< 500), la demostración de escalabilidad pierde impacto.

---

### 🥉 OPCIÓN 3 — Logística Humanitaria (VRP para Desastres)

| Campo | Valor |
|:---|:---|
| **Título** | Vehicle Routing Optimization for Humanitarian Supply Chain: A Systematic Review of Approaches and Solutions |
| **Autores** | Ayesha Maroof, Qazi Salman Khalid, Mahawish Mahmood, et al. |
| **Año** | 2023 |
| **Revista** | *IEEE Access* — Q1 |
| **DOI** | [10.1109/ACCESS.2023.3330691](https://doi.org/10.1109/ACCESS.2023.3330691) |
| **Corpus inicial** | **273 papers** (de Scopus + WoS) → ⚠️ (597 según otra fuente, necesita verificación) |
| **Papers incluidos finales** | **126 papers incluidos** |
| **Acceso** | ✅ Open Access (IEEE Access) |
| **PRISMA** | ✅ Con framework PICOS |
| **Ecuación de búsqueda** | ✅ Documentada |

**¿Por qué es el #3?**

1. **Ventaja:** 126 papers incluidos es mucho — da un Recall con altísima significancia estadística.
2. **Desventaja CLAVE:** El corpus inicial es bajo (~273-597 papers). Esto **NO cumple el criterio #5** (> 1,000 papers). Tu demostración de escalabilidad no impresionará tanto si el corpus de partida cabe en una sentada de lectura humana (~2 tardes).
3. **Alternativa:** Útil como **segundo dataset de validación** para demostrar generalizabilidad (probaste con >10K papers en VRP-TW y también con ~500 papers en logística humanitaria y en ambos funciona).

---

### 📋 OPCIÓN 4 — ML Supervisado para PdM (2025, Vanguardia)

| Campo | Valor |
|:---|:---|
| **Título** | A Systematic Literature Review of Supervised Machine Learning Techniques for Predictive Maintenance in Industry 4.0 |
| **Autores** | Dario Guidotti, Laura Pandolfo, Luca Pulina |
| **Año** | Febrero 2025 |
| **Revista** | *IEEE Access* — Q1 |
| **DOI** | [10.1109/ACCESS.2025.3578686](https://doi.org/10.1109/ACCESS.2025.3578686) |
| **Corpus inicial** | ⚠️ No confirmado (necesita PDF) |
| **Papers incluidos finales** | **216 papers** |
| **Acceso** | ✅ Open Access (IEEE Access) |
| **PRISMA** | ✅ PRISMA 2020 + Kitchenham |
| **Ecuación de búsqueda** | ✅ Documentada |

**¿Por qué es el #4?**

1. **216 papers incluidos:** Es el dataset Gold Standard más grande de todos, lo cual da una granularidad espectacular al Recall.
2. **Riesgo de fecha:** Es de Febrero 2025. Si descargas el CSV de Scopus hoy (Abril 2026), el corpus tendrá cientos de papers de 2025-2026 que Guidotti no tenía. Tendrás que filtrar de forma estricta por fecha para replicar sus condiciones exactas.
3. **No sé si el corpus inicial es > 1,000** — Necesita verificación del PDF. Si lo es, podría competir con la Opción 1.

---

### 📋 OPCIÓN 5 — Digital Twins y CPS (Para los Amantes de la Industria 4.0)

| Campo | Valor |
|:---|:---|
| **Título** | A Literature Review on the Development and Creation of Digital Twins, Cyber-Physical Systems, and Product-Service Systems |
| **Autores** | Michel Fett, Fabian Wilking, Stefan Goetz, Eckhard Kirchner, Sandro Wartzack |
| **Año** | Diciembre 2023 |
| **Revista** | *Sensors* (MDPI) — Q1/Q2 |
| **DOI** | [10.3390/s23249786](https://doi.org/10.3390/s23249786) |
| **Corpus inicial** | ⚠️ **No confirmado** (necesita lectura del PDF) |
| **Papers incluidos finales** | ⚠️ No confirmado |
| **Acceso** | ✅ Open Access (MDPI — CC BY 4.0) |
| **PRISMA** | ⚠️ Usa revisión sistemática pero quizás sea más bibliométrica que PRISMA formal |
| **Ecuación de búsqueda** | ✅ Documentada según la sección Materials and Methods |

**¿Por qué es el #5?**

1. **Riesgo:** No pude verificar los números exactos del corpus ni confirmar que tenga un PRISMA flow diagram formal (con cajitas de Identificación → Screening → Elegibilidad → Inclusión). Algunos reviews de MDPI usan "systematic review" de forma laxa sin el diagrama estándar. Si no puedes obtener su diagrama PRISMA, no podrás medir correctamente el Recall.
2. **Si lo verificas y tiene PRISMA completo**, sube al puesto #2 o #3 por la riqueza temática (DT + CPS + PSS son conceptos con fronteras difusas — perfecto para probar la discriminación semántica del Cross-Encoder).

---

## 🎯 Mi Veredicto Final y Recomendación

### Estrategia Primaria: Opción 1 (VRP-TW, Liu et al., 2023)

**Es la elección correcta por estas razones:**

| Criterio | ¿Cumple? | Comentario |
|:---|:---:|:---|
| Ingeniería dura cuantitativa | ✅ | VRP es puro problema de optimización combinatoria |
| Año 2023-2024 | ✅ | Agosto 2023 |
| Open Access | ✅ | MDPI CC BY 4.0 |
| PRISMA completo con diagrama | ✅ | Figura 2 del paper |
| Corpus > 1,000 papers | ✅ ✅ ✅ | **10,556 papers** — el más grande de todos los candidatos |
| Papers incluidos 15-30+ | ✅ | **64 papers** — excelente para Recall |
| Ecuación booleana documentada | ✅ | En sección Methodology |
| Alineación con tu campo | ✅ | Logística, Cadena de Suministro, Ingeniería Industrial |

### Estrategia Secundaria (Opcional pero Potente): Opción 3 (VRP Humanitario, Maroof et al., 2023)

Usarla como **segundo dataset de validación** demuestra que tu pipeline no es un "one-trick pony" — funciona en diferentes sub-dominios de la ingeniería.

---

## Próximo Paso: Plan de Ataque para la Opción 1

1. **Descargar el PDF** de Liu et al. (2023) desde [DOI](https://doi.org/10.3390/su151512004)
2. **Extraer la ecuación booleana exacta** de la sección de Methodology
3. **Anotar los 64 papers incluidos** (extraer de la bibliografía los que fueron analizados)
4. **Reproducir la búsqueda en Scopus** con su mismo query + mismas fechas (2018-2022)
5. **Descargar el CSV** de ~10,000 papers
6. **Traducir sus "Criteria de Inclusión"** a un `thesis_target` denso para tu pipeline
7. **Ejecutar el pipeline en Colab** y medir: Recall@20, Recall@50, Precision@20, NDCG@20, WSS@95
8. **Ejecutar ablación** (4 configuraciones)
9. **Documentar resultados** → Núcleo de tu artículo para LACCEI / IEEE / MDPI

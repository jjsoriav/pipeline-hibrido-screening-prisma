# Hoja de Ruta Q1: Estudio de Ablación, Generalización y Análisis de Competencia

Este documento formaliza la estrategia para elevar el pipeline RAG híbrido de un nivel de "Estudio de Caso" (suficiente para conferencias como LACCEI) a una **"Propuesta Tecnológica Generalizable"**, estándar exigido por revistas internacionales Q1 (Ej. *Expert Systems with Applications*).

---

## 1. El Mito del "Sobre-entrenamiento" (Overfitting) en Zero-Shot RAG

Es crucial aclarar este concepto ante jurados estrictos:
*   **¿Sobre-entrenaste la red neuronal? NO.** Los modelos que usas (`all-mpnet-base-v2` y `ms-marco-MiniLM`) son de código abierto y sus pesos matemáticos están *congelados*. No hubo entrenamiento tradicional, por ende, el *overfitting* de Machine Learning clásico no existe en tu tesis.
*   **¿De qué te pueden acusar entonces? De "Sesgo de Dominio" (Domain Overfitting).** Un revisor podría argumentar que tu diseño metodológico (tu `thesis_target`, el límite de K=500, los umbrales del Cross-Encoder) fue hiper-calibrado empíricamente para que funcione solo con Logística y Vehículos de Ruteo (VRPTW). Si no demuestras que el sistema funciona en otras ciencias, tu metodología no es "generalizable".

---

## 2. El Estudio de Ablación (Paso 4)

El Estudio de Ablación es la herramienta matemática para demostrar que tu arquitectura no tiene componentes "de adorno". **Se ejecuta sobre tu MISMA base de datos actual (Logística VRPTW - Gold Standard de 64).**

Deberás correr tu código de Colab 4 veces, apagando componentes, para llenar esta tabla en tu paper:

| Arquitectura Evaluada | Qué se Apaga en el Código | Impacto Esperado (Hipótesis) |
| :--- | :--- | :--- |
| **Híbrido Completo (Propuesto)** | Nada (Baseline). | Máximo Recall y Precisión en el Top 50. |
| **Solo SBERT + CE** | Comentar la fase BM25. | Caída en Recall. SBERT diluye términos técnicos rígidos como acrónimos específicos ("MTO", "ALNS"). |
| **Solo BM25 + CE** | Comentar la fase SBERT. | Caída en Recall. BM25 no entiende que "Logistics Optimization" es sinónimo de "Routing". |
| **Solo BM25 + SBERT (Sin CE)**| No pasar los resultados al Cross-Encoder. | Desplome masivo de la Precisión. El Top 50 se llena de "falsos positivos" teóricos. |

> **Conclusión:** Si las 3 arquitecturas degradadas rinden peor que el pipeline completo, has demostrado la necesidad estructural de tu modelo.

---

## 3. Estrategia de Publicación Q1: Framework vs. Generalización (El Rol de SYNERGY)

Una revista Q1 exige innovación teórica y demostración empírica. La estrategia para cumplir esto sin tener que correr decenas de bases de datos desde el Día 1 se basa en separar el *Framework* de la *Escalabilidad*:

### 3.1. El Artículo Actual (Prueba de Concepto y Framework)
*   **La Innovación Teórica:** Propones tu "Taxonomía de 4 Motores Cross-Encoder" (Ingeniería, Negocios, Ciencias Sociales, Medicina) como respuesta a la "Paradoja SOTA" (un modelo excelente en biología fracasa en logística).
*   **La Validación Empírica:** Para demostrar que el *Framework* funciona, seleccionas un Caso de Estudio aplicado y real: Logística de Rutas (VRPTW). Por ende, aíslas y validas matemáticamente el motor de Ingeniería (`ms-marco-MiniLM`).
*   **¿Por qué no usar SYNERGY aquí?** Porque si usas SYNERGY desde el inicio, el paper deja de ser de Ingeniería Industrial (donde está tu fortaleza aplicada) y se convierte en un benchmark informático frío. Los revisores Q1 de Ingeniería aman ver IA resolviendo casos logísticos reales. Las otras 3 ramas de tu Framework quedan formalmente planteadas como "Trabajo Futuro".

### 3.2. El Futuro Artículo Q1 (Validación Multi-Disciplinaria SYNERGY)
Para destruir el argumento del "Sesgo de Dominio" en una futura investigación, someterás tu máquina a bases de datos de SYNERGY (que contienen datasets de múltiples disciplinas).
*   **El Experimento Definitivo:** Tomarás un Gold Standard Médico de SYNERGY y lo correrás con el motor de Ingeniería (MS MARCO) y luego con el motor Médico (BGE-M3).
*   **La Demostración:** Comprobarás empíricamente tu teoría de "Polinización Cruzada" y "Paradoja SOTA": El modelo médico destrozará a MS MARCO buscando enfermedades, pero MS MARCO destrozará al modelo médico buscando algoritmos. 
*   **Conclusión:** Este segundo paper validará los otros 3 motores de tu taxonomía y probará que tu pipeline es verdaderamente Agnóstico al Dominio.

### El Indicador Rey: WSS (Work Saved over Sampling)
El indicador universal que te exigirá una revista Q1 no es solo el Recall, es el **WSS@95 o WSS@100** (Trabajo Ahorrado sobre Muestreo).
*   **Fórmula Conceptual:** `WSS = (Total de Artículos - Artículos leídos hasta hallar el 100% de los relevantes) / Total de Artículos`.
*   **Ejemplo en tu tesis:** Había 4,712 artículos. Tu máquina solo necesitó enviar 807 al Cross-Encoder (el 17.1%). Esto significa que tu **WSS fue de aproximadamente 82.9%**. Le ahorraste a un humano leer más del 80% de la basura, sin perder la literatura principal. 

---

## 4. Historia y Análisis de la Competencia (Screening Tools)

Para publicar un Q1, debes saber contra quién compites y cuál es el estado del arte histórico.

### Origen del Problema
Históricamente, el método PRISMA obligaba a investigadores y médicos a leer manualmente miles de *Abstracts* (Fase de Screening), un proceso que tomaba meses. A mediados de la década de 2010, nació el **AI-Assisted Screening** basado en *Active Learning* (Aprendizaje Activo).

### Tus Competidores Actuales

1.  **Rayyan:** 
    *   *Historia:* Uno de los pioneros gratuitos. 
    *   *Tecnología:* Usa Support Vector Machines (SVM) y TF-IDF (antiguo).
    *   *Defecto:* Requiere que el humano empiece a etiquetar manualmente decenas de artículos para que la máquina "aprenda" qué buscar.
2.  **ASReview (Universidad de Utrecht):**
    *   *Historia:* El actual rey del *Open Source* académico. Ellos crearon el dataset SYNERGY para estandarizar las métricas WSS.
    *   *Tecnología:* Active Learning puro con Naive Bayes o Redes Neuronales superficiales.
    *   *Defecto:* Igual que Rayyan, sufre de "Arranque en Frío" (Cold Start). Necesita "Knowledge Prior" (que tú le des 5 papers buenos al inicio para que empiece a sugerir).
3.  **Covidence:**
    *   *Historia:* El estándar de oro en revisiones médicas (Cochrane).
    *   *Tecnología:* Robusto, pero altamente manual. Las funciones de IA son incipientes.
    *   *Defecto:* Es software comercial extremadamente caro, inaccesible para universidades de países en desarrollo sin convenios.
4.  **Elicit / SciSpace:**
    *   *Historia:* La nueva ola post-ChatGPT (2023-presente).
    *   *Tecnología:* Large Language Models (LLMs) acoplados a bases de datos propietarias (Semantic Scholar).
    *   *Defecto:* Cajas negras comerciales. No puedes subir tu propio CSV gigante fácilmente sin pagar, y es imposible auditar matemáticamente por qué rankean algo.

### Tu Valor Agregado vs. La Competencia (Tu "Sales Pitch" para el Paper)

A diferencia de ASReview o Rayyan, tu metodología es **Zero-Shot**. Tu pipeline **no sufre de arranque en frío** y **no requiere que el humano etiquete decenas de papers previos para entrenar al modelo**. 

Tu sistema reemplaza el "Active Learning" manual por un **Target Semántico Denso (Prompt Engineering)** acoplado a un Cross-Encoder masivo. Literalmente, desde el segundo cero, la máquina lee tus reglas y te entrega la matriz rankeada. Este enfoque "cero clics" combinado con un WSS del 80%+ es el verdadero aporte tecnológico que sustenta tu Q1.

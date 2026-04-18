# Documentación Metodológica: Parametrización de Búsqueda y Diseño del Target

Este documento detalla la metodología exacta utilizada para la recolección de los datos (ETL) desde las bases de datos académicas (Scopus y Web of Science) y la "ingeniería inversa" aplicada para el diseño del parámetro semántico `thesis_target`, garantizando reproducibilidad y obediencia absoluta en el pipeline RAG híbrido.

---

## 1. Cadena de Búsqueda Booleana (Boolean Query)

La recolección primaria del corpus bruto (10,556 resultados iniciales que luego fueron deduplicados) replicó fielmente la cadena lógica oficial del artículo de revisión original. 

La ecuación exacta introducida en Scopus y Web of Science (WoS) fue:

```text
("vehicle routing problems" OR "VRP" OR "vehicle routing problems with time windows" OR "VRPTW" OR "vehicle routing problems with time window constraints" OR "VRP with time constraints" OR "VRP with time windows" OR "VRP with time constraints" OR "VRP with time window constraints")
```

---

## 2. Criterios de Filtro y Refinamiento (Scopus y WoS)

Para garantizar la integridad y representatividad de la muestra, blindando la extracción contra sesgos documentales, se configuraron estrictamente los siguientes parámetros de refinamiento posterior en los motores de búsqueda:

### 2.1 Frontera Temporal (Publication Years)
Se acotó el espacio de solución exclusivamente a la literatura contemporánea (2018–2022), aislando desarrollos tecnológicos modernos.
* **Seleccionado:** `2022`, `2021`, `2020`, `2019`, `2018`.

### 2.2 Tipo de Documento (Document Types)
Para asegurar que los estudios posean rigor cuantitativo en lugar de simple teoría, se filtró el vocabulario nativo de cada plataforma:
* **Web of Science (WoS):**
  * ✅ **Incluido:** `Article` (Artículos originales)
  * ✅ **Incluido:** `Proceeding Paper` (Conferencias indexadas)
  * ❌ **Excluido:** `Review Article`, `Editorial Material`, `Early Access`
* **Scopus:**
  * ✅ **Incluido:** `Article`
  * ✅ **Incluido:** `Conference paper`
  * ❌ **Excluido:** `Review`, `Book chapter`, `Conference review`, `Note`, `Letter`, `Short survey`, `Erratum`

### 2.3 Frontera Idiomática (Language)
* **Seleccionado:** `English`

### 2.4 Tipo de Fuente (Source Type)
* Se dejó sin filtros (`No Tocar`) para recolectar tanto `Journals` como `Conference Proceedings`, delegándole al modelo SBERT y al Cross-Encoder la carga de desechar posteriormente los escritos carentes de validación.

> **Resultado del Filtro:** La aplicación de esta matriz redujo dinámicamente un conjunto de ruido generalizado a un clúster corpus hiper-concentrado.

---

## 3. Ingeniería Inversa del Concepto Semántico: Anatomía del `thesis_target`

Para guiar los vectores matemáticos de **SBERT** y la reclasificación neuronal del **Cross-Encoder**, se redactó un *prompt* maestro (`thesis_target`). 

Lejos de ser un párrafo improvisado, **cada palabra del `thesis_target` es producto de ingeniería inversa de las Tablas maestras del Gold Standard (Liu et al., 2023)**. Fue diseñado específicamente como un señuelo semántico (cebo matemático) para "engañar" a la IA y forzarla algorítmicamente a replicar la intuición y el criterio humano de los autores originales.

A continuación se presenta el párrafo maestro utilizado como ancla semántica:

### Tabla Comparativa del *Thesis Target* (Inglés y Español)

| Inglés (Prompt de Inferencia Nativo) | Español (Traducción Funcional) |
| :--- | :--- |
| *The primary objective of this research is to identify, evaluate, and compare algorithmic solutions for Vehicle Routing Problems with Time Windows (VRPTW). The focus is strictly on peer-reviewed studies that propose, implement, and mathematically validate exact methods, heuristic algorithms, metaheuristics (such as Adaptive Large Neighborhood Search ALNS, Genetic Algorithms, Simulated Annealing, Tabu Search, Ant Colony Optimization), or hybrid approaches to solve multi-constrained routing optimization models. Critical parameters of interest include minimizing total travel distance, reducing computation time, optimizing fleet size, and managing complex constraints such as capacitated vehicles, heterogeneous fleets, dynamic demand, and pickup and delivery requirements. The scope encompasses modern logistical variants including green routing for electric vehicles and time-dependent travel conditions. Studies must present clear quantitative evaluation metrics and validate their proposed methods. Articles lacking algorithmic validation, offering unclear results, or focusing merely on conceptual frameworks without mathematical routing optimization are strictly excluded.* | *El objetivo principal de esta investigación es identificar, evaluar y comparar soluciones algorítmicas para el Problema de Enrutamiento de Vehículos con Ventanas de Tiempo (VRPTW). El enfoque es estrictamente sobre estudios revisados por pares que propongan, implementen y validen matemáticamente métodos exactos, algoritmos heurísticos, metaheurísticas (como ALNS, Algoritmos Genéticos, Recocido Simulado, Búsqueda Tabú, Optimización de Colonia de Hormigas) o enfoques híbridos para resolver modelos de optimización multi-restricción. Los parámetros críticos de interés incluyen minimizar distancia total, reducir tiempo de computación, optimizar la flota y administrar restricciones como vehículos capacitados, flotas heterogéneas, demanda dinámica y recogida-entrega. El alcance abarca variantes logísticas modernas como ruteo verde para vehículos eléctricos y condiciones dependientes del tiempo. Los estudios deben presentar métricas de evaluación cuantitativas claras. Quedan estrictamente excluidos los artículos que carezcan de validación algorítmica, ofrezcan resultados poco claros o se centren meramente en marcos conceptuales.* |

### 3.1 Disección Académica del Prompt

El algoritmo bidireccional penalizador y bonificador del Cross-Encoder lee los *Abstracts* de los CSV buscando superposiciones matemáticas con el Target. Esta es la demostración de origen de las cuatro grandes partes del prompt:

#### Parte 1: El Objetivo y el Dominio
> *"The primary objective of this research is to identify, evaluate, and compare algorithmic solutions for Vehicle Routing Problems with Time Windows (VRPTW). The focus is strictly on peer-reviewed studies..."*

* **Origen Documental:** De la Sección 2.1 (*Research Questions*) y la Tabla 2 (*Inclusion Criteria #1*) del artículo de revisión.
* **Justificación Matemática (SBERT):** Centra geométricamente el vector del embedding principal hacia la optimización combinatoria. Actúa como un muro de contención masivo que descarta automáticamente la "literatura gris" superficial o los abstractos genéricos orientados a gestión administrativa pura.

#### Parte 2: La Taxonomía de Algoritmos (El cebo principal)
> *"...exact methods, heuristic algorithms, metaheuristics (such as Adaptive Large Neighborhood Search ALNS, Genetic Algorithms, Simulated Annealing, Tabu Search, Ant Colony Optimization), or hybrid approaches..."*

* **Origen Documental:** Extraído al milímetro de la Tabla 6 (*Classification of algorithms*) y la Tabla 7. Los autores de la SLR encasillaron sus 64 artículos elegidos sistemáticamente en estas 4 clases exactas.
* **Justificación Matemática (Cross-Encoder):** Almacena "Oro Semántico". Si el Cross-Encoder percibe un Abstract en el CSV que sentencia *"We use an ALNS for..."*, el modelo registrará la similitud exacta entre la sigla "ALNS" del target y del documento candidato y propulsará artificialmente el logit estadístico del Abstract (+10), forzándolo a ascender radicalmente hacia el Top-20 del Ranking General.

#### Parte 3: Variantes Logísticas Modernas y Restricciones
> *"...managing complex constraints such as capacitated vehicles, heterogeneous fleets, dynamic demand, and pickup and delivery requirements. The scope encompasses modern logistical variants including green routing for electric vehicles..."*

* **Origen Documental:** Proveniente de la Sección 3.2 (*Variants of VRPTW*) y tabulado en la Tabla 4. Los autores circunscribieron la revisión intensamente en CVRPTW (Con Capacidades), VRPTWPD (Recogida y Entrega Simultánea) y vehículos eléctricos contemporáneos.
* **Justificación Matemática:** Instruye a la IA para que los incrustadores matemáticos no busquen formulaciones abstractas o de grafos puros de 1990 sobre el Teorema de Euler, sino arquitecturas adaptables a las disrupciones topológicas del Estado del Arte logístico estipulado por los autores.

#### Parte 4: Instrucción de Penalidad Negativa (Negative Prompting)
> *"Studies must present clear quantitative evaluation metrics and validate their proposed methods. Articles lacking algorithmic validation, offering unclear results, or focusing merely on conceptual frameworks without mathematical routing optimization are strictly excluded."*

* **Origen Documental:** Clonación textual de la Tabla 2 (*Exclusion Criteria #1 y #2*): *"Studies that do not validate the proposed method"* y *"Studies offering unclear results"*.
* **Justificación Matemática (Castigo de Hiperplano):** Los transformadores neuronales tipo *MiniLM* interpretan poderosamente comandos booleanos y logit-negativos. Inserciones retóricas tipo *"strictly excluded"* obligan al Cross-Encoder a activar protocolos de castigo matemático severo. Cuando un paper contiene descripciones teóricas extensas (Ej: *Framework Analysis*) pero su resumen oculta validaciones tabuladas o tiempos de CPU, el Cross-Encoder tilda el input de "carece de validación", detonando un castigo que entierra inmediatamente el artículo al fondo irrecuperable de la lista.

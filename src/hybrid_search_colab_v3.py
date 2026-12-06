# ==============================================================================
# 🚀 MINI-README: ¿QUÉ HACE EXACTAMENTE ESTE SCRIPT?
# Este es un Motor de Búsqueda Académica Híbrida (Retrieve & Re-Rank). Su misión es
# ingerir miles de exportaciones masivas sucias (CSVs de Scopus/EBSCO, TXTs y XLS de WoS), limpiarlas,
# y usar Inteligencia Artificial (BM25 + SBERT + Cross-Encoders) para leer los
# resúmenes (abstracts) y rankear exclusivamente los papers más útiles para tu tesis,
# ahorrándote muchísimas horas de lectura humana e identificando la literatura exacta que buscas.
# ==============================================================================

# ==============================================================================
# 🚨 PASO 0: CAMBIO DE ENTORNO A GPU Y PREPARACIÓN DEL SCRIPT (¡LEER ANTES DE EJECUTAR!)
# ==============================================================================
# 1. ENTORNO GPU: Antes de presionar cualquier botón de "Play", debes activar la GPU:
#    - Ve al menú superior de Colab -> "Entorno de ejecución".
#    - Clic en "Cambiar tipo de entorno de ejecución".
#    - En "Acelerador de hardware", selecciona "T4 GPU" (o similar) y dale a Guardar.
#    (Si omites esto, el escaneo profundo tardará horas en lugar de segundos).
#
# 2. CONFIGURACIÓN (BLOQUE 2): No corras el código ciegamente. Baja en este mismo
#    texto hasta encontrar el "BLOQUE 2: CONFIGURACIÓN DEL TARGET" y reemplaza el
#    texto que está entre las comillas triples en la variable `thesis_target`.
#    Utiliza a ChatGPT o Claude para obtener el mejor 'thesis_target' posible
#    tal como se indica abajo.
#
# 3. CAPACIDAD: Puedes subir tantos archivos (CSV, TXT, XLS) como quieras sin miedo.
#    La VRAM de la T4 NO es el cuello de botella (el pipeline usa <8% de los 14.6GB).
#    El límite real es el tiempo de sesión de Colab (~90 min de inactividad).
#    Recomendación: hasta ~50,000 artículos con MPNet (~19 min) o ~20,000 con Nomic (~31 min).
#    Si la GPU se queda sin memoria (OOM), el sistema reduce el batch automáticamente.
#    Para CSVs grandes (>30MB), arrastra el archivo al panel lateral de Colab
#    en vez de usar el botón de subida (es más rápido y estable).
#
# 4. FORMATO: Exporta tus resultados de Scopus, EBSCO, Web of Science, etc.
#    en formato CSV, TXT (tab-separated de WOS) o XLS (Excel clásico de WOS).
#    Otros formatos (.ris, .bib) NO son compatibles.
#
# 5. [v2.2] SI USAS OPENALEX:
#    A) FILTROS PRE-EXPORT (en panel lateral de OpenAlex, antes de descargar):
#       - Type: Article, Review-article (excluye books/editoriales)
#       - Has abstract: True (excluye papers sin abstract)
#       - Year: tu rango (ej: 2015-2025)
#       - Language: en, es (idiomas que lees)
#       - Retracted: False (excluye papers retractados)
#    B) COLUMNAS A SELECCIONAR PARA EXPORTAR (solo estas, son las que el pipeline usa):
#       1. Title         (→ corpus_text, CRÍTICO para SBERT)
#       2. Abstract      (→ corpus_text, CRÍTICO para SBERT)
#       3. Author        (→ tabla Pódium)
#       4. Year          (→ filtros y KPI cards)
#       5. DOI           (→ enriquecimiento Unpaywall y link clicable)
#       6. Topic         (→ all_keywords, alimenta SBERT)
#       7. Concept       (→ all_keywords, alimenta SBERT)
#       8. Subfield      (→ all_keywords, alimenta SBERT)
#       9. Field         (→ all_keywords, alimenta SBERT)
#      10. Domain        (→ all_keywords, alimenta SBERT)
#      11. Keyword       (→ all_keywords, alimenta SBERT si el autor las declaró)
#      12. PDF-linked    (opcional, → URL PDF inicial antes de Unpaywall)
#    El pipeline detectará automáticamente estas columnas. NO afecta a Scopus/WoS/EBSCO.
#
# 6. [v2.2] FUENTES GRATUITAS RECOMENDADAS (si no tienes acceso a Scopus/WoS/EBSCO):
#    - OpenAlex (openalex.org): 250M+ papers, gratis, sin login. Export CSV con 12 columnas (ver punto 5).
#    - Lens.org (lens.org): 225M+ papers, cuenta académica gratis, export CSV hasta 50,000 registros.
#    - Europe PMC (europepmc.org): 48M+ papers biomédicos, gratis, export CSV hasta 50,000 registros.
#    - El pipeline detecta automáticamente la fuente y normaliza las columnas.
# ==============================================================================

# ==============================================================================
# 🚀 SISTEMA DE BÚSQUEDA "STATE OF THE ART" (RETRIEVE & RE-RANK)
# ==============================================================================
# BLOQUE 1: INSTALACIÓN DE DEPENDENCIAS E IMPORTACIONES
# ==============================================================================
# [v2.2 NUEVO] start_time_global ANTES del pip install para medir tiempo total real
import time
start_time_global = time.time()

# [v2.2 NUEVO] hf_transfer: acelera descargas de HuggingFace 5-10x (MPNet, Cross-Encoder)
!pip install -q sentence-transformers pandas numpy rank_bm25 itables tqdm openpyxl xlrd wordcloud hf_transfer

# [v2.2 NUEVO] Activar hf_transfer para descargas HF aceleradas
import os
os.environ['HF_HUB_ENABLE_HF_TRANSFER'] = '1'
os.environ['HF_HUB_DOWNLOAD_TIMEOUT'] = '60'

# [v2.3] Timestamp maestro de Perú (UTC-5) — usado por PDFs, PRISMA y Excel
from datetime import datetime, timezone, timedelta
PERU_TZ = timezone(timedelta(hours=-5))
now_peru = datetime.now(PERU_TZ)

import pandas as pd
import numpy as np
import io
import re
import glob

# [v2.3] Patrones Regex precompilados (optimización de CPU en bucles)
_RE_WORD = re.compile(r'\w+')
_RE_WORDS_3PLUS = re.compile(r'[a-zA-Z]{3,}')
_RE_WORDS_4PLUS = re.compile(r'[a-zA-Z]{4,}')
_RE_YEAR = re.compile(r'\b(19\d{2}|20\d{2})\b')

import torch
from google.colab import files
from sentence_transformers import SentenceTransformer, CrossEncoder, util
from rank_bm25 import BM25Okapi
from IPython.display import display, HTML
from itables import init_notebook_mode, show
from tqdm.auto import tqdm

init_notebook_mode(all_interactive=True)

# --- VERIFICACIÓN DE GPU ---
if torch.cuda.is_available():
    gpu_name = torch.cuda.get_device_name(0)
    gpu_mem = torch.cuda.get_device_properties(0).total_memory / 1024**3
    print(f"✅ GPU DETECTADA: {gpu_name} ({gpu_mem:.1f} GB VRAM)")
    print("   Tiempos verificados en T4: MPNet ~8 min / Nomic ~31 min para 20,000 artículos.")
else:
    print("⚠️⚠️⚠️ NO SE DETECTÓ GPU ⚠️⚠️⚠️")
    print("Estás ejecutando en CPU. El Paso 2 (SBERT) será ~50x más lento.")
    print("Para activar GPU: Menú → Entorno de ejecución → Cambiar tipo → T4 GPU")
    print("Sin GPU: 5,000 artículos tardarán ~15-25 minutos en vez de ~15 segundos.")

# Helper UI: Banners Modernos (B2B Premium Style)
def print_banner(text, color="#1E40AF", icon="🚀"):
    # {color}1A inyecta el fondo pastel dinámicamente con ~10% de opacidad del propio color
    display(HTML(f"""
    <div style="background-color: {color}1A; border-left: 4px solid {color}; padding: 16px 20px; border-radius: 8px; font-family: inherit; margin: 20px 0 10px 0; display: flex; align-items: center; gap: 12px;">
        <span style="font-size: 1.4em; filter: drop-shadow(0 2px 4px rgba(0,0,0,0.1));">{icon}</span>
        <h3 style="margin: 0; color: {color}; font-size: 15px; font-weight: 600; letter-spacing: 0.02em;">{text}</h3>
    </div>
    """))

# ==============================================================================
# BLOQUE 2: CONFIGURACIÓN DEL TARGET DE INVESTIGACIÓN (Tesis)
# ==============================================================================
# 🚨🚨🚨 INSTRUCCIÓN CRÍTICA DE MÁXIMA IMPORTANCIA 🚨🚨🚨
# El 'thesis_target' es el ALMA de este sistema. Si este texto es malo, los resultados serán mediocres.
# NO redactes esto a mano como si fuera Google. Sigue ESTRICTAMENTE estas reglas:
#
# REGLA 1: LONGITUD ÓPTIMA (100-250 palabras)
# - MPNet truncará a 384 tokens (~300 palabras). Si excedes, juzgará a ciegas.
# - Si es muy corto (<50 palabras), pierdes potencial de encontrar sinónimos.
# - Punto dulce: ~150 palabras densas.
#
# REGLA 2: ESTRUCTURA DE 4 SEGMENTOS (validada empíricamente)
# El thesis_target debe contener 4 segmentos funcionales con propósito matemático específico:
#   (a) DOMINIO Y OBJETIVO: "identify, evaluate, compare..." + tu área exacta.
#       → Centra el vector SBERT, descarta temas genéricos no relacionados.
#   (b) TAXONOMÍA DE MÉTODOS: lista siglas exactas (ej: ALNS, EOQ, MTO, ROP, (R,s,S)).
#       → BM25 las captura como "oro semántico". El Cross-Encoder bonifica papers que las mencionan.
#   (c) VARIANTES Y CONTEXTO: parámetros de interés, restricciones, variables medibles.
#       → Instruye a los modelos para priorizar formulaciones modernas sobre trabajos puramente teóricos.
#   (d) CLÁUSULA NEGATIVA (negative prompting): "Articles lacking X... are strictly excluded".
#       → Activa el castigo logarítmico del Cross-Encoder: papers sin validación reciben logits negativos.
#
# REGLA 3: DENSIDAD TÉCNICA (Evita la Dilución BM25)
# Cero palabras de relleno ("En esta tesis quiero...", "La historia de...").
# Solo: variables medibles, nombres de metodologías, técnicas exactas, contexto industrial.
#
# REGLA 4: IDIOMA INGLÉS
# SBERT y Cross-Encoder están pre-entrenados predominantemente en inglés.
# Abstracts en español existen pero los modelos los evalúan con menor precisión.
#
# 🤖 PROMPT RECOMENDADO (copia y pega en ChatGPT/Claude/Gemini con tu protocolo de tesis):
# "Actúa como un ingeniero en Recuperación de Información (IR) y experto en NLP.
# Lee mi protocolo de investigación o tesis y redacta un ÚNICO párrafo denso (entre 100 y 150 palabras, en inglés)
# que sirva como ancla semántica ('thesis target') para un pipeline de Recuperación de Información compuesto por
# tres modelos (BM25 léxico, SBERT semántico y Cross-Encoder neuronal).
#
# El párrafo debe tener una altísima densidad técnica y estructurarse obligatoriamente en 4 segmentos:
# 1. Dominio y Objetivo: Define el área exacta y el objetivo de la investigación. (Centra el vector SBERT).
# 2. Taxonomía de Métodos: Lista siglas, algoritmos o metodologías exactas (ej: ALNS, RCT, ANOVA, EOQ).
#    (BM25 captura estas siglas como 'oro semántico' para recuperar papers exactos).
# 3. Variantes y Contexto: Menciona parámetros de interés, variables medibles, restricciones industriales/clinicas.
#    (Instruye a los modelos para priorizar formulaciones modernas y aplicadas).
# 4. Cláusula Negativa: Especifica qué artículos deben ser excluidos (ej: "Articles lacking quantitative
#    validation are strictly excluded"). (El Cross-Encoder castiga con logits negativos a los papers que cumplen esto).
#
# Omita introducciones triviales, contexto histórico o relleno. Ve directo a algoritmos, métricas,
# metodologías y objetivos de optimización."
# ==============================================================================
# @markdown ### 🎯 Thesis Target (Pega aquí tu párrafo de investigación en inglés)
# @markdown ⚠️ **LEE EL BLOQUE 2 EN EL CÓDIGO (OBLIGATORIO)** ⚠️
# @markdown El texto que pegues aquí decide el éxito o fracaso del pipeline. Sigue las instrucciones del BLOQUE 2.
# @markdown Estructura de 4 segmentos: Dominio + Taxonomía + Variantes + Cláusula negativa.
# @markdown No uses comillas. Solo pega el texto plano. El sistema lo leerá automáticamente.
thesis_target = "The primary objective of this research is to identify, evaluate, and compare algorithmic solutions for Vehicle Routing Problems with Time Windows (VRPTW). The focus is strictly on peer-reviewed studies that propose, implement, and mathematically validate exact methods, heuristic algorithms, metaheuristics (such as Adaptive Large Neighborhood Search ALNS, Genetic Algorithms, Simulated Annealing, Tabu Search, Ant Colony Optimization), or hybrid approaches to solve multi-constrained routing optimization models. Critical parameters of interest include minimizing total travel distance, reducing computation time, optimizing fleet size, and managing complex constraints such as capacitated vehicles, heterogeneous fleets, dynamic demand, and pickup and delivery requirements. The scope encompasses modern logistical variants including green routing for electric vehicles and time-dependent travel conditions. Studies must present clear quantitative evaluation metrics and validate their proposed methods. Articles lacking algorithmic validation, offering unclear results, or focusing merely on conceptual frameworks without mathematical routing optimization are strictly excluded."  # @param {type:"string"}

# @markdown ---
# @markdown ### 📝 Asistente de thesis_target (opcional)
# @markdown Marca para mostrar formulario guía al ejecutar. No traduce. Escribes en inglés.
usar_asistente_target = False  # @param {type:"boolean"}

# ==============================================================================
# [v2.4] BLOQUE 2.4: ASISTENTE DE thesis_target (formulario opcional)
# Aparece solo si el usuario marca usar_asistente_target = True
# NO traduce, NO valida, NO bloquea. Solo guía estructuralmente.
# ==============================================================================
if usar_asistente_target:
    import ipywidgets as widgets
    from IPython.display import display as _display_widgets, clear_output as _clear_output

    print_banner("Asistente de thesis_target (guía estructural)", color="#7C3AED", icon="📝")
    display(HTML("""
    <div style="background:#FAF5FF; border-left:4px solid #7C3AED; padding:12px 16px; border-radius:6px; margin:8px 0; font-size:12px;">
      <b>[v2.4] Asistente de thesis_target:</b> Llena los 5 campos en inglés. El sistema los concatenará
      automáticamente en el thesis_target de arriba. <b>NO traduce</b>: tú escribes en inglés.
      Esto es solo una guía estructural. Puedes editar el resultado final manualmente.
    </div>
    """))

    # 4 campos del formulario = 4 segmentos validados empíricamente (REGLA 2 Bloque 2)
    # (a) Dominio y objetivo, (b) Taxonomía de métodos, (c) Variantes y contexto, (d) Cláusula negativa
    _campo_dominio = widgets.Textarea(
        placeholder='(a) DOMINIO Y OBJETIVO (en inglés):\ne.g.: Identify and evaluate inventory management in metalworking SMEs under Make-To-Order production. Reduce urgent purchases and rush deliveries.',
        description='Dominio:',
        layout=widgets.Layout(width='90%', height='60px')
    )
    _campo_metodos = widgets.Text(
        placeholder='(b) TAXONOMÍA DE MÉTODOS (en inglés, siglas exactas):\ne.g.: ALNS, EOQ, MTO, (R,s,S), discrete event simulation',
        description='Métodos:',
        layout=widgets.Layout(width='90%')
    )
    _campo_contexto = widgets.Textarea(
        placeholder='(c) VARIANTES Y CONTEXTO (en inglés):\ne.g.: Stochastic demand, custom manufacturing, aluminum profiles, glass. Variables: safety stock, reorder point, stockout cost, overstock, supply chain optimization.',
        description='Contexto:',
        layout=widgets.Layout(width='90%', height='60px')
    )
    _campo_exclusiones = widgets.Text(
        placeholder='(d) CLÁUSULA NEGATIVA (en inglés):\ne.g.: Articles lacking quantitative validation or empirical case studies are strictly excluded',
        description='Exclusión:',
        layout=widgets.Layout(width='90%')
    )

    _output_asistente = widgets.Output()
    _boton_generar = widgets.Button(
        description='Concatenar en thesis_target',
        button_style='primary',
        icon='check'
    )
    _boton_limpiar = widgets.Button(
        description='Limpiar campos',
        button_style='warning',
        icon='trash'
    )
    _boton_cancelar = widgets.Button(
        description='Cancelar (usar target actual)',
        button_style='danger',
        icon='times'
    )

    def _generar_target(b):
        with _output_asistente:
            _clear_output()
            # Concatenar los 4 segmentos en orden (a)(b)(c)(d)
            partes = []
            if _campo_dominio.value.strip():
                partes.append(_campo_dominio.value.strip())
            if _campo_metodos.value.strip():
                partes.append(f"Consider {_campo_metodos.value.strip()}.")
            if _campo_contexto.value.strip():
                partes.append(_campo_contexto.value.strip())
            if _campo_exclusiones.value.strip():
                partes.append(_campo_exclusiones.value.strip())

            if partes:
                _target_generado = ' '.join(partes)
                # Actualizar la variable global thesis_target
                globals()['thesis_target'] = _target_generado
                print(f"✅ thesis_target actualizado ({len(_target_generado.split())} palabras):")
                print()
                print(_target_generado)
                print()
                print("💡 Puedes editarlo manualmente arriba si necesitas afinar.")
            else:
                print("⚠️ Llena al menos un campo para generar el thesis_target.")

    def _limpiar_campos(b):
        _campo_dominio.value = ''
        _campo_metodos.value = ''
        _campo_contexto.value = ''
        _campo_exclusiones.value = ''
        with _output_asistente:
            _clear_output()
            print(" Campos limpiados.")

    def _cancelar_asistente(b):
        with _output_asistente:
            _clear_output()
            print("❌ Asistente cancelado. Se mantiene el thesis_target actual.")
            print()
            print(f"   thesis_target en uso ({len(thesis_target.split())} palabras):")
            print(f"   {thesis_target[:200]}...")

    _boton_generar.on_click(_generar_target)
    _boton_limpiar.on_click(_limpiar_campos)
    _boton_cancelar.on_click(_cancelar_asistente)

    # Mostrar formulario
    _display_widgets(widgets.VBox([
        widgets.HTML("<b>Llena los 4 segmentos en inglés (NO traduce, solo guía):</b>"),
        widgets.HTML("<small>(a) Dominio y objetivo → centra el vector SBERT</small>"),
        _campo_dominio,
        widgets.HTML("<small>(b) Taxonomía de métodos → BM25 captura siglas exactas</small>"),
        _campo_metodos,
        widgets.HTML("<small>(c) Variantes y contexto → prioriza formulaciones modernas</small>"),
        _campo_contexto,
        widgets.HTML("<small>(d) Cláusula negativa → castiga papers irrelevantes en Cross-Encoder</small>"),
        _campo_exclusiones,
        widgets.HBox([_boton_generar, _boton_limpiar, _boton_cancelar]),
        _output_asistente
    ]))
    print()
    print("   ⚠️ Si NO presionas 'Concatenar en thesis_target', el thesis_target original se mantiene.")
    print()

# ==============================================================================

# ==============================================================================
# BLOQUE 2.5: SELECTOR CENTRAL DE INTELIGENCIA Y PARÁMETROS (v3.0 UI/UX Edition)
# ==============================================================================
# @markdown ---
# @markdown ### 🧠 1. Selección de Inteligencia y Modelos (Retrieve & Re-Rank)
# @markdown Elige tu disciplina para auto-configurar la combinación óptima de modelos.
perfil_disciplina = "⚙️ Ingeniería y Operaciones (ms-marco + MPNet)" # @param ["⚙️ Ingeniería y Operaciones (ms-marco + MPNet)", "💼 Negocios y Mercado (mxbai + MPNet)", "🧠 Ciencias Sociales (bge-base + MPNet)", "⚕️ Medicina y Salud (bge-v2-m3 + Nomic)", "🛠️ Configuración Manual (definir abajo)"]
top_k_retrieval = 100 # @param [100, 300, 500] {type:"raw"}

# @markdown *Modelos Manuales (se aplican solo si seleccionaste "🛠️ Configuración Manual" arriba):*
manual_biencoder = "all-mpnet-base-v2 (ESTÁNDAR | 384 tokens | Máxima Estabilidad)" # @param ["all-mpnet-base-v2 (ESTÁNDAR | 384 tokens | Máxima Estabilidad)", "nomic-ai/nomic-embed-text-v1.5 (CONTEXTO EXTENDIDO | 8192 tokens | Abstracts Largos)"]
manual_crossencoder = "cross-encoder/ms-marco-MiniLM-L-6-v2 (~2s | INGENIERÍA | Algoritmos y Operaciones Exactas)" # @param ["cross-encoder/ms-marco-MiniLM-L-6-v2 (~2s | INGENIERÍA | Algoritmos y Operaciones Exactas)", "mixedbread-ai/mxbai-rerank-large-v1 (~20s | NEGOCIOS | Administración y Mercado)", "BAAI/bge-reranker-base (~15s | CIENCIAS SOCIALES | Letras y Conceptos)", "BAAI/bge-reranker-v2-m3 (~30s | MEDICINA | Abstracción Clínica)"]

# ==============================================================================
# 📚 TAXONOMÍA DE ARQUITECTURAS MULTI-DISCIPLINARES (DOCUMENTACIÓN COMPLETA)
# El sistema cuenta con un selector de cuádruple arquitectura iterativa:
# [1] ⚙️ INGENIERÍA (ms-marco) • Especialidad: Alta coincidencia operativa ("Buscador Avanzado").
#     Implacable buscando ecuaciones exactas y operaciones explícitas (Ej. EOQ, Odoo).
#     Uso Obligatorio: Tesis correlacionales clásicas donde la presencia de la Variable Exacta dictamina la utilidad del paper.
# [2] 💼 NEGOCIOS (mxbai-large) • Especialidad: Adaptabilidad semántica general.
#     Interpola increíblemente bien conceptos abstractos con lenguaje corporativo y de startups.
# [3] 🧠 CIENCIAS SOCIALES (bge-base) • Especialidad: Densidad cualitativa media.
#     Destaca ante tesis que evalúan dinámicas abstractas mitigando el sobre-peso numérico y literal.
# [4] ⚕️ MEDICINA (bge-v2-m3) • Especialidad: Máxima asociación semántica mundial.
#     Logra relacionar un cuadro general asumiendo contextos complejísimos. No usar para variables matemáticas exactas.
#
# 💡 CONCEPTOS CRÍTICOS (¡Leer para evitar destruir tus resultados!)
# 1. La Paradoja de la IA (Analogía de la Ferretería):
#    Existe el falso mito de que el modelo "más avanzado o complejo" siempre es mejor.
#    Si le pides a Ingeniería un "Tornillo de 5mm", te traerá exactamente un clavo de esa medida (Rígido).
#    Si se lo pides al modelo más Abstracto, la IA interpretará tu necesidad de "unir bloques"
#    y podría traerte "Pegamento Termoplástico". Por tanto, en tesis de Ingeniería, usar el modelo más complejo
#    destruye el resultado matemático al inundarlo de filosofías (ej. Lean, JIT), perdiendo la ecuación literal.
# 2. Polinización Cruzada:
#    Elija la red según el comportamiento que desee en su embudo, no estrictamente por su carrera.
#    Un Administrador buscando metodologías matemáticas estrictas usará Ingeniería.
#    Un Ingeniero investigando el estrés psicológico de sus obreros usará Ciencias Sociales.
#
# 🔬 MOTOR SEMÁNTICO (Bi-Encoder / Fase 2)
# [A] 📐 ESTÁNDAR (MPNet): 384 tokens (~250 palabras). El modelo de embeddings más descargado del mundo (~29M/mes).
#     Máxima estabilidad y velocidad. Ideal para la mayoría de búsquedas en campos con terminología estandarizada.
# [B] 📏 CONTEXTO EXTENDIDO (Nomic v1.5): 8,192 tokens (21x más). Mismo tamaño de modelo (137M vs 110M),
#     mismas dimensiones (768). Útil si los abstracts de tu campo son muy largos o usan terminología difusa.
# ==============================================================================

# @markdown ---
# @markdown ### 📦 2. Perfil de Exportación y Entregables
# @markdown Selecciona el conjunto de archivos que deseas generar al finalizar.
perfil_exportacion = "📦 Tesis Completa (Excel + Metadata + Hoja Screening Manual PRISMA)" # @param ["📦 Tesis Completa (Excel + Metadata + Hoja Screening Manual PRISMA)", "📊 Revisión Sistemática (Excel + Screening + Diagrama PRISMA)", "📚 Gestores Bibliográficos (+ BibTeX + RIS para Zotero / Mendeley)", "🤖 Active Learning (+ ASReview + Seed Pack)", "📄 Básico Rápido (Solo Excel)", "🛠️ Personalizado (definir casillas abajo)"]
export_top_n = "Todo" # @param ["Todo", "Top-10", "Top-20", "Top-50", "Top-100", "Top-200", "Solo con PDF", "Solo BM25+SBERT ambos"]

# @markdown *Casillas Manuales de Exportación (solo aplican si seleccionaste "🛠️ Personalizado" arriba):*
manual_excel = True # @param {type:"boolean"}
manual_csv = False # @param {type:"boolean"}
manual_metadata = True # @param {type:"boolean"}
manual_screening = True # @param {type:"boolean"}
manual_bibtex = False # @param {type:"boolean"}
manual_ris = False # @param {type:"boolean"}
manual_asreview = False # @param {type:"boolean"}
manual_seed_pack = False # @param {type:"boolean"}

# @markdown ---
# @markdown ### 🔓 3. PDFs y Enlaces (Unpaywall)
# @markdown Búsqueda legal de PDFs full-text vía API Unpaywall (gratis, solo envía DOIs).
enriquecer_unpaywall = True # @param {type:"boolean"}
descargar_pdfs_automatico = False # @param {type:"boolean"}
top_n_unpaywall = 50 # @param [20, 50, 100] {type:"raw"}
email_unpaywall = "investigador@gmail.com" # @param {type:"string"}

# @markdown ---
# @markdown ### 📊 4. Visualizaciones, Archivos y Ajustes Avanzados
archivos_ya_en_panel = True # @param {type:"boolean"}
mostrar_busqueda_interactiva = True # @param {type:"boolean"}
mostrar_wordcloud = True # @param {type:"boolean"}
mostrar_auditoria_calidad = True # @param {type:"boolean"}
mostrar_diagrama_prisma = False # @param {type:"boolean"}
usar_cache_embeddings = True # @param {type:"boolean"}
concurrent_downloads = 4 # @param [2, 4, 8] {type:"raw"}
n_custom_screening = 100 # @param {type:"integer"}

# ==============================================================================
# RESOLUCIÓN DE PRESETS Y ASIGNACIÓN DE VARIABLES (100% COMPATIBILIDAD)
# ==============================================================================
if "Ingeniería" in perfil_disciplina:
    modelo_biencoder = "all-mpnet-base-v2 (ESTÁNDAR | 384 tokens | Máxima Estabilidad)"
    modelo_ranking = "cross-encoder/ms-marco-MiniLM-L-6-v2 (~2s | INGENIERÍA | Algoritmos y Operaciones Exactas)"
    disciplina_activa = "Ingeniería & Operaciones"
elif "Negocios" in perfil_disciplina:
    modelo_biencoder = "all-mpnet-base-v2 (ESTÁNDAR | 384 tokens | Máxima Estabilidad)"
    modelo_ranking = "mixedbread-ai/mxbai-rerank-large-v1 (~20s | NEGOCIOS | Administración y Mercado)"
    disciplina_activa = "Negocios & Mercado"
elif "Ciencias Sociales" in perfil_disciplina:
    modelo_biencoder = "all-mpnet-base-v2 (ESTÁNDAR | 384 tokens | Máxima Estabilidad)"
    modelo_ranking = "BAAI/bge-reranker-base (~15s | CIENCIAS SOCIALES | Letras y Conceptos)"
    disciplina_activa = "Ciencias Sociales"
elif "Medicina" in perfil_disciplina:
    modelo_biencoder = "nomic-ai/nomic-embed-text-v1.5 (CONTEXTO EXTENDIDO | 8192 tokens | Abstracts Largos)"
    modelo_ranking = "BAAI/bge-reranker-v2-m3 (~30s | MEDICINA | Abstracción Clínica)"
    disciplina_activa = "Medicina & Salud Clínica"
else:
    modelo_biencoder = manual_biencoder
    modelo_ranking = manual_crossencoder
    disciplina_activa = "Personalizada"

if "Tesis Completa" in perfil_exportacion:
    exportar_excel, exportar_csv = True, False
    agregar_hoja_metadata, agregar_hoja_screening = True, True
    exportar_bibtex, exportar_ris = False, False
    exportar_asreview, exportar_seed_pack = False, False
elif "Revisión Sistemática" in perfil_exportacion:
    exportar_excel, exportar_csv = True, False
    agregar_hoja_metadata, agregar_hoja_screening = True, True
    exportar_bibtex, exportar_ris = False, False
    exportar_asreview, exportar_seed_pack = False, False
    mostrar_diagrama_prisma = True
elif "Gestores Bibliográficos" in perfil_exportacion:
    exportar_excel, exportar_csv = True, False
    agregar_hoja_metadata, agregar_hoja_screening = True, True
    exportar_bibtex, exportar_ris = True, True
    exportar_asreview, exportar_seed_pack = False, False
elif "Active Learning" in perfil_exportacion:
    exportar_excel, exportar_csv = True, False
    agregar_hoja_metadata, agregar_hoja_screening = True, True
    exportar_bibtex, exportar_ris = False, False
    exportar_asreview, exportar_seed_pack = True, True
elif "Básico Rápido" in perfil_exportacion:
    exportar_excel, exportar_csv = True, False
    agregar_hoja_metadata, agregar_hoja_screening = False, False
    exportar_bibtex, exportar_ris = False, False
    exportar_asreview, exportar_seed_pack = False, False
else:
    exportar_excel, exportar_csv = manual_excel, manual_csv
    agregar_hoja_metadata, agregar_hoja_screening = manual_metadata, manual_screening
    exportar_bibtex, exportar_ris = manual_bibtex, manual_ris
    exportar_asreview, exportar_seed_pack = manual_asreview, manual_seed_pack

# Derivar IDs limpios de modelos para SentenceTransformers y HuggingFace
biencoder_id = modelo_biencoder.split(" ")[0]
modelo_elegido_id = modelo_ranking.split(" ")[0]

# ==============================================================================
# HUD EJECUTIVO & CENTRO DE CONOCIMIENTO (DIVULGACIÓN PROGRESIVA)
# ==============================================================================
target_palabras = len(thesis_target.split())
target_badge = f"{target_palabras} palabras"
target_color = "#059669" if 100 <= target_palabras <= 250 else "#D97706"

salidas_activas = []
if exportar_excel: salidas_activas.append("Excel")
if agregar_hoja_metadata: salidas_activas.append("Metadata")
if agregar_hoja_screening: salidas_activas.append("Screening Manual (17 col)")
if exportar_bibtex: salidas_activas.append("BibTeX")
if exportar_ris: salidas_activas.append("RIS")
if exportar_asreview: salidas_activas.append("ASReview")
if exportar_seed_pack: salidas_activas.append("Seed Pack")
if enriquecer_unpaywall: salidas_activas.append(f"Unpaywall Top-{top_n_unpaywall}")
if descargar_pdfs_automatico: salidas_activas.append("Descarga PDFs (ZIP)")

salidas_str = " &bull; ".join(salidas_activas)

display(HTML(f"""
<div style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; margin: 16px 0; color: #1E293B;">
  <div style="background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 12px; padding: 18px; box-shadow: 0 2px 4px rgba(0,0,0,0.04); margin-bottom: 16px;">
    <div style="display: flex; align-items: center; justify-content: space-between; border-bottom: 1px solid #F1F5F9; padding-bottom: 12px; margin-bottom: 14px;">
      <div style="display: flex; align-items: center; gap: 8px;">
        <span style="font-size: 20px;">🎛️</span>
        <strong style="font-size: 15px; color: #0F172A;">ESTADO DE LA CONFIGURACIÓN ACTIVA</strong>
      </div>
      <span style="background: #EFF6FF; color: #1D4ED8; font-size: 12px; font-weight: 600; padding: 4px 10px; border-radius: 6px; border: 1px solid #DBEAFE;">
        Perfil: {disciplina_activa}
      </span>
    </div>
    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; font-size: 12.5px;">
      <div style="background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 8px; padding: 10px 12px;">
        <div style="color: #64748B; font-weight: 500; margin-bottom: 4px;">🎯 Thesis Target</div>
        <div style="font-weight: 600; color: {target_color}; display: flex; align-items: center; gap: 6px;">
          <span>{target_badge}</span>
          <span style="font-size: 11px; font-weight: normal; color: #64748B;">({'Óptimo' if 100 <= target_palabras <= 250 else 'Revisar longitud'})</span>
        </div>
      </div>
      <div style="background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 8px; padding: 10px 12px;">
        <div style="color: #64748B; font-weight: 500; margin-bottom: 4px;">🧠 Modelos Seleccionados</div>
        <div style="font-weight: 600; color: #0F172A; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">
          {biencoder_id} + {modelo_elegido_id.split('/')[-1]}
        </div>
      </div>
      <div style="background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 8px; padding: 10px 12px;">
        <div style="color: #64748B; font-weight: 500; margin-bottom: 4px;">⚙️ Filtro K por Fase</div>
        <div style="font-weight: 600; color: #0F172A;">
          Top-{top_k_retrieval} candidatos (Pool hasta {top_k_retrieval*2})
        </div>
      </div>
      <div style="background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 8px; padding: 10px 12px;">
        <div style="color: #64748B; font-weight: 500; margin-bottom: 4px;">📦 Paquete de Salidas</div>
        <div style="font-size: 11.5px; color: #334155; line-height: 1.3;">
          {salidas_str}
        </div>
      </div>
    </div>
  </div>

  <details style="background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 10px; padding: 12px 16px; margin-bottom: 10px; box-shadow: 0 1px 2px rgba(0,0,0,0.03);">
    <summary style="cursor: pointer; font-weight: 600; font-size: 13.5px; color: #1E40AF; display: flex; align-items: center; justify-content: space-between; user-select: none;">
      <span>📚 Consultar Taxonomía de Modelos & Analogía de la Ferretería</span>
      <span style="font-size: 11px; background: #DBEAFE; color: #1E40AF; padding: 3px 8px; border-radius: 12px;">Haz clic para ver</span>
    </summary>
    <div style="margin-top: 14px; font-size: 12.5px; line-height: 1.6; color: #334155; border-top: 1px solid #F1F5F9; padding-top: 12px;">
      <p><b>[1] ⚙️ INGENIERÍA (ms-marco):</b> Alta coincidencia operativa. Implacable buscando ecuaciones exactas y operaciones explícitas (Ej. EOQ, Odoo). Uso Obligatorio en tesis correlacionales clásicas donde la Variable Exacta dictamina la utilidad del paper.<br>
      <b>[2] 💼 NEGOCIOS (mxbai-large):</b> Adaptabilidad semántica general. Interpola conceptos abstractos con lenguaje corporativo.<br>
      <b>[3] 🧠 CIENCIAS SOCIALES (bge-base):</b> Densidad cualitativa media. Evalúa dinámicas abstractas mitigando el sobre-peso numérico.<br>
      <b>[4] ⚕️ MEDICINA (bge-v2-m3):</b> Máxima asociación semántica mundial. Asume contextos complejísimos. No usar para variables matemáticas exactas.</p>
      <div style="background: #FFFBEB; border-left: 3px solid #F59E0B; padding: 10px 14px; border-radius: 4px; margin: 10px 0;">
        <strong style="color: #92400E;">💡 La Paradoja de la IA (Analogía de la Ferretería):</strong><br>
        Existe el mito de que el modelo más complejo siempre es mejor. Si le pides a Ingeniería un "Tornillo de 5mm", te traerá exactamente un clavo de esa medida (Rígido). Si se lo pides al modelo más Abstracto, la IA interpretará tu necesidad de "unir bloques" y podría traerte "Pegamento Termoplástico". Por tanto, en tesis de Ingeniería, usar el modelo más complejo destruye el resultado matemático al inundarlo de filosofías (ej. Lean, JIT), perdiendo la ecuación literal.
      </div>
    </div>
  </details>
</div>
"""))
# BLOQUE 3: ETL UNIVERSAL Y RESILIENTE (Limpieza de archivos académicos)
# ==============================================================================
# [v2.0 NUEVO] Función de detección automática de fuente por heurística de columnas.
# No modifica el DataFrame; solo imprime informativamente qué fuente se detectó.
# ==============================================================================
def _detectar_fuente_v2(df_temp):
    """
    Detecta la fuente académica de un DataFrame analizando los nombres de columnas.
    Heurística basada en columnas 'signature' únicas de cada plataforma.

    Args:
        df_temp: DataFrame con columnas ya lowerizadas.

    Returns:
        str: Nombre legible de la fuente detectada.
    """
    cols = set(str(c).lower().strip() for c in df_temp.columns)
    # Scopus: EID es único
    if 'eid' in cols: return 'Scopus'
    # Web of Science: UT field-tagged
    if 'ut' in cols or 'ut (unique wos id)' in cols: return 'Web of Science'
    # Lens.org Scholarly: lens_id + is open access + citing works count
    if 'lens id' in cols or 'lens_id' in cols: return 'Lens.org Scholarly Works'
    # Dimensions: publication id + field of research
    if 'publication id' in cols and 'field of research' in cols: return 'Dimensions'
    # NASA ADS: bibcode
    if 'bibcode' in cols: return 'NASA ADS'
    # OpenAlex API: abstract_inverted_index
    if 'abstract_inverted_index' in cols or 'openalex_id' in cols: return 'OpenAlex (API)'
    # OpenAlex web export (columnas simplificadas que vimos en CSVs reales)
    if 'open access' in cols and 'cited by' in cols and 'type' in cols and 'topic' in cols:
        return 'OpenAlex (web export)'
    if 'open access' in cols and 'cited by' in cols and 'pdf-linked' in cols:
        return 'OpenAlex (web export)'
    # OpenAlex web export (versión reducida con 8 columnas: title, author, year, citation count, open access, keyword, doi, abstract)
    if 'open access' in cols and 'citation count' in cols and 'keyword' in cols and 'doi' in cols and 'abstract' in cols:
        return 'OpenAlex (web export, simplified)'
    # Semantic Scholar: paperId + openAccessPdf
    if 'paperid' in cols or 'openaccesspdf' in cols: return 'Semantic Scholar'
    # Europe PMC: SOURCE + EXTERNAL_ID (uppercase) o AuthorString + PubTypeList
    if 'authorstring' in cols or 'pubtypelist' in cols: return 'Europe PMC'
    if 'source' in cols and 'external_id' in cols and 'pmcid' in cols: return 'Europe PMC'
    if 'source' in cols and 'external_id' in cols and 'in_epmc' in cols: return 'Europe PMC'
    # PubMed: PMID + MeSH Terms
    if 'pmid' in cols and 'mesh terms' in cols: return 'PubMed'
    # arXiv: categories + primary_category
    if 'categories' in cols and 'primary_category' in cols: return 'arXiv'
    # Zenodo: upload_type
    if 'upload_type' in cols or 'conceptdoi' in cols: return 'Zenodo'
    # Fatcat: license_slug
    if 'license_slug' in cols: return 'Fatcat (Internet Archive)'
    # ERIC/IEEE: accession number + author affiliations
    if 'accession number' in cols and 'author affiliations' in cols: return 'ERIC/IEEE Xplore'
    # EBSCO: accession number + author keywords (sin EID porque eso sería Scopus)
    if 'accession number' in cols and 'author keywords' in cols and 'eid' not in cols:
        return 'EBSCO (probable)'
    return 'Unknown (formato genérico)'


# [v2.3] Función DRY unificadora: cascada de encodings para CSV/TSV
def _leer_con_encoding_cascada(content, sep=None):
    """Intenta leer un CSV/TSV probando encodings en cascada.
    Devuelve (df, encoding) o (None, None) si todos fallan.
    Orden: utf-8 → utf-8-sig (BOM) → latin-1 → cp1252 (Windows)."""
    read_kwargs = {'on_bad_lines': 'skip', 'low_memory': False}
    if sep is not None:
        read_kwargs['sep'] = sep
    for enc in ['utf-8', 'utf-8-sig', 'latin-1', 'cp1252']:
        try:
            return pd.read_csv(io.BytesIO(content), encoding=enc, **read_kwargs), enc
        except UnicodeDecodeError:
            continue
    return None, None


# @markdown ### 📤 Método de Carga de Archivos
# @markdown Marca la casilla si tus archivos **ya están** en el panel lateral 📁 de Colab y no necesitas subir nada nuevo.
archivos_ya_en_panel = True # @param {type:"boolean"}

display(HTML("<hr>"))
print_banner("Paso 1: Carga de bases de datos (Scopus, EBSCO, WOS, etc.)", color="#EA4335", icon="📤")
display(HTML("""
<div style="background:#FFF3E0; border-left:4px solid #FF6F00; padding:12px 16px; border-radius:6px; margin:8px 0; font-size:13px;">
  <b>💡 Dos formas de cargar tus archivos:</b><br>
  <b>Formatos soportados:</b> CSV (Scopus/EBSCO), TXT tab-separated (WOS), XLS (WOS Excel clásico)<br>
  <b>Método 1 (Archivos < 30MB):</b> Usa el botón de subida que aparece abajo ↓<br>
  <b>Método 2 (Archivos grandes ≥ 30MB):</b> Arrastra tus archivos al <b>panel lateral 📁</b> de Colab y marca la casilla <b>"archivos_ya_en_panel"</b> arriba ↑<br>
  <i>Si marcaste la casilla, el botón de subida NO aparecerá y el sistema buscará directamente en /content/.</i>
</div>
"""))

# --- DETECCIÓN HÍBRIDA: upload + panel lateral ---
# Extensiones soportadas: .csv (Scopus/EBSCO), .txt (WOS tab-separated), .xls (WOS Excel clásico)
# [v2.0 NUEVO] Añadido .xlsx (OpenAlex y Lens.org exportan este formato por defecto)
SUPPORTED_EXTENSIONS = ('.csv', '.txt', '.xls', '.xlsx')

if archivos_ya_en_panel:
    uploaded = {}
    print("   📁 Modo 'panel lateral' activado — saltando botón de subida, buscando archivos en /content/...")
else:
    try:
        uploaded = files.upload()
    except Exception:
        uploaded = {}
        print("   ℹ️ No se usó el botón de subida. Buscando archivos en el panel lateral...")

# Buscar archivos soportados arrastrados al panel lateral (/content/)
for ext in SUPPORTED_EXTENSIONS:
    sidebar_files = glob.glob(f'/content/*{ext}')
    for fpath in sidebar_files:
        fname = os.path.basename(fpath)
        if fname not in uploaded:
            with open(fpath, 'rb') as f:
                uploaded[fname] = f.read()
            print(f"   📁 Detectado via panel lateral: {fname} ({os.path.getsize(fpath)/1024/1024:.1f} MB)")

if not uploaded:
    raise ValueError("❌ No se encontró ningún archivo soportado (.csv, .txt, .xls). Sube archivos con el botón O arrástralos al panel lateral 📁 de Colab.")

dfs = []
t_etl_start = time.time()
total_raw_rows = 0
for filename, content in uploaded.items():
    # Filtrar solo archivos soportados
    if not filename.lower().endswith(SUPPORTED_EXTENSIONS): continue
    file_size_mb = len(content) / (1024 * 1024)
    file_ext = os.path.splitext(filename)[1].lower()
    print(f"\n   📂 Procesando: {filename} ({file_size_mb:.1f} MB) [Formato: {file_ext}]")
    try:
        df_temp = None
        detected_enc = 'N/A'

        # --- PARSER POR TIPO DE ARCHIVO ---
        if file_ext == '.xls':
            # Excel binario clásico (WOS export) → requiere xlrd
            try:
                df_temp = pd.read_excel(io.BytesIO(content), engine='xlrd')
                detected_enc = 'xlrd-binary'
            except Exception as e_xls:
                print(f"   ⚠️ Error leyendo XLS {filename}: {e_xls}. Saltando...")
                continue

        # [v2.0 NUEVO] Soporte .xlsx (OpenAlex y Lens.org exportan este formato moderno)
        elif file_ext == '.xlsx':
            try:
                df_temp = pd.read_excel(io.BytesIO(content), engine='openpyxl')
                detected_enc = 'openpyxl-xlsx'
            except Exception as e_xlsx:
                print(f"   ⚠️ Error leyendo XLSX {filename}: {e_xlsx}. Saltando...")
                continue

        elif file_ext == '.txt':
            # WOS exporta como tab-separated (\t) con encoding UTF-8 o UTF-8-BOM
            # [v2.3] Usa función unificadora _leer_con_encoding_cascada (DRY)
            df_temp, detected_enc = _leer_con_encoding_cascada(content, sep='\t')
            if df_temp is None:
                print(f"   ⚠️ No se pudo decodificar {filename}. Saltando...")
                continue

        else:  # .csv
            # Cascada de encodings: intenta UTF-8 primero, luego fallbacks para EBSCO/WoS latinos
            # [v2.3] Usa función unificadora _leer_con_encoding_cascada (DRY)
            df_temp, detected_enc = _leer_con_encoding_cascada(content)
            if df_temp is None:
                print(f"   ⚠️ No se pudo decodificar {filename}. Saltando...")
                continue

        df_temp.columns = df_temp.columns.str.lower().str.strip()
        total_raw_rows += len(df_temp)
        # [v2.0 NUEVO] Detección automática de fuente académica (print informativo, no modifica nada)
        fuente_detectada = _detectar_fuente_v2(df_temp)
        print(f"   📊 {len(df_temp)} filas leídas | {len(df_temp.columns)} columnas detectadas | Formato: {file_ext} | Encoding: {detected_enc}")
        print(f"   🔍 Fuente detectada: {fuente_detectada}")
        
        df_std = pd.DataFrame()
        # Mapeo de columnas: incluye nombres estándar (Scopus/EBSCO) + abreviaturas WOS (ti, ab, di, au, py)
        col_title = next((c for c in ['title', 'article title', 'document title', 'ti'] if c in df_temp.columns), None)
        col_abs = next((c for c in ['abstract', 'summary', 'ab'] if c in df_temp.columns), None)
        col_doi = next((c for c in ['doi', 'eid', 'di'] if c in df_temp.columns), None)
        # [v2.0 NUEVO] Añadidos: 'author/s' (Lens.org), 'author names' (Lens.org alt)
        col_authors = next((c for c in ['authors', 'author', 'creators', 'contributors', 'author full names', 'document author', 'author(s)', 'writer', 'au', 'af', 'author names', 'author/s'] if c in df_temp.columns), None)
        # [v2.0 NUEVO] Añadidos: 'publication year' (Lens.org), 'publication_year' (OpenAlex API/Europe PMC)
        col_year = next((c for c in ['year', 'publicationdate', 'coverdate', 'publication year', 'publication_year', 'date', 'published', 'pub year', 'fecha', 'py'] if c in df_temp.columns), None)
        
        # Reportar columnas encontradas
        found = [c for c in [col_title, col_abs, col_doi, col_authors, col_year] if c]
        print(f"   🔍 Columnas mapeadas: {', '.join(found)}")
        if not col_abs:
            print(f"   ⚠️ Sin columna de Abstract — los artículos de {filename} no tendrán score SBERT")

        df_std['title'] = df_temp[col_title] if col_title else 'N/A'
        df_std['abstract'] = df_temp[col_abs].fillna('') if col_abs else ''
        df_std['doi'] = df_temp[col_doi] if col_doi else "N/A"
        df_std['authors'] = df_temp[col_authors] if col_authors else 'N/A'
        
        if col_year:
            df_std['year'] = df_temp[col_year].astype(str).str.extract(r'^(\d{4})', expand=False).fillna('N/A')
        else:
            df_std['year'] = 'N/A'
            
        # --- Fallback de emergencia para el Año ---
        # Si la columna viene vacía (como pasa a veces en Scopus), extraemos el último año mencionado en el abstract (casi siempre es el "© YYYY")
        mask_na = df_std['year'] == 'N/A'
        if mask_na.any():
            def force_extract_year(text):
                matches = _RE_YEAR.findall(str(text))
                return matches[-1] if matches else 'N/A'
            df_std.loc[mask_na, 'year'] = df_std.loc[mask_na, 'abstract'].apply(force_extract_year)
        
        # Keywords: incluye WOS short names (de = Author Keywords, id = Keywords Plus)
        # [v2.2] Añadidas columnas temáticas de OpenAlex (Topic, Concept, Subfield, Field, Domain, Keyword)
        # para enriquecer el corpus_text que usa el SBERT/Cross-Encoder.
        # Esto NO afecta a Scopus/WoS/EBSCO porque esas fuentes no tienen estas columnas
        # (la búsqueda de columnas es case-insensitive y solo agrega las que existan).
        kw_synonyms = ['author keywords', 'index keywords', 'keywords', 'keyword',
                       'de', 'id',  # WOS short names
                       'topic', 'concept', 'subfield', 'field', 'domain',  # OpenAlex temáticas
                       'fields of study', 'subject', 'subjects', 'subject terms',  # Otras fuentes
                       'mesh terms', 'keywords plus']
        kw_cols = [c for c in kw_synonyms if c in df_temp.columns]
        if kw_cols:
            # Unir todas las columnas de keywords encontradas con separador espacio
            df_std['all_keywords'] = df_temp[kw_cols].fillna('').astype(str).agg(' '.join, axis=1)
            # Limpiar separadores múltiples y espacios extra
            df_std['all_keywords'] = df_std['all_keywords'].str.replace(r'\s+', ' ', regex=True).str.strip()
        else:
            df_std['all_keywords'] = ''
            
        df_std['source_file'] = filename
        dfs.append(df_std)
        print(f"   ✅ {filename} procesado correctamente")
    except Exception as e: 
        print(f"   ❌ Error al procesar {filename}: {e}")

df_master = pd.concat(dfs, ignore_index=True)
sin_abstract = len(df_master[df_master['abstract'].str.strip() == ''])
df_master = df_master[df_master['abstract'].str.strip() != '']
duplicados = len(df_master) - len(df_master.drop_duplicates(subset=['title']))
df_master = df_master.drop_duplicates(subset=['title']).reset_index(drop=True)
df_master['corpus_text'] = df_master['title'] + " " + df_master['abstract'] + " " + df_master['all_keywords']
t_etl = time.time() - t_etl_start

print(f"\n{'='*60}")
print("📊 RESUMEN ETL:")
print(f"   📁 Archivos procesados: {len(uploaded)}")
print(f"   📄 Filas brutas totales: {total_raw_rows:,}")
print(f"   🗑️ Sin abstract (eliminados): {sin_abstract:,}")
print(f"   🔄 Duplicados por título (eliminados): {duplicados:,}")
print(f"   ✅ Artículos únicos y válidos: {len(df_master):,}")
print(f"   ⏱️ Tiempo ETL: {t_etl:.1f}s")
print(f"{'='*60}")

# [v2.2] BLOQUE 3.5 ELIMINADO: Los filtros de idioma y tipo de paper se hacen
# en la fuente (OpenAlex/Lens.org/Scopus) antes de exportar el CSV.
# Inicializamos variables en 0 para que el PRISMA y otros reportes no fallen.
excluidos_idioma = 0
excluidos_tipo = 0

# [v2.3] Eliminado recálculo redundante de corpus_text (ya calculado en línea 497)

# ==============================================================================
# [v2.1 NUEVO] BLOQUE 3.6: AUDITORÍA RÁPIDA DE CALIDAD DEL CORPUS
# Banner con semáforo informativo: % de abstract, DOI, año, autores, keywords completos.
# Informativo, no bloqueante. No modifica el DataFrame.
# ==============================================================================
if mostrar_auditoria_calidad:
    display(HTML("<hr>"))
    print_banner("Auditoría de calidad del corpus (post-filtros)",
                 color="#059669", icon="📊")
    display(HTML("""
    <div style="background:#ECFDF5; border-left:4px solid #059669; padding:10px 14px; border-radius:6px; margin:8px 0; font-size:12px;">
      <b>[v2.1] Auditoría de calidad:</b> Verifica completitud de campos críticos del corpus antes de correr el pipeline de IR. Informativo, no bloqueante.
    </div>
    """))

    n_total_aud = len(df_master)

    def _calcular_pct_completitud(col_name):
        """Calcula % de filas con el campo no vacío."""
        if col_name not in df_master.columns:
            return None, 0
        serie = df_master[col_name].fillna('').astype(str).str.strip()
        n_vacios = (serie == '').sum() + (serie.str.lower().isin(['nan', 'none', 'null', 'n/a'])).sum()
        n_llenos = n_total_aud - n_vacios
        pct = n_llenos / n_total_aud * 100 if n_total_aud > 0 else 0
        return n_llenos, pct

    # Calcular métricas
    n_abs, pct_abs = _calcular_pct_completitud('abstract')
    n_doi_aud, pct_doi_aud = _calcular_pct_completitud('doi')
    n_year_aud, pct_year_aud = _calcular_pct_completitud('year')
    n_auth_aud, pct_auth_aud = _calcular_pct_completitud('authors')
    n_kw_aud, pct_kw_aud = _calcular_pct_completitud('all_keywords')

    def _semaforo(pct):
        """Devuelve (color, icono) según el porcentaje."""
        if pct >= 95:
            return '#10B981', '✅'  # verde
        elif pct >= 80:
            return '#F59E0B', '⚠️'  # amarillo
        else:
            return '#EF4444', '🚨'  # rojo

    campos_auditoria = [
        ('Abstract',   n_abs,    pct_abs,    'CRÍTICO para SBERT/BM25'),
        ('DOI',        n_doi_aud, pct_doi_aud, 'Para deduplicación y enriquecimiento Unpaywall'),
        ('Año',        n_year_aud, pct_year_aud, 'Para reportes y filtros temporales'),
        ('Autores',    n_auth_aud, pct_auth_aud, 'Para citación y reportes'),
        ('Keywords',   n_kw_aud,  pct_kw_aud,  'Mejora BM25'),
    ]

    # Tabla HTML con semáforo
    filas_html = ""
    for nombre, n_llenos, pct, descripcion in campos_auditoria:
        if pct is None:
            filas_html += f"""
            <tr>
                <td style="padding:6px 10px;">{nombre}</td>
                <td style="padding:6px 10px; text-align:center;">—</td>
                <td style="padding:6px 10px; text-align:center;">—</td>
                <td style="padding:6px 10px; color:#6B7280; font-size:11px;">Columna no presente en el corpus</td>
            </tr>"""
        else:
            color, icono = _semaforo(pct)
            filas_html += f"""
            <tr style="background:{color}11;">
                <td style="padding:6px 10px;"><b>{nombre}</b></td>
                <td style="padding:6px 10px; text-align:center; color:{color}; font-weight:600;">{icono} {pct:.1f}%</td>
                <td style="padding:6px 10px; text-align:center;">{n_llenos:,} / {n_total_aud:,}</td>
                <td style="padding:6px 10px; color:#374151; font-size:11px;">{descripcion}</td>
            </tr>"""

    display(HTML(f"""
    <div style="margin:12px 0;">
        <h4 style="margin:0 0 8px 0; color:#1F2937;">📊 Estado de completitud del corpus (n={n_total_aud:,})</h4>
        <table style="border-collapse:collapse; width:100%; font-size:12px; font-family:inherit;">
            <thead>
                <tr style="background:#1E293B; color:white;">
                    <th style="padding:8px 10px; text-align:left;">Campo</th>
                    <th style="padding:8px 10px; text-align:center;">Completitud</th>
                    <th style="padding:8px 10px; text-align:center;">Filas llenas</th>
                    <th style="padding:8px 10px; text-align:left;">Impacto en el pipeline</th>
                </tr>
            </thead>
            <tbody>
                {filas_html}
            </tbody>
        </table>
        <div style="margin-top:8px; font-size:11px; color:#6B7280;">
            <b>Leyenda:</b> ✅ ≥95% (excelente) | ⚠️ 80-95% (aceptable) | 🚨 &lt;80% (revisar)
        </div>
    </div>
    """))

    # Sugerencias si hay campos críticos bajos
    sugerencias = []
    if pct_abs is not None and pct_abs < 95:
        sugerencias.append(f"Abstract al {pct_abs:.0f}%: {n_total_aud - n_abs:,} papers sin abstract no serán bien rankeados por SBERT.")
    if pct_doi_aud is not None and pct_doi_aud < 80:
        sugerencias.append(f"DOI al {pct_doi_aud:.0f}%: {n_total_aud - n_doi_aud:,} papers sin DOI no se enriquecerán con Unpaywall (sin PDF gratis).")
    if pct_year_aud is not None and pct_year_aud < 95:
        sugerencias.append(f"Año al {pct_year_aud:.0f}%: el pipeline intenta extraer año del abstract como fallback.")

    if sugerencias:
        print("   💡 Sugerencias:")
        for sug in sugerencias:
            print(f"      • {sug}")
    else:
        print("   ✅ Todos los campos críticos están sobre 95% de completitud.")


# ==============================================================================
# [v2.4] BLOQUE 3.7: VALIDADOR DE thesis_target (guía no bloqueante)
# Verifica la calidad del thesis_target antes de ejecutar el pipeline completo.
# NO impide la ejecución, solo muestra alertas y espera 5 segundos.
# ==============================================================================
def _validar_thesis_target(target):
    """
    Valida la calidad del thesis_target. SOLO GUÍA, no bloquea ejecución.
    Retorna (reporte_lista, n_alertas_criticas).
    """
    reporte = []
    n_alertas = 0

    # 1. Longitud óptima (100-250 palabras)
    n_palabras = len(target.split())
    if n_palabras < 50:
        reporte.append(f"❌ MUY CORTO: {n_palabras} palabras. Mínimo recomendado: 50")
        n_alertas += 1
    elif n_palabras < 100:
        reporte.append(f"⚠️ CORTO: {n_palabras} palabras. Óptimo: 100-250")
    elif n_palabras > 350:
        reporte.append(f"⚠️ LARGO: {n_palabras} palabras. MPNet trunca a 384 tokens (~300 palabras)")
    else:
        reporte.append(f"✅ Longitud óptima: {n_palabras} palabras")

    # 2. ¿Contiene métodos/siglas técnicas?
    metodos_comunes = ['ALNS', 'EOQ', 'MTO', 'BM25', 'VRP', 'VRPTW', '(R,s,S)', 'JIT', 'MRP', 'ERP',
                       'MILP', 'GA', 'SA', 'PSO', 'DRL', 'LSTM', 'CNN', 'GRU']
    metodos_encontrados = [m for m in metodos_comunes if m.lower() in target.lower()]
    if len(metodos_encontrados) >= 2:
        reporte.append(f"✅ Contiene siglas técnicas: {', '.join(metodos_encontrados)}")
    elif len(metodos_encontrados) == 1:
        reporte.append(f"⚠️ Pocas siglas técnicas ({metodos_encontrados[0]}). BM25 las necesita para match exacto")
    else:
        reporte.append(f"❌ Sin siglas técnicas detectadas. BM25 no tendrá variables exactas que buscar")
        n_alertas += 1

    # 3. ¿Tiene cláusula negativa?
    clausulas_neg = ['excluded', 'excluding', 'not include', 'strictly excluded', 'lack', 'omit', 'exclude']
    tiene_negativa = any(cn in target.lower() for cn in clausulas_neg)
    if tiene_negativa:
        reporte.append("✅ Contiene cláusula negativa (castiga papers irrelevantes)")
    else:
        reporte.append("⚠️ Sin cláusula negativa. Cross-Encoder no castigará papers fuera de scope")

    # 4. ¿Está en inglés? (detección simple por palabras comunes en español)
    palabras_es = ['el', 'la', 'los', 'las', 'de', 'del', 'para', 'con', 'por', 'una', 'unos',
                   'este', 'esta', 'estos', 'estas', 'que', 'como', 'más', 'menos', 'muy']
    n_es = sum(1 for w in target.lower().split() if w.strip('.,;:') in palabras_es)
    if n_es > 5:
        reporte.append(f"⚠️ Parece estar en español ({n_es} palabras comunes en español). Modelos funcionan mejor en inglés")
    else:
        reporte.append("✅ Parece estar en inglés")

    # 5. Densidad técnica (palabras únicas / total)
    if n_palabras > 0:
        palabras_unicas = set(target.lower().split())
        densidad = len(palabras_unicas) / n_palabras
        if densidad > 0.7:
            reporte.append(f"✅ Alta densidad técnica ({densidad:.1%} palabras únicas)")
        else:
            reporte.append(f"⚠️ Baja densidad técnica ({densidad:.1%}). Muchas palabras repetidas")

    # 6. Token count estimado para MPNet (aproximación 1.3 tokens por palabra)
    tokens_estimados = int(n_palabras * 1.3)
    if tokens_estimados > 384:
        reporte.append(f"⚠️ Estimado {tokens_estimados} tokens. MPNet truncará a 384 (perderá texto al final)")
    else:
        reporte.append(f"✅ Estimado {tokens_estimados} tokens (dentro de límite MPNet 384)")

    return reporte, n_alertas


# Ejecutar validación
print_banner("Validación de thesis_target (guía, no bloqueante)", color="#7C3AED", icon="📋")
reporte_validacion, n_alertas_criticas = _validar_thesis_target(thesis_target)
for linea in reporte_validacion:
    print(f"   {linea}")

if n_alertas_criticas > 0:
    print()
    print(f"   ⚠️ {n_alertas_criticas} alerta(s) crítica(s) detectada(s).")
    print("   💡 Puedes continuar, pero considera revisar tu thesis_target.")
    print("   ⏳ Continuando en 5 segundos... (puedes interrumpir con Ctrl+C si quieres corregir)")
    time.sleep(5)
else:
    print()
    print("   ✅ thesis_target aprobado. Continuando ejecución...")

print()


# ==============================================================================
# BLOQUE 4: FASE 1 - RECUPERACIÓN MÁSIVA ("LA RED DE ARRASTRE")
# Motivo: El Cross-Encoder necesita un pool acotado. Con K configurado por fase,
# el pool cruzado A∪B tendrá hasta K*2 candidatos.
# ==============================================================================
display(HTML("<hr>"))
print_banner("Paso 2: Ejecutando Red de Arrastre (BM25 + SBERT)", color="#FBBC05", icon="🕸️")
display(HTML("<p><i>Buscando a los mejores candidatos iniciales (Esto es muy rápido)...</i></p>"))

# ---> PRE-FILTRO A: MOTOR LÉXICO (BM25)
print_banner("Paso 2a: Motor Léxico BM25 (Busca palabras exactas en todo el texto)", color="#FF6F00", icon="🟠")
display(HTML("<p><i>BM25 lee CADA abstract completo, sin límite de tokens. Busca coincidencias exactas con tu thesis_target...</i></p>"))

t0 = time.time()
# Tokenización limpia: regex extrae solo palabras alfanuméricas (elimina comas, paréntesis, puntos pegados)
tokenized_corpus = [_RE_WORD.findall(doc.lower()) for doc in df_master['corpus_text'].tolist()]
tokenized_query = _RE_WORD.findall(thesis_target.lower())
print(f"   📝 Tokenización completada: {len(tokenized_corpus)} documentos fragmentados en palabras")
print(f"   🔑 Tu thesis_target tiene {len(tokenized_query)} palabras únicas que BM25 buscará")

# Calculamos Score BM25 en todo el Pool
bm25 = BM25Okapi(tokenized_corpus)
df_master['Score_BM25'] = bm25.get_scores(tokenized_query)
t_bm25 = time.time() - t0
print(f"   ✅ BM25 completado en {t_bm25:.1f}s — {len(df_master)} artículos escaneados léxicamente")
print(f"   📊 Score BM25 máximo: {df_master['Score_BM25'].max():.2f} | Promedio: {df_master['Score_BM25'].mean():.2f}")

# ---> PRE-FILTRO B: MOTOR SEMÁNTICO (SBERT)
# Selección dinámica del Bi-Encoder según el selector del BLOQUE 2.5
biencoder_id = modelo_biencoder.split(" ")[0]
es_nomic = 'nomic' in biencoder_id.lower()

# --- LIMPIEZA PREVENTIVA DE VRAM (evita fragmentación de sesiones anteriores) ---
torch.cuda.empty_cache()

display(HTML("<hr>"))
print_banner("Paso 2b: Motor Semántico Bi-Encoder (Entiende sinónimos y contexto)", color="#1565C0", icon="🔵")

if es_nomic:
    display(HTML("<p><i>Inicializando Nomic v1.5 (137M parámetros, 768 dims, 8192 tokens). Los prefijos search_query/search_document se agregan automáticamente...</i></p>"))
    t1 = time.time()
    sbert_model = SentenceTransformer(biencoder_id, trust_remote_code=True)
    t_load = time.time() - t1
    print(f"   ⏱️ Modelo Nomic cargado en GPU en {t_load:.1f}s")
    # Nomic requiere prefijos de tarea para embeddings de calidad
    target_text_sbert = f"search_query: {thesis_target}"
    corpus_texts_sbert = [f"search_document: {doc}" for doc in df_master['corpus_text'].tolist()]
    print(f"   🏷️ Prefijos 'search_query:' y 'search_document:' inyectados automáticamente a {len(corpus_texts_sbert)} textos")
    encode_batch_size = 8  # Nomic usa contexto 8192 tok → batches pequeños para no desbordar VRAM T4
    print(f"   ⚙️ batch_size ajustado a {encode_batch_size} (Nomic necesita más VRAM por su contexto extendido de 8,192 tokens)")
else:
    display(HTML("<p><i>Inicializando MPNet (110M parámetros, 768 dimensiones). Descargando pesos si es la primera vez...</i></p>"))
    t1 = time.time()
    sbert_model = SentenceTransformer(biencoder_id)
    t_load = time.time() - t1
    print(f"   ⏱️ Modelo MPNet cargado en GPU en {t_load:.1f}s")
    target_text_sbert = thesis_target
    corpus_texts_sbert = df_master['corpus_text'].tolist()
    encode_batch_size = 64  # MPNet usa contexto 384 tok → batches grandes, cabe de sobra

# Paso 1: Codificar el thesis_target (instantáneo)
print("\n   🧠 Codificando tu thesis_target en un vector de 768 dimensiones...")
t2 = time.time()
target_emb = sbert_model.encode(target_text_sbert, convert_to_tensor=True)
print(f"   ✅ thesis_target codificado en {time.time()-t2:.2f}s → 1 vector de 768 coordenadas en el hiperespacio")

# Paso 2: Codificar TODOS los abstracts (con estimación dinámica y recuperación ante OOM)
n_docs = len(corpus_texts_sbert)

# Estimaciones basadas en benchmarks empíricos reales en T4 Colab (sesión limpia, 20,231 abstracts académicos):
# - MPNet (batch=64): ~43 docs/seg → 20K arts en ~8 min
# - Nomic  (batch=8):  ~11 docs/seg → 20K arts en ~31 min
# La velocidad depende de la longitud de los abstracts (O(L²) por atención), NO de bugs de GPU.
if es_nomic:
    # Nomic: ~11 docs/seg verificado empíricamente
    docs_per_sec_est = 11
else:
    # MPNet: ~43 docs/seg verificado empíricamente
    docs_per_sec_est = 43

est_seconds = n_docs / docs_per_sec_est
if est_seconds < 30:
    est = f"~{int(est_seconds)+5} segundos"
elif est_seconds < 120:
    est = f"~{est_seconds/60:.1f} minutos"
else:
    est = f"~{int(est_seconds//60)}-{int(est_seconds//60)+2} minutos para {n_docs:,} artículos"

print(f"\n   🔄 Codificando {n_docs:,} abstracts en vectores de 768 dimensiones (batch_size={encode_batch_size})...")
print(f"   ⏳ Tiempo estimado: {est} (basado en ~{docs_per_sec_est} docs/seg verificados en T4). Barra de progreso abajo:")
t3 = time.time()

# [v2.0 NUEVO] Cache de embeddings SBERT
# Hash del corpus + nombre del modelo → clave única para cache
# [v2.3] FIX CRÍTICO: muestreo equidistante representativo (antes solo 5000 filas, bug de integridad)
import hashlib as _hashlib
import pickle as _pickle

_sample_indices = np.linspace(0, len(df_master) - 1, min(100, len(df_master)), dtype=int)
_sample_texts = df_master['corpus_text'].iloc[_sample_indices].astype(str).tolist()
_hash_payload = f"{biencoder_id}_{len(df_master)}_{''.join(_sample_texts)}"
corpus_hash_v2 = _hashlib.md5(_hash_payload.encode('utf-8')).hexdigest()[:16]
modelo_slug = biencoder_id.split('/')[0].replace('-', '_')
cache_path = f'/content/embeddings_cache_{modelo_slug}_{corpus_hash_v2}.pkl'

cache_loaded_v2 = False
if usar_cache_embeddings and os.path.exists(cache_path):
    try:
        with open(cache_path, 'rb') as f:
            cached = _pickle.load(f)
        if cached.get('model') == biencoder_id and cached.get('corpus_size') == n_docs:
            corpus_embs = cached['embeddings']
            t_cache = time.time() - t3
            print(f"   💾 [v2.0] Cache HIT: embeddings cargados desde disco en {t_cache:.1f}s (no recalcular)")
            print("      Mismo corpus + mismo modelo → 100x más rápido que recalcular")
            cache_loaded_v2 = True
        else:
            print("   💾 [v2.0] Cache MISS: hash/modelo no coincide, recalculando...")
    except Exception as e:
        print(f"   💾 [v2.0] Cache corrupto ({e}), recalculando...")

if not cache_loaded_v2:
    # --- ENCODING CON DOBLE RECUPERACIÓN AUTOMÁTICA ANTE OOM ---
    try:
        corpus_embs = sbert_model.encode(corpus_texts_sbert, convert_to_tensor=True, batch_size=encode_batch_size, show_progress_bar=True)
    except torch.cuda.OutOfMemoryError:
        # NIVEL 1: Reducir batch_size a 1/4 y reintentar en GPU
        torch.cuda.empty_cache()
        encode_batch_size_retry = max(encode_batch_size // 4, 4)
        print(f"\n   ⚠️ VRAM insuficiente con batch_size={encode_batch_size}. Limpiando GPU...")
        print(f"   🔄 Reintentando en GPU con batch_size={encode_batch_size_retry} (más lento pero seguro)...")
        try:
            corpus_embs = sbert_model.encode(corpus_texts_sbert, convert_to_tensor=True, batch_size=encode_batch_size_retry, show_progress_bar=True)
        except torch.cuda.OutOfMemoryError:
            # NIVEL 2: Si la GPU colapsa incluso con batch mínimo, usar CPU como último recurso
            torch.cuda.empty_cache()
            print(f"\n   🚨 GPU agotada incluso con batch_size={encode_batch_size_retry}. Activando CPU como último recurso...")
            print("   🐢 CPU es ~50x más lenta que GPU, pero funciona siempre. Esto puede tardar varios minutos...")
            sbert_model = sbert_model.cpu()
            corpus_embs = sbert_model.encode(corpus_texts_sbert, convert_to_tensor=True, batch_size=32, show_progress_bar=True)

    # [v2.0 NUEVO] Guardar en cache para próximas corridas
    if usar_cache_embeddings:
        try:
            with open(cache_path, 'wb') as f:
                _pickle.dump({
                    'model': biencoder_id,
                    'corpus_size': n_docs,
                    'embeddings': corpus_embs,
                    'timestamp': time.time()
                }, f)
            print(f"   💾 [v2.0] Cache guardado: {cache_path}")
            print("      Próxima corrida con mismo corpus + modelo será ~100x más rápida")
        except Exception as e:
            print(f"   ⚠️ [v2.0] No se pudo guardar cache: {e}")

t_encode = time.time() - t3
print(f"   ✅ {n_docs:,} abstracts codificados en {t_encode:.1f}s ({n_docs/max(t_encode,0.1):.0f} docs/seg)")

# Paso 3: Calcular similitud coseno (instantáneo)
print(f"\n   📐 Calculando Similitud Coseno entre tu tesis y los {n_docs:,} vectores...")
df_master['Score_SBERT'] = util.cos_sim(target_emb, corpus_embs)[0].cpu().numpy()
print(f"   ✅ Similitud coseno calculada — Score máximo: {df_master['Score_SBERT'].max():.4f} | Promedio: {df_master['Score_SBERT'].mean():.4f}")

# Liberación de memoria: SBERT ya cumplió su función, liberar VRAM antes de cargar el Cross-Encoder
del sbert_model, target_emb, corpus_embs
torch.cuda.empty_cache()
print("   🗑️ Memoria SBERT liberada (VRAM devuelta a la GPU para el Cross-Encoder)")

# ---> FUSIÓN A ∪ B: Creación de la piscina cruzada
display(HTML("<hr>"))
print_banner("Paso 2c: Fusión A∪B (Unión de los mejores de BM25 + SBERT)", color="#2E7D32", icon="🟢")

# AHORA rescatamos los TOP K con ambos puntajes ya calculados
# El K configurado por el usuario garantiza control metodológico
top_bm25 = df_master.nlargest(top_k_retrieval, 'Score_BM25').copy()
top_bm25['Atrapado_Por'] = '🟠 BM25 (Léxico)'

top_sbert = df_master.nlargest(top_k_retrieval, 'Score_SBERT').copy()
top_sbert['Atrapado_Por'] = '🔵 SBERT (Semántico)'

# --> CREAMOS LA "PISCINA" FINAL CRUZADA (Unión de conjuntos, borrando duplicados)
df_pool = pd.concat([top_bm25, top_sbert]).drop_duplicates(subset=['title']).reset_index(drop=True)

# Detectar visualmente si alguno fue atrapado por ambos antes de Re-Rankear
titulos_ambos = set(top_bm25['title']).intersection(set(top_sbert['title']))
df_pool.loc[df_pool['title'].isin(titulos_ambos), 'Atrapado_Por'] = '🟢 AMBOS Filtros'

solo_bm25 = len(top_bm25) - len(titulos_ambos)
solo_sbert = len(top_sbert) - len(titulos_ambos)
ambos_count = len(titulos_ambos)

print(f"   🟠 BM25 atrapó {solo_bm25} papers ÚNICOS (no encontrados por SBERT)")
print(f"   🔵 SBERT atrapó {solo_sbert} papers ÚNICOS (no encontrados por BM25)")
print(f"   🟢 AMBOS filtros coincidieron en {ambos_count} papers (máxima confianza)")
print(f"\n   ✅ Piscina final: {len(df_pool)} candidatos élite pasan al Cross-Encoder (Juez Final)")
t_total = time.time() - t0
print(f"   ⏱️ Tiempo total Fase 1 completa: {t_total:.1f}s")

# ==============================================================================
# BLOQUE 5: FASE 2 - RE-RANKING NEURONAL ("EL GOD MODE / CROSS-ENCODER")
# Motivo: MS-MARCO analiza palabra por palabra, texto A contra texto B.
# Es la cúspide de la certeza, ordenando la piscina del filtro anterior.
# ==============================================================================
display(HTML("<hr>"))
print_banner("Paso 3: Análisis Neuronal de Precisión (Cross-Encoder)", color="#34A853", icon="🔬")
display(HTML("<p><i>Despertando al Jurado Supremo. El tiempo dependerá de la arquitectura que elegiste al inicio...</i></p>"))

# Aislamos el string del modelo exacto (cortamos antes del primer espacio)
modelo_elegido_id = modelo_ranking.split(" ")[0]

# Cargamos el modelo en precisión completa (FP32) garantizando la ejecución de código remoto (Requisito BAAI)
print(f"   📥 Descargando y/o inicializando: {modelo_elegido_id}")
t_ce_start = time.time()
cross_encoder = CrossEncoder(modelo_elegido_id, trust_remote_code=True)
t_ce_load = time.time() - t_ce_start
print(f"   ⏱️ Cross-Encoder cargado en {t_ce_load:.1f}s")

# Preparamos las parejas a evaluar: [Tesis, Artículo Candidato]
pares_evaluacion = [[thesis_target, doc] for doc in df_pool['corpus_text'].tolist()]
print(f"   📋 Parejas armadas: {len(pares_evaluacion)} combinaciones [thesis_target × candidato]")

display(HTML(f"<p><b>⚖️ Evaluando {len(df_pool)} artículos. El Cross-Encoder lee tu tesis + cada abstract JUNTOS, palabra por palabra...</b></p>"))
# El CrossEncoder dispara puntajes "Logits" (-10 a +10 usualmente) y muestra barra de progreso nativa
t_ce_inf = time.time()
df_pool['Score_Definitivo_CE'] = cross_encoder.predict(pares_evaluacion, show_progress_bar=True)
t_ce_total = time.time() - t_ce_inf
print(f"\n   ✅ Cross-Encoder completado en {t_ce_total:.1f}s ({len(pares_evaluacion)/t_ce_total:.0f} pares/seg)")
print(f"   📊 Logit máximo: {df_pool['Score_Definitivo_CE'].max():.2f} | Mínimo: {df_pool['Score_Definitivo_CE'].min():.2f}")

# ==============================================================================
# BLOQUE 6: ORDENAMIENTO FINAL Y VISUALIZACIÓN (MÁXIMA UI/UX)
# ==============================================================================
display(HTML("<hr>"))
# [v2.2] Cambio de nombre: Paso 4 ahora es "Resultados Preliminares" (sin tabla).
# La tabla final se muestra en el Paso 5 "Pódium Final" después del enriquecimiento.
print_banner("Paso 4: Resultados Preliminares del Pipeline de Recuperación de Información", color="#8A2BE2", icon="📊")
display(HTML("""
<div style="background:#FAF5FF; border-left:4px solid #8A2BE2; padding:10px 14px; border-radius:6px; margin:8px 0; font-size:12px;">
  <b>[v2.2] Resultados preliminares:</b> Ranking calculado por el Cross-Encoder. A continuación se enriquecerá con PDFs gratis (Unpaywall) y cuartil de revista (OpenAlex). La <b>tabla Pódium Final completa</b> se muestra más abajo en el Paso 5 con toda la información consolidada.
</div>
"""))

# Ordenamos por la ley divina del CrossEncoder (Score más alto primero)
df_final = df_pool.sort_values(by='Score_Definitivo_CE', ascending=False).reset_index(drop=True)
df_final.insert(0, 'Rank', np.arange(1, len(df_final) + 1))

# [v2.2] Mantenemos Match_Score internamente para gradient visual, pero la columna
# que se muestra al usuario es Relevancia_Absoluta (%). Match_Score se conserva en Excel.
# [v2.3.2] FIX: Guard de división por cero cuando todos los logits son idénticos (caso edge)
min_sc = df_final['Score_Definitivo_CE'].min()
max_sc = df_final['Score_Definitivo_CE'].max()
if max_sc > min_sc:
    df_final['Match_Score (%)'] = ((df_final['Score_Definitivo_CE'] - min_sc) / (max_sc - min_sc) * 100).round(1)
else:
    # Caso edge: corpus de 1 paper o todos los logits idénticos → asignar 100.0 (no crashea)
    df_final['Match_Score (%)'] = 100.0
    print("   ⚠️ [v2.3.2] Todos los logits del Cross-Encoder son idénticos. Match_Score fijado a 100.0 (caso edge).")

# Sigmoid: probabilidad ABSOLUTA de relevancia (independiente del pool)
df_final['Relevancia_Absoluta (%)'] = (torch.sigmoid(torch.tensor(df_final['Score_Definitivo_CE'].values)).numpy() * 100).round(1)

# Inicializar columnas de enriquecimiento (se llenan en bloques siguientes)
df_final['PDF Gratis'] = ''

# [v2.2] TÉRMINOS MATCH (BM25) — extrae qué palabras del thesis_target aparecen en cada paper
# Solo se añade al Excel (no se muestra en la tabla interactiva de Colab)
_stopwords_bm25 = {'the', 'a', 'an', 'and', 'or', 'of', 'for', 'in', 'on', 'to', 'with', 'by',
                    'is', 'are', 'was', 'were', 'be', 'been', 'being', 'this', 'that', 'these',
                    'those', 'it', 'its', 'as', 'at', 'from', 'into', 'also', 'each', 'both',
                    'such', 'more', 'than', 'very', 'have', 'has', 'had', 'will', 'would',
                    'your', 'their', 'our', 'we', 'they', 'he', 'she', 'can', 'may', 'might',
                    'should', 'must', 'shall', 'do', 'does', 'did', 'not', 'no', 'but', 'if',
                    'then', 'else', 'when', 'where', 'while', 'about', 'how', 'what', 'which',
                    'who', 'whom', 'whose', 'why', 'all', 'any', 'some', 'few', 'many', 'most',
                    'other', 'so', 'up', 'out', 'over', 'under', 'again', 'further', 'once',
                    'here', 'there', 'now', 'only', 'own', 'same', 'too', 'via', 'using',
                    'based', 'study', 'studies', 'paper', 'research', 'approach', 'method',
                    'model', 'system', 'results', 'analysis', 'proposed', 'show', 'shown'}

# Tokenizar thesis_target: extraer palabras únicas, lowercase, sin stopwords, mín 3 letras
_target_tokens_bm25 = set(
    w.lower() for w in _RE_WORDS_3PLUS.findall(thesis_target)
    if w.lower() not in _stopwords_bm25
)
print(f"   🔍 [v2.2] Términos del thesis_target para BM25 match ({len(_target_tokens_bm25)}): {_target_tokens_bm25}")

def _extraer_terminos_match(corpus_text):
    """Extrae qué palabras del thesis_target aparecen en el corpus_text del paper."""
    if not corpus_text or not _target_tokens_bm25:
        return ''
    # Tokenizar corpus_text del paper (lowercase, mín 3 letras)
    paper_tokens = set(w.lower() for w in _RE_WORDS_3PLUS.findall(str(corpus_text)))
    # Intersección: qué palabras del target están en el paper
    matched = sorted(_target_tokens_bm25 & paper_tokens)
    return ', '.join(matched) if matched else '(ninguno)'

# Aplicar a cada paper del df_final
df_final['Términos Match (BM25)'] = df_final['corpus_text'].apply(_extraer_terminos_match)
n_con_match = (df_final['Términos Match (BM25)'] != '(ninguno)').sum()
print(f"   ✅ {n_con_match}/{len(df_final)} papers tienen al menos 1 término del thesis_target")



# ==============================================================================
# [v2.0 NUEVO] BLOQUE 6.5: ENRIQUECIMIENTO CON UNPAYWALL (Top-50 PDFs gratis)
# ==============================================================================
import requests as _requests_v2
from requests.adapters import HTTPAdapter as _HTTPAdapter_v2
from urllib3.util.retry import Retry as _Retry_v2

def _session_unpaywall_v2():
    """Sesión HTTP con reintentos para Unpaywall y OpenAlex."""
    s = _requests_v2.Session()
    retry = _Retry_v2(total=3, backoff_factor=1.0,
                      status_forcelist=[429, 500, 502, 503, 504],
                      allowed_methods=["GET"])
    s.mount("https://", _HTTPAdapter_v2(max_retries=retry))
    s.headers.update({"User-Agent": f"PipelineIR/2.0 (mailto:{email_unpaywall})"})
    return s

def _limpiar_doi_v2(doi):
    """Limpia un DOI: quita prefijos URL, devuelve string limpio o ''."""
    if doi is None: return ""
    if isinstance(doi, float): return ""
    s = str(doi).strip()
    if not s or s.lower() in ('nan', 'none', 'null', 'n/a'): return ""
    s = re.sub(r'^https?://(dx\.)?doi\.org/', '', s, flags=re.IGNORECASE)
    s = re.sub(r'^doi:\s*', '', s, flags=re.IGNORECASE)
    return s.strip()

pdfs_gratis_count = 0
top_n_unpaywall_real = 0
if enriquecer_unpaywall:
    display(HTML("<hr>"))
    print_banner(f"Paso 4: Buscando PDFs gratis (Unpaywall Top-{top_n_unpaywall})",
                 color="#FB923C", icon="🔓")
    display(HTML("""
    <div style="background:#FFF7ED; border-left:4px solid #FB923C; padding:10px 14px; border-radius:6px; margin:8px 0; font-size:12px;">
      <b>[v2.0] Unpaywall Top-50:</b> Para cada paper del Top, consulta la API de Unpaywall para encontrar PDFs gratuitos legales en repositorios institucionales, preprints, y postprints.
    </div>
    """))

    top_n_unpaywall_real = min(top_n_unpaywall, len(df_final))
    top_n_df_unp = df_final.head(top_n_unpaywall_real).copy()
    print(f"   🔍 Consultando Unpaywall para {top_n_unpaywall_real} papers...")
    sess_unp = _session_unpaywall_v2()

    pdf_urls_v2 = []
    for idx, row in top_n_df_unp.iterrows():
        doi = _limpiar_doi_v2(row.get('doi', ''))
        if not doi:
            pdf_urls_v2.append('')
            continue
        try:
            r = sess_unp.get(f"https://api.unpaywall.org/v2/{doi}",
                            params={"email": email_unpaywall}, timeout=10)
            if r.status_code == 200:
                d = r.json()
                oa = d.get('best_oa_location') or {}
                url_pdf = oa.get('url_for_pdf') or oa.get('url') or ''
                pdf_urls_v2.append(url_pdf)
                if url_pdf:
                    pdfs_gratis_count += 1
            else:
                pdf_urls_v2.append('')
        except Exception:
            pdf_urls_v2.append('')
        time.sleep(0.1)  # rate limit 10 req/s

    # Añadir columna al DataFrame final
    df_final['PDF Gratis'] = ''
    df_final.loc[top_n_df_unp.index, 'PDF Gratis'] = pdf_urls_v2

    print(f"   ✅ {pdfs_gratis_count}/{top_n_unpaywall_real} PDFs gratis encontrados "
          f"({pdfs_gratis_count/max(top_n_unpaywall_real,1)*100:.0f}%)")
else:
    df_final['PDF Gratis'] = ''
    print("   ℹ️ [v2.0] Unpaywall desactivado por el usuario.")

# [v2.2] BLOQUE 6.55 ELIMINADO: Cuartil OpenAlex (siempre vacío, tardaba 22s sin aportar)
q1_q2_count = 0

# ==============================================================================
# [v2.0 NUEVO] BLOQUE 6.6: BULK PDF DOWNLOADER (OPCIONAL)
# ==============================================================================
if descargar_pdfs_automatico and enriquecer_unpaywall and pdfs_gratis_count > 0:
    display(HTML("<hr>"))
    print_banner("Paso 4: Descargando PDFs automáticamente",
                 color="#06B6D4", icon="⬇️")
    display(HTML("""
    <div style="background:#ECFEFF; border-left:4px solid #06B6D4; padding:10px 14px; border-radius:6px; margin:8px 0; font-size:12px;">
      <b>[v2.0] Bulk PDF Downloader:</b> Descarga automática de PDFs a /content/pdfs/ con verificación de integridad (magic bytes %PDF). Genera ZIP para descarga unificada.
    </div>
    """))

    import zipfile as _zipfile
    from concurrent.futures import ThreadPoolExecutor as _TPE, as_completed as _as_completed
    # [v2.2] Silenciar warnings de SSL (intento 3 de descarga usa verify=False)
    import urllib3 as _urllib3_v22
    _urllib3_v22.disable_warnings(_urllib3_v22.exceptions.InsecureRequestWarning)

    pdf_dir = '/content/pdfs'
    
    # [v2.2] Nombre dinámico para la carpeta de PDFs (igual que el Excel)
    # [v2.3] Reutiliza now_peru del Bloque 1 (timestamp maestro Perú UTC-5)
    _ts_pdf = now_peru.strftime('%Y-%m-%d_%H%M')
    _stopwords_pdf = {'this', 'that', 'with', 'from', 'into', 'also', 'each', 'both', 'such', 'more', 'than', 'very', 'have', 'been', 'will', 'your', 'their'}
    _target_words_pdf = [w for w in _RE_WORDS_4PLUS.findall(thesis_target.lower()) if w not in _stopwords_pdf]
    _topic_slug_pdf = '_'.join(dict.fromkeys(_target_words_pdf[:5])) if _target_words_pdf else 'tesis'
    _pdf_base_name = f"IR_Hybrid_{_topic_slug_pdf}_{_ts_pdf}"
    _pdf_base_name = re.sub(r'[^\w\-]', '_', _pdf_base_name)
    
    # Carpeta dinámica (no sobrescribe corridas anteriores)
    pdf_dir = f'/content/pdfs_{_pdf_base_name}'
    os.makedirs(pdf_dir, exist_ok=True)

    top_with_pdf = df_final.head(top_n_unpaywall_real).copy()
    top_with_pdf = top_with_pdf[top_with_pdf['PDF Gratis'].str.strip() != '']
    print(f"   📥 Descargando {len(top_with_pdf)} PDFs a {pdf_dir}/ ...")

    def descargar_un_pdf_v2(row_data):
        idx, url, title = row_data
        if not url:
            return (idx, False, "Sin URL")
        safe_title = re.sub(r'[^\w\s-]', '', str(title)[:80]).strip().replace(' ', '_')
        filename = f"{pdf_dir}/{idx+1:03d}_{safe_title}.pdf"
        
        # [v2.2] Sistema de 3 reintentos con estrategias diferentes
        user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',  # Chrome real
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15',  # Safari
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0'  # Firefox
        ]
        
        for intento in range(3):
            try:
                headers = {'User-Agent': user_agents[intento]}
                # En el intento 2, añadir referer (algunos servidores lo exigen)
                if intento == 1:
                    headers['Referer'] = url
                # En el intento 3, no verificar SSL (algunos repositorios tienen certificados caducados)
                verify_ssl = intento != 2
                
                r = _requests_v2.get(url, timeout=30, stream=True, headers=headers, verify=verify_ssl,
                                    allow_redirects=True)
                
                if r.status_code == 200:
                    content_type = r.headers.get('Content-Type', '')
                    first_chunk = next(r.iter_content(chunk_size=1024), b'')
                    
                    # Verificar que es un PDF real (magic bytes)
                    if b'%PDF' not in first_chunk and 'pdf' not in content_type.lower():
                        if intento < 2:
                            continue  # Reintentar con otra estrategia
                        return (idx, False, "No es PDF (HTML/error)")
                    
                    with open(filename, 'wb') as f:
                        f.write(first_chunk)
                        for chunk in r.iter_content(chunk_size=8192):
                            if chunk:
                                f.write(chunk)
                    
                    file_size = os.path.getsize(filename)
                    if file_size < 5120:  # < 5KB = definitivamente no es un paper real (es HTML disfrazado)
                        os.remove(filename)
                        if intento < 2:
                            continue
                        return (idx, False, "HTML disfrazado (<5KB)")
                    return (idx, True, f"{file_size/1024:.0f}KB")
                else:
                    if intento < 2:
                        continue  # Reintentar
                    return (idx, False, f"HTTP {r.status_code}")
            except Exception as e:
                if intento < 2:
                    continue  # Reintentar
                return (idx, False, str(e)[:50])
        
        return (idx, False, "3 reintentos fallidos")

    rows_data = [(idx, row['PDF Gratis'], row.get('title', f'paper_{idx}'))
                 for idx, row in top_with_pdf.iterrows()]

    exitos_pdf = 0
    fallos_pdf = 0
    with _TPE(max_workers=concurrent_downloads) as executor:
        futures = [executor.submit(descargar_un_pdf_v2, rd) for rd in rows_data]
        for future in tqdm(_as_completed(futures), total=len(futures),
                          desc="   Descargando", unit="PDF"):
            idx, ok, msg = future.result()
            if ok:
                exitos_pdf += 1
            else:
                fallos_pdf += 1

    # Generar ZIP con nombre dinámico
    zip_path = f'/content/pdfs_{_pdf_base_name}.zip'
    with _zipfile.ZipFile(zip_path, 'w', _zipfile.ZIP_DEFLATED) as zipf:
        for fname in sorted(os.listdir(pdf_dir)):
            if fname.endswith('.pdf'):
                zipf.write(os.path.join(pdf_dir, fname), fname)

    print(f"\n   ✅ {exitos_pdf} PDFs descargados correctamente")
    print(f"   ⚠️ {fallos_pdf} PDFs fallidos (URL caída, paywall, o no es PDF)")
    print(f"   📦 ZIP generado: {zip_path} ({os.path.getsize(zip_path)/1024/1024:.1f} MB)")

    try:
        files.download(zip_path)
    except Exception:
        print(f"   📁 Descarga manual: {zip_path}")
elif descargar_pdfs_automatico and not enriquecer_unpaywall:
    print("   ⚠️ [v2.0] Para descargar PDFs necesitas activar también 'enriquecer_unpaywall'.")


# ==============================================================================
# [v2.0 NUEVO] BLOQUE 6.9: VISUALIZACIONES (Timeline + WordCloud + Búsqueda)
# [v2.2] Renombrado a "Pódium Final" y muestra tabla completa con Relevancia_Absoluta
# ==============================================================================
if mostrar_wordcloud or mostrar_busqueda_interactiva or mostrar_diagrama_prisma:
    display(HTML("<hr>"))
    # [v2.2] Banner renombrado a "Pódium Final"
    print_banner("Paso 5: Pódium Final — Resultados consolidados",
                 color="#EC4899", icon="👑")
    display(HTML("""
    <div style="background:#FDF2F8; border-left:4px solid #EC4899; padding:10px 14px; border-radius:6px; margin:8px 0; font-size:12px;">
      <b>[v2.2] Pódium Final:</b> Ranking consolidado con Relevancia Absoluta (%), PDFs gratis, cuartil de revista y visualizaciones. Esta es la tabla definitiva para tu tesis.
    </div>
    """))
    # [v2.2] CSS scoped para compactar tabla Pódium Final
    # [v2.2] Título COMPLETO (sin truncar, wrap natural). DOI y PDF como links clicables.
    display(HTML("""
    <style>
    .tabla-podio-compacta td {
        padding: 4px 8px !important;
        line-height: 1.3 !important;
        font-size: 11px !important;
        vertical-align: middle !important;
    }
    .tabla-podio-compacta th {
        padding: 6px 8px !important;
        font-size: 11px !important;
        white-space: nowrap !important;
    }
    /* [v2.2] Título (columna 3): COMPLETO, wrap natural, sin max-width */
    .tabla-podio-compacta td:nth-child(3) {
        white-space: normal !important;
        max-width: none !important;
        min-width: 350px !important;
        word-break: break-word !important;
        overflow: visible !important;
        text-overflow: clip !important;
    }
    /* [v2.2] DOI y PDF: links clicables, wrap para URLs largas */
    .tabla-podio-compacta td:nth-child(4),
    .tabla-podio-compacta td:nth-child(8) {
        white-space: normal !important;
        max-width: 280px !important;
        min-width: 200px !important;
        word-break: break-all !important;
        overflow: visible !important;
        text-overflow: clip !important;
    }
    .tabla-podio-compacta td:nth-child(4) a,
    .tabla-podio-compacta td:nth-child(8) a {
        color: #2563EB !important;
        text-decoration: none !important;
        word-break: break-all !important;
    }
    .tabla-podio-compacta td:nth-child(4) a:hover,
    .tabla-podio-compacta td:nth-child(8) a:hover {
        text-decoration: underline !important;
        color: #1E40AF !important;
    }
    /* [v2.2] Otras columnas: nowrap + ellipsis para que ocupen menos espacio */
    .tabla-podio-compacta td:nth-child(1),
    .tabla-podio-compacta td:nth-child(2),
    .tabla-podio-compacta td:nth-child(5),
    .tabla-podio-compacta td:nth-child(6),
    .tabla-podio-compacta td:nth-child(7),
    .tabla-podio-compacta td:nth-child(9) {
        white-space: nowrap !important;
        max-width: 150px !important;
        overflow: hidden !important;
        text-overflow: ellipsis !important;
    }
    /* [v2.2] Scroll horizontal activado */
    .tabla-podio-compacta_wrapper .dataTables_scroll {
        overflow-x: auto !important;
    }
    .tabla-podio-compacta_wrapper {
        width: 100% !important;
    }
    </style>
    """))

# --- KPI CARDS: Resumen visual instantáneo ---
total_analizados = len(df_final)
ambos_filtros = len(df_final[df_final['Atrapado_Por'] == '🟢 AMBOS Filtros'])
# [v2.2] KPI usa Relevancia_Absoluta (%) en vez de Match_Score
top_relevancia = df_final['Relevancia_Absoluta (%)'].max()
years_valid = df_final[df_final['year'] != 'N/A']['year']
rango_anos = f"{years_valid.min()}-{years_valid.max()}" if not years_valid.empty else "N/A"

kpi_html = f"""
<style>
  .kpi-container {{
    display: flex;
    gap: 12px;
    margin: 16px 0;
    flex-wrap: wrap;
    font-family: inherit;
  }}
  
  .kpi-card {{
    flex: 1;
    min-width: 150px;
    background: #ffffff;
    border-radius: 8px; /* High density corners */
    border: 1px solid rgba(15, 23, 42, 0.08); /* Static border, no shadow */
    display: flex;
    flex-direction: row;
    align-items: stretch;
    justify-content: space-between;
    overflow: hidden; /* Ensures full-height badge background is clipped to borders */
  }}
  
  .kpi-info {{
    padding: 16px 20px;
    display: flex;
    flex-direction: column;
    justify-content: center;
  }}
  
  .kpi-title {{
    font-size: 11px; /* Smaller uppercase track */
    font-weight: 600;
    color: #64748b;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin: 0 0 4px 0;
  }}
  
  /* Badge full height right side */
  .kpi-badge {{
    background: #eff6ff; 
    color: #1d4ed8; 
    border-left: 1px solid rgba(37, 99, 235, 0.2); 
    padding: 0 20px; 
    display: flex;
    align-items: center;
    justify-content: center;
  }}
  
  .kpi-badge.emerald {{
    background: #ecfdf5;
    color: #047857;
    border-left-color: rgba(5, 150, 105, 0.2);
  }}

  .kpi-badge.amber {{
    background: #fffbeb;
    color: #b45309;
    border-left-color: rgba(217, 119, 6, 0.2);
  }}

  .kpi-badge.purple {{
    background: #faf5ff;
    color: #7e22ce;
    border-left-color: rgba(147, 51, 234, 0.2);
  }}
  
  .kpi-value {{
    font-size: 24px; /* Slightly larger due to horizontal layout */
    font-weight: 600;
    color: #1E3A8A; /* Texto oscuro primario */
    letter-spacing: -0.02em;
    margin: 0;
  }}
</style>

<div class="kpi-container">
    <div class="kpi-card">
        <div class="kpi-info">
            <h3 class="kpi-title">Rankeados</h3>
            <span class="kpi-value">{total_analizados}</span>
        </div>
        <div class="kpi-badge purple">
            <svg xmlns="http://www.w3.org/2000/svg" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14.5 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7.5L14.5 2z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/><line x1="10" y1="9" x2="8" y2="9"/></svg>
        </div>
    </div>
    
    <div class="kpi-card">
        <div class="kpi-info">
            <h3 class="kpi-title">Matches Dobles</h3>
            <span class="kpi-value">{ambos_filtros}</span>
        </div>
        <div class="kpi-badge emerald">
            <svg xmlns="http://www.w3.org/2000/svg" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>
        </div>
    </div>

    <div class="kpi-card">
        <div class="kpi-info">
            <h3 class="kpi-title">Rango Años</h3>
            <span class="kpi-value">{rango_anos}</span>
        </div>
        <div class="kpi-badge">
            <svg xmlns="http://www.w3.org/2000/svg" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="18" rx="2" ry="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/></svg>
        </div>
    </div>

    <div class="kpi-card">
        <div class="kpi-info">
            <h3 class="kpi-title">Relevancia Máx</h3>
            <span class="kpi-value">{top_relevancia:.1f}%</span>
        </div>
        <div class="kpi-badge amber">
            <svg xmlns="http://www.w3.org/2000/svg" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/><polyline points="17 6 23 6 23 12"/></svg>
        </div>
    </div>
</div>
"""
display(HTML(kpi_html))


# --- J1: Búsqueda interactiva en resultados ---
if mostrar_busqueda_interactiva:
    try:
        import ipywidgets as widgets
        from IPython.display import display as _display_w

        display(HTML("<h4>🔍 Búsqueda interactiva en resultados</h4>"))

        # [v2.2] Slider usa Relevancia_Absoluta (%) en vez de Match_Score
        score_slider = widgets.FloatSlider(
            value=0, min=0, max=100, step=5,
            description='Relevancia mín (%):',
            layout=widgets.Layout(width='400px')
        )
        # [v2.2] Multiselect de años: por defecto 'Todos' (no muestra tabla al inicio)
        years_unique = ['Todos'] + sorted(df_final['year'].astype(str).unique().tolist(),
                                          key=lambda x: (x != 'N/A', x))
        year_filter_w = widgets.SelectMultiple(
            options=years_unique,
            value=('Todos',),
            description='Años:',
            layout=widgets.Layout(width='300px')
        )
        output_area = widgets.Output()

        # [v2.2] Función helper: truncar visualmente columnas largas (solo visual, no afecta Excel/CSV)
        # [v2.2] Título COMPLETO (sin truncar). Solo Autores se trunca a 40. DOI y PDF como links.
        def _truncar_visuales(df_to_trunc, max_lens={'Autores': 40}):
            """Trunca solo Autores a 40 chars. Título completo, DOI y PDF como links."""
            df_out = df_to_trunc.copy()
            for col, max_len in max_lens.items():
                if col in df_out.columns:
                    df_out[col] = df_out[col].astype(str).apply(
                        lambda x: (x[:max_len] + '...') if len(str(x)) > max_len else x
                    )
            return df_out

        # [v2.2] Función helper: convertir DOI y PDF en links HTML clicables
        def _convertir_a_links(df_to_link):
            """Convierte columnas 'DOI' y 'PDF' en HTML <a href> clicable."""
            import html as _html
            df_out = df_to_link.copy()
            # DOI: link clicable
            if 'DOI' in df_out.columns:
                def _make_doi_link(val):
                    val_str = str(val).strip()
                    if not val_str or val_str.lower() in ('nan', 'none', ''):
                        return ''
                    # Si ya tiene URL completa, usarla; si no, prepend https://doi.org/
                    href = val_str if val_str.startswith('http') else f'https://doi.org/{val_str}'
                    return f'<a href="{_html.escape(href)}" target="_blank" title="{_html.escape(val_str)}">{_html.escape(val_str)}</a>'
                df_out['DOI'] = df_out['DOI'].apply(_make_doi_link)
            # PDF: link clicable
            if 'PDF' in df_out.columns:
                def _make_pdf_link(val):
                    val_str = str(val).strip()
                    if not val_str or val_str.lower() in ('nan', 'none', ''):
                        return ''
                    href = val_str if val_str.startswith('http') else val_str
                    # Mostrar "📄 Abrir PDF" como texto corto del link
                    return f'<a href="{_html.escape(href)}" target="_blank" title="{_html.escape(val_str)}">📄 Abrir PDF</a>'
                df_out['PDF'] = df_out['PDF'].apply(_make_pdf_link)
            return df_out

        # [v2.2] Función de filtrado — se conecta al observe DESPUÉS del setup
        # para evitar la llamada automática inicial que duplicaba la tabla
        def filtrar_y_mostrar_v2(change=None):
            output_area.clear_output()
            with output_area:
                df_filt = df_final.copy()
                # [v2.2] Filtrar por Relevancia_Absoluta (%) en vez de Match_Score
                if 'Relevancia_Absoluta (%)' in df_filt.columns:
                    df_filt = df_filt[df_filt['Relevancia_Absoluta (%)'] >= score_slider.value]
                if year_filter_w.value and 'Todos' not in year_filter_w.value:
                    df_filt = df_filt[df_filt['year'].astype(str).isin(year_filter_w.value)]
                # [v2.2] reset_index(drop=True) para eliminar la columna extra de índice
                df_filt = df_filt.reset_index(drop=True)
                print(f"📊 Mostrando {len(df_filt)} de {len(df_final)} papers")
                if len(df_filt) > 0:
                    # [v2.2] Mostrar Relevancia_Absoluta + PDF Gratis (sin Cuartil)
                    cols_view = ['Rank', 'Relevancia_Absoluta (%)', 'title', 'doi',
                                 'authors', 'year', 'PDF Gratis', 'Atrapado_Por']
                    cols_view = [c for c in cols_view if c in df_filt.columns]
                    df_view = df_filt[cols_view].copy()
                    rename_map = {
                        'Rank': 'Rank',
                        'Relevancia_Absoluta (%)': 'Relevancia (%)',
                        'title': 'Título',
                        'doi': 'DOI',
                        'authors': 'Autores',
                        'year': 'Año',
                        'PDF Gratis': 'PDF',
                        'Atrapado_Por': 'Radar'
                    }
                    df_view = df_view.rename(columns={k: v for k, v in rename_map.items() if k in df_view.columns})
                    # [v2.2] Truncar solo Autores (Título completo, DOI y PDF como links)
                    df_view = _truncar_visuales(df_view)
                    # [v2.2] Convertir DOI y PDF en links HTML clicables
                    df_view = _convertir_a_links(df_view)
                    show(df_view, classes="display compact cell-border tabla-podio-compacta",
                        paging=True, lengthMenu=[10, 25, 50], allow_html=True, scrollX=True)
                else:
                    print("   ⚠️ Ningún paper cumple los filtros. Baja el slider o cambia años.")

        # [v2.2] OPCIÓN B: el widget SÍ muestra tabla al inicio (slider=0 = todos los papers)
        # Esto reemplaza a la tabla Pódium Final duplicada de abajo.
        # Al mover slider/años, esta MISMA tabla se filtra (sin parpadeo, sin duplicación).
        _display_w(widgets.VBox([score_slider, year_filter_w, output_area]))
        # Conectar observe y ejecutar UNA vez al inicio para mostrar tabla completa
        score_slider.observe(filtrar_y_mostrar_v2, names='value')
        year_filter_w.observe(filtrar_y_mostrar_v2, names='value')
        filtrar_y_mostrar_v2()  # muestra tabla completa inicial (slider=0, años=Todos)
    except ImportError:
        print("   ⚠️ ipywidgets no disponible. Saltando búsqueda interactiva.")


# [v2.2] OPCIÓN B: la tabla Pódium Final duplicada de abajo se ELIMINA.
# La única tabla es la del widget de arriba, que se filtra dinámicamente.
# Si ipywidgets no está disponible (ImportError), mostramos fallback con tabla estática:
if not mostrar_busqueda_interactiva:
    display(HTML("<h4>👑 Tabla Pódium Final (Navegable y Exportable)</h4>"))
    cols_visual = ['Rank', 'Relevancia_Absoluta (%)', 'title', 'doi', 'authors', 'year',
                   'PDF Gratis', 'Atrapado_Por']
    cols_visual = [c for c in cols_visual if c in df_final.columns]
    df_visual = df_final[cols_visual].copy()
    df_visual = df_visual.rename(columns={
        'Relevancia_Absoluta (%)': 'Relevancia (%)',
        'title': 'Título del Artículo',
        'doi': 'DOI',
        'authors': 'Autor(es)',
        'year': 'Año',
        'PDF Gratis': 'PDF Gratis',
        'Atrapado_Por': 'Radar'
    })
    if 'Relevancia (%)' in df_visual.columns:
        styled_df = df_visual.style.background_gradient(subset=['Relevancia (%)'], cmap='Greens', vmin=0, vmax=100)
    else:
        styled_df = df_visual
    # [v2.2] Truncar columnas largas para visualización compacta
    # [v2.2] Título COMPLETO (sin truncar). Solo Autores a 40. DOI y PDF como links.
    max_lens_fallback = {'Autor(es)': 40}
    for col, max_len in max_lens_fallback.items():
        if col in df_visual.columns:
            df_visual[col] = df_visual[col].astype(str).apply(
                lambda x: (x[:max_len] + '...') if len(str(x)) > max_len else x
            )
    # [v2.2] Convertir DOI y PDF en links HTML clicables (fallback)
    import html as _html_fb
    if 'DOI' in df_visual.columns:
        df_visual['DOI'] = df_visual['DOI'].apply(lambda v: f'<a href="{_html_fb.escape(str(v)) if str(v).startswith("http") else _html_fb.escape("https://doi.org/" + str(v))}" target="_blank" title="{_html_fb.escape(str(v))}">{_html_fb.escape(str(v))}</a>' if str(v).strip() and str(v).lower() not in ('nan', 'none', '') else '')
    if 'PDF Gratis' in df_visual.columns:
        df_visual['PDF Gratis'] = df_visual['PDF Gratis'].apply(lambda v: f'<a href="{_html_fb.escape(str(v))}" target="_blank" title="{_html_fb.escape(str(v))}">📄 Abrir PDF</a>' if str(v).strip() and str(v).lower() not in ('nan', 'none', '') else '')
    # Recrear styled_df después del truncado + links (degradado verde sobre Relevancia)
    if 'Relevancia (%)' in df_visual.columns:
        styled_df = df_visual.style.background_gradient(subset=['Relevancia (%)'], cmap='Greens', vmin=0, vmax=100)
    else:
        styled_df = df_visual
    show(styled_df, classes="display compact cell-border tabla-podio-compacta", paging=True, lengthMenu=[15, 25, 50, 100], allow_html=True, scrollX=True)

# [v2.2] Timeline eliminado: no renderizaba en Colab. Distribución temporal disponible en hoja Metadata del Excel.

# --- D2: Word Cloud de keywords ---
# ¿PARA QUÉ SIRVE ESTO EN TU TESIS?
# 1. VALIDACIÓN DE COBERTURA: si tu tesis es sobre "Inventarios" y la nube muestra palabras
#    gigantes como "Vehicle Routing" o "Neural Networks", significa que el thesis_target desvió
#    el ranking. Las palabras grandes te dicen el tema dominante que el algoritmo encontró.
# 2. DESCUBRIMIENTO DE SUB-TEMAS: a veces aparecen palabras medianas que no esperabas
#    (ej: "sustainability", "circular economy"). Esto te da ideas para secciones de discusión
#    en tu tesis que no habías considerado. Son las "tendencias ocultas" de tu corpus final.
if mostrar_wordcloud:
    try:
        from wordcloud import WordCloud, STOPWORDS
        import matplotlib.pyplot as plt

        all_keywords_wc = ' '.join(df_final['all_keywords'].fillna('').astype(str))
        all_keywords_wc = re.sub(r'[|;,]', ' ', all_keywords_wc)

        if all_keywords_wc.strip():
            stopwords_custom = set(STOPWORDS)
            stopwords_custom.update(['study', 'result', 'conclusion', 'method',
                                    'introduction', 'objective', 'purpose',
                                    'background', 'discussion'])

            wc = WordCloud(
                width=1200, height=500,
                background_color='white',
                colormap='viridis',
                stopwords=stopwords_custom,
                max_words=80,
                collocations=False
            ).generate(all_keywords_wc)

            plt.figure(figsize=(14, 6))
            plt.imshow(wc, interpolation='bilinear')
            plt.axis('off')
            plt.title(f'Word Cloud de Keywords — Generado de los {len(df_final)} artículos seleccionados en el Pódium Final',
                      fontsize=13, pad=15)
            plt.tight_layout()
            plt.savefig('/content/wordcloud.png', dpi=100, bbox_inches='tight')
            plt.show()
            print(f"   ✅ Word cloud generado a partir de {len(df_final)} artículos seleccionados en el Pódium Final.")
            print("   💡 ¿Para qué te sirve esto en tu tesis?")
            print("      1. VALIDACIÓN DE COBERTURA: si tu tesis es sobre un tema y la nube muestra palabras gigantes de otro tema distinto, significa que el 'thesis_target' desvió el ranking.")
            print("      2. DESCUBRIMIENTO DE SUB-TEMAS: las palabras medianas que no esperabas te dan ideas para secciones de discusión en tu tesis (tendencias ocultas del corpus).")
        else:
            print("   ⚠️ Sin keywords para word cloud")
    except ImportError:
        print("   ⚠️ wordcloud no instalado. Saltando.")



# ==============================================================================
# [v2.2] BLOQUE 6.97: DIAGRAMA PRISMA 2020 OFICIAL (Matplotlib adaptado)
# La imagen PNG SIEMPRE se genera en /content/diagrama_prisma.png.
# El flag mostrar_diagrama_prisma solo controla si se MUESTRA inline en Colab.
# ==============================================================================
# [v2.3] now_peru ya está definido en Bloque 1 (timestamp maestro Perú UTC-5)

if mostrar_diagrama_prisma:
    display(HTML("<hr>"))
    print_banner("Diagrama PRISMA 2020 (Formato Oficial)",
                 color="#0EA5E9", icon="📋")
    display(HTML("""
    <div style="background:#F0F9FF; border-left:4px solid #0EA5E9; padding:10px 14px; border-radius:6px; margin:8px 0; font-size:12px;">
      <b>[v2.2] Diagrama PRISMA 2020:</b> Flowchart estandar oficial con los numeros reales de tu pipeline. La imagen se guarda en /content/diagrama_prisma.png.
    </div>
    """))

    try:
        import matplotlib.pyplot as plt
        import matplotlib.patches as patches

        # Recopilar numeros reales del pipeline
        n_identificacion = total_raw_rows
        n_duplicados = duplicados
        n_sin_abstract = sin_abstract
        # [v2.3] Eliminadas 4 variables fantasma: n_excluidos_idioma_v, n_excluidos_tipo_v,
        # pdfs_count_prisma, top_k_prisma (nunca se usaban en el diagrama PRISMA)
        n_screening = len(df_master)
        n_pool = len(df_pool) if 'df_pool' in globals() else 0
        n_included = len(df_final)

        # 1. Configuracion del lienzo
        fig, ax = plt.subplots(figsize=(11, 14.5), dpi=150)
        ax.set_xlim(0, 100)
        ax.set_ylim(0, 100)
        ax.axis('off')
        plt.rcParams['font.family'] = 'sans-serif'

        # Paleta de colores oficial
        c_blue = "#A9CBE0"
        c_yellow = "#F6C100"

        # 2. Funciones auxiliares geometricas
        def add_box(x, y, w, h, text, bg="white", rad=0.0, align='left', bold=False, indent=False):
            font_weight = 'bold' if bold else 'normal'
            if rad > 0:
                box = patches.FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={rad}", ec="black", fc=bg, zorder=2, lw=0.8)
            else:
                box = patches.Rectangle((x, y), w, h, ec="black", fc=bg, zorder=2, lw=0.8)
            ax.add_patch(box)
            tx = x + (3 if indent else 2) if align == 'left' else x + w/2
            ty = y + h - 2 if align == 'left' else y + h/2
            va = 'top' if align == 'left' else 'center'
            ax.text(tx, ty, text, ha=align, va=va, fontsize=10.5, weight=font_weight, zorder=3, linespacing=1.4)

        def add_phase_box(x, y, w, h, text):
            box = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1", ec="black", fc=c_blue, zorder=2, lw=0.8)
            ax.add_patch(box)
            ax.text(x + w/2, y + h/2, text, ha='center', va='center', rotation=90, fontsize=11, weight='bold', zorder=3)

        def add_arrow(x1, y1, x2, y2):
            ax.annotate('', xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(facecolor='black', width=0.8, headwidth=6, headlength=7, shrink=0, lw=0.5))

        # 3. Construccion Estructural (Top-Down) - FORMATO PRISMA-trAIce 2025
        # Titulo principal
        ax.text(50, 98, "Diagrama de flujo PRISMA-trAIce (2025) — Pipeline de Recuperación de Información Híbrido", ha='center', va='center', fontsize=12, weight='bold', color='gray')
        # Subtítulo aclaratorio
        ax.text(50, 95.5, "El pipeline automatizado cubre hasta la fase de Cribado. Elegibilidad e Inclusión son fases manuales posteriores.", ha='center', va='center', fontsize=9, color='#6B7280', style='italic')

        # Encabezado amarillo
        add_box(15, 92, 70, 3, "Identificación de estudios vía bases de datos y registros", bg=c_yellow, rad=0.8, align='center', bold=True)

        # Fases Laterales
        add_phase_box(7, 72, 4.5, 17, "Identificación")
        add_phase_box(7, 34, 4.5, 35, "Cribado")
        add_phase_box(7, 20, 4.5, 11, "Incluidos")

        # Columna Central de Flujo (con numeros reales)
        t_id = f"Registros identificados de*:\n    Bases de datos (n = {n_identificacion:,})\n    Registros (n = 0)"
        add_box(15, 72, 30, 17, t_id)

        t_scr1 = f"Registros cribados\n(n = {n_screening:,})"
        add_box(15, 62, 30, 7, t_scr1)

        t_scr2 = f"Reportes buscados para recuperación\n(n = {n_pool:,})\n[Automatizado: Top-K BM25+SBERT]"
        add_box(15, 51, 30, 7, t_scr2)

        t_scr3 = f"Reportes evaluados para elegibilidad\n(Fase manual - fuera del pipeline)"
        add_box(15, 39, 30, 8, t_scr3)

        t_inc = f"Estudios incluidos en la revisión\n(Fase manual - fuera del pipeline)"
        add_box(15, 20, 30, 11, t_inc)

        # Columna Derecha de Exclusiones (FORMATO trAIce: by Human / by AI)
        # Caja 1: Exclusiones antes de cribado (automated tools)
        t_id_r = f"Registros eliminados $\\mathit{{antes}}$\n$\\mathit{{del cribado}}$:\n    Registros duplicados eliminados\n    (n = {n_duplicados:,})\n    Registros marcados como inelegibles\n    por herramientas automatizadas* (n = 0)\n    Registros eliminados por otras\n    razones (n = {n_sin_abstract:,})"
        add_box(55, 72, 30, 17, t_id_r)

        # Caja 2: Exclusiones en cribado (SEPARA by Human / by AI)
        n_excluidos_ia = n_screening - n_pool if n_screening > n_pool else 0
        t_scr1_r = f"Registros excluidos**:\n    por Humano (n = 0)\n    por IA (n = {n_excluidos_ia:,})\n    [BM25+SBERT+Cross-Encoder]"
        add_box(55, 62, 30, 7, t_scr1_r)

        t_scr2_r = "Reportes no recuperados\n(n = 0)"
        add_box(55, 51, 30, 7, t_scr2_r)

        # Caja 4: Exclusiones en elegibilidad (SEPARA by Human / by AI)
        t_scr3_r = "Reportes excluidos:\n    por Humano Razón 1 (n = 0)\n    por Humano Razón 2 (n = 0)\n    por IA (n = 0)\n    [Fase manual - fuera del pipeline]"
        add_box(55, 32, 30, 15, t_scr3_r)

        # 4. Vectores de Flujo (Flechas)
        x_center = 30
        add_arrow(x_center, 72, x_center, 69)
        add_arrow(x_center, 62, x_center, 58)
        add_arrow(x_center, 51, x_center, 47)
        add_arrow(x_center, 39, x_center, 31)

        # Flechas Horizontales (Exclusiones)
        x_arrow_start = 45
        x_arrow_end = 55
        add_arrow(x_arrow_start, 80.5, x_arrow_end, 80.5)
        add_arrow(x_arrow_start, 65.5, x_arrow_end, 65.5)
        add_arrow(x_arrow_start, 54.5, x_arrow_end, 54.5)
        add_arrow(x_arrow_start, 43, x_arrow_end, 43)

        # 5. Metadatos y Pie de Pagina (Footer) - FORMATO trAIce
        footer_x = 6
        foot1 = "*Considera, si es factible, reportar el número de registros identificados de cada base de datos o registro buscado (en lugar del\ntotal a través de todas las bases de datos/registros)."
        ax.text(footer_x, 15, foot1, ha='left', va='top', fontsize=10.5)
        # [v2.2] Footnote trAIce: distinción automated tools vs AI
        foot2 = "**Una herramienta automatizada es fundamentalmente diferente de una aplicación de IA y se refiere a herramientas basadas\nen reglas para tareas administrativas (ej. deduplicación)."
        ax.text(footer_x, 10, foot2, ha='left', va='top', fontsize=10.5)
        foot3 = "Fuente: Adaptado de Page MJ, et al. BMJ 2021;372:n71 y PRISMA-trAIce (Holst et al., 2025)."
        ax.text(footer_x, 4, foot3, ha='left', va='top', fontsize=10.5)
        foot4 = "Este trabajo está licenciado bajo CC BY 4.0. Para ver una copia de esta licencia, visita https://creativecommons.org/licenses/by/4.0/"
        ax.text(footer_x, 1.5, foot4, ha='left', va='top', fontsize=10.5)

        # Subrayados especificos
        ax.plot([47.8, 56.5], [3.3, 3.3], color='black', lw=0.8)
        ax.plot([56.5, 96.5], [0.8, 0.8], color='black', lw=0.8)

        plt.tight_layout()
        # Guardar PNG siempre
        plt.savefig('/content/diagrama_prisma.png', dpi=150, bbox_inches='tight', facecolor='white', edgecolor='none')
        # Mostrar inline
        plt.show()
        plt.close()
        print("   \u2705 Diagrama PRISMA-trAIce (2025) generado y guardado en /content/diagrama_prisma.png")
        print(f"      Identificacion: {n_identificacion:,} -> Cribado: {n_screening:,} -> Pool: {n_pool:,} -> Incluidos: {n_included}")
        print(f"      Excluidos por IA en cribado: {n_excluidos_ia:,} | Excluidos por Humano: 0")
    except Exception as e:
        print(f"   \u26a0\ufe0f Error generando diagrama PRISMA: {e}")

# --- GENERACIÓN DE NOMBRE INTELIGENTE (Tema + Fecha/Hora Perú UTC-5) ---
# [v2.3] now_peru ya definido en Bloque 1 (timestamp maestro Perú UTC-5)
timestamp_peru = now_peru.strftime('%Y-%m-%d_%H%M')  # Ej: 2026-04-12_2037

# Extraer palabras clave del thesis_target para el nombre del archivo
# Toma las primeras 4-5 palabras significativas (>3 letras) del target
# [v2.3] Usa regex precompilado _RE_WORDS_4PLUS en lugar de re.findall inline
_stopwords = {'this', 'that', 'with', 'from', 'into', 'also', 'each', 'both', 'such', 'more', 'than', 'very', 'have', 'been', 'will', 'your', 'their'}
_target_words = [w for w in _RE_WORDS_4PLUS.findall(thesis_target.lower()) if w not in _stopwords]
_topic_slug = '_'.join(dict.fromkeys(_target_words[:5]))  # Primeras 5 palabras únicas
if not _topic_slug:
    _topic_slug = 'tesis'

base_filename = f"IR_Hybrid_{_topic_slug}_{timestamp_peru}"  # Ej: IR_Hybrid_inventory_management_metalworking_reduce_urgent_2026-04-12_2037
# Sanitizar: eliminar caracteres no válidos para nombre de archivo
base_filename = re.sub(r'[^\w\-]', '_', base_filename)

output_xlsx = f"{base_filename}.xlsx"
output_csv = f"{base_filename}.csv"

print(f"   📝 Nombre base: {base_filename}")
print(f"   🕐 Timestamp Perú (UTC-5): {now_peru.strftime('%Y-%m-%d %H:%M:%S')}")

# [v2.4] FILTRO TOP-N UNIFICADO: controla tanto Excel exportado como hoja de screening manual
# Determinar subset a exportar basado en @param export_top_n
if export_top_n == "Top-10":
    df_export = df_final.head(10).copy()
    _suffix_export = "_TOP10"
    _n_screening = min(10, len(df_export))
elif export_top_n == "Top-20":
    df_export = df_final.head(20).copy()
    _suffix_export = "_TOP20"
    _n_screening = min(20, len(df_export))
elif export_top_n == "Top-50":
    df_export = df_final.head(50).copy()
    _suffix_export = "_TOP50"
    _n_screening = min(50, len(df_export))
elif export_top_n == "Top-100":
    df_export = df_final.head(100).copy()
    _suffix_export = "_TOP100"
    _n_screening = min(100, len(df_export))
elif export_top_n == "Top-200":
    df_export = df_final.head(200).copy()
    _suffix_export = "_TOP200"
    _n_screening = min(200, len(df_export))
elif export_top_n == "Solo con PDF":
    df_export = df_final[df_final['PDF Gratis'].astype(str) != ''].copy()
    _suffix_export = "_SOLO_PDF"
    _n_screening = min(n_custom_screening, len(df_export))
elif export_top_n == "Solo BM25+SBERT ambos":
    df_export = df_final[df_final['Atrapado_Por'] == '🟢 AMBOS Filtros'].copy()
    _suffix_export = "_SOLO_AMBOS"
    _n_screening = min(n_custom_screening, len(df_export))
else:  # "Todo"
    df_export = df_final.copy()
    _suffix_export = "_TODO"
    _n_screening = min(n_custom_screening, len(df_export))

print(f"   📤 [v2.4] Export Top-N: {export_top_n} → {len(df_export)} papers para Excel/CSV")
print(f"   📋 [v2.4] Hoja Screening Manual: {_n_screening} papers (Top-N o n_custom)")

# Sobrescribir output_xlsx/csv con sufijo del subset
output_xlsx = f"{base_filename}{_suffix_export}.xlsx"
output_csv = f"{base_filename}{_suffix_export}.csv"

# --- EXCEL PROFESIONAL (B2B Premium) con openpyxl ---
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.utils import get_column_letter

# [v2.1] Validar que al menos uno de Excel/CSV esté activado
if not exportar_excel and not exportar_csv:
    print("   ⚠️ [v2.1] exportar_excel y exportar_csv están ambos desactivados. Forzando Excel=True para no perder resultados.")
    exportar_excel = True

# [v2.1] Excel export (condicional)
# [v2.4] Usa df_export (subset Top-N) en lugar de df_final completo
if exportar_excel:
    df_export.to_excel(output_xlsx, index=False, engine='openpyxl', sheet_name='Resultados IR Híbrido')
else:
    print("   ℹ️ [v2.1] exportar_excel=False: omitiendo generación de Excel.")

if exportar_excel:
    import openpyxl
    wb = openpyxl.load_workbook(output_xlsx)
    ws = wb['Resultados IR Híbrido']

    # 1. Freeze top row + Auto-filters
    ws.freeze_panes = 'A2'
    ws.auto_filter.ref = ws.dimensions

    # 2. Header styling (dark slate + white text)
    header_font = Font(name='Calibri', bold=True, color='FFFFFF', size=11)
    header_fill = PatternFill(start_color='1E293B', end_color='1E293B', fill_type='solid')
    header_align = Alignment(horizontal='center', vertical='center', wrap_text=True)

    for cell in ws[1]:
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_align

    # 3. Data rows: alternating row color + alignment
    data_font = Font(name='Calibri', size=10)
    data_align = Alignment(vertical='center', wrap_text=False)
    stripe_fill = PatternFill(start_color='F8FAFC', end_color='F8FAFC', fill_type='solid')
    white_fill = PatternFill(start_color='FFFFFF', end_color='FFFFFF', fill_type='solid')
    thin_border = Border(
        left=Side(style='thin', color='E2E8F0'),
        right=Side(style='thin', color='E2E8F0'),
        top=Side(style='thin', color='E2E8F0'),
        bottom=Side(style='thin', color='E2E8F0')
    )

    for row_idx, row in enumerate(ws.iter_rows(min_row=2, max_row=ws.max_row, max_col=ws.max_column), start=2):
        fill = stripe_fill if row_idx % 2 == 0 else white_fill
        for cell in row:
            cell.font = data_font
            cell.alignment = data_align
            cell.fill = fill
            cell.border = thin_border

    # 4. Auto-width columns (capped at 45 chars for readability)
    for col_idx in range(1, ws.max_column + 1):
        col_letter = get_column_letter(col_idx)
        max_len = 0
        for row in ws.iter_rows(min_row=1, max_row=min(ws.max_row, 50), min_col=col_idx, max_col=col_idx):
            for cell in row:
                if cell.value:
                    max_len = max(max_len, len(str(cell.value)))
        ws.column_dimensions[col_letter].width = min(max_len + 3, 45)

    # 5. Color gradient on Match_Score (%) and Relevancia_Absoluta (%) columns
    for col_idx in range(1, ws.max_column + 1):
        header_val = ws.cell(row=1, column=col_idx).value
        if header_val in ['Match_Score (%)', 'Relevancia_Absoluta (%)']:
            col_letter = get_column_letter(col_idx)
            cell_range = f"{col_letter}2:{col_letter}{ws.max_row}"
            ws.conditional_formatting.add(cell_range, ColorScaleRule(
                start_type='min', start_color='FEF3C7',
                mid_type='percentile', mid_value=50, mid_color='6EE7B7',
                end_type='max', end_color='059669'
            ))

    # 6. Header border (bottom accent line)
    header_border = Border(
        left=Side(style='thin', color='1E293B'),
        right=Side(style='thin', color='1E293B'),
        top=Side(style='thin', color='1E293B'),
        bottom=Side(style='medium', color='059669')
    )
    for cell in ws[1]:
        cell.border = header_border

    # ==============================================================================
    # [v2.1 NUEVO] HOJA "Metadata" EN EXCEL — Reproductibilidad de la corrida
    # ==============================================================================
    if agregar_hoja_metadata:
        print("   📝 [v2.1] Añadiendo hoja 'Metadata' al Excel...")
        # Crear hoja Metadata al inicio del workbook
        if 'Metadata' in wb.sheetnames:
            del wb['Metadata']
        ws_meta = wb.create_sheet('Metadata', 0)  # 0 = primera posición

        # Estilos para la hoja Metadata
        meta_title_font = Font(name='Calibri', bold=True, size=14, color='1E40AF')
        meta_section_font = Font(name='Calibri', bold=True, size=11, color='FFFFFF')
        meta_section_fill = PatternFill(start_color='1E293B', end_color='1E293B', fill_type='solid')
        meta_label_font = Font(name='Calibri', bold=True, size=10, color='374151')
        meta_value_font = Font(name='Calibri', size=10, color='1F2937')
        meta_thesis_font = Font(name='Calibri', size=10, color='1F2937', italic=True)

        # Título principal
        ws_meta['A1'] = 'PIPELINE IR HÍBRIDO (RETRIEVE AND RERANK) — METADATA DE REPRODUCTIBILIDAD'
        ws_meta['A1'].font = meta_title_font
        ws_meta.merge_cells('A1:D1')
        ws_meta.row_dimensions[1].height = 22

        ws_meta['A2'] = f'Generado: {now_peru.strftime("%d/%m/%Y %H:%M:%S")} (Hora Perú UTC-5)'
        ws_meta['A2'].font = Font(name='Calibri', size=9, color='6B7280', italic=True)
        ws_meta.merge_cells('A2:D2')

        fila_actual = 4  # empezar en fila 4

        def _escribir_seccion(titulo, fila):
            ws_meta[f'A{fila}'] = titulo
            ws_meta[f'A{fila}'].font = meta_section_font
            ws_meta[f'A{fila}'].fill = meta_section_fill
            ws_meta[f'A{fila}'].alignment = Alignment(horizontal='left', vertical='center', indent=1)
            ws_meta.merge_cells(f'A{fila}:D{fila}')
            ws_meta.row_dimensions[fila].height = 18
            return fila + 1

        def _escribir_par(label, valor, fila):
            ws_meta[f'A{fila}'] = label
            ws_meta[f'A{fila}'].font = meta_label_font
            ws_meta[f'A{fila}'].alignment = Alignment(horizontal='right', vertical='top')
            ws_meta[f'B{fila}'] = str(valor)
            ws_meta[f'B{fila}'].font = meta_value_font
            ws_meta[f'B{fila}'].alignment = Alignment(horizontal='left', vertical='top', wrap_text=True)
            ws_meta.merge_cells(f'B{fila}:D{fila}')
            return fila + 1

        # Sección 1: Thesis Target (lo más importante)
        fila_actual = _escribir_seccion('📝 THESIS TARGET (Query maestra)', fila_actual)
        fila_actual = _escribir_par('Texto completo:', thesis_target.strip(), fila_actual)
        # Estilo especial para el thesis_target (italic, wrap)
        ws_meta[f'B{fila_actual - 1}'].font = meta_thesis_font
        ws_meta.row_dimensions[fila_actual - 1].height = 80
        fila_actual += 1

        # Sección 2: Modelos de IA usados
        fila_actual = _escribir_seccion('🧠 MODELOS DE IA USADOS', fila_actual)
        fila_actual = _escribir_par('Bi-Encoder (SBERT):', modelo_biencoder, fila_actual)
        fila_actual = _escribir_par('Cross-Encoder (Re-ranker):', modelo_ranking, fila_actual)
        fila_actual += 1

        # Sección 3: Parámetros del pipeline
        fila_actual = _escribir_seccion('⚙️ PARÁMETROS DEL PIPELINE', fila_actual)
        fila_actual = _escribir_par('Top-K retrieval (por fase):', top_k_retrieval, fila_actual)
        fila_actual = _escribir_par('Filtros idioma/tipo:', 'Eliminados (filtrar en fuente: OpenAlex/Lens)', fila_actual)
        fila_actual = _escribir_par('Unpaywall Top-N:', top_n_unpaywall, fila_actual)
        fila_actual = _escribir_par('Cache embeddings activo:', usar_cache_embeddings, fila_actual)
        fila_actual += 1

        # Sección 4: Estadísticas del corpus
        fila_actual = _escribir_seccion('📊 ESTADÍSTICAS DEL CORPUS', fila_actual)
        fila_actual = _escribir_par('Archivos procesados:', len(uploaded), fila_actual)
        fila_actual = _escribir_par('Filas brutas iniciales:', f"{total_raw_rows:,}", fila_actual)
        fila_actual = _escribir_par('Duplicados eliminados:', f"{duplicados:,}", fila_actual)
        fila_actual = _escribir_par('Sin abstract eliminados:', f"{sin_abstract:,}", fila_actual)
        fila_actual = _escribir_par('Excluidos por idioma:', f"{excluidos_idioma:,}", fila_actual)
        fila_actual = _escribir_par('Excluidos por tipo:', f"{excluidos_tipo:,}", fila_actual)
        fila_actual = _escribir_par('Corpus final al pipeline:', f"{len(df_master):,}", fila_actual)
        fila_actual = _escribir_par('Pool fusionado (BM25∪SBERT):', f"{len(df_pool):,}", fila_actual)
        fila_actual = _escribir_par('Top-50 final:', f"{len(df_final):,}", fila_actual)
        fila_actual = _escribir_par('PDFs gratis encontrados:', f"{pdfs_gratis_count:,}", fila_actual)
        fila_actual += 1

        # Sección 5: Tiempos de ejecución
        fila_actual = _escribir_seccion('⏱️ TIEMPOS DE EJECUCIÓN', fila_actual)
        fila_actual = _escribir_par('Tiempo ETL (s):', f"{t_etl:.1f}", fila_actual)
        fila_actual = _escribir_par('Tiempo BM25 (s):', f"{t_bm25:.1f}", fila_actual)
        fila_actual = _escribir_par('Tiempo SBERT encode (s):', f"{t_encode:.1f}", fila_actual)
        fila_actual = _escribir_par('Tiempo Cross-Encoder (s):', f"{t_ce_total:.1f}", fila_actual)
        fila_actual = _escribir_par('Tiempo total pipeline (s):', f"{time.time() - start_time_global:.1f}", fila_actual)
        fila_actual += 1

        # Sección 6: Archivos fuente (cuáles CSVs se subieron)
        fila_actual = _escribir_seccion('📁 ARCHIVOS FUENTE PROCESADOS', fila_actual)
        for fname in uploaded.keys():
            if fname.lower().endswith(SUPPORTED_EXTENSIONS):
                fila_actual = _escribir_par('•', fname, fila_actual)
        fila_actual += 1

        # [v2.2] Sección 7: Resultados del ranking (Top-10 con scores)
        fila_actual = _escribir_seccion('🏆 TOP-10 RESULTADOS DEL RANKING', fila_actual)
        fila_actual = _escribir_par('Columna ranking usada:', 'Score_Definitivo_CE (Cross-Encoder logit)', fila_actual)
        fila_actual = _escribir_par('Score CE máximo:', f"{df_final['Score_Definitivo_CE'].max():.4f}", fila_actual)
        fila_actual = _escribir_par('Score CE mínimo:', f"{df_final['Score_Definitivo_CE'].min():.4f}", fila_actual)
        fila_actual = _escribir_par('Relevancia Absoluta máxima (%):', f"{df_final['Relevancia_Absoluta (%)'].max():.1f}", fila_actual)
        fila_actual = _escribir_par('Relevancia Absoluta mínima (%):', f"{df_final['Relevancia_Absoluta (%)'].min():.1f}", fila_actual)
        fila_actual = _escribir_par('Relevancia Absoluta promedio (%):', f"{df_final['Relevancia_Absoluta (%)'].mean():.1f}", fila_actual)
        fila_actual += 1
        fila_actual = _escribir_par('Top-5 títulos:', '', fila_actual)
        for i, row in df_final.head(5).iterrows():
            title_short = str(row.get('title', ''))[:120]
            fila_actual = _escribir_par(f"  #{row['Rank']}", f"{row['Relevancia_Absoluta (%)']:.1f}% | {title_short}", fila_actual)
        fila_actual += 1

        # [v2.2] Sección 8: Distribución de fuentes
        fila_actual = _escribir_seccion('📚 DISTRIBUCIÓN DE FUENTES EN CORPUS FINAL', fila_actual)
        if 'source_file' in df_final.columns:
            source_counts = df_final['source_file'].value_counts()
            for src, count in source_counts.items():
                pct = count / len(df_final) * 100
                fila_actual = _escribir_par(f'• {src}:', f"{count:,} papers ({pct:.1f}%)", fila_actual)
        else:
            fila_actual = _escribir_par('Info:', 'Columna source_file no disponible', fila_actual)
        fila_actual += 1

        # [v2.2] Sección 9: Distribución temporal
        fila_actual = _escribir_seccion('📅 DISTRIBUCIÓN TEMPORAL DEL CORPUS', fila_actual)
        years_dist = df_final['year'].astype(str).value_counts().sort_index()
        for year_val, count in years_dist.items():
            if year_val not in ('', 'nan', 'N/A'):
                fila_actual = _escribir_par(f'• {year_val}:', f"{count} papers", fila_actual)
        fila_actual += 1

        # [v2.2] Sección 10: Estado de enriquecimiento
        fila_actual = _escribir_seccion('🔓 ESTADO DE ENRIQUECIMIENTO', fila_actual)
        if 'PDF Gratis' in df_final.columns:
            n_pdf = (df_final['PDF Gratis'].astype(str).str.strip() != '').sum()
            fila_actual = _escribir_par('PDFs gratis encontrados:', f"{n_pdf} / {len(df_final)} ({n_pdf/len(df_final)*100:.0f}%)", fila_actual)
        fila_actual += 1

        # [v2.2] Sección 11: Reproducibilidad técnica
        fila_actual = _escribir_seccion('🔧 REPRODUCIBILIDAD TÉCNICA', fila_actual)
        fila_actual = _escribir_par('Plataforma:', 'Google Colab (T4 GPU recomendada)', fila_actual)
        fila_actual = _escribir_par('Python:', '3.10+ (Colab default)', fila_actual)
        fila_actual = _escribir_par('PyTorch:', torch.__version__ if 'torch' in dir() else 'N/A', fila_actual)
        fila_actual = _escribir_par('GPU disponible:', f"{torch.cuda.is_available()} ({torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU'})", fila_actual)
        fila_actual = _escribir_par('Versión script:', 'hybrid_search_colab_v2.2 (Pipeline IR Híbrido)', fila_actual)
        fila_actual = _escribir_par('hf_transfer activo:', os.environ.get('HF_HUB_ENABLE_HF_TRANSFER', '0') == '1', fila_actual)
        fila_actual = _escribir_par('Cache embeddings usado:', f"{'Sí' if cache_loaded_v2 else 'No (miss o desactivado)'}", fila_actual)

        # Ajustar anchos de columna
        ws_meta.column_dimensions['A'].width = 32
        ws_meta.column_dimensions['B'].width = 50
        ws_meta.column_dimensions['C'].width = 25
        ws_meta.column_dimensions['D'].width = 25

        # Freeze la fila de título
        ws_meta.freeze_panes = 'A3'

        print("   ✅ Hoja 'Metadata' agregada al Excel (11 secciones, reproductibilidad garantizada)")

    # ==================================================================
    # [v2.4.1] HOJA SCREENING MANUAL — herramienta de decisión humana (OPCIONAL, default OFF)
    # 17 columnas: 11 locked (datos del pipeline) + 6 editables (decisión humano)
    # Incluye dropdowns (Data Validation), Abstract para leer, PDF link clicable
    # ==================================================================
    if exportar_excel and agregar_hoja_screening:
        from openpyxl.worksheet.datavalidation import DataValidation

        # Crear hoja Screening_Manual después de Resultados
        if 'Screening_Manual' in wb.sheetnames:
            del wb['Screening_Manual']
        ws_scr = wb.create_sheet('Screening_Manual')

        # Subset para hoja de screening (usa _n_screening determinado por export_top_n)
        df_scr = df_export.head(_n_screening).copy()

        # Headers (17 columnas — v2.4.1: eliminadas Match_BM25 y Match_SBERT, añadida Abstract, PDF es link)
        headers_scr = [
            'Rank', 'Title', 'Authors', 'Year', 'Abstract', 'DOI', 'Source',
            'Relevancia_%', 'PDF_Gratis', 'Atrapado_Por', 'Términos_Match',
            'Decisión', 'Razón_Exclusión', 'Notas', 'Sección_Tesis',
            'Reviewer_1', 'Reviewer_2'
        ]

        # Estilos para headers
        header_fill = PatternFill(start_color='1E40AF', end_color='1E40AF', fill_type='solid')
        header_font = Font(bold=True, color='FFFFFF', size=11)
        header_align = Alignment(horizontal='center', vertical='center', wrap_text=True)

        # Datos locked (solo lectura visual, fondo gris claro)
        locked_fill = PatternFill(start_color='F3F4F6', end_color='F3F4F6', fill_type='solid')

        # Datos editables (fondo blanco)
        editable_fill = PatternFill(start_color='FFFFFF', end_color='FFFFFF', fill_type='solid')

        # Escribir headers
        for col_idx, header in enumerate(headers_scr, 1):
            cell = ws_scr.cell(row=1, column=col_idx, value=header)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = header_align

        # Escribir datos
        for row_idx, (_, row) in enumerate(df_scr.iterrows(), 2):
            # Columnas locked (1-11)
            ws_scr.cell(row=row_idx, column=1, value=int(row.get('Rank', row_idx-1)))
            ws_scr.cell(row=row_idx, column=2, value=str(row.get('title', ''))[:32000])
            ws_scr.cell(row=row_idx, column=3, value=str(row.get('authors', ''))[:32000])
            ws_scr.cell(row=row_idx, column=4, value=str(row.get('year', '')))
            # [v2.4.1] Abstract añadido — crítico para decisión incluir/excluir
            ws_scr.cell(row=row_idx, column=5, value=str(row.get('abstract', ''))[:32000])
            ws_scr.cell(row=row_idx, column=6, value=_limpiar_doi_v2(row.get('doi', '')))
            ws_scr.cell(row=row_idx, column=7, value=str(row.get('source_file', '')))
            ws_scr.cell(row=row_idx, column=8, value=float(row.get('Relevancia_Absoluta (%)', 0)))
            # [v2.4.1] PDF_Gratis ahora muestra el URL clicable en vez de "Sí/No"
            pdf_url = str(row.get('PDF Gratis', ''))
            if pdf_url and pdf_url != 'nan':
                cell_pdf = ws_scr.cell(row=row_idx, column=9, value=pdf_url)
                cell_pdf.hyperlink = pdf_url
                cell_pdf.font = Font(color='0563C1', underline='single')
            else:
                ws_scr.cell(row=row_idx, column=9, value='No disponible')
            ws_scr.cell(row=row_idx, column=10, value=str(row.get('Atrapado_Por', '')))
            ws_scr.cell(row=row_idx, column=11, value=str(row.get('Términos Match (BM25)', '')))

            # Columnas editables (12-17) — vacías al inicio
            # 12: Decisión, 13: Razón_Exclusión, 14: Notas, 15: Sección_Tesis, 16: Reviewer_1, 17: Reviewer_2

            # Aplicar fondo: locked (gris) para 1-11, editable (blanco) para 12-17
            for col in range(1, 12):
                ws_scr.cell(row=row_idx, column=col).fill = locked_fill
            for col in range(12, 18):
                ws_scr.cell(row=row_idx, column=col).fill = editable_fill

        n_rows_scr = len(df_scr)

        # Data Validation (dropdowns) para columnas editables
        # Columna 12 (Decisión): Incluir / Excluir / Tal vez / Duplicado
        dv_decision = DataValidation(
            type='list',
            formula1='"Incluir,Excluir,Tal vez,Duplicado"',
            allow_blank=True,
            showDropDown=False
        )
        dv_decision.add(f'L2:L{n_rows_scr+1}')
        ws_scr.add_data_validation(dv_decision)

        # Columna 13 (Razón_Exclusión) — 19 opciones estándar Covidence/Cochrane
        razones_str = '"Fuera de alcance,Población incorrecta,Intervención incorrecta,Comparador incorrecto,Outcomes incorrectos,Diseño de estudio incorrecto,Contexto incorrecto,Período temporal incorrecto,Método no aplicable,Sin validación empírica,Idioma no relevante,Tipo documento no válido,Solo abstract de conferencia,Paper retractado,Acceso restringido,Sin datos extraíbles,Calidad metodológica baja,Duplicado,Otro"'
        dv_razon = DataValidation(type='list', formula1=razones_str, allow_blank=True)
        dv_razon.add(f'M2:M{n_rows_scr+1}')
        ws_scr.add_data_validation(dv_razon)

        # Columna 15 (Sección_Tesis)
        dv_seccion = DataValidation(
            type='list',
            formula1='"Introducción,Marco teórico,Metodología,Casos de aplicación,Discusión,Trabajo futuro,No aplica"',
            allow_blank=True
        )
        dv_seccion.add(f'O2:O{n_rows_scr+1}')
        ws_scr.add_data_validation(dv_seccion)

        # Formato visual adicional
        # Freeze panes: fila 1 + columnas 1-2 (Rank + Title)
        ws_scr.freeze_panes = 'C2'

        # Auto-filter en todos los headers (17 columnas A-Q)
        ws_scr.auto_filter.ref = f'A1:Q{n_rows_scr+1}'

        # Ancho de columnas (17 columnas A-Q)
        ws_scr.column_dimensions['A'].width = 6    # Rank
        ws_scr.column_dimensions['B'].width = 50   # Title
        ws_scr.column_dimensions['C'].width = 25   # Authors
        ws_scr.column_dimensions['D'].width = 8    # Year
        ws_scr.column_dimensions['E'].width = 80   # Abstract (ancho para lectura)
        ws_scr.column_dimensions['F'].width = 30   # DOI
        ws_scr.column_dimensions['G'].width = 15   # Source
        ws_scr.column_dimensions['H'].width = 12   # Relevancia_%
        ws_scr.column_dimensions['I'].width = 40   # PDF_Gratis (URL clicable)
        ws_scr.column_dimensions['J'].width = 18   # Atrapado_Por
        ws_scr.column_dimensions['K'].width = 40   # Términos_Match
        ws_scr.column_dimensions['L'].width = 12   # Decisión
        ws_scr.column_dimensions['M'].width = 25   # Razón_Exclusión
        ws_scr.column_dimensions['N'].width = 35   # Notas
        ws_scr.column_dimensions['O'].width = 20   # Sección_Tesis
        ws_scr.column_dimensions['P'].width = 12   # Reviewer_1
        ws_scr.column_dimensions['Q'].width = 12   # Reviewer_2

        # Wrap text en columnas con texto largo (incluido Abstract)
        for col_letter in ['B', 'C', 'E', 'F', 'K', 'N']:
            for row_idx in range(2, n_rows_scr + 2):
                ws_scr[f'{col_letter}{row_idx}'].alignment = Alignment(wrap_text=True, vertical='top')

        print(f"   ✅ [v2.4.1] Hoja 'Screening_Manual' agregada ({n_rows_scr} papers, 17 columnas con dropdowns)")
        print("      📋 Columnas: Rank, Title, Authors, Year, Abstract, DOI, Source, Relevancia_%, PDF(link), Atrapado_Por, Términos_Match")
        print("      📝 Editables: Decisión, Razón_Exclusión (19 opciones), Notas, Sección_Tesis, Reviewer_1, Reviewer_2")
        print("      💡 Abstract incluido para leer y decidir incluir/excluir sin salir de Excel")
        print("      💡 PDF_Gratis muestra URL clicable directo al PDF")

    wb.save(output_xlsx)

# --- EXPORTAR TAMBIÉN CSV (mismo nombre, extensión .csv) ---
# [v2.4] Usa df_export (subset Top-N) en lugar de df_final completo
if exportar_csv:
    df_export.to_csv(output_csv, index=False, encoding='utf-8-sig')  # utf-8-sig para compatibilidad con Excel al abrir CSV
else:
    print("   ℹ️ [v2.1] exportar_csv=False: omitiendo generación de CSV.")

# --- DESCARGA AUTOMÁTICA: Excel + CSV ---
downloaded_files = []
archivos_a_descargar = []
if exportar_excel:
    archivos_a_descargar.append(output_xlsx)
if exportar_csv:
    archivos_a_descargar.append(output_csv)
for fpath in archivos_a_descargar:
    try:
        files.download(fpath)
        downloaded_files.append(fpath)
    except Exception:
        pass  # Se maneja abajo

if downloaded_files:
    files_list_html = ''.join([f'<li style="font-family: monospace; margin: 2px 0;">{f}</li>' for f in downloaded_files])
    display(HTML(f"""
    <div style="background-color: #ecfdf5; border: 1px solid rgba(5, 150, 105, 0.2); padding: 16px; border-radius: 8px; font-family: 'Fira Sans', sans-serif; margin-top: 16px;">
        <div style="color: #047857; font-weight: 600; font-size: 14px; margin-bottom: 4px;">✅ Archivos Generados Exitosamente</div>
        <div style="color: #065f46; font-size: 13px;">Se descargaron automáticamente:</div>
        <ul style="color: #065f46; font-size: 12px; margin: 6px 0 0 0; padding-left: 20px;">{files_list_html}</ul>
        <div style="color: #6b7280; font-size: 11px; margin-top: 8px;">🕐 Generado: {now_peru.strftime('%d/%m/%Y %H:%M:%S')} (Hora Perú UTC-5)</div>
    </div>
    """))
else:
    display(HTML(f"""
    <div style="background-color: #fffbeb; border: 1px solid rgba(217, 119, 6, 0.2); padding: 16px; border-radius: 8px; font-family: 'Fira Sans', sans-serif; margin-top: 16px;">
        <div style="color: #b45309; font-weight: 600; font-size: 14px; margin-bottom: 4px;">⚠️ Archivos Generados (Descarga Manual)</div>
        <div style="color: #92400e; font-size: 13px;">Los archivos <b>{output_xlsx}</b> y <b>{output_csv}</b> fueron creados en Colab pero debes descargarlos manualmente desde el panel lateral 📁.</div>
        <div style="color: #6b7280; font-size: 11px; margin-top: 8px;">🕐 Generado: {now_peru.strftime('%d/%m/%Y %H:%M:%S')} (Hora Perú UTC-5)</div>
    </div>
    """))

# ==============================================================================
# [v2.0 NUEVO] BLOQUE 7.5: EXPORTACIÓN BIBTEX Y RIS (Zotero/Mendeley/EndNote)
# ==============================================================================
archivos_extra_v2 = []
if exportar_bibtex:
    print("   📚 [v2.0] Generando BibTeX...")
    output_bib = f"{base_filename}.bib"

    def _escapar_bibtex_v2(s):
        if not s: return ''
        s = str(s).replace('\\', '\\\\').replace('{', '\\{').replace('}', '\\}')
        s = s.replace('&', '\\&').replace('%', '\\%').replace('#', '\\#')
        s = s.replace('_', '\\_').replace('^', '\\^').replace('~', '\\~')
        return s

    def _generar_bibtex_key_v2(titulo, year, primer_autor):
        palabras = re.findall(r'[a-zA-Z]+', str(titulo))[:3]
        apellidos = re.findall(r'[a-zA-Z]+', str(primer_autor))
        primero = apellidos[0].lower() if apellidos else 'anon'
        year_str = str(year)[:4] if year else 'XXXX'
        key = f"{primero}{year_str}{palabras[0].lower() if palabras else 'paper'}"
        return re.sub(r'[^a-zA-Z0-9]', '', key)

    # [v2.4] Usa df_export (subset Top-N) en lugar de df_final
    with open(output_bib, 'w', encoding='utf-8') as f:
        for idx, row in df_export.iterrows():
            key = _generar_bibtex_key_v2(row.get('title', ''), row.get('year', ''),
                                          str(row.get('authors', '')).split(',')[0])
            f.write(f"@article{{{key},\n")
            f.write(f"  title = {{{_escapar_bibtex_v2(row.get('title', ''))}}},\n")
            autores_str = _escapar_bibtex_v2(row.get('authors', ''))
            f.write(f"  author = {{{autores_str}}},\n")
            f.write(f"  year = {{{row.get('year', '')}}},\n")
            doi = _limpiar_doi_v2(row.get('doi', ''))
            if doi:
                f.write(f"  doi = {{{doi}}},\n")
            abstract = _escapar_bibtex_v2(row.get('abstract', ''))
            if abstract:
                f.write(f"  abstract = {{{abstract}}},\n")
            keywords = _escapar_bibtex_v2(row.get('all_keywords', ''))
            if keywords:
                f.write(f"  keywords = {{{keywords}}},\n")
            f.write("}\n\n")

    archivos_extra_v2.append(output_bib)
    print(f"   ✅ BibTeX: {output_bib} ({len(df_export)} entradas)")

if exportar_ris:
    print("   📚 [v2.0] Generando RIS...")
    output_ris = f"{base_filename}{_suffix_export}.ris"
    # [v2.4] Usa df_export (subset Top-N) en lugar de df_final
    with open(output_ris, 'w', encoding='utf-8') as f:
        for idx, row in df_export.iterrows():
            f.write("TY  - JOUR\n")
            f.write(f"TI  - {row.get('title', '')}\n")
            autores = str(row.get('authors', '')).split(';')
            for au in autores:
                au = au.strip()
                if au:
                    f.write(f"AU  - {au}\n")
            f.write(f"PY  - {row.get('year', '')}\n")
            doi = _limpiar_doi_v2(row.get('doi', ''))
            if doi:
                f.write(f"DO  - {doi}\n")
            abstract = row.get('abstract', '')
            if abstract:
                abstract_flat = str(abstract).replace('\n', ' ').replace('\r', ' ')
                f.write(f"AB  - {abstract_flat}\n")
            keywords = str(row.get('all_keywords', ''))
            for kw in keywords.split(';'):
                kw = kw.strip()
                if kw:
                    f.write(f"KW  - {kw}\n")
            f.write("ER  - \n\n")

    archivos_extra_v2.append(output_ris)
    print(f"   ✅ RIS: {output_ris} ({len(df_export)} entradas)")

# [v2.3.2] NUEVO: EXPORTACIÓN ASReview COMPATIBLE
# Formato: CSV con columnas estándar ASReview para import directo
# Referencia: https://asreview.readthedocs.io/en/latest/data_preparation.html
if exportar_asreview:
    print("   🎯 [v2.3.2] Generando CSV compatible con ASReview...")
    output_asreview = f"{base_filename}{_suffix_export}_asreview.csv"

    # ASReview requiere estas columnas (en este orden):
    # record_id, title, abstract, authors, doi, year, keywords
    # [v2.4] Usa df_export (subset Top-N) en lugar de df_final
    df_asreview = pd.DataFrame()
    df_asreview['record_id'] = range(1, len(df_export) + 1)
    df_asreview['title'] = df_export['title'].fillna('').astype(str)
    df_asreview['abstract'] = df_export['abstract'].fillna('').astype(str)
    # Autores: ASReview espera formato "Author1; Author2; Author3"
    df_asreview['authors'] = df_export['authors'].fillna('').astype(str).apply(
        lambda x: '; '.join([a.strip() for a in str(x).replace(',', ';').split(';') if a.strip()])
    )
    # DOI: limpiar formato (quitar URL prefix si existe)
    df_asreview['doi'] = df_export['doi'].fillna('').astype(str).apply(
        lambda x: x.replace('https://doi.org/', '').replace('http://doi.org/', '').strip() if x != 'N/A' else ''
    )
    df_asreview['year'] = df_export['year'].fillna('').astype(str)
    df_asreview['keywords'] = df_export['all_keywords'].fillna('').astype(str)

    # Guardar como CSV UTF-8 con BOM (ASReview recomienda UTF-8)
    df_asreview.to_csv(output_asreview, index=False, encoding='utf-8')

    archivos_extra_v2.append(output_asreview)
    n_papers = len(df_asreview)
    print(f"   ✅ ASReview CSV: {output_asreview} ({n_papers} papers)")
    print("   📖 Para usar en ASReview:")
    print("      1. Instala ASReview: pip install asreview")
    print(f"      2. Carga el CSV: asreview lab {output_asreview}")
    print(f"      3. ASReview hará active learning sobre tus {n_papers} papers rankeados")
    print("   💡 Tip: este CSV ya viene ordenado por relevancia (top del pipeline primero),")
    print("      lo que ayuda a ASReview a converger más rápido en su active learning loop.")

# ==============================================================================
# [v2.4] SEED PACK PARA SNOWBALLING VISUAL EXTERNO
# Genera CSV con Top-20 papers para importar a herramientas de discovery visual:
#   1. Research Rabbit (researchrabbit.ai) — discovery visual por similitud
#   2. Local Citation Network (localcitationnetwork.github.io) — snowballing técnico
#   3. Litmaps (litmaps.com) — monitoreo temporal de literatura
# Las 3 herramientas permiten importar semillas y exportar CSV reingresable al pipeline.
# ==============================================================================
# [v2.4.1] Seed Pack ahora es OPCIONAL via @param exportar_seed_pack
if exportar_seed_pack:
    print("   🐰 [v2.4] Generando Seed Pack para snowballing visual externo...")
    output_seed = f"{base_filename}{_suffix_export}_seed_pack_top20.csv"

# Tomar Top-20 del ranking (o menos si hay menos papers)
    df_seed = df_export.head(min(20, len(df_export))).copy()

    # Seleccionar columnas estándar que las 3 herramientas aceptan
    seed_pack = pd.DataFrame()
    seed_pack['Rank'] = df_seed['Rank'] if 'Rank' in df_seed.columns else range(1, len(df_seed) + 1)
    seed_pack['Title'] = df_seed['title'].fillna('').astype(str)
    seed_pack['DOI'] = df_seed['doi'].fillna('').astype(str).apply(
        lambda x: _limpiar_doi_v2(x) if x != 'N/A' else ''
    )
    seed_pack['Year'] = df_seed['year'].fillna('').astype(str)
    seed_pack['Authors'] = df_seed['authors'].fillna('').astype(str)
    seed_pack['Source'] = df_seed['source_file'].fillna('').astype(str)
    seed_pack['Relevancia_%'] = df_seed['Relevancia_Absoluta (%)'] if 'Relevancia_Absoluta (%)' in df_seed.columns else ''
    seed_pack['PDF_Gratis'] = df_seed['PDF Gratis'].fillna('').astype(str).apply(
        lambda x: 'Sí' if x else 'No'
    )

    # Guardar CSV UTF-8 (compatible con las 3 herramientas)
    seed_pack.to_csv(output_seed, index=False, encoding='utf-8')

    archivos_extra_v2.append(output_seed)
    n_seed = len(seed_pack)
    print(f"   ✅ Seed Pack: {output_seed} ({n_seed} papers Top-{n_seed})")
    print()
    print("   📖 Para expandir tu corpus mediante snowballing visual externo:")
    print()
    print("      1. Research Rabbit (researchrabbit.ai)")
    print("         → Snowballing visual + recomendaciones por similitud")
    print("         → Importa vía integración Zotero o archivo BibTeX")
    print("         → Exporta CSV (DOI, Title, Authors, Year, Abstract, Journal)")
    print("         → Gratis (requiere registro)")
    print()
    print("      2. Local Citation Network (localcitationnetwork.github.io) ⭐ RECOMENDADO")
    print("         → Snowballing técnico con red de citas interactiva")
    print("         → Pega lista de DOIs directamente (uno por fila)")
    print("         → Exporta CSV, RIS, BibTeX, JSON")
    print("         → 100% gratis y open source (sin login)")
    print()
    print("      3. Litmaps (litmaps.com)")
    print("         → Mapa iterativo + monitoreo de literatura en tiempo real")
    print("         → Importa BibTeX/RIS o bulk DOIs manual")
    print("         → Exporta CSV, BibTeX, RIS")
    print("         → Plan gratis: 20 semillas + 100 papers por mapa")
    print()
    print("   💡 Flujo recomendado (snowballing visual externo):")
    print(f"      a) Genera seed pack con este pipeline (Top-{n_seed} papers)")
    print("      b) Importa a 1-2 de estas herramientas")
    print("      c) Exporta nuevos papers descubiertos en CSV")
    print("      d) Vuelve a correr este pipeline con corpus ampliado")
    print()

# Descarga automática de BibTeX/RIS/ASReview/Seed Pack
for fpath in archivos_extra_v2:
    try:
        files.download(fpath)
    except Exception:
        pass

if archivos_extra_v2:
    display(HTML(f"""
    <div style="background-color: #fef3c7; border: 1px solid rgba(217, 119, 6, 0.3); padding: 12px 16px; border-radius: 8px; margin-top: 12px;">
        <div style="color: #92400e; font-weight: 600; font-size: 13px;">📚 [v2.0] Archivos para gestores de referencia generados</div>
        <div style="color: #78350f; font-size: 12px; margin-top: 4px;">
            Importa estos archivos a Zotero, Mendeley o EndNote para gestionar tu bibliografía:
            <ul style="margin: 4px 0;">
                {''.join(f'<li><code>{f}</code></li>' for f in archivos_extra_v2)}
            </ul>
        </div>
    </div>
    """))

# ==============================================================================
# BLOQUE 7: PRÓXIMOS PASOS - PROMPTS PARA PROFUNDIZACIÓN CON IAs (FASE 2 a 4)
# ==============================================================================
display(HTML('<hr style="border: 0; height: 1px; background: rgba(15, 23, 42, 0.06); margin: 30px 0;">'))
print_banner("Paso 5: Tu Siguiente Misión (Extracción Profunda de PDFs)", color="#E11D48", icon="🤖")
display(HTML("<p style='color: #666;'><i>(👆 <b>Nota:</b> La Tabla Interactiva se generó con éxito. Haz scroll hacia <b>ARRIBA</b> de esta celda para explorarla).</i></p>"))

next_steps_md = """
¡Felicidades por completar el filtrado híbrido! Literalmente la IA de Colab acaba de hacerte el trabajo sucio de leer y rankear por relevancia 500+ papers basándose en su abstract.

Ahora necesitas **datos crudos desde adentro de los PDFs**. Descarga los 20 mejores artículos rankeados en tu Excel, abre una nueva ventana con ChatGPT(Plus)/Claude(Pro) y pégale exactamente la siguiente guía interactiva.

> ⚠️ **Metodología mejorada (v2.1):** el Bloque 7 original era un solo prompt monolítico que pedía extraer Y evaluar Y sintetizar al mismo tiempo — eso mezclaba datos duros con interpretación y era propenso a alucinaciones numéricas. Ahora está dividido en **5 fases especializadas** inspiradas en la literatura sobre IR multi-agente (meta-pipe, ChatCite): cada fase tiene un rol único, evita contaminación de contexto, y separa extracción verbatim de síntesis interpretativa. Pega cada prompt en secuencia, esperando a que la IA termine uno antes de pegar el siguiente.

---

### ✅ FASE 1: EXTRACCIÓN VERBATIM (Pegar en ChatGPT/Claude con los 20 PDFs adjuntos)

**Instrucción para ti:** Adjunta los **20 PDFs completos** del Pódium a tu IA favorita y pégale el prompt de abajo.
*(⚠️ IMPORTANTE: Algunas IAs como ChatGPT tienen límite de archivos por mensaje. Si no te permite subir los 20 juntos, hazlo por lotes de 10. Solo súbelos en bloques y cuando termines de adjuntar el último bloque, pégale esta instrucción).*

> **Tu rol:** Eres un EXTRACTOR VERBATIM. Tu única función es transcribir datos duros del PDF, SIN opinar, SIN interpretar, SIN sintetizar. Eres un escáner, no un analista.
>
> **Instrucción:**
> Lee cada PDF completo y extrae SOLO datos verbatim (transcripción literal del documento):
>
> - **Datos cuantitativos exactos:** % de mejora, reducción de costos, variaciones de tiempo, P-values, coeficientes, tamaños de muestra (n=), niveles de servicio (ej. OTIF, fill rate), umbrales. Transcribe el número EXACTO como aparece, con su unidad.
> - **Metodología y software:** técnica usada (ej. simulación discreta, M/M/c, EOQ, (R,s,S)), software/herramienta (ej. AnyLogic, Arena, Odoo, Python, R), ecuaciones estructurales principales.
> - **Sector y contexto industrial:** industria (ej. metalmecánico, automotriz, farmacéutico), tipo de producción (MTO, MTS, ATO), escala (SME, multinacional).
> - **Limitaciones declaradas por los autores:** transcribe textualmente la sección "Limitations" o "Future Work" si existe.
>
> **Reglas estrictas:**
> 1. NO interpretes ni sintetices. Solo transcribe.
> 2. Si un dato no está en el PDF, escribe "N/D" (no disponible) — NO lo inventes.
> 3. Cita el número de página entre paréntesis cuando extraigas un dato crítico.
>
> **Formato de salida esperado para CADA paper:**
> ```
> PAPER #[número] — [Título corto]
> - Datos cuantitativos: [lista con unidades y %página]
> - Metodología: [técnica + software]
> - Sector: [industria + tipo producción + escala]
> - Limitaciones: [transcripción textual o "N/D"]
> ```
>
> Procesa los 20 papers en orden. Al terminar, responde únicamente: *"Extracción verbatim completada para los 20 documentos. Listo para la Fase 2."* y resalta 3 hallazgos numéricos que te hayan llamado la atención por su precisión o magnitud.

---

### ✅ FASE 2: EVALUACIÓN METODOLÓGICA (Pegar en el mismo chat, después de que termine la Fase 1)

> **Tu rol:** Eres un METODÓLOGO. Tu función es evaluar el RIGOR CIENTÍFICO de cada paper, no su contenido. Eres crítico pero constructivo.
>
> **Instrucción:**
> Usando la extracción verbatim de la Fase 1, evalúa cada paper en estos 5 criterios:
>
> 1. **Validación estadística:** ¿reporta intervalos de confianza, P-values, o test de hipótesis? ¿Cuál?
> 2. **Reproducibilidad:** ¿detalla suficientemente el setup experimental (parámetros, datos de entrada, supuestos) para que otro investigador lo replique? Sí/Parcial/No.
> 3. **Tamaño de muestra adecuado:** ¿n es estadísticamente suficiente para las conclusiones? Justifica.
> 4. **Comparación con baseline:** ¿compara contra un escenario de referencia (estado actual, política anterior, benchmark)? Sí/No.
> 5. **Rigor de la validación del modelo:** si es simulación, ¿valida contra datos reales? Si es modelo analítico, ¿verifica con caso numérico?
>
> **Formato de salida esperado para CADA paper:**
> ```
> PAPER #[n] — Evaluación metodológica:
> - Validación estadística: [Sí/No + detalle]
> - Reproducibilidad: [Sí/Parcial/No + justificación]
> - Tamaño muestra: [adecuado/insuficiente + n=]
> - Comparación baseline: [Sí/No + contra qué]
> - Validación modelo: [descripción o N/D]
> - Score metodológico: [Alto/Medio/Bajo] + razón en 1 línea
> ```
>
> Al terminar los 20, responde: *"Evaluación metodológica completada. Listo para la Fase 3."*

---

### ✅ FASE 3: RELEVANCIA CONTEXTUAL PARA TU TESIS (Pegar después de que termine la Fase 2)

> **Tu rol:** Eres un ASESOR DE TESIS. Tu función es juzgar cómo cada paper específicamente APOYA, REFUTA o es TANGENCIAL a MI tesis. No generalices; usa citas textuales cortas como evidencia.
>
> **Mi thesis_target (la query maestra de mi tesis):**
> ```
> """ + thesis_target.strip() + """
> ```
>
> **Instrucción:**
> Para cada paper, responde:
>
> 1. **Veredicto:** Apoya / Refuta / Tangencial / Marco teórico (define cuál).
> 2. **Cita textual clave:** una frase EXACTA del paper (máx 30 palabras, entre comillas) que justifica tu veredicto. Incluye número de página.
> 3. **Aporte específico a mi tesis:** ¿para qué sección concreta me sirve? (Justificación del problema / Marco teórico / Metodología / Discusión de resultados / Conclusiones). Sé específico.
> 4. **Riesgo de usar este paper:** ¿hay algo que mi tribunal podría cuestionar si lo cito? (ej. paper antiguo, revista de bajo impacto, sample size pequeño).
>
> **Formato de salida esperado para CADA paper:**
> ```
> PAPER #[n] — Relevancia contextual:
> - Veredicto: [Apoya/Refuta/Tangencial/Marco teórico]
> - Cita clave: "[frase exacta]" (p. X)
> - Aporte a sección: [sección concreta + cómo]
> - Riesgo de citación: [descripción o "Ninguno"]
> ```
>
> Al terminar los 20, responde: *"Relevancia contextual completada. Listo para la Fase 4."*

---

### ✅ FASE 4: DETECCIÓN DE CONTRADICCIONES CROSS-PAPER (Pegar después de la Fase 3)

> **Tu rol:** Eres un AUDITOR DE CONTRADICCIONES. Tu función es encontrar dónde los 20 papers **se contradicen entre sí**, discrepan en magnitud de efectos, o usan definiciones incompatibles. Esto es ORO para tu sección de Discusión.
>
> **Instrucción:**
> Compara los hallazgos cuantitativos y metodológicos extraídos en Fases 1-2 entre TODOS los papers. Identifica:
>
> 1. **Contradicciones directas:** papers que reportan efectos opuestos para la misma variable (ej. paper A dice JIT reduce lead time 30%, paper B dice lo aumenta 15%).
> 2. **Discrepancias de magnitud:** mismo efecto, pero magnitudes muy distintas (ej. reducción de costos de 5% vs 45% en contextos similares).
> 3. **Definiciones incompatibles:** papers que usan el mismo término (ej. "safety stock") con definiciones operacionales distintas.
> 4. **Consenso fuerte:** 3+ papers que reportan el mismo hallazgo con magnitud similar (esto valida tu hipótesis).
>
> **Formato de salida esperado:**
> ```
> CONTRADICCIONES Y CONSENSOS DETECTADOS:
>
> 🔴 Contradicciones directas:
> - [Paper A vs Paper B]: [descripción + citas]
> ...
>
> 🟡 Discrepancias de magnitud:
> - Variable [X]: Paper A reporta [valor], Paper B reporta [valor] — posible causa: [diferencia metodológica]
> ...
>
> 🟠 Definiciones incompatibles:
> - Término "[Y]": Paper A lo define como [...], Paper C como [...]
> ...
>
> 🟢 Consensos fuertes (3+ papers de acuerdo):
> - Hallazgo: [...] — apoyado por Papers [A, C, F]
> ...
> ```
>
> Al terminar, responde: *"Auditoría de contradicciones completada. Listo para la Fase 5 de síntesis."*

---

### ✅ FASE 5: SÍNTESIS FINAL EN TABLA DE 10 COLUMNAS (Pegar después de la Fase 4)

> **Tu rol:** Eres un SINTETIZADOR. Tu única función es CONSOLIDAR en una tabla lo que ya extrajiste en las 4 fases anteriores. NO leas los PDFs de nuevo — usa solo lo que ya está en tu memoria del chat.
>
> **Instrucción Final:**
> Construye la tabla comparativa definitiva consolidando la información profunda extraída en Fases 1-4. Integra los datos empíricos reales (Fase 1), la evaluación metodológica (Fase 2), la relevancia contextual (Fase 3) y las contradicciones detectadas (Fase 4).
>
> La columna "Resultados Principales" debe ser estrictamente empírica/cuantitativa, ideal para la Discusión de mi tesis. La columna "Aporte Estratégico" debe mencionar si el paper participa en alguna contradicción o consenso detectado en Fase 4.
>
> **Estructura estricta de la tabla (No omitas ni fusiones columnas, usa Markdown riguroso nivel ingeniería):**
> 1. N° (Del 1 al 20, ordenado por Score del Cross-Encoder)
> 2. Relevancia / Tipo de Aporte (Alta/Media/Baja | Teórico/Metodológico/Empírico) — de Fase 3
> 3. Referencia, Fuente e Industria (Autor y Año, DOI, Base de datos y Sector de aplicación) — de Fase 1
> 4. Título del Artículo
> 5. Objetivo(s) del paper
> 6. Metodología Empleada (Herramientas, simuladores, ecuaciones estructurales) — de Fase 1
> 7. Resultados Principales (Datos Cuantitativos verbatim con unidades. Prioriza % de variación, indicadores de eficiencia, métricas de validación. **DA TODOS LOS DATOS RELEVANTES**) — de Fase 1
> 8. Conclusiones Relevantes (Directas del documento, sin interpretar)
> 9. Aporte Estratégico a la Tesis (¿para qué sección me sirve? ¿participa en contradicción o consenso de Fase 4?) — de Fases 3 y 4
> 10. Score del Cross-Encoder y Ranking Inicial (Del 1 al 20 basado en el Match previo del pipeline)
>
> Después de la tabla, agrega una sección **"⚠️ Contradicciones a discutir en la tesis"** listando los 3 hallazgos más relevantes de la Fase 4 que deberías abordar explícitamente en tu Discusión.

---

### 💡 Por qué esta secuencia de 5 fases funciona mejor que un solo prompt

1. **Evita alucinaciones numéricas:** la Fase 1 solo transcribe, no interpreta. Las cifras llegan verbatim con cita de página.
2. **Contexto limpio por función:** cada fase tiene un rol único, sin mezclar extracción con evaluación.
3. **Auditable por bloques:** si tu asesor cuestiona un dato del paper #7, puedes mostrarle la Fase 1 de ese paper específico.
4. **Prepara tu Discusión:** la Fase 4 (contradicciones cross-paper) es exactamente lo que tu tribunal espera ver en la sección "Discusión" de tu tesis.
5. **Reproducible:** si otro investigador pega los mismos PDFs con los mismos prompts, obtendrá resultados comparables.

**Tiempo estimado total:** 30-60 minutos de procesamiento en ChatGPT Plus o Claude Pro (dependiendo del largo de los PDFs). Las Fases 1-3 consumen ~80% del tiempo; las Fases 4-5 son rápidas porque solo consolidan.
"""
from IPython.display import Markdown
display(Markdown(next_steps_md))

end_time_global = time.time()
total_time_seconds = end_time_global - start_time_global
display(HTML(f"""
<div style="background-color: #f8fafc; border-left: 4px solid #3b82f6; padding: 12px; margin-top: 20px; font-family: 'Fira Sans', sans-serif;">
    <h4 style="margin: 0 0 8px 0; color: #1e40af;">⏱️ Tiempo Total de Ejecución del Pipeline</h4>
    <p style="margin: 0; font-size: 14px; color: #334155;">El procesamiento completo (desde la ingesta hasta el Reranking neuronal) tomó <b>{total_time_seconds:.2f} segundos</b> (<i>{total_time_seconds/60:.2f} minutos</i>).</p>
</div>
"""))

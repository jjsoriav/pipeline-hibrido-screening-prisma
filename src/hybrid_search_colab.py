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
# ==============================================================================

# ==============================================================================
# 🚀 SISTEMA DE BÚSQUEDA "STATE OF THE ART" (RETRIEVE & RE-RANK)
# ==============================================================================
# BLOQUE 1: INSTALACIÓN DE DEPENDENCIAS E IMPORTACIONES
# ==============================================================================
!pip install -q sentence-transformers pandas numpy rank_bm25 itables plotly tqdm openpyxl xlrd

import pandas as pd
import time
start_time_global = time.time()
import numpy as np
import io
import re
import os
import glob
import time
import torch
from google.colab import files
from sentence_transformers import SentenceTransformer, CrossEncoder, util
from rank_bm25 import BM25Okapi
from IPython.display import display, HTML
import plotly.express as px
from itables import init_notebook_mode, show
from tqdm.auto import tqdm

init_notebook_mode(all_interactive=True)

# --- VERIFICACIÓN DE GPU ---
if torch.cuda.is_available():
    gpu_name = torch.cuda.get_device_name(0)
    gpu_mem = torch.cuda.get_device_properties(0).total_memory / 1024**3
    print(f"✅ GPU DETECTADA: {gpu_name} ({gpu_mem:.1f} GB VRAM)")
    print(f"   Tiempos verificados en T4: MPNet ~8 min / Nomic ~31 min para 20,000 artículos.")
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
# NO redactes esto a mano como si fuera Google. Sigue ESTRICTAMENTE estas reglas matemáticas:
#
# REGLA 1: LONGITUD EXACTA (Evita el Truncamiento)
# El texto DEBE tener entre 50 y 250 palabras (Un párrafo).
# - Si superas las 300 palabras (~384 tokens), la IA SBERT cortará el texto y juzgará a ciegas.
# - Si es muy corto, pierdes potencial de encontrar sinónimos.
#
# REGLA 2: DENSIDAD TÉCNICA (Evita la Dilución BM25)
# Cero palabras de relleno ("En esta tesis quiero...", "La historia de la empresa...").
# Si pones basura léxica, el modelo BM25 posicionará papers basura.
# Solo usa: Variables medibles, nombres de metodologías, técnicas exactas, contexto industrial (EN INGLÉS).
#
# 🤖 MÉTODO RECOMENDADO (PROMPT PARA CHATGPT/CLAUDE):
# Sube tu protocolo de tesis a una IA y pégale exactamente esto:
# "Lee mi tesis y resume TODA la esencia técnica, el problema, el marco metodológico y las variables
# medibles en un ÚNICO párrafo denso de 150 palabras, en inglés. Escríbelo estructurado narrativa
# y semánticamente para ser ingerido por modelos SBERT-BiEncoder. Omite introducciones triviales,
# ve directo a algoritmos, industria, y métricas de optimización."
# ==============================================================================
thesis_target = """
Inventory management in metalworking SME (Make to Order - MTO). Reduce urgent purchases and rush deliveries.
Stochastic demand, custom manufacturing, aluminum profiles, glass.
Discrete event simulation, safety stock, reorder point, periodic review policy (R, s, S), min-max inventory.
Cost-benefit analysis, overstock, stockouts, supply chain optimization.
"""

# ==============================================================================
# BLOQUE 2.5: SELECTOR CENTRAL DE INTELIGENCIA Y PARÁMETROS (Antes de arrancar)
# ==============================================================================
# @markdown ### ⚙️ Parámetro de Extracción (Top-K por Fase)
# @markdown **ADVERTENCIA:** Alterar esto afecta el Recall vs Precision. "100" es estadísticamente riguroso para corpus <1500. Subir a "300" o "500" aumentará los encontrados, pero si tu corpus es pequeño (~800) anulará matemáticamente el filtro de las fases 1 y 2, enviando TODO al Cross-Encoder (Trampa Estadística).
top_k_retrieval = 100 # @param [100, 300, 500] {type:"raw"}

# @markdown ---
# @markdown ### 🧠 Motor Semántico (Bi-Encoder / Fase 2)
modelo_biencoder = "all-mpnet-base-v2 (EST\u00c1NDAR | 384 tokens | M\u00e1xima Estabilidad)" # @param ["all-mpnet-base-v2 (EST\u00c1NDAR | 384 tokens | M\u00e1xima Estabilidad)", "nomic-ai/nomic-embed-text-v1.5 (CONTEXTO EXTENDIDO | 8192 tokens | Abstracts Largos)"]

# @markdown ### 🤖 Arquitectura Neuronal (Cross-Encoder / Fase 3)
modelo_ranking = "cross-encoder/ms-marco-MiniLM-L-6-v2 (~2s | INGENIER\u00cdA | Algoritmos y Operaciones Exactas)" # @param ["cross-encoder/ms-marco-MiniLM-L-6-v2 (~2s | INGENIER\u00cdA | Algoritmos y Operaciones Exactas)", "mixedbread-ai/mxbai-rerank-large-v1 (~20s | NEGOCIOS | Administraci\u00f3n y Mercado)", "BAAI/bge-reranker-base (~15s | CIENCIAS SOCIALES | Letras y Conceptos)", "BAAI/bge-reranker-v2-m3 (~30s | MEDICINA | Abstracci\u00f3n Cl\u00ednica)"]

# @markdown ---
# @markdown <div style="font-size: 11px; color: #666; line-height: 1.4;">
# @markdown <b>📚 TAXONOMÍA DE ARQUITECTURAS MULTI-DISCIPLINARES</b><br>
# @markdown El sistema cuenta con un selector de cuádruple arquitectura iterativa. Los modelos operan en una Escalera de Abstracción:<br>
# @markdown <b>[1] ⚙️ INGENIERÍA (ms-marco)</b> &bull; <i>Especialidad:</i> Alta coincidencia operativa ("Buscador Avanzado"). Implacable buscando ecuaciones exactas y operaciones explícitas (Ej. EOQ, Odoo). <i>Uso Obligatorio:</i> Tesis correlacionales clásicas donde la presencia de la Variable Exacta dictamina la utilidad del paper.<br>
# @markdown <b>[2] 💼 NEGOCIOS (mxbai-large)</b> &bull; <i>Especialidad:</i> Adaptabilidad semántica general. Interpola increíblemente bien conceptos abstractos con lenguaje corporativo y de startups.<br>
# @markdown <b>[3] 🧠 CIENCIAS SOCIALES (bge-base)</b> &bull; <i>Especialidad:</i> Densidad cualitativa media. Destaca ante tesis que evalúan dinámicas abstractas mitigando el sobre-peso numérico y literal.<br>
# @markdown <b>[4] ⚕️ MEDICINA (Avanzado Súper-Abstracto)</b> &bull; <i>Especialidad:</i> Máxima asociación semántica mundial. Logra relacionar un cuadro general asumiendo contextos complejísimos. No usar para variables matemáticas exactas.<br>
# @markdown <br>
# @markdown <b>💡 CONCEPTOS CRÍTICOS (¡Leer para evitar destruir tus resultados!)</b><br>
# @markdown <b>1. La Paradoja de la IA (Analogía de la Ferretería):</b> Existe el falso mito de que el modelo "más avanzado o complejo" siempre es mejor. Si le pides a Ingeniería un "Tornillo de 5mm", te traerá exactamente un clavo de esa medida (Rígido). Si se lo pides al modelo más Abstracto, la IA interpretará tu necesidad de "unir bloques" y podría traerte "Pegamento Termoplástico". Por tanto, en tesis de Ingeniería, usar el modelo más complejo destruye el resultado matemático al inundarlo de filosofías (ej. Lean, JIT), perdiendo la ecuación literal.<br>
# @markdown <b>2. Polinización Cruzada:</b> Elija la red según el comportamiento que desee en su embudo, no estrictamente por su carrera. Un Administrador buscando metodologías matemáticas estrictas usará Ingeniería. Un Ingeniero investigando el estrés psicológico de sus obreros usará Ciencias Sociales.<br>
# @markdown <br>
# @markdown <b>🔬 MOTOR SEMÁNTICO (Bi-Encoder)</b><br>
# @markdown <b>[A] 📐 ESTÁNDAR (MPNet)</b> &bull; <i>Contexto:</i> 384 tokens (~250 palabras). El modelo de embeddings más descargado del mundo (~29M/mes). Máxima estabilidad y velocidad. Ideal para la mayoría de búsquedas en campos con terminología estandarizada.<br>
# @markdown <b>[B] 📏 CONTEXTO EXTENDIDO (Nomic v1.5)</b> &bull; <i>Contexto:</i> 8,192 tokens (21x más). Mismo tamaño de modelo (137M vs 110M), mismas dimensiones (768). Útil si los abstracts de tu campo son muy largos o usan terminología difusa. Los prefijos de tarea se agregan automáticamente.
# @markdown </div>

# ==============================================================================
# BLOQUE 3: ETL UNIVERSAL Y RESILIENTE (Limpieza de archivos académicos)
# ==============================================================================
# @markdown ### 📤 Método de Carga de Archivos
# @markdown Marca la casilla si tus archivos **ya están** en el panel lateral 📁 de Colab y no necesitas subir nada nuevo.
archivos_ya_en_panel = False # @param {type:"boolean"}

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
SUPPORTED_EXTENSIONS = ('.csv', '.txt', '.xls')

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

        elif file_ext == '.txt':
            # WOS exporta como tab-separated (\t) con encoding UTF-8 o UTF-8-BOM
            for enc in ['utf-8', 'utf-8-sig', 'latin-1', 'cp1252']:
                try:
                    df_temp = pd.read_csv(io.BytesIO(content), sep='\t', encoding=enc, on_bad_lines='skip', low_memory=False)
                    detected_enc = enc
                    break
                except UnicodeDecodeError:
                    continue
            if df_temp is None:
                print(f"   ⚠️ No se pudo decodificar {filename}. Saltando...")
                continue

        else:  # .csv
            # Cascada de encodings: intenta UTF-8 primero, luego fallbacks para EBSCO/WoS latinos
            for enc in ['utf-8', 'utf-8-sig', 'latin-1', 'cp1252']:
                try:
                    df_temp = pd.read_csv(io.BytesIO(content), encoding=enc, on_bad_lines='skip', low_memory=False)
                    detected_enc = enc
                    break
                except UnicodeDecodeError:
                    continue
            if df_temp is None:
                print(f"   ⚠️ No se pudo decodificar {filename}. Saltando...")
                continue

        df_temp.columns = df_temp.columns.str.lower().str.strip()
        total_raw_rows += len(df_temp)
        print(f"   📊 {len(df_temp)} filas leídas | {len(df_temp.columns)} columnas detectadas | Formato: {file_ext} | Encoding: {detected_enc}")
        
        df_std = pd.DataFrame()
        # Mapeo de columnas: incluye nombres estándar (Scopus/EBSCO) + abreviaturas WOS (ti, ab, di, au, py)
        col_title = next((c for c in ['title', 'article title', 'document title', 'ti'] if c in df_temp.columns), None)
        col_abs = next((c for c in ['abstract', 'summary', 'ab'] if c in df_temp.columns), None)
        col_doi = next((c for c in ['doi', 'eid', 'di'] if c in df_temp.columns), None)
        col_authors = next((c for c in ['authors', 'author', 'creators', 'contributors', 'author full names', 'document author', 'author(s)', 'writer', 'au', 'af'] if c in df_temp.columns), None)
        col_year = next((c for c in ['year', 'publicationdate', 'coverdate', 'publication year', 'date', 'published', 'pub year', 'fecha', 'py'] if c in df_temp.columns), None)
        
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
                matches = re.findall(r'\b(19\d{2}|20\d{2})\b', str(text))
                return matches[-1] if matches else 'N/A'
            df_std.loc[mask_na, 'year'] = df_std.loc[mask_na, 'abstract'].apply(force_extract_year)
        
        # Keywords: incluye WOS short names (de = Author Keywords, id = Keywords Plus)
        kw_cols = [c for c in ['author keywords', 'index keywords', 'keywords', 'de', 'id'] if c in df_temp.columns]
        df_std['all_keywords'] = df_temp[kw_cols].fillna('').astype(str).agg(' '.join, axis=1) if kw_cols else ''
            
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
print(f"📊 RESUMEN ETL:")
print(f"   📁 Archivos procesados: {len(uploaded)}")
print(f"   📄 Filas brutas totales: {total_raw_rows:,}")
print(f"   🗑️ Sin abstract (eliminados): {sin_abstract:,}")
print(f"   🔄 Duplicados por título (eliminados): {duplicados:,}")
print(f"   ✅ Artículos únicos y válidos: {len(df_master):,}")
print(f"   ⏱️ Tiempo ETL: {t_etl:.1f}s")
print(f"{'='*60}")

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
tokenized_corpus = [re.findall(r'\w+', doc.lower()) for doc in df_master['corpus_text'].tolist()]
tokenized_query = re.findall(r'\w+', thesis_target.lower())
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
print(f"\n   🧠 Codificando tu thesis_target en un vector de 768 dimensiones...")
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
        print(f"   🐢 CPU es ~50x más lenta que GPU, pero funciona siempre. Esto puede tardar varios minutos...")
        sbert_model = sbert_model.cpu()
        corpus_embs = sbert_model.encode(corpus_texts_sbert, convert_to_tensor=True, batch_size=32, show_progress_bar=True)

t_encode = time.time() - t3
print(f"   ✅ {n_docs:,} abstracts codificados en {t_encode:.1f}s ({n_docs/t_encode:.0f} docs/seg)")

# Paso 3: Calcular similitud coseno (instantáneo)
print(f"\n   📐 Calculando Similitud Coseno entre tu tesis y los {n_docs:,} vectores...")
df_master['Score_SBERT'] = util.cos_sim(target_emb, corpus_embs)[0].cpu().numpy()
print(f"   ✅ Similitud coseno calculada — Score máximo: {df_master['Score_SBERT'].max():.4f} | Promedio: {df_master['Score_SBERT'].mean():.4f}")

# Liberación de memoria: SBERT ya cumplió su función, liberar VRAM antes de cargar el Cross-Encoder
del sbert_model, target_emb, corpus_embs
torch.cuda.empty_cache()
print(f"   🗑️ Memoria SBERT liberada (VRAM devuelta a la GPU para el Cross-Encoder)")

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
print_banner("Paso 4: Pódium de Resultados Definitivos", color="#8A2BE2", icon="👑")

# Ordenamos por la ley divina del CrossEncoder (Score más alto primero)
df_final = df_pool.sort_values(by='Score_Definitivo_CE', ascending=False).reset_index(drop=True)
df_final.insert(0, 'Rank', np.arange(1, len(df_final) + 1))

# Normalizamos el Score del CE a "0-100%" relativo al pool actual.
# Esto significa: 100% = el artículo MÁS relevante encontrado, 0% = el menos relevante del grupo.
# NO es una probabilidad absoluta, es un ranking visual para facilitar la lectura.
min_sc = df_final['Score_Definitivo_CE'].min()
max_sc = df_final['Score_Definitivo_CE'].max()
df_final['Match_Score (%)'] = ((df_final['Score_Definitivo_CE'] - min_sc) / (max_sc - min_sc) * 100).round(1)

# Sigmoid: probabilidad ABSOLUTA de relevancia (independiente del pool)
df_final['Relevancia_Absoluta (%)'] = (torch.sigmoid(torch.tensor(df_final['Score_Definitivo_CE'].values)).numpy() * 100).round(1)

# --- KPI CARDS: Resumen visual instantáneo ---
total_analizados = len(df_final)
ambos_filtros = len(df_final[df_final['Atrapado_Por'] == '🟢 AMBOS Filtros'])
top_score = df_final['Match_Score (%)'].max()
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
</div>
"""
display(HTML(kpi_html))

# Estética de la Tabla
df_visual = df_final[['Rank', 'Match_Score (%)', 'title', 'doi', 'authors', 'year', 'Atrapado_Por']].copy()
df_visual = df_visual.rename(columns={
    'title': 'Título del Artículo (Leer Inmediatamente)', 
    'doi': 'DOI',
    'authors': 'Autor(es)',
    'year': 'Año',
    'Atrapado_Por': 'Radar Inicial'
})

# --- UI HACK 1: Tabla ITables + Color Gradient ---
styled_df = df_visual.style.background_gradient(subset=['Match_Score (%)'], cmap='Greens', vmin=0, vmax=100)

display(HTML("<h4>📚 Tabla de Literatura Filtrada (Navegable y Exportable)</h4>"))
# Quitamos scrollY para matar el scroll_inception. lengthMenu permite al usuario seguir escogiendo 100+ filas.
show(styled_df, classes="display compact cell-border", paging=True, lengthMenu=[15, 25, 50, 100], allow_html=True)


# --- GENERACIÓN DE NOMBRE INTELIGENTE (Tema + Fecha/Hora Perú UTC-5) ---
from datetime import datetime, timezone, timedelta

# Zona horaria de Perú (UTC-5, sin horario de verano)
PERU_TZ = timezone(timedelta(hours=-5))
now_peru = datetime.now(PERU_TZ)
timestamp_peru = now_peru.strftime('%Y-%m-%d_%H%M')  # Ej: 2026-04-12_2037

# Extraer palabras clave del thesis_target para el nombre del archivo
# Toma las primeras 4-5 palabras significativas (>3 letras) del target
_stopwords = {'this', 'that', 'with', 'from', 'into', 'also', 'each', 'both', 'such', 'more', 'than', 'very', 'have', 'been', 'will', 'your', 'their'}
_target_words = [w for w in re.findall(r'[a-zA-Z]{4,}', thesis_target.lower()) if w not in _stopwords]
_topic_slug = '_'.join(dict.fromkeys(_target_words[:5]))  # Primeras 5 palabras únicas
if not _topic_slug:
    _topic_slug = 'tesis'

base_filename = f"RAG_{_topic_slug}_{timestamp_peru}"  # Ej: RAG_inventory_management_metalworking_reduce_urgent_2026-04-12_2037
# Sanitizar: eliminar caracteres no válidos para nombre de archivo
base_filename = re.sub(r'[^\w\-]', '_', base_filename)

output_xlsx = f"{base_filename}.xlsx"
output_csv = f"{base_filename}.csv"

print(f"   📝 Nombre base: {base_filename}")
print(f"   🕐 Timestamp Perú (UTC-5): {now_peru.strftime('%Y-%m-%d %H:%M:%S')}")

# --- EXCEL PROFESIONAL (B2B Premium) con openpyxl ---
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.utils import get_column_letter

df_final.to_excel(output_xlsx, index=False, engine='openpyxl', sheet_name='Resultados RAG')

import openpyxl
wb = openpyxl.load_workbook(output_xlsx)
ws = wb['Resultados RAG']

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

wb.save(output_xlsx)

# --- EXPORTAR TAMBIÉN CSV (mismo nombre, extensión .csv) ---
df_final.to_csv(output_csv, index=False, encoding='utf-8-sig')  # utf-8-sig para compatibilidad con Excel al abrir CSV

# --- DESCARGA AUTOMÁTICA: Excel + CSV ---
downloaded_files = []
for fpath in [output_xlsx, output_csv]:
    try:
        files.download(fpath)
        downloaded_files.append(fpath)
    except:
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
# BLOQUE 7: PRÓXIMOS PASOS - PROMPTS PARA PROFUNDIZACIÓN CON IAs (FASE 2 a 4)
# ==============================================================================
display(HTML('<hr style="border: 0; height: 1px; background: rgba(15, 23, 42, 0.06); margin: 30px 0;">'))
print_banner("Paso 5: Tu Siguiente Misión (Extracción Profunda de PDFs)", color="#E11D48", icon="🤖")
display(HTML("<p style='color: #666;'><i>(👆 <b>Nota:</b> La Tabla Interactiva se generó con éxito. Haz scroll hacia <b>ARRIBA</b> de esta celda para explorarla).</i></p>"))

next_steps_md = """
¡Felicidades por completar el filtrado híbrido! Literalmente la IA de Colab acaba de hacerte el trabajo sucio de leer y rankear por relevancia 500+ papers basándose en su abstract.

Ahora necesitas **datos crudos desde adentro de los PDFs**. Descarga los 20 mejores artículos rankeados en tu Excel, abre una nueva ventana con ChatGPT(Plus)/Claude(Pro) y pégale exactamente la siguiente guía interactiva:

---

### ✅ PASO 1: Análisis Extractivo de PDFs (Copiar a la IA)
**Instrucción para ti:** Adjunta los **20 PDFs completos** del Pódium a tu IA favorita y pégale el prompt de abajo. 
*(⚠️ IMPORTANTE: Algunas IAs como ChatGPT tienen límite de archivos por mensaje. Si no te permite subir los 20 juntos, hazlo por lotes de 10. Solo súbelos en bloques y cuando termines de adjuntar el último bloque, pégale esta instrucción).*

> **Contexto:** Aquí están los PDFs completos correspondientes a los mejores artículos seleccionados para mi estado del arte.
> 
> **Instrucción:**
> Realiza una lectura profunda y exhaustiva de cada PDF. Tu objetivo es encontrar los datos duros que no estaban presentes en el abstract. No generes la tabla final aún. Estructura la información en tu memoria con el siguiente rigor:
> 
> - **Datos Cuantitativos:** Ubica números exactos (ej. % de mejora, reducción de costos, variaciones de tiempo, P-values, coeficientes, niveles de servicio). Extrae las variables matemáticas optimizadas o evaluadas.
> - **Metodología y Software:** Define con precisión la técnica, herramienta (ej. AnyLogic, Arena, Odoo), software o modelo estadístico empleado en el paper.
> - **Aporte Específico:** Evalúa críticamente cómo los resultados empíricos de estos artículos sirven para sustentar, discutir o contrastar las hipótesis y objetivos de mi tesis.
> 
> **Responde únicamente:** *"Extracción cuantitativa de todos los documentos almacenada en mi base de datos mental."* y resalta 2 o 3 hallazgos numéricos clave de altísimo valor empírico que acabas de descubrir en los textos.

---

### ✅ PASO 2: Construcción de la Matriz Final (Copiar a la misma IA)
**Instrucción para ti:** ¡Momento de la verdad! En el mismo chat, una vez que la IA haya procesado los textos, pega este prompt:

> **Instrucción Final:**
> Construye la tabla comparativa definitiva consolidando la información profunda extraída de los PDFs procesados. Integra los datos empíricos reales encontrados en tus memorias recientes.
> La columna de "Resultados Principales" debe ser estrictamente empírica/cuantitativa, ideal para la Discusión de mi tesis.
> 
> **Estructura estricta de la tabla (No omitas ni fusiones columnas, usa Markdown riguroso nivel ingeniería):**
> 1. N° (Del 1 al 20)
> 2. Relevancia / Tipo de Aporte (Alta/Media/Baja | Teórico/Metodológico/Empírico)
> 3. Referencia, Fuente e Industria (Autor y Año, DOI, Base de datos y Sector de aplicación)
> 4. Título del Artículo
> 5. Objetivo(s)
> 6. Metodología Empleada (Herramientas, simuladores, ecuaciones estructurales, etc.)
> 7. Resultados Principales (Datos Cuantitativos. Prioriza % de variación, indicadores de eficiencia, métricas de validación extraídas. **DA TODOS LOS DATOS RELEVANTES**)
> 8. Conclusiones Relevantes (Directas del documento)
> 9. Aporte Estratégico a la Tesis (¿Para qué me sirve? Aplicabilidad directa para justificar mi marco metodológico o mis resultados)
> 10. Score del Cross-Encoder y Ranking Inicial (Del 1 al 20 basado en el Match previo)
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

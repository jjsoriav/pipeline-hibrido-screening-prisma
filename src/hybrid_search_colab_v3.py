# -*- coding: utf-8 -*-
# %% [markdown]
# # 🎓 Buscador Sistemático de Antecedentes — Motor Híbrido PRISMA (v3.0)
#
# **Motor de Cribado Académico PRISMA** · *José Soria — USAT (Ingeniería Industrial)* · [📖 Manual Técnico y Documentación en GitHub →](https://github.com/redentor159/pipeline-hibrido-screening-prisma)
#
# > **¿Qué hace esta herramienta?** Lee miles de artículos exportados desde **Scopus, Web of Science, EBSCO, OpenAlex, Lens.org o Europe PMC**, limpia y unifica los datos, y combina **BM25 + SBERT + Cross-Encoder** para entregarte un ranking priorizado listo para tu tesis o revisión sistemática **PRISMA-trAIce** *(Paper LEIRD 2026 — Soria Vásquez, Arroyo Ulloa & Peche Cieza, USAT)*.
#
# ### 🚀 Guía Rápida en 4 Pasos (para cualquier usuario)
# 1. **Activa la GPU T4 gratuita:** en el menú superior de Google Colab haz clic en `Entorno de ejecución → Cambiar tipo de entorno de ejecución → T4 GPU → Guardar`.
# 2. **Prepara tus archivos:** exporta tus búsquedas en formato `.csv`, `.txt` (WoS tab-separated), `.xls` o `.xlsx` *(no uses `.ris` ni `.bib` como entrada)*.
# 3. **Define tu `thesis_target` (Paso 2):** pega tu párrafo técnico en inglés (100–250 palabras) o usa el **Prompt Maestro** / **Asistente Guiado de 4 campos**.
# 4. **Configura y ejecuta Pasos 3 al 9:** elige tu disciplina, sube tus archivos y descarga el Excel de 3 hojas (`Resultados IR Híbrido`, `Metadata`, `Screening_Manual`), el diagrama PRISMA, PDFs abiertos y gestores bibliográficos.
#
# <details>
# <summary><b>📚 Fuentes gratuitas recomendadas y columnas si usas OpenAlex (clic para desplegar)</b></summary>
#
# - **OpenAlex** (`openalex.org`): 250M+ registros gratis sin login. Filtros recomendados antes de exportar: `Type: Article / Review-article`, `Has abstract: True`, `Year: tu rango`, `Language: en, es`, `Retracted: False`.
#   - Columnas sugeridas al exportar desde OpenAlex: `Title`, `Abstract`, `Author`, `Year`, `DOI`, `Topic`, `Concept`, `Subfield`, `Field`, `Domain`, `Keyword`, `PDF-linked`.
# - **Lens.org** (`lens.org`): 225M+ registros, cuenta académica gratuita (exportación CSV/XLSX hasta 50,000 filas).
# - **Europe PMC** (`europepmc.org`): 48M+ registros biomédicos gratis (exportación CSV hasta 50,000 filas).
# - **Capacidad en GPU T4:** hasta ~50,000 artículos con MPNet (~19 min) o ~20,000 con Nomic (~31 min). Para archivos >30 MB arrástralos directamente al panel lateral 📁 de Colab.
# </details>

# %%
#@title ⚙️ Paso 1: Preparar Entorno y Verificar GPU T4
# @markdown Marca esta casilla para protegerte de ejecuciones lentas accidentales en CPU (si no hay GPU T4 conectada, la celda se detendrá con instrucciones exactas para activarla).
detener_si_no_hay_gpu = True  # @param {type:"boolean"}

import glob
import hashlib
import html as _html
import importlib.util
import io
import os
import pickle
import re
import subprocess
import sys
import time
import urllib3
import zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta, timezone

import numpy as np
import pandas as pd

try:
    from IPython.display import HTML, Markdown, clear_output, display
    HAS_IPYTHON = True
except ImportError:
    HAS_IPYTHON = False
    def HTML(x): return x
    def Markdown(x): return x
    def clear_output(): pass
    def display(x): pass


def _es_entorno_interactivo():
    """Retorna True cuando el archivo corre dentro de Colab/Jupyter o como script principal."""
    if __name__ == "__main__":
        return True
    try:
        return get_ipython() is not None  # type: ignore[name-defined]
    except NameError:
        return False


def asegurar_dependencias():
    """Instala dependencias faltantes solo si el entorno no las tiene ya cargadas."""
    paquetes = [
        ("sentence-transformers", "sentence_transformers"),
        ("pandas", "pandas"),
        ("numpy", "numpy"),
        ("rank_bm25", "rank_bm25"),
        ("itables", "itables"),
        ("tqdm", "tqdm"),
        ("openpyxl", "openpyxl"),
        ("xlrd", "xlrd"),
        ("wordcloud", "wordcloud"),
        ("hf_transfer", "hf_transfer"),
    ]
    faltantes = [pkg for pkg, mod in paquetes if importlib.util.find_spec(mod) is None]
    if faltantes:
        print(f"📦 Instalando librerías faltantes en Colab: {', '.join(faltantes)}...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", *faltantes])


if _es_entorno_interactivo():
    start_time_global = time.time()
    asegurar_dependencias()

os.environ.setdefault("HF_HUB_ENABLE_HF_TRANSFER", "1")
os.environ.setdefault("HF_HUB_DOWNLOAD_TIMEOUT", "60")

try:
    import torch
    HAS_TORCH = True
except ImportError:
    HAS_TORCH = False
    torch = None

try:
    from google.colab import files as colab_files
    HAS_COLAB = True
except ImportError:
    colab_files = None
    HAS_COLAB = False

try:
    from sentence_transformers import CrossEncoder, SentenceTransformer, util
except ImportError:
    CrossEncoder = SentenceTransformer = util = None

try:
    from rank_bm25 import BM25Okapi
except ImportError:
    BM25Okapi = None

try:
    from itables import init_notebook_mode, show as itables_show
    if _es_entorno_interactivo():
        init_notebook_mode(all_interactive=True)
except ImportError:
    itables_show = None

try:
    from tqdm.auto import tqdm
except ImportError:
    def tqdm(iterable, **kwargs):
        return iterable

# ==============================================================================
# CONSTANTES, REGEX Y TABLAS DECLARATIVAS DE CONFIGURACIÓN (v3.0)
# ==============================================================================
PERU_TZ = timezone(timedelta(hours=-5))
WORK_DIR = "/content" if os.path.isdir("/content") else "."
SUPPORTED_EXTENSIONS = (".csv", ".txt", ".xls", ".xlsx")
SCRIPT_VERSION_LABEL = "hybrid_search_colab_v3.0 (Pipeline IR Híbrido)"
FONT_STACK = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif"

_RE_WORD = re.compile(r"\w+")
_RE_WORDS_3PLUS = re.compile(r"[a-zA-Z]{3,}")
_RE_WORDS_4PLUS = re.compile(r"[a-zA-Z]{4,}")
_RE_YEAR = re.compile(r"\b(19\d{2}|20\d{2})\b")
_RE_ACRONYM = re.compile(r"\b[A-Z][A-Z0-9\-/]{1,10}\b")

PERFILES_DISCIPLINA = {
    "Ingeniería": (
        "all-mpnet-base-v2 (ESTÁNDAR | 384 tokens | Máxima Estabilidad)",
        "cross-encoder/ms-marco-MiniLM-L-6-v2 (~2s | INGENIERÍA | Algoritmos y Operaciones Exactas)",
        "Ingeniería & Operaciones",
    ),
    "Negocios": (
        "all-mpnet-base-v2 (ESTÁNDAR | 384 tokens | Máxima Estabilidad)",
        "mixedbread-ai/mxbai-rerank-large-v1 (~20s | NEGOCIOS | Administración y Mercado)",
        "Negocios & Mercado",
    ),
    "Ciencias Sociales": (
        "all-mpnet-base-v2 (ESTÁNDAR | 384 tokens | Máxima Estabilidad)",
        "BAAI/bge-reranker-base (~15s | CIENCIAS SOCIALES | Letras y Conceptos)",
        "Ciencias Sociales",
    ),
    "Medicina": (
        "nomic-ai/nomic-embed-text-v1.5 (CONTEXTO EXTENDIDO | 8192 tokens | Abstracts Largos)",
        "BAAI/bge-reranker-v2-m3 (~30s | MEDICINA | Abstracción Clínica)",
        "Medicina & Salud Clínica",
    ),
}

# (excel, csv, metadata, screening, bibtex, ris, asreview, seed_pack, prisma_override)
PERFILES_EXPORTACION = {
    "Tesis Completa": (True, False, True, True, False, False, False, False, None),
    "Revisión Sistemática": (True, False, True, True, False, False, False, False, True),
    "Gestores Bibliográficos": (True, False, True, True, True, True, False, False, None),
    "Active Learning": (True, False, True, True, False, False, True, True, None),
    "Básico Rápido": (True, False, False, False, False, False, False, False, None),
}

EXPORT_SUBSET_CONFIG = {
    "Top-10": (10, "_TOP10"),
    "Top-20": (20, "_TOP20"),
    "Top-50": (50, "_TOP50"),
    "Top-100": (100, "_TOP100"),
    "Top-200": (200, "_TOP200"),
}

SIGLAS_POR_DISCIPLINA = {
    "Ingeniería": [
        "ALNS", "EOQ", "MTO", "BM25", "VRP", "VRPTW", "(R,s,S)", "JIT",
        "MRP", "ERP", "MILP", "GA", "SA", "PSO", "DRL", "LSTM", "CNN", "GRU",
    ],
    "Negocios": [
        "ROI", "KPI", "ERP", "CRM", "B2B", "B2C", "ESG", "PLS", "SEM",
        "SME", "SMEs", "ROA", "ROE", "EBITDA", "SCM", "KPIs",
    ],
    "Ciencias Sociales": [
        "ANOVA", "SEM", "CFA", "EFA", "OLS", "PRISMA", "SLR", "NLP",
        "GDP", "OECD", "SDGs", "UNESCO", "SPSS", "AMOS",
    ],
    "Medicina": [
        "RCT", "PRISMA", "ICU", "BMI", "HbA1c", "MRI", "ROC", "AUC",
        "HR", "OR", "CI", "PICO", "EEG", "ECG", "WHO", "FDA",
    ],
}

_STOPWORDS_GENERIC_UPPER = {
    "THE", "AND", "FOR", "WITH", "FROM", "THAT", "THIS", "ARE", "NOT", "ALL",
    "ANY", "CAN", "MAY", "USE", "USED", "USING", "INTO", "ONLY", "SUCH",
}

_STOPWORDS_SLUG = {
    "this", "that", "with", "from", "into", "also", "each", "both", "such",
    "more", "than", "very", "have", "been", "will", "your", "their",
}

_STOPWORDS_BM25 = {
    "the", "a", "an", "and", "or", "of", "for", "in", "on", "to", "with", "by",
    "is", "are", "was", "were", "be", "been", "being", "this", "that", "these",
    "those", "it", "its", "as", "at", "from", "into", "also", "each", "both",
    "such", "more", "than", "very", "have", "has", "had", "will", "would",
    "your", "their", "our", "we", "they", "he", "she", "can", "may", "might",
    "should", "must", "shall", "do", "does", "did", "not", "no", "but", "if",
    "then", "else", "when", "where", "while", "about", "how", "what", "which",
    "who", "whom", "whose", "why", "all", "any", "some", "few", "many", "most",
    "other", "so", "up", "out", "over", "under", "again", "further", "once",
    "here", "there", "now", "only", "own", "same", "too", "via", "using",
    "based", "study", "studies", "paper", "research", "approach", "method",
    "model", "system", "results", "analysis", "proposed", "show", "shown",
}

PROMPT_MAESTRO_TARGET = """Actúa como un ingeniero en Recuperación de Información (IR) y experto en NLP.
Lee mi protocolo de investigación o tesis y redacta un ÚNICO párrafo denso (entre 100 y 150 palabras, en inglés) que sirva como ancla semántica ('thesis target') para un pipeline de Recuperación de Información compuesto por tres modelos (BM25 léxico, SBERT semántico y Cross-Encoder neuronal).

El párrafo debe tener una altísima densidad técnica y estructurarse obligatoriamente en 4 segmentos:
1. Dominio y Objetivo: Define el área exacta y el objetivo de la investigación (centra el vector SBERT).
2. Taxonomía de Métodos: Lista siglas, algoritmos o metodologías exactas (ej: ALNS, RCT, ANOVA, EOQ). BM25 captura estas siglas para recuperar papers exactos.
3. Variantes y Contexto: Menciona parámetros de interés, variables medibles y restricciones industriales/clínicas.
4. Cláusula Negativa: Especifica qué artículos deben ser excluidos (ej: "Articles lacking quantitative validation are strictly excluded").

Omite introducciones triviales, contexto histórico o relleno. Ve directo a algoritmos, métricas, metodologías y objetivos de optimización."""

# ==============================================================================
# HELPERS UI Y UTILIDADES COMPARTIDAS
# ==============================================================================
def print_banner(text, color="#1E40AF", icon="🚀"):
    """Renderiza un banner moderno con borde lateral y fondo suave en Colab."""
    safe_text = _html.escape(str(text))
    display(HTML(f"""
    <div style="background-color: {color}1A; border-left: 4px solid {color}; padding: 16px 20px; border-radius: 8px; font-family: {FONT_STACK}; margin: 20px 0 10px 0; display: flex; align-items: center; gap: 12px;">
        <span style="font-size: 1.4em; filter: drop-shadow(0 2px 4px rgba(0,0,0,0.1));">{icon}</span>
        <h3 style="margin: 0; color: {color}; font-size: 15px; font-weight: 600; letter-spacing: 0.02em;">{safe_text}</h3>
    </div>
    """))


def render_callout(html_body, bg="#F8FAFC", border="#3B82F6"):
    """Renderiza una tarjeta informativa compacta reutilizable."""
    display(HTML(f"""
    <div style="background:{bg}; border-left:4px solid {border}; padding:12px 16px; border-radius:6px; margin:8px 0; font-size:12.5px; line-height:1.5; font-family:{FONT_STACK}; color:#1E293B;">
      {html_body}
    </div>
    """))


def render_divider():
    """Renderiza un separador sutil compatible con modo claro y oscuro de Colab."""
    display(HTML('<hr style="border: 0; height: 1px; background: rgba(100, 116, 139, 0.25); margin: 20px 0;">'))


def respaldar_en_google_drive(rutas_archivos, nombre_corrida, base_drive_dir="/content/drive/MyDrive", drive_module=None):
    """Monta el Google Drive propio del usuario activo y copia allí sus entregables."""
    if not HAS_COLAB and drive_module is None:
        print("   ℹ️ Respaldo en Google Drive omitido (disponible solo dentro de Google Colab).")
        return None
    try:
        import shutil
        if drive_module is None:
            from google.colab import drive as drive_module
        drive_module.mount("/content/drive", force_remount=False)
        destino = os.path.join(base_drive_dir, "PRISMA_Hybrid_Results", nombre_corrida)
        os.makedirs(destino, exist_ok=True)
        copiados = []
        for src_p in rutas_archivos:
            if src_p and os.path.exists(src_p):
                shutil.copy2(src_p, os.path.join(destino, os.path.basename(src_p)))
                copiados.append(os.path.basename(src_p))
        return destino, copiados
    except Exception as e_drv:
        print(f"   ⚠️ No se pudo respaldar en Google Drive ({e_drv}). Tus archivos siguen intactos en {WORK_DIR}.")
        return None


def verificar_entorno_gpu(detener_sin_gpu=True):
    """Muestra estado visual de la GPU T4 y opcionalmente detiene si solo hay CPU."""
    if HAS_TORCH and torch.cuda.is_available():
        gpu_name = torch.cuda.get_device_name(0)
        gpu_mem = torch.cuda.get_device_properties(0).total_memory / 1024**3
        print(f"✅ GPU DETECTADA: {gpu_name} ({gpu_mem:.1f} GB VRAM)")
        print("   Tiempos verificados en T4: MPNet ~8 min / Nomic ~31 min para 20,000 artículos.")
        render_callout(
            f"<b>✅ GPU Lista:</b> <code>{_html.escape(gpu_name)}</code> ({gpu_mem:.1f} GB VRAM). "
            f"Puedes continuar con el <b>Paso 2</b>.",
            bg="#ECFDF5", border="#059669"
        )
        return True

    print("⚠️⚠️⚠️ NO SE DETECTÓ GPU ⚠️⚠️⚠️")
    print("Estás ejecutando en CPU. El Paso 5 (SBERT) será ~50x más lento.")
    print("Para activar GPU: Menú → Entorno de ejecución → Cambiar tipo → T4 GPU")
    render_callout(
        "<b>🚨 GPU T4 no detectada (estás en modo CPU):</b><br>"
        "En CPU, procesar 5,000 artículos tarda ~15–25 minutos en lugar de ~15 segundos.<br>"
        "<b>Cómo activarla en 4 clics:</b><br>"
        "1. Menú superior <b>Entorno de ejecución</b><br>"
        "2. <b>Cambiar tipo de entorno de ejecución</b><br>"
        "3. En Acelerador de hardware selecciona <b>T4 GPU</b> y haz clic en <b>Guardar</b><br>"
        "4. Vuelve a ejecutar este Paso 1.<br>"
        "<small><i>Si deseas continuar intencionalmente en CPU para una prueba pequeña, desmarca <code>detener_si_no_hay_gpu</code> arriba.</i></small>",
        bg="#FEF2F2", border="#DC2626"
    )
    if detener_sin_gpu:
        raise RuntimeError(
            "Ejecución detenida para evitar espera prolongada en CPU. "
            "Activa T4 GPU en Google Colab o desmarca 'detener_si_no_hay_gpu' para continuar."
        )
    return False


def _registrar_tiempo_etapa(clave, t_inicio, registro=None):
    """Registra la duración real de cómputo de una etapa sin incluir pausas humanas entre celdas."""
    reg = registro if registro is not None else globals().setdefault("_tiempos_etapas", {})
    duracion = max(time.time() - t_inicio, 0.0)
    reg[clave] = duracion
    return duracion


def _obtener_tiempo_computo(registro=None):
    """Suma los tiempos reales de cómputo de todas las etapas ejecutadas en la sesión."""
    reg = registro if registro is not None else globals().get("_tiempos_etapas", {})
    return float(sum(reg.values()))


def _construir_nombre_base(target_text, dt_peru):
    """Genera un identificador de corrida limpio y determinista basado en tema y hora Perú."""
    ts = dt_peru.strftime("%Y-%m-%d_%H%M")
    palabras = [w for w in _RE_WORDS_4PLUS.findall(str(target_text).lower()) if w not in _STOPWORDS_SLUG]
    slug = "_".join(dict.fromkeys(palabras[:5])) or "tesis"
    return re.sub(r"[^\w\-]", "_", f"IR_Hybrid_{slug}_{ts}")


def resolver_configuracion_v3(
    perfil_disciplina,
    top_k_retrieval,
    manual_biencoder,
    manual_crossencoder,
    perfil_exportacion,
    export_top_n,
    manual_excel,
    manual_csv,
    manual_metadata,
    manual_screening,
    manual_bibtex,
    manual_ris,
    manual_asreview,
    manual_seed_pack,
    mostrar_diagrama_prisma,
):
    """Resuelve los presets de disciplina y exportación de forma determinista y auditable."""
    clave_disc = next((k for k in PERFILES_DISCIPLINA if k in str(perfil_disciplina)), None)
    if clave_disc:
        modelo_biencoder, modelo_ranking, disciplina_activa = PERFILES_DISCIPLINA[clave_disc]
    else:
        modelo_biencoder = manual_biencoder
        modelo_ranking = manual_crossencoder
        disciplina_activa = "Personalizada"

    clave_exp = next((k for k in PERFILES_EXPORTACION if k in str(perfil_exportacion)), None)
    if clave_exp:
        (
            exportar_excel, exportar_csv, agregar_hoja_metadata, agregar_hoja_screening,
            exportar_bibtex, exportar_ris, exportar_asreview, exportar_seed_pack, prisma_ov,
        ) = PERFILES_EXPORTACION[clave_exp]
        if prisma_ov is not None:
            mostrar_diagrama_prisma = prisma_ov
    else:
        exportar_excel, exportar_csv = bool(manual_excel), bool(manual_csv)
        agregar_hoja_metadata, agregar_hoja_screening = bool(manual_metadata), bool(manual_screening)
        exportar_bibtex, exportar_ris = bool(manual_bibtex), bool(manual_ris)
        exportar_asreview, exportar_seed_pack = bool(manual_asreview), bool(manual_seed_pack)

    aviso_fallback_excel = False
    if not exportar_excel and not exportar_csv:
        exportar_excel = True
        aviso_fallback_excel = True

    return {
        "modelo_biencoder": modelo_biencoder,
        "modelo_ranking": modelo_ranking,
        "disciplina_activa": disciplina_activa,
        "biencoder_id": str(modelo_biencoder).split(" ")[0],
        "modelo_elegido_id": str(modelo_ranking).split(" ")[0],
        "top_k_retrieval": int(top_k_retrieval),
        "export_top_n": export_top_n,
        "exportar_excel": exportar_excel,
        "exportar_csv": exportar_csv,
        "agregar_hoja_metadata": agregar_hoja_metadata,
        "agregar_hoja_screening": agregar_hoja_screening,
        "exportar_bibtex": exportar_bibtex,
        "exportar_ris": exportar_ris,
        "exportar_asreview": exportar_asreview,
        "exportar_seed_pack": exportar_seed_pack,
        "mostrar_diagrama_prisma": bool(mostrar_diagrama_prisma),
        "aviso_fallback_excel": aviso_fallback_excel,
    }


def construir_hud_html(
    cfg, target_text, enriquecer_unpaywall=True, top_n_unpaywall=50,
    descargar_pdfs_automatico=False, guardar_en_drive=False
):
    """Construye el HTML del HUD ejecutivo y la taxonomía desplegable de modelos."""
    target_palabras = len(str(target_text).split())
    target_badge = f"{target_palabras} palabras"
    target_color = "#059669" if 100 <= target_palabras <= 250 else "#D97706"
    target_estado = "Óptimo" if 100 <= target_palabras <= 250 else "Revisar longitud"

    salidas_activas = []
    if cfg["exportar_excel"]: salidas_activas.append("Excel")
    if cfg["exportar_csv"]: salidas_activas.append("CSV")
    if cfg["agregar_hoja_metadata"]: salidas_activas.append("Metadata")
    if cfg["agregar_hoja_screening"]: salidas_activas.append("Screening Manual (17 col)")
    if cfg["mostrar_diagrama_prisma"]: salidas_activas.append("Diagrama PRISMA")
    if cfg["exportar_bibtex"]: salidas_activas.append("BibTeX")
    if cfg["exportar_ris"]: salidas_activas.append("RIS")
    if cfg["exportar_asreview"]: salidas_activas.append("ASReview")
    if cfg["exportar_seed_pack"]: salidas_activas.append("Seed Pack")
    if enriquecer_unpaywall: salidas_activas.append(f"Unpaywall Top-{top_n_unpaywall}")
    if descargar_pdfs_automatico and enriquecer_unpaywall:
        salidas_activas.append("Descarga PDFs (ZIP)")
    if guardar_en_drive:
        salidas_activas.append("Respaldo Drive (propio)")

    salidas_str = " &bull; ".join(salidas_activas) if salidas_activas else "Excel (por defecto)"
    disc = _html.escape(cfg["disciplina_activa"])
    bi_id = _html.escape(cfg["biencoder_id"])
    ce_id = _html.escape(cfg["modelo_elegido_id"].split("/")[-1])
    k_val = int(cfg["top_k_retrieval"])

    return f"""
<div style="font-family: {FONT_STACK}; margin: 16px 0; color: #1E293B;">
  <div style="background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 12px; padding: 18px; box-shadow: 0 2px 4px rgba(0,0,0,0.04); margin-bottom: 16px;">
    <div style="display: flex; align-items: center; justify-content: space-between; border-bottom: 1px solid #F1F5F9; padding-bottom: 12px; margin-bottom: 14px;">
      <div style="display: flex; align-items: center; gap: 8px;">
        <span style="font-size: 20px;">🎛️</span>
        <strong style="font-size: 15px; color: #0F172A;">ESTADO DE LA CONFIGURACIÓN ACTIVA</strong>
      </div>
      <span style="background: #EFF6FF; color: #1D4ED8; font-size: 12px; font-weight: 600; padding: 4px 10px; border-radius: 6px; border: 1px solid #DBEAFE;">
        Perfil: {disc}
      </span>
    </div>
    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; font-size: 12.5px;">
      <div style="background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 8px; padding: 10px 12px;">
        <div style="color: #64748B; font-weight: 500; margin-bottom: 4px;">🎯 Thesis Target</div>
        <div style="font-weight: 600; color: {target_color}; display: flex; align-items: center; gap: 6px;">
          <span>{target_badge}</span>
          <span style="font-size: 11px; font-weight: normal; color: #64748B;">({target_estado})</span>
        </div>
      </div>
      <div style="background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 8px; padding: 10px 12px;">
        <div style="color: #64748B; font-weight: 500; margin-bottom: 4px;">🧠 Modelos Seleccionados</div>
        <div style="font-weight: 600; color: #0F172A; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">
          {bi_id} + {ce_id}
        </div>
      </div>
      <div style="background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 8px; padding: 10px 12px;">
        <div style="color: #64748B; font-weight: 500; margin-bottom: 4px;">⚙️ Filtro K por Fase</div>
        <div style="font-weight: 600; color: #0F172A;">
          Top-{k_val} candidatos (Pool hasta {k_val * 2})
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
      <span>📚 Consultar Taxonomía de Modelos &amp; Analogía de la Ferretería</span>
      <span style="font-size: 11px; background: #DBEAFE; color: #1E40AF; padding: 3px 8px; border-radius: 12px;">Haz clic para ver</span>
    </summary>
    <div style="margin-top: 14px; font-size: 12.5px; line-height: 1.6; color: #334155; border-top: 1px solid #F1F5F9; padding-top: 12px;">
      <p><b>[1] ⚙️ INGENIERÍA (ms-marco):</b> Alta coincidencia operativa. Implacable buscando ecuaciones exactas y operaciones explícitas (Ej. EOQ, Odoo). Uso obligatorio en tesis correlacionales donde la Variable Exacta dictamina la utilidad del paper.<br>
      <b>[2] 💼 NEGOCIOS (mxbai-large):</b> Adaptabilidad semántica general. Interpola conceptos abstractos con lenguaje corporativo.<br>
      <b>[3] 🧠 CIENCIAS SOCIALES (bge-base):</b> Densidad cualitativa media. Evalúa dinámicas abstractas mitigando el sobre-peso numérico.<br>
      <b>[4] ⚕️ MEDICINA (bge-v2-m3):</b> Máxima asociación semántica mundial. Asume contextos complejísimos. No usar para variables matemáticas exactas.</p>
      <div style="background: #FFFBEB; border-left: 3px solid #F59E0B; padding: 10px 14px; border-radius: 4px; margin: 10px 0;">
        <strong style="color: #92400E;">💡 La Paradoja de la IA (Analogía de la Ferretería):</strong><br>
        Existe el mito de que el modelo más complejo siempre es mejor. Si le pides a Ingeniería un "Tornillo de 5mm", te traerá exactamente un tornillo de esa medida (rígido). Si se lo pides al modelo más abstracto, la IA interpretará tu necesidad de "unir bloques" y podría traerte "Pegamento Termoplástico". Por tanto, en tesis de Ingeniería, usar el modelo más complejo destruye el resultado matemático al inundarlo de filosofías (ej. Lean, JIT), perdiendo la ecuación literal.
      </div>
    </div>
  </details>
</div>
"""


# ==============================================================================
# FUNCIONES DE VALIDACIÓN DE THESIS TARGET Y ASISTENTE
# ==============================================================================
def _validar_thesis_target(target, perfil_disciplina="Ingeniería"):
    """Valida la calidad del thesis_target sin bloquear la ejecución."""
    target_str = str(target or "").strip()
    reporte = []
    n_alertas = 0

    n_palabras = len(target_str.split())
    if n_palabras < 50:
        reporte.append(f"❌ MUY CORTO: {n_palabras} palabras. Mínimo recomendado: 50")
        n_alertas += 1
    elif n_palabras < 100:
        reporte.append(f"⚠️ CORTO: {n_palabras} palabras. Óptimo: 100-250")
    elif n_palabras > 350:
        reporte.append(f"⚠️ LARGO: {n_palabras} palabras. MPNet trunca a 384 tokens (~300 palabras)")
    else:
        reporte.append(f"✅ Longitud óptima: {n_palabras} palabras")

    clave_disc = next((k for k in SIGLAS_POR_DISCIPLINA if k in str(perfil_disciplina)), "Ingeniería")
    todas_siglas = sorted({s for lista in SIGLAS_POR_DISCIPLINA.values() for s in lista})
    target_lower = target_str.lower()

    def _match_sigla(sigla):
        if not re.match(r"^[A-Za-z0-9]+$", sigla):
            return sigla.lower() in target_lower
        if len(sigla) <= 2:
            return re.search(rf"\b{re.escape(sigla)}\b", target_str) is not None
        return re.search(rf"\b{re.escape(sigla.lower())}\b", target_lower) is not None

    siglas_conocidas = [m for m in todas_siglas if _match_sigla(m)]
    acronimos_extra = [
        a for a in _RE_ACRONYM.findall(target_str)
        if a not in _STOPWORDS_GENERIC_UPPER and a.lower() not in {s.lower() for s in siglas_conocidas}
    ]
    metodos_encontrados = list(dict.fromkeys(siglas_conocidas + acronimos_extra))

    if len(metodos_encontrados) >= 2:
        reporte.append(f"✅ Contiene siglas técnicas ({clave_disc}): {', '.join(metodos_encontrados[:8])}")
    elif len(metodos_encontrados) == 1:
        reporte.append(f"⚠️ Pocas siglas técnicas ({metodos_encontrados[0]}). BM25 las necesita para match exacto")
    else:
        reporte.append("❌ Sin siglas técnicas detectadas. BM25 no tendrá acrónimos exactos que priorizar")
        if clave_disc == "Ingeniería":
            n_alertas += 1

    clausulas_neg = ["excluded", "excluding", "not include", "strictly excluded", "lack", "omit", "exclude"]
    if any(cn in target_str.lower() for cn in clausulas_neg):
        reporte.append("✅ Contiene cláusula negativa (orienta exclusiones en el target)")
    else:
        reporte.append("⚠️ Sin cláusula negativa explícita (puedes indicar criterios de exclusión)")

    palabras_es = {
        "el", "la", "los", "las", "de", "del", "para", "con", "por", "una",
        "unos", "este", "esta", "estos", "estas", "que", "como", "más", "menos", "muy",
    }
    n_es = sum(1 for w in target_str.lower().split() if w.strip(".,;:") in palabras_es)
    if n_es > 5:
        reporte.append(f"⚠️ Parece estar en español ({n_es} palabras en español). Los modelos funcionan mejor en inglés")
    else:
        reporte.append("✅ Redactado en inglés")

    if n_palabras > 0:
        densidad = len(set(target_str.lower().split())) / n_palabras
        if densidad > 0.7:
            reporte.append(f"✅ Alta densidad técnica ({densidad:.1%} palabras únicas)")
        else:
            reporte.append(f"⚠️ Baja densidad técnica ({densidad:.1%}). Muchas palabras repetidas")

    tokens_estimados = int(n_palabras * 1.3)
    if tokens_estimados > 384:
        reporte.append(f"⚠️ Estimado {tokens_estimados} tokens. MPNet truncará a 384 (BM25 y Nomic siguen leyendo completo)")
    else:
        reporte.append(f"✅ Estimado {tokens_estimados} tokens (dentro de límite MPNet 384)")

    return reporte, n_alertas


def renderizar_validador_target(target_text, perfil_disciplina="Ingeniería", pausar_en_alerta=False):
    """Muestra reporte visual del validador de thesis_target."""
    reporte, n_alertas = _validar_thesis_target(target_text, perfil_disciplina)
    items_html = "".join(f"<li style='margin:3px 0;'>{_html.escape(linea)}</li>" for linea in reporte)
    bg = "#ECFDF5" if n_alertas == 0 else "#FFFBEB"
    border = "#059669" if n_alertas == 0 else "#D97706"
    titulo = "✅ thesis_target listo para el pipeline" if n_alertas == 0 else f"⚠️ {n_alertas} alerta(s) crítica(s) detectada(s)"

    render_callout(
        f"<b>{titulo}</b><ul style='margin:6px 0 0 18px; padding:0;'>{items_html}</ul>",
        bg=bg, border=border
    )
    for linea in reporte:
        print(f"   {linea}")
    if pausar_en_alerta and n_alertas > 0:
        print("   ⏳ Continuando en 5 segundos... (puedes interrumpir si quieres corregir el target)")
        time.sleep(5)
    return reporte, n_alertas


def mostrar_celda_target(usar_asistente=False):
    """Renderiza Prompt Maestro copiable, estado actual del thesis_target y asistente de 4 segmentos."""
    print_banner("Paso 2: Configuración del Thesis Target (Ancla Semántica)", color="#7C3AED", icon="🎯")
    prompt_escaped = _html.escape(PROMPT_MAESTRO_TARGET)
    display(HTML(f"""
    <div style="font-family:{FONT_STACK}; margin:8px 0 14px 0;">
      <details style="background:#FFFFFF; border:1px solid #DDD6FE; border-radius:10px; padding:12px 16px;">
        <summary style="cursor:pointer; font-weight:600; font-size:13.5px; color:#5B21B6; display:flex; align-items:center; justify-content:space-between;">
          <span>🤖 Ver Prompt Maestro para crear tu thesis_target en ChatGPT / Claude / Gemini</span>
          <span style="font-size:11px; background:#EDE9FE; color:#5B21B6; padding:3px 8px; border-radius:12px;">Clic para copiar</span>
        </summary>
        <div style="margin-top:10px; border-top:1px solid #F3F4F6; padding-top:10px;">
          <button onclick="navigator.clipboard.writeText(document.getElementById('prompt-maestro-box').innerText).then(() => {{ this.innerText='✅ ¡Copiado al portapapeles!'; setTimeout(() => this.innerText='📋 Copiar Prompt Maestro', 2500); }})"
                  style="background:#7C3AED; color:white; border:none; border-radius:6px; padding:6px 12px; font-size:12px; font-weight:600; cursor:pointer; margin-bottom:8px;">
            📋 Copiar Prompt Maestro
          </button>
          <pre id="prompt-maestro-box" style="background:#F8FAFC; border:1px solid #E2E8F0; border-radius:8px; padding:12px; font-size:12px; white-space:pre-wrap; line-height:1.45; color:#1E293B; margin:0;">{prompt_escaped}</pre>
        </div>
      </details>
    </div>
    """))

    renderizar_validador_target(globals().get("thesis_target", ""), pausar_en_alerta=False)

    if not usar_asistente:
        return

    try:
        import ipywidgets as widgets
    except ImportError:
        print("   ⚠️ ipywidgets no disponible en este entorno. Edita 'thesis_target' arriba directamente.")
        return

    render_callout(
        "<b>Asistente Guiado de thesis_target (4 campos en inglés):</b> "
        "Completa los 4 segmentos en inglés (<b>no traduce</b>) y haz clic en <b>Concatenar y Validar</b>. "
        "El nuevo texto reemplazará automáticamente a <code>thesis_target</code> en memoria para las siguientes celdas.<br>"
        "<small><i>Tip: después de concatenar y ver ✅ Óptimo, continúa directamente al Paso 3 (sin re-ejecutar este Paso 2, para no sobrescribir tu texto con el valor por defecto).</i></small>",
        bg="#FAF5FF", border="#7C3AED"
    )

    _campo_dominio = widgets.Textarea(
        placeholder="(a) DOMINIO Y OBJETIVO (en inglés):\ne.g.: Identify and evaluate inventory management in metalworking SMEs under Make-To-Order production.",
        description="Dominio:", layout=widgets.Layout(width="92%", height="62px")
    )
    _campo_metodos = widgets.Text(
        placeholder="(b) TAXONOMÍA DE MÉTODOS (siglas exactas en inglés):\ne.g.: ALNS, EOQ, MTO, (R,s,S), discrete event simulation",
        description="Métodos:", layout=widgets.Layout(width="92%")
    )
    _campo_contexto = widgets.Textarea(
        placeholder="(c) VARIANTES Y CONTEXTO (en inglés):\ne.g.: Stochastic demand, safety stock, reorder point, stockout cost, supply chain optimization.",
        description="Contexto:", layout=widgets.Layout(width="92%", height="62px")
    )
    _campo_exclusiones = widgets.Text(
        placeholder="(d) CLÁUSULA NEGATIVA (en inglés):\ne.g.: Articles lacking quantitative validation or empirical case studies are strictly excluded.",
        description="Exclusión:", layout=widgets.Layout(width="92%")
    )
    _output_asistente = widgets.Output()
    _btn_gen = widgets.Button(description="Concatenar y Validar", button_style="primary", icon="check")
    _btn_clr = widgets.Button(description="Limpiar campos", button_style="warning", icon="trash")
    _btn_can = widgets.Button(description="Cancelar (usar target actual)", button_style="danger", icon="times")

    def _on_gen(_):
        with _output_asistente:
            clear_output()
            partes = [
                _campo_dominio.value.strip(),
                f"Consider {_campo_metodos.value.strip()}." if _campo_metodos.value.strip() else "",
                _campo_contexto.value.strip(),
                _campo_exclusiones.value.strip(),
            ]
            partes = [p for p in partes if p]
            if not partes:
                print("⚠️ Llena al menos un campo para generar el thesis_target.")
                return
            nuevo = " ".join(partes)
            globals()["thesis_target"] = nuevo
            print(f"✅ thesis_target actualizado en memoria ({len(nuevo.split())} palabras):\n")
            print(nuevo)
            print("\n📋 Validación en tiempo real:")
            rep, _ = _validar_thesis_target(nuevo)
            for linea in rep:
                print(f"   {linea}")

    def _on_clr(_):
        _campo_dominio.value = _campo_metodos.value = _campo_contexto.value = _campo_exclusiones.value = ""
        with _output_asistente:
            clear_output()
            print("🧹 Campos limpiados.")

    def _on_can(_):
        with _output_asistente:
            clear_output()
            actual = globals().get("thesis_target", "")
            print(f"❌ Asistente cancelado. Se mantiene thesis_target actual ({len(actual.split())} palabras).")

    _btn_gen.on_click(_on_gen)
    _btn_clr.on_click(_on_clr)
    _btn_can.on_click(_on_can)

    display(widgets.VBox([
        widgets.HTML("<b>Llena los 4 segmentos en inglés y pulsa 'Concatenar y Validar':</b>"),
        widgets.HTML("<small>(a) Dominio y objetivo → centra el vector SBERT</small>"),
        _campo_dominio,
        widgets.HTML("<small>(b) Taxonomía de métodos → BM25 captura siglas exactas</small>"),
        _campo_metodos,
        widgets.HTML("<small>(c) Variantes y contexto → prioriza formulaciones aplicadas</small>"),
        _campo_contexto,
        widgets.HTML("<small>(d) Cláusula negativa → define exclusiones en el target</small>"),
        _campo_exclusiones,
        widgets.HBox([_btn_gen, _btn_clr, _btn_can]),
        _output_asistente,
    ]))


# ==============================================================================
# FUNCIONES DE ETL Y AUDITORÍA DE CALIDAD (INVARIANTES)
# ==============================================================================
def _detectar_fuente_v2(df_temp):
    """Detecta la fuente académica analizando firmas de columnas."""
    cols = {str(c).lower().strip() for c in df_temp.columns}
    if "eid" in cols: return "Scopus"
    if "ut" in cols or "ut (unique wos id)" in cols: return "Web of Science"
    if "lens id" in cols or "lens_id" in cols: return "Lens.org Scholarly Works"
    if "publication id" in cols and "field of research" in cols: return "Dimensions"
    if "bibcode" in cols: return "NASA ADS"
    if "abstract_inverted_index" in cols or "openalex_id" in cols: return "OpenAlex (API)"
    if {"open access", "cited by", "type", "topic"}.issubset(cols): return "OpenAlex (web export)"
    if {"open access", "cited by", "pdf-linked"}.issubset(cols): return "OpenAlex (web export)"
    if {"open access", "citation count", "keyword", "doi", "abstract"}.issubset(cols):
        return "OpenAlex (web export, simplified)"
    if "paperid" in cols or "openaccesspdf" in cols: return "Semantic Scholar"
    if "authorstring" in cols or "pubtypelist" in cols: return "Europe PMC"
    if {"source", "external_id", "pmcid"}.issubset(cols) or {"source", "external_id", "in_epmc"}.issubset(cols):
        return "Europe PMC"
    if "pmid" in cols and "mesh terms" in cols: return "PubMed"
    if "categories" in cols and "primary_category" in cols: return "arXiv"
    if "upload_type" in cols or "conceptdoi" in cols: return "Zenodo"
    if "license_slug" in cols: return "Fatcat (Internet Archive)"
    if "accession number" in cols and "author affiliations" in cols: return "ERIC/IEEE Xplore"
    if "accession number" in cols and "author keywords" in cols and "eid" not in cols:
        return "EBSCO (probable)"
    return "Unknown (formato genérico)"


def _leer_con_encoding_cascada(content, sep=None):
    """Lee CSV/TSV probando utf-8 → utf-8-sig → latin-1 → cp1252."""
    read_kwargs = {"on_bad_lines": "skip", "low_memory": False}
    if sep is not None:
        read_kwargs["sep"] = sep
    for enc in ("utf-8", "utf-8-sig", "latin-1", "cp1252"):
        try:
            return pd.read_csv(io.BytesIO(content), encoding=enc, **read_kwargs), enc
        except UnicodeDecodeError:
            continue
    return None, None


def procesar_archivos_etl(uploaded_dict):
    """Ejecuta ETL multi-fuente preservando exactamente las reglas de normalización y deduplicación de v3."""
    dfs = []
    t_etl_start = time.time()
    total_raw_rows = 0
    archivos_validos = []

    kw_synonyms = [
        "author keywords", "index keywords", "keywords", "keyword",
        "de", "id",
        "topic", "concept", "subfield", "field", "domain",
        "fields of study", "subject", "subjects", "subject terms",
        "mesh terms", "keywords plus",
    ]

    for filename, content in uploaded_dict.items():
        if not filename.lower().endswith(SUPPORTED_EXTENSIONS):
            continue
        archivos_validos.append(filename)
        file_size_mb = len(content) / (1024 * 1024)
        file_ext = os.path.splitext(filename)[1].lower()
        print(f"\n   📂 Procesando: {filename} ({file_size_mb:.1f} MB) [Formato: {file_ext}]")

        try:
            df_temp = None
            detected_enc = "N/A"
            if file_ext == ".xls":
                df_temp = pd.read_excel(io.BytesIO(content), engine="xlrd")
                detected_enc = "xlrd-binary"
            elif file_ext == ".xlsx":
                df_temp = pd.read_excel(io.BytesIO(content), engine="openpyxl")
                detected_enc = "openpyxl-xlsx"
            elif file_ext == ".txt":
                df_temp, detected_enc = _leer_con_encoding_cascada(content, sep="\t")
            else:
                df_temp, detected_enc = _leer_con_encoding_cascada(content)

            if df_temp is None:
                print(f"   ⚠️ No se pudo decodificar {filename}. Saltando...")
                continue

            df_temp.columns = df_temp.columns.str.lower().str.strip()
            total_raw_rows += len(df_temp)
            fuente_detectada = _detectar_fuente_v2(df_temp)
            print(f"   📊 {len(df_temp)} filas leídas | {len(df_temp.columns)} columnas | Formato: {file_ext} | Encoding: {detected_enc}")
            print(f"   🔍 Fuente detectada: {fuente_detectada}")

            col_title = next((c for c in ["title", "article title", "document title", "ti"] if c in df_temp.columns), None)
            col_abs = next((c for c in ["abstract", "summary", "ab"] if c in df_temp.columns), None)
            col_doi = next((c for c in ["doi", "eid", "di"] if c in df_temp.columns), None)
            col_authors = next((c for c in [
                "authors", "author", "creators", "contributors", "author full names",
                "document author", "author(s)", "writer", "au", "af", "author names", "author/s",
            ] if c in df_temp.columns), None)
            col_year = next((c for c in [
                "year", "publicationdate", "coverdate", "publication year", "publication_year",
                "date", "published", "pub year", "fecha", "py",
            ] if c in df_temp.columns), None)

            found = [c for c in [col_title, col_abs, col_doi, col_authors, col_year] if c]
            print(f"   🔍 Columnas mapeadas: {', '.join(found)}")
            if not col_abs:
                print(f"   ⚠️ Sin columna de Abstract — los artículos de {filename} no tendrán score SBERT")

            df_std = pd.DataFrame()
            df_std["title"] = df_temp[col_title] if col_title else "N/A"
            df_std["abstract"] = df_temp[col_abs].fillna("") if col_abs else ""
            df_std["doi"] = df_temp[col_doi] if col_doi else "N/A"
            df_std["authors"] = df_temp[col_authors] if col_authors else "N/A"
            df_std["year"] = (
                df_temp[col_year].astype(str).str.extract(r"^(\d{4})", expand=False).fillna("N/A")
                if col_year else "N/A"
            )

            mask_na = df_std["year"] == "N/A"
            if mask_na.any():
                df_std.loc[mask_na, "year"] = df_std.loc[mask_na, "abstract"].apply(
                    lambda t: (_RE_YEAR.findall(str(t))[-1] if _RE_YEAR.findall(str(t)) else "N/A")
                )

            kw_cols = [c for c in kw_synonyms if c in df_temp.columns]
            if kw_cols:
                df_std["all_keywords"] = (
                    df_temp[kw_cols].fillna("").astype(str).agg(" ".join, axis=1)
                    .str.replace(r"\s+", " ", regex=True).str.strip()
                )
            else:
                df_std["all_keywords"] = ""

            df_std["source_file"] = filename
            dfs.append(df_std)
            print(f"   ✅ {filename} procesado correctamente")
        except Exception as e:
            print(f"   ❌ Error al procesar {filename}: {e}")

    if not dfs:
        raise ValueError("❌ No se pudo extraer ningún archivo válido (.csv, .txt, .xls, .xlsx).")

    df_master = pd.concat(dfs, ignore_index=True)
    sin_abstract = len(df_master[df_master["abstract"].str.strip() == ""])
    df_master = df_master[df_master["abstract"].str.strip() != ""]
    duplicados = len(df_master) - len(df_master.drop_duplicates(subset=["title"]))
    df_master = df_master.drop_duplicates(subset=["title"]).reset_index(drop=True)
    if len(df_master) == 0:
        raise ValueError("❌ Ningún registro tiene abstract válido para procesar en BM25/SBERT.")

    df_master["corpus_text"] = df_master["title"] + " " + df_master["abstract"] + " " + df_master["all_keywords"]
    t_etl = time.time() - t_etl_start

    stats = {
        "archivos_procesados": len(archivos_validos),
        "archivos_nombres": archivos_validos,
        "total_raw_rows": total_raw_rows,
        "sin_abstract": sin_abstract,
        "duplicados": duplicados,
        "excluidos_idioma": 0,
        "excluidos_tipo": 0,
        "t_etl": t_etl,
    }
    return df_master, stats


def renderizar_auditoria_calidad(df_master):
    """Renderiza el semáforo de completitud del corpus."""
    render_divider()
    print_banner("Auditoría de calidad del corpus (post-filtros)", color="#059669", icon="📊")
    render_callout(
        "<b>Auditoría de calidad:</b> Verifica completitud de campos críticos del corpus antes de correr el pipeline de IR. Informativo, no bloqueante.",
        bg="#ECFDF5", border="#059669"
    )

    n_total = len(df_master)

    def _pct(col_name):
        if col_name not in df_master.columns:
            return None, 0.0
        serie = df_master[col_name].fillna("").astype(str).str.strip()
        vacios = (serie == "").sum() + serie.str.lower().isin(["nan", "none", "null", "n/a"]).sum()
        llenos = int(n_total - vacios)
        return llenos, (llenos / n_total * 100.0 if n_total > 0 else 0.0)

    def _semaforo(pct):
        if pct >= 95: return "#10B981", "✅"
        if pct >= 80: return "#F59E0B", "⚠️"
        return "#EF4444", "🚨"

    campos = [
        ("Abstract", *_pct("abstract"), "CRÍTICO para SBERT/BM25"),
        ("DOI", *_pct("doi"), "Para deduplicación y enriquecimiento Unpaywall"),
        ("Año", *_pct("year"), "Para reportes y filtros temporales"),
        ("Autores", *_pct("authors"), "Para citación y reportes"),
        ("Keywords", *_pct("all_keywords"), "Mejora BM25"),
    ]

    filas = []
    for nombre, n_llenos, pct, desc in campos:
        color, icono = _semaforo(pct)
        filas.append(f"""
        <tr style="background:{color}11;">
            <td style="padding:6px 10px;"><b>{nombre}</b></td>
            <td style="padding:6px 10px; text-align:center; color:{color}; font-weight:600;">{icono} {pct:.1f}%</td>
            <td style="padding:6px 10px; text-align:center;">{n_llenos:,} / {n_total:,}</td>
            <td style="padding:6px 10px; color:#374151; font-size:11px;">{desc}</td>
        </tr>""")

    display(HTML(f"""
    <div style="margin:12px 0; padding:14px 16px; background:#FFFFFF; border:1px solid #E2E8F0; border-radius:10px; font-family:{FONT_STACK}; color:#1E293B; box-shadow:0 1px 2px rgba(0,0,0,0.03);">
        <h4 style="margin:0 0 10px 0; color:#0F172A; font-size:14px;">📊 Estado de completitud del corpus (n={n_total:,})</h4>
        <table style="border-collapse:collapse; width:100%; font-size:12px;">
            <thead>
                <tr style="background:#1E293B; color:white;">
                    <th style="padding:8px 10px; text-align:left;">Campo</th>
                    <th style="padding:8px 10px; text-align:center;">Completitud</th>
                    <th style="padding:8px 10px; text-align:center;">Filas llenas</th>
                    <th style="padding:8px 10px; text-align:left;">Impacto en el pipeline</th>
                </tr>
            </thead>
            <tbody>{"".join(filas)}</tbody>
        </table>
        <div style="margin-top:8px; font-size:11px; color:#64748B;">
            <b>Leyenda:</b> ✅ ≥95% (excelente) | ⚠️ 80-95% (aceptable) | 🚨 &lt;80% (revisar)
        </div>
    </div>
    """))


# ==============================================================================
# FUNCIONES DEL PIPELINE DE RECUPERACIÓN DE INFORMACIÓN (INVARIANTES)
# ==============================================================================
def ejecutar_bm25_v3(df_master, target_text):
    """Calcula Score_BM25 sobre todo el corpus usando exactamente BM25Okapi + _RE_WORD."""
    t0 = time.time()
    tokenized_corpus = [_RE_WORD.findall(doc.lower()) for doc in df_master["corpus_text"].tolist()]
    tokenized_query = _RE_WORD.findall(target_text.lower())
    bm25 = BM25Okapi(tokenized_corpus)
    df_out = df_master.copy()
    df_out["Score_BM25"] = bm25.get_scores(tokenized_query)
    return df_out, time.time() - t0, len(tokenized_query)


def construir_pool_fusion_v3(df_master, top_k):
    """Construye la unión A ∪ B entre Top-K BM25 y Top-K SBERT exactamente igual que v3."""
    top_bm25 = df_master.nlargest(top_k, "Score_BM25").copy()
    top_bm25["Atrapado_Por"] = "🟠 BM25 (Léxico)"
    top_sbert = df_master.nlargest(top_k, "Score_SBERT").copy()
    top_sbert["Atrapado_Por"] = "🔵 SBERT (Semántico)"

    df_pool = pd.concat([top_bm25, top_sbert]).drop_duplicates(subset=["title"]).reset_index(drop=True)
    titulos_ambos = set(top_bm25["title"]).intersection(set(top_sbert["title"]))
    df_pool.loc[df_pool["title"].isin(titulos_ambos), "Atrapado_Por"] = "🟢 AMBOS Filtros"
    return df_pool, {
        "solo_bm25": len(top_bm25) - len(titulos_ambos),
        "solo_sbert": len(top_sbert) - len(titulos_ambos),
        "ambos": len(titulos_ambos),
    }


def _extraer_terminos_match(corpus_text, target_tokens):
    """Extrae qué términos relevantes del thesis_target aparecen en el paper."""
    if not corpus_text or not target_tokens:
        return ""
    paper_tokens = {w.lower() for w in _RE_WORDS_3PLUS.findall(str(corpus_text))}
    matched = sorted(target_tokens & paper_tokens)
    return ", ".join(matched) if matched else "(ninguno)"


def normalizar_scores_y_terminos_v3(df_pool, target_text):
    """Ordena por Score_Definitivo_CE y calcula Rank, Match_Score (%), Relevancia_Absoluta (%) y términos."""
    df_final = df_pool.sort_values(by="Score_Definitivo_CE", ascending=False).reset_index(drop=True)
    df_final.insert(0, "Rank", np.arange(1, len(df_final) + 1))

    min_sc = df_final["Score_Definitivo_CE"].min()
    max_sc = df_final["Score_Definitivo_CE"].max()
    if max_sc > min_sc:
        df_final["Match_Score (%)"] = ((df_final["Score_Definitivo_CE"] - min_sc) / (max_sc - min_sc) * 100).round(1)
    else:
        df_final["Match_Score (%)"] = 100.0
        print("   ⚠️ Todos los logits del Cross-Encoder son idénticos. Match_Score fijado a 100.0 (caso edge).")

    logits_np = df_final["Score_Definitivo_CE"].to_numpy(dtype=float)
    if HAS_TORCH:
        sig = torch.sigmoid(torch.tensor(logits_np)).numpy() * 100
    else:
        sig = (1.0 / (1.0 + np.exp(-np.clip(logits_np, -60, 60)))) * 100
    df_final["Relevancia_Absoluta (%)"] = np.round(sig, 1)
    df_final["PDF Gratis"] = ""

    target_tokens = {
        w.lower() for w in _RE_WORDS_3PLUS.findall(target_text)
        if w.lower() not in _STOPWORDS_BM25
    }
    df_final["Términos Match (BM25)"] = df_final["corpus_text"].apply(
        lambda t: _extraer_terminos_match(t, target_tokens)
    )
    return df_final, target_tokens


def _calcular_cache_path(biencoder_id, df_master):
    """Genera ruta de caché MD5 con 100 muestras equidistantes y slug único completo del modelo."""
    sample_indices = np.linspace(0, len(df_master) - 1, min(100, len(df_master)), dtype=int)
    sample_texts = df_master["corpus_text"].iloc[sample_indices].astype(str).tolist()
    payload = f"{biencoder_id}_{len(df_master)}_{''.join(sample_texts)}"
    corpus_hash = hashlib.md5(payload.encode("utf-8")).hexdigest()[:16]
    modelo_slug = re.sub(r"[^a-zA-Z0-9_]", "_", biencoder_id)
    return os.path.join(WORK_DIR, f"embeddings_cache_{modelo_slug}_{corpus_hash}.pkl")


# ==============================================================================
# UNPAYWALL, DESCARGA PDF, TABLA PÓDIUM, KPI, WORDCLOUD Y PRISMA
# ==============================================================================
def _limpiar_doi_v2(doi):
    """Limpia un DOI removiendo prefijos URL."""
    if doi is None or isinstance(doi, float):
        return ""
    s = str(doi).strip()
    if not s or s.lower() in ("nan", "none", "null", "n/a"):
        return ""
    s = re.sub(r"^https?://(dx\.)?doi\.org/", "", s, flags=re.IGNORECASE)
    s = re.sub(r"^doi:\s*", "", s, flags=re.IGNORECASE)
    return s.strip()


def _session_unpaywall_v2(email="investigador@gmail.com"):
    """Sesión HTTP con reintentos para Unpaywall."""
    import requests
    from requests.adapters import HTTPAdapter
    from urllib3.util.retry import Retry

    s = requests.Session()
    retry = Retry(
        total=3, backoff_factor=1.0,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
    )
    s.mount("https://", HTTPAdapter(max_retries=retry))
    s.headers.update({"User-Agent": f"PipelineIR/3.0 (mailto:{email})"})
    return s


def _preparar_tabla_podio(df_filt, nombres_fallback=False):
    """Unifica renombrado, truncado de autores y enlaces HTML clicables para DOI y PDF."""
    cols_view = [
        c for c in ["Rank", "Relevancia_Absoluta (%)", "title", "doi", "authors", "year", "PDF Gratis", "Atrapado_Por"]
        if c in df_filt.columns
    ]
    df_view = df_filt[cols_view].copy()
    col_titulo = "Título del Artículo" if nombres_fallback else "Título"
    col_autor = "Autor(es)" if nombres_fallback else "Autores"
    col_pdf = "PDF Gratis" if nombres_fallback else "PDF"

    rename_map = {
        "Rank": "Rank",
        "Relevancia_Absoluta (%)": "Relevancia (%)",
        "title": col_titulo,
        "doi": "DOI",
        "authors": col_autor,
        "year": "Año",
        "PDF Gratis": col_pdf,
        "Atrapado_Por": "Radar",
    }
    df_view = df_view.rename(columns={k: v for k, v in rename_map.items() if k in df_view.columns})

    if col_autor in df_view.columns:
        df_view[col_autor] = df_view[col_autor].astype(str).apply(
            lambda x: (x[:40] + "...") if len(str(x)) > 40 else x
        )

    if "DOI" in df_view.columns:
        def _link_doi(val):
            s = str(val).strip()
            if not s or s.lower() in ("nan", "none", "n/a", ""):
                return ""
            href = s if s.startswith("http") else f"https://doi.org/{s}"
            return f'<a href="{_html.escape(href)}" target="_blank" title="{_html.escape(s)}">{_html.escape(s)}</a>'
        df_view["DOI"] = df_view["DOI"].apply(_link_doi)

    if col_pdf in df_view.columns:
        def _link_pdf(val):
            s = str(val).strip()
            if not s or s.lower() in ("nan", "none", "n/a", ""):
                return ""
            return f'<a href="{_html.escape(s)}" target="_blank" title="{_html.escape(s)}">📄 Abrir PDF</a>'
        df_view[col_pdf] = df_view[col_pdf].apply(_link_pdf)

    return df_view


def renderizar_kpi_cards(df_final):
    """Renderiza las 4 tarjetas KPI con sus iconos SVG originales."""
    total_analizados = len(df_final)
    ambos_filtros = int((df_final["Atrapado_Por"] == "🟢 AMBOS Filtros").sum()) if "Atrapado_Por" in df_final.columns else 0
    top_relevancia = float(df_final["Relevancia_Absoluta (%)"].max()) if total_analizados else 0.0
    years_valid = df_final[df_final["year"] != "N/A"]["year"] if "year" in df_final.columns else pd.Series([], dtype=str)
    rango_anos = f"{years_valid.min()}-{years_valid.max()}" if not years_valid.empty else "N/A"

    display(HTML(f"""
<style>
  .kpi-container {{ display: flex; gap: 12px; margin: 16px 0; flex-wrap: wrap; font-family: {FONT_STACK}; }}
  .kpi-card {{ flex: 1; min-width: 150px; background: #ffffff; border-radius: 8px; border: 1px solid rgba(15, 23, 42, 0.08); display: flex; flex-direction: row; align-items: stretch; justify-content: space-between; overflow: hidden; }}
  .kpi-info {{ padding: 16px 20px; display: flex; flex-direction: column; justify-content: center; }}
  .kpi-title {{ font-size: 11px; font-weight: 600; color: #64748b; text-transform: uppercase; letter-spacing: 0.05em; margin: 0 0 4px 0; }}
  .kpi-badge {{ background: #eff6ff; color: #1d4ed8; border-left: 1px solid rgba(37, 99, 235, 0.2); padding: 0 20px; display: flex; align-items: center; justify-content: center; }}
  .kpi-badge.emerald {{ background: #ecfdf5; color: #047857; border-left-color: rgba(5, 150, 105, 0.2); }}
  .kpi-badge.amber {{ background: #fffbeb; color: #b45309; border-left-color: rgba(217, 119, 6, 0.2); }}
  .kpi-badge.purple {{ background: #faf5ff; color: #7e22ce; border-left-color: rgba(147, 51, 234, 0.2); }}
  .kpi-value {{ font-size: 24px; font-weight: 600; color: #1E3A8A; letter-spacing: -0.02em; margin: 0; }}
</style>
<div class="kpi-container">
    <div class="kpi-card">
        <div class="kpi-info"><h3 class="kpi-title">Rankeados</h3><span class="kpi-value">{total_analizados}</span></div>
        <div class="kpi-badge purple"><svg xmlns="http://www.w3.org/2000/svg" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14.5 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7.5L14.5 2z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/><line x1="10" y1="9" x2="8" y2="9"/></svg></div>
    </div>
    <div class="kpi-card">
        <div class="kpi-info"><h3 class="kpi-title">Matches Dobles</h3><span class="kpi-value">{ambos_filtros}</span></div>
        <div class="kpi-badge emerald"><svg xmlns="http://www.w3.org/2000/svg" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg></div>
    </div>
    <div class="kpi-card">
        <div class="kpi-info"><h3 class="kpi-title">Rango Años</h3><span class="kpi-value">{rango_anos}</span></div>
        <div class="kpi-badge"><svg xmlns="http://www.w3.org/2000/svg" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="18" rx="2" ry="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/></svg></div>
    </div>
    <div class="kpi-card">
        <div class="kpi-info"><h3 class="kpi-title">Relevancia Máx</h3><span class="kpi-value">{top_relevancia:.1f}%</span></div>
        <div class="kpi-badge amber"><svg xmlns="http://www.w3.org/2000/svg" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/><polyline points="17 6 23 6 23 12"/></svg></div>
    </div>
</div>
    """))


def generar_diagrama_prisma_v3(
    total_raw_rows, duplicados, sin_abstract, n_screening, n_pool, n_included,
    output_path=None, mostrar_inline=False
):
    """Genera siempre el PNG del diagrama PRISMA-trAIce 2025 y opcionalmente lo muestra inline."""
    import matplotlib.patches as patches
    import matplotlib.pyplot as plt

    ruta_png = output_path or os.path.join(WORK_DIR, "diagrama_prisma.png")
    fig, ax = plt.subplots(figsize=(11, 14.5), dpi=150)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    plt.rcParams["font.family"] = "sans-serif"

    c_blue, c_yellow = "#A9CBE0", "#F6C100"

    def add_box(x, y, w, h, text, bg="white", rad=0.0, align="left", bold=False):
        fw = "bold" if bold else "normal"
        if rad > 0:
            box = patches.FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={rad}", ec="black", fc=bg, zorder=2, lw=0.8)
        else:
            box = patches.Rectangle((x, y), w, h, ec="black", fc=bg, zorder=2, lw=0.8)
        ax.add_patch(box)
        tx = x + 2 if align == "left" else x + w / 2
        ty = y + h - 2 if align == "left" else y + h / 2
        va = "top" if align == "left" else "center"
        ax.text(tx, ty, text, ha=align, va=va, fontsize=10.5, weight=fw, zorder=3, linespacing=1.4)

    def add_phase_box(x, y, w, h, text):
        ax.add_patch(patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1", ec="black", fc=c_blue, zorder=2, lw=0.8))
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", rotation=90, fontsize=11, weight="bold", zorder=3)

    def add_arrow(x1, y1, x2, y2):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(facecolor="black", width=0.8, headwidth=6, headlength=7, shrink=0, lw=0.5))

    ax.text(50, 98, "Diagrama de flujo PRISMA-trAIce (2025) — Pipeline de Recuperación de Información Híbrido", ha="center", va="center", fontsize=12, weight="bold", color="gray")
    ax.text(50, 95.5, "El pipeline automatizado cubre hasta la fase de Cribado. Elegibilidad e Inclusión son fases manuales posteriores.", ha="center", va="center", fontsize=9, color="#6B7280", style="italic")

    add_box(15, 92, 70, 3, "Identificación de estudios vía bases de datos y registros", bg=c_yellow, rad=0.8, align="center", bold=True)
    add_phase_box(7, 72, 4.5, 17, "Identificación")
    add_phase_box(7, 34, 4.5, 35, "Cribado")
    add_phase_box(7, 20, 4.5, 11, "Incluidos")

    add_box(15, 72, 30, 17, f"Registros identificados de*:\n    Bases de datos (n = {total_raw_rows:,})\n    Registros (n = 0)")
    add_box(15, 62, 30, 7, f"Registros cribados\n(n = {n_screening:,})")
    add_box(15, 51, 30, 7, f"Reportes buscados para recuperación\n(n = {n_pool:,})\n[Automatizado: Top-K BM25+SBERT]")
    add_box(15, 39, 30, 8, "Reportes evaluados para elegibilidad\n(Fase manual - fuera del pipeline)")
    add_box(15, 20, 30, 11, "Estudios incluidos en la revisión\n(Fase manual - fuera del pipeline)")

    n_excluidos_ia = n_screening - n_pool if n_screening > n_pool else 0
    add_box(55, 72, 30, 17, f"Registros eliminados $\\mathit{{antes}}$\n$\\mathit{{del\\ cribado}}$:\n    Registros duplicados eliminados\n    (n = {duplicados:,})\n    Registros marcados como inelegibles\n    por herramientas automatizadas* (n = 0)\n    Registros eliminados por otras\n    razones (n = {sin_abstract:,})")
    add_box(55, 62, 30, 7, f"Registros excluidos**:\n    por Humano (n = 0)\n    por IA (n = {n_excluidos_ia:,})\n    [BM25+SBERT+Cross-Encoder]")
    add_box(55, 51, 30, 7, "Reportes no recuperados\n(n = 0)")
    add_box(55, 32, 30, 15, "Reportes excluidos:\n    por Humano Razón 1 (n = 0)\n    por Humano Razón 2 (n = 0)\n    por IA (n = 0)\n    [Fase manual - fuera del pipeline]")

    for y1, y2 in [(72, 69), (62, 58), (51, 47), (39, 31)]:
        add_arrow(30, y1, 30, y2)
    for y_h in [80.5, 65.5, 54.5, 43]:
        add_arrow(45, y_h, 55, y_h)

    footer_x = 6
    ax.text(footer_x, 15, "*Considera, si es factible, reportar el número de registros identificados de cada base de datos o registro buscado (en lugar del\ntotal a través de todas las bases de datos/registros).", ha="left", va="top", fontsize=10.5)
    ax.text(footer_x, 10, "**Una herramienta automatizada es fundamentalmente diferente de una aplicación de IA y se refiere a herramientas basadas\nen reglas para tareas administrativas (ej. deduplicación).", ha="left", va="top", fontsize=10.5)
    ax.text(footer_x, 4, "Fuente: Adaptado de Page MJ, et al. BMJ 2021;372:n71 y PRISMA-trAIce (Holst et al., 2025).", ha="left", va="top", fontsize=10.5)
    ax.text(footer_x, 1.5, "Este trabajo está licenciado bajo CC BY 4.0. Para ver una copia de esta licencia, visita https://creativecommons.org/licenses/by/4.0/", ha="left", va="top", fontsize=10.5)

    plt.tight_layout()
    plt.savefig(ruta_png, dpi=150, bbox_inches="tight", facecolor="white", edgecolor="none")
    if mostrar_inline:
        plt.show()
    plt.close(fig)
    print(f"   ✅ Diagrama PRISMA-trAIce (2025) guardado en {ruta_png}")
    print(f"      Identificación: {total_raw_rows:,} -> Cribado: {n_screening:,} -> Pool: {n_pool:,} -> Ranking: {n_included:,}")
    return ruta_png


# ==============================================================================
# EXPORTADORES: TOP-N, EXCEL (3 HOJAS), CSV, BIBTEX, RIS, ASREVIEW, SEED PACK
# ==============================================================================
def seleccionar_subset_export(df_final, export_top_n, n_custom_screening=100):
    """Aplica la lógica unificada de export_top_n y n_custom_screening."""
    if export_top_n in EXPORT_SUBSET_CONFIG:
        n_lim, sufijo = EXPORT_SUBSET_CONFIG[export_top_n]
        df_export = df_final.head(n_lim).copy()
        n_screening = min(n_lim, len(df_export))
        return df_export, sufijo, n_screening

    if export_top_n == "Solo con PDF":
        df_export = df_final[df_final["PDF Gratis"].astype(str).str.strip() != ""].copy()
        sufijo = "_SOLO_PDF"
    elif export_top_n == "Solo BM25+SBERT ambos":
        df_export = df_final[df_final["Atrapado_Por"] == "🟢 AMBOS Filtros"].copy()
        sufijo = "_SOLO_AMBOS"
    else:
        df_export = df_final.copy()
        sufijo = "_TODO"
    return df_export, sufijo, min(int(n_custom_screening), len(df_export))


def _escapar_bibtex_v2(s):
    if not s:
        return ""
    s = str(s).replace("\\", "\\\\").replace("{", "\\{").replace("}", "\\}")
    for ch in ("&", "%", "#", "_", "^", "~"):
        s = s.replace(ch, f"\\{ch}")
    return s


def _generar_bibtex_key_v2(titulo, year, primer_autor):
    palabras = re.findall(r"[a-zA-Z]+", str(titulo))[:3]
    apellidos = re.findall(r"[a-zA-Z]+", str(primer_autor))
    primero = apellidos[0].lower() if apellidos else "anon"
    year_str = str(year)[:4] if year else "XXXX"
    key = f"{primero}{year_str}{palabras[0].lower() if palabras else 'paper'}"
    return re.sub(r"[^a-zA-Z0-9]", "", key)


def exportar_excel_v3(
    df_export, output_xlsx, target_text, cfg, stats_etl, df_master, df_pool, df_final,
    timings, pdfs_gratis_count, top_n_unpaywall, usar_cache_embeddings,
    cache_loaded, n_screening, dt_peru
):
    """Genera el archivo Excel profesional de 3 hojas (Resultados, Metadata, Screening_Manual)."""
    import openpyxl
    from openpyxl.formatting.rule import ColorScaleRule
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.datavalidation import DataValidation

    df_export.to_excel(output_xlsx, index=False, engine="openpyxl", sheet_name="Resultados IR Híbrido")
    wb = openpyxl.load_workbook(output_xlsx)
    ws = wb["Resultados IR Híbrido"]
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions

    header_font = Font(name="Calibri", bold=True, color="FFFFFF", size=11)
    header_fill = PatternFill(start_color="1E293B", end_color="1E293B", fill_type="solid")
    header_align = Alignment(horizontal="center", vertical="center", wrap_text=True)
    header_border = Border(
        left=Side(style="thin", color="1E293B"), right=Side(style="thin", color="1E293B"),
        top=Side(style="thin", color="1E293B"), bottom=Side(style="medium", color="059669"),
    )
    for cell in ws[1]:
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_align
        cell.border = header_border

    data_font = Font(name="Calibri", size=10)
    data_align = Alignment(vertical="center", wrap_text=False)
    stripe_fill = PatternFill(start_color="F8FAFC", end_color="F8FAFC", fill_type="solid")
    white_fill = PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid")
    thin_border = Border(*(Side(style="thin", color="E2E8F0"),) * 4)

    for row_idx, row in enumerate(ws.iter_rows(min_row=2, max_row=ws.max_row, max_col=ws.max_column), start=2):
        fill = stripe_fill if row_idx % 2 == 0 else white_fill
        for cell in row:
            cell.font = data_font
            cell.alignment = data_align
            cell.fill = fill
            cell.border = thin_border

    for col_idx in range(1, ws.max_column + 1):
        col_letter = get_column_letter(col_idx)
        max_len = 0
        for row in ws.iter_rows(min_row=1, max_row=min(ws.max_row, 50), min_col=col_idx, max_col=col_idx):
            for cell in row:
                if cell.value is not None:
                    max_len = max(max_len, len(str(cell.value)))
        ws.column_dimensions[col_letter].width = min(max_len + 3, 45)
        if ws.cell(row=1, column=col_idx).value in ("Match_Score (%)", "Relevancia_Absoluta (%)") and ws.max_row >= 2:
            ws.conditional_formatting.add(
                f"{col_letter}2:{col_letter}{ws.max_row}",
                ColorScaleRule(
                    start_type="min", start_color="FEF3C7",
                    mid_type="percentile", mid_value=50, mid_color="6EE7B7",
                    end_type="max", end_color="059669",
                ),
            )

    if cfg["agregar_hoja_metadata"]:
        if "Metadata" in wb.sheetnames:
            del wb["Metadata"]
        ws_meta = wb.create_sheet("Metadata", 0)
        ws_meta["A1"] = "PIPELINE IR HÍBRIDO (RETRIEVE AND RERANK) — METADATA DE REPRODUCTIBILIDAD"
        ws_meta["A1"].font = Font(name="Calibri", bold=True, size=14, color="1E40AF")
        ws_meta.merge_cells("A1:D1")
        ws_meta.row_dimensions[1].height = 22
        ws_meta["A2"] = f'Generado: {dt_peru.strftime("%d/%m/%Y %H:%M:%S")} (Hora Perú UTC-5)'
        ws_meta["A2"].font = Font(name="Calibri", size=9, color="6B7280", italic=True)
        ws_meta.merge_cells("A2:D2")

        meta_section_font = Font(name="Calibri", bold=True, size=11, color="FFFFFF")
        meta_section_fill = PatternFill(start_color="1E293B", end_color="1E293B", fill_type="solid")
        meta_label_font = Font(name="Calibri", bold=True, size=10, color="374151")
        meta_value_font = Font(name="Calibri", size=10, color="1F2937")
        fila_actual = 4

        def _sec(titulo):
            nonlocal fila_actual
            ws_meta[f"A{fila_actual}"] = titulo
            ws_meta[f"A{fila_actual}"].font = meta_section_font
            ws_meta[f"A{fila_actual}"].fill = meta_section_fill
            ws_meta[f"A{fila_actual}"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
            ws_meta.merge_cells(f"A{fila_actual}:D{fila_actual}")
            ws_meta.row_dimensions[fila_actual].height = 18
            fila_actual += 1

        def _par(label, valor):
            nonlocal fila_actual
            ws_meta[f"A{fila_actual}"] = label
            ws_meta[f"A{fila_actual}"].font = meta_label_font
            ws_meta[f"A{fila_actual}"].alignment = Alignment(horizontal="right", vertical="top")
            ws_meta[f"B{fila_actual}"] = str(valor)
            ws_meta[f"B{fila_actual}"].font = meta_value_font
            ws_meta[f"B{fila_actual}"].alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
            ws_meta.merge_cells(f"B{fila_actual}:D{fila_actual}")
            fila_actual += 1

        _sec("📝 THESIS TARGET (Query maestra)")
        _par("Texto completo:", target_text.strip())
        ws_meta[f"B{fila_actual - 1}"].font = Font(name="Calibri", size=10, color="1F2937", italic=True)
        ws_meta.row_dimensions[fila_actual - 1].height = 80
        fila_actual += 1

        _sec("🧠 MODELOS DE IA USADOS")
        _par("Bi-Encoder (SBERT):", cfg["modelo_biencoder"])
        _par("Cross-Encoder (Re-ranker):", cfg["modelo_ranking"])
        fila_actual += 1

        _sec("⚙️ PARÁMETROS DEL PIPELINE")
        _par("Top-K retrieval (por fase):", cfg["top_k_retrieval"])
        _par("Filtros idioma/tipo:", "Filtrado previo en fuente (OpenAlex/Lens/Scopus)")
        _par("Unpaywall Top-N:", top_n_unpaywall)
        _par("Cache embeddings activo:", usar_cache_embeddings)
        fila_actual += 1

        _sec("📊 ESTADÍSTICAS DEL CORPUS")
        _par("Archivos procesados:", stats_etl["archivos_procesados"])
        _par("Filas brutas iniciales:", f"{stats_etl['total_raw_rows']:,}")
        _par("Duplicados eliminados:", f"{stats_etl['duplicados']:,}")
        _par("Sin abstract eliminados:", f"{stats_etl['sin_abstract']:,}")
        _par("Excluidos por idioma:", f"{stats_etl['excluidos_idioma']:,}")
        _par("Excluidos por tipo:", f"{stats_etl['excluidos_tipo']:,}")
        _par("Corpus final al pipeline:", f"{len(df_master):,}")
        _par("Pool fusionado (BM25∪SBERT):", f"{len(df_pool):,}")
        _par("Candidatos en ranking final:", f"{len(df_final):,}")
        _par("PDFs gratis encontrados:", f"{pdfs_gratis_count:,}")
        fila_actual += 1

        _sec("⏱️ TIEMPOS DE EJECUCIÓN")
        _par("Tiempo ETL (s):", f"{stats_etl['t_etl']:.1f}")
        _par("Tiempo BM25 (s):", f"{timings.get('t_bm25', 0.0):.1f}")
        _par("Tiempo SBERT encode (s):", f"{timings.get('t_encode', 0.0):.1f}")
        _par("Tiempo Cross-Encoder (s):", f"{timings.get('t_ce', 0.0):.1f}")
        _par("Tiempo total pipeline (s):", f"{timings.get('t_total', 0.0):.1f}")
        fila_actual += 1

        _sec("📁 ARCHIVOS FUENTE PROCESADOS")
        for fname in stats_etl["archivos_nombres"]:
            _par("•", fname)
        fila_actual += 1

        _sec("🏆 TOP-10 RESULTADOS DEL RANKING")
        _par("Columna ranking usada:", "Score_Definitivo_CE (Cross-Encoder logit)")
        if len(df_final) > 0:
            _par("Score CE máximo:", f"{df_final['Score_Definitivo_CE'].max():.4f}")
            _par("Score CE mínimo:", f"{df_final['Score_Definitivo_CE'].min():.4f}")
            _par("Relevancia Absoluta máxima (%):", f"{df_final['Relevancia_Absoluta (%)'].max():.1f}")
            _par("Relevancia Absoluta mínima (%):", f"{df_final['Relevancia_Absoluta (%)'].min():.1f}")
            _par("Relevancia Absoluta promedio (%):", f"{df_final['Relevancia_Absoluta (%)'].mean():.1f}")
            _par("Top-5 títulos:", "")
            for _, row in df_final.head(5).iterrows():
                _par(f"  #{row['Rank']}", f"{row['Relevancia_Absoluta (%)']:.1f}% | {str(row.get('title', ''))[:120]}")
        fila_actual += 1

        _sec("📚 DISTRIBUCIÓN DE FUENTES EN CORPUS FINAL")
        if "source_file" in df_final.columns and len(df_final) > 0:
            for src, cnt in df_final["source_file"].value_counts().items():
                _par(f"• {src}:", f"{cnt:,} papers ({cnt / len(df_final) * 100:.1f}%)")
        fila_actual += 1

        _sec("📅 DISTRIBUCIÓN TEMPORAL DEL CORPUS")
        for yr, cnt in df_final["year"].astype(str).value_counts().sort_index().items():
            if yr not in ("", "nan", "N/A"):
                _par(f"• {yr}:", f"{cnt} papers")
        fila_actual += 1

        _sec("🔓 ESTADO DE ENRIQUECIMIENTO")
        n_pdf = int((df_final["PDF Gratis"].astype(str).str.strip() != "").sum()) if "PDF Gratis" in df_final.columns else 0
        _par("PDFs gratis encontrados:", f"{n_pdf} / {len(df_final)} ({n_pdf / max(len(df_final), 1) * 100:.0f}%)")
        fila_actual += 1

        _sec("🔧 REPRODUCIBILIDAD TÉCNICA")
        _par("Plataforma:", "Google Colab (T4 GPU recomendada)")
        _par("Python:", sys.version.split(" ")[0])
        _par("PyTorch:", torch.__version__ if HAS_TORCH else "N/A")
        gpu_txt = f"{torch.cuda.is_available()} ({torch.cuda.get_device_name(0) if HAS_TORCH and torch.cuda.is_available() else 'CPU'})"
        _par("GPU disponible:", gpu_txt)
        _par("Versión script:", SCRIPT_VERSION_LABEL)
        _par("hf_transfer activo:", os.environ.get("HF_HUB_ENABLE_HF_TRANSFER", "0") == "1")
        _par("Cache embeddings usado:", "Sí" if cache_loaded else "No (miss o desactivado)")

        ws_meta.column_dimensions["A"].width = 32
        ws_meta.column_dimensions["B"].width = 50
        ws_meta.column_dimensions["C"].width = 25
        ws_meta.column_dimensions["D"].width = 25
        ws_meta.freeze_panes = "A3"

    if cfg["agregar_hoja_screening"]:
        if "Screening_Manual" in wb.sheetnames:
            del wb["Screening_Manual"]
        ws_scr = wb.create_sheet("Screening_Manual")
        df_scr = df_export.head(n_screening).copy()
        headers_scr = [
            "Rank", "Title", "Authors", "Year", "Abstract", "DOI", "Source",
            "Relevancia_%", "PDF_Gratis", "Atrapado_Por", "Términos_Match",
            "Decisión", "Razón_Exclusión", "Notas", "Sección_Tesis",
            "Reviewer_1", "Reviewer_2",
        ]
        scr_fill = PatternFill(start_color="1E40AF", end_color="1E40AF", fill_type="solid")
        scr_font = Font(bold=True, color="FFFFFF", size=11)
        locked_fill = PatternFill(start_color="F3F4F6", end_color="F3F4F6", fill_type="solid")
        editable_fill = PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid")

        for c_idx, h_val in enumerate(headers_scr, 1):
            c = ws_scr.cell(row=1, column=c_idx, value=h_val)
            c.fill = scr_fill
            c.font = scr_font
            c.alignment = header_align

        for r_idx, (_, row) in enumerate(df_scr.iterrows(), 2):
            ws_scr.cell(row=r_idx, column=1, value=int(row.get("Rank", r_idx - 1)))
            ws_scr.cell(row=r_idx, column=2, value=str(row.get("title", ""))[:32000])
            ws_scr.cell(row=r_idx, column=3, value=str(row.get("authors", ""))[:32000])
            ws_scr.cell(row=r_idx, column=4, value=str(row.get("year", "")))
            ws_scr.cell(row=r_idx, column=5, value=str(row.get("abstract", ""))[:32000])
            ws_scr.cell(row=r_idx, column=6, value=_limpiar_doi_v2(row.get("doi", "")))
            ws_scr.cell(row=r_idx, column=7, value=str(row.get("source_file", "")))
            ws_scr.cell(row=r_idx, column=8, value=float(row.get("Relevancia_Absoluta (%)", 0)))
            pdf_url = str(row.get("PDF Gratis", "")).strip()
            if pdf_url and pdf_url.lower() != "nan":
                cpdf = ws_scr.cell(row=r_idx, column=9, value=pdf_url)
                cpdf.hyperlink = pdf_url
                cpdf.font = Font(color="0563C1", underline="single")
            else:
                ws_scr.cell(row=r_idx, column=9, value="No disponible")
            ws_scr.cell(row=r_idx, column=10, value=str(row.get("Atrapado_Por", "")))
            ws_scr.cell(row=r_idx, column=11, value=str(row.get("Términos Match (BM25)", "")))

            for c in range(1, 12):
                ws_scr.cell(row=r_idx, column=c).fill = locked_fill
            for c in range(12, 18):
                ws_scr.cell(row=r_idx, column=c).fill = editable_fill

        n_rows_scr = len(df_scr)
        if n_rows_scr > 0:
            dv_dec = DataValidation(type="list", formula1='"Incluir,Excluir,Tal vez,Duplicado"', allow_blank=True, showDropDown=False)
            dv_dec.add(f"L2:L{n_rows_scr + 1}")
            ws_scr.add_data_validation(dv_dec)

            razones = '"Fuera de alcance,Población incorrecta,Intervención incorrecta,Comparador incorrecto,Outcomes incorrectos,Diseño de estudio incorrecto,Contexto incorrecto,Período temporal incorrecto,Método no aplicable,Sin validación empírica,Idioma no relevante,Tipo documento no válido,Solo abstract de conferencia,Paper retractado,Acceso restringido,Sin datos extraíbles,Calidad metodológica baja,Duplicado,Otro"'
            dv_raz = DataValidation(type="list", formula1=razones, allow_blank=True)
            dv_raz.add(f"M2:M{n_rows_scr + 1}")
            ws_scr.add_data_validation(dv_raz)

            dv_sec = DataValidation(type="list", formula1='"Introducción,Marco teórico,Metodología,Casos de aplicación,Discusión,Trabajo futuro,No aplica"', allow_blank=True)
            dv_sec.add(f"O2:O{n_rows_scr + 1}")
            ws_scr.add_data_validation(dv_sec)

            for col_l in ("B", "C", "E", "F", "K", "N"):
                for r_idx in range(2, n_rows_scr + 2):
                    ws_scr[f"{col_l}{r_idx}"].alignment = Alignment(wrap_text=True, vertical="top")

        ws_scr.freeze_panes = "C2"
        ws_scr.auto_filter.ref = f"A1:Q{max(n_rows_scr + 1, 1)}"
        widths_scr = {
            "A": 6, "B": 50, "C": 25, "D": 8, "E": 80, "F": 30, "G": 15,
            "H": 12, "I": 40, "J": 18, "K": 40, "L": 12, "M": 25, "N": 35,
            "O": 20, "P": 12, "Q": 12,
        }
        for col_l, w_val in widths_scr.items():
            ws_scr.column_dimensions[col_l].width = w_val

    wb.save(output_xlsx)
    return output_xlsx


def exportar_formatos_extra_v3(df_export, base_filename, suffix_export, cfg, out_dir="."):
    """Genera BibTeX, RIS, ASReview CSV y Seed Pack según flags activos."""
    generados = []
    if cfg["exportar_bibtex"]:
        output_bib = os.path.join(out_dir, f"{base_filename}{suffix_export}.bib")
        claves_usadas = {}
        with open(output_bib, "w", encoding="utf-8") as f:
            for _, row in df_export.iterrows():
                raw_key = _generar_bibtex_key_v2(
                    row.get("title", ""), row.get("year", ""),
                    str(row.get("authors", "")).split(",")[0],
                )
                count = claves_usadas.get(raw_key, 0) + 1
                claves_usadas[raw_key] = count
                key = raw_key if count == 1 else f"{raw_key}_{count}"
                f.write(f"@article{{{key},\n")
                f.write(f"  title = {{{_escapar_bibtex_v2(row.get('title', ''))}}},\n")
                f.write(f"  author = {{{_escapar_bibtex_v2(row.get('authors', ''))}}},\n")
                f.write(f"  year = {{{row.get('year', '')}}},\n")
                doi = _limpiar_doi_v2(row.get("doi", ""))
                if doi:
                    f.write(f"  doi = {{{doi}}},\n")
                abstract = _escapar_bibtex_v2(row.get("abstract", ""))
                if abstract:
                    f.write(f"  abstract = {{{abstract}}},\n")
                kw = _escapar_bibtex_v2(row.get("all_keywords", ""))
                if kw:
                    f.write(f"  keywords = {{{kw}}},\n")
                f.write("}\n\n")
        generados.append(output_bib)
        print(f"   ✅ BibTeX: {output_bib} ({len(df_export)} entradas)")

    if cfg["exportar_ris"]:
        output_ris = os.path.join(out_dir, f"{base_filename}{suffix_export}.ris")
        with open(output_ris, "w", encoding="utf-8") as f:
            for _, row in df_export.iterrows():
                f.write("TY  - JOUR\n")
                f.write(f"TI  - {row.get('title', '')}\n")
                for au in str(row.get("authors", "")).split(";"):
                    if au.strip():
                        f.write(f"AU  - {au.strip()}\n")
                f.write(f"PY  - {row.get('year', '')}\n")
                doi = _limpiar_doi_v2(row.get("doi", ""))
                if doi:
                    f.write(f"DO  - {doi}\n")
                abstract = str(row.get("abstract", "")).replace("\n", " ").replace("\r", " ")
                if abstract:
                    f.write(f"AB  - {abstract}\n")
                for kw in str(row.get("all_keywords", "")).split(";"):
                    if kw.strip():
                        f.write(f"KW  - {kw.strip()}\n")
                f.write("ER  - \n\n")
        generados.append(output_ris)
        print(f"   ✅ RIS: {output_ris} ({len(df_export)} entradas)")

    if cfg["exportar_asreview"]:
        output_asr = os.path.join(out_dir, f"{base_filename}{suffix_export}_asreview.csv")
        df_asr = pd.DataFrame({
            "record_id": range(1, len(df_export) + 1),
            "title": df_export["title"].fillna("").astype(str),
            "abstract": df_export["abstract"].fillna("").astype(str),
            "authors": df_export["authors"].fillna("").astype(str).apply(
                lambda x: "; ".join(a.strip() for a in str(x).replace(",", ";").split(";") if a.strip())
            ),
            "doi": df_export["doi"].fillna("").astype(str).apply(_limpiar_doi_v2),
            "year": df_export["year"].fillna("").astype(str),
            "keywords": df_export["all_keywords"].fillna("").astype(str),
        })
        df_asr.to_csv(output_asr, index=False, encoding="utf-8")
        generados.append(output_asr)
        print(f"   ✅ ASReview CSV: {output_asr} ({len(df_asr)} papers)")
        print("   📖 Para usar en ASReview: pip install asreview → asreview lab", output_asr)

    if cfg["exportar_seed_pack"]:
        output_seed = os.path.join(out_dir, f"{base_filename}{suffix_export}_seed_pack_top20.csv")
        df_seed = df_export.head(min(20, len(df_export))).copy()
        seed_pack = pd.DataFrame({
            "Rank": df_seed["Rank"] if "Rank" in df_seed.columns else range(1, len(df_seed) + 1),
            "Title": df_seed["title"].fillna("").astype(str),
            "DOI": df_seed["doi"].fillna("").astype(str).apply(_limpiar_doi_v2),
            "Year": df_seed["year"].fillna("").astype(str),
            "Authors": df_seed["authors"].fillna("").astype(str),
            "Source": df_seed["source_file"].fillna("").astype(str),
            "Relevancia_%": df_seed["Relevancia_Absoluta (%)"] if "Relevancia_Absoluta (%)" in df_seed.columns else "",
            "PDF_Gratis": df_seed["PDF Gratis"].fillna("").astype(str).apply(lambda x: "Sí" if x.strip() else "No"),
        })
        seed_pack.to_csv(output_seed, index=False, encoding="utf-8")
        generados.append(output_seed)
        print(f"   ✅ Seed Pack: {output_seed} ({len(seed_pack)} papers Top-{len(seed_pack)})")
        print("   💡 Herramientas de snowballing compatibles: Research Rabbit (researchrabbit.ai), Local Citation Network (localcitationnetwork.github.io) y Litmaps (litmaps.com).")

    return generados


def construir_prompts_profundos(target_text):
    """Genera el texto Markdown completo de las 5 fases secuenciales con el thesis_target inyectado."""
    return f"""
¡Felicidades por completar el filtrado híbrido! Literalmente la IA de Colab acaba de hacerte el trabajo de leer y rankear cientos o miles de papers basándose en su abstract.

Ahora necesitas **datos crudos desde adentro de los PDFs**. Descarga los 20 mejores artículos rankeados en tu Excel, abre una nueva ventana con ChatGPT(Plus)/Claude(Pro) y pégale exactamente la siguiente guía interactiva en **5 fases especializadas** (cada fase tiene un rol único para evitar mezclar extracción verbatim con síntesis interpretativa).

---

### ✅ FASE 1: EXTRACCIÓN VERBATIM (Pegar en ChatGPT/Claude con los 20 PDFs adjuntos)

**Instrucción para ti:** Adjunta los **20 PDFs completos** del Pódium a tu IA favorita y pégale el prompt de abajo *(si tiene límite de archivos por mensaje, súbelos por lotes de 10 y pega esta instrucción al adjuntar el último bloque)*.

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
> - Datos cuantitativos: [lista con unidades y página]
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
> {str(target_text).strip()}
> ```
>
> **Instrucción:**
> Para cada paper, responde:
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
> 1. **Contradicciones directas:** papers que reportan efectos opuestos para la misma variable.
> 2. **Discrepancias de magnitud:** mismo efecto, pero magnitudes muy distintas en contextos similares.
> 3. **Definiciones incompatibles:** papers que usan el mismo término con definiciones operacionales distintas.
> 4. **Consenso fuerte:** 3+ papers que reportan el mismo hallazgo con magnitud similar.
>
> **Formato de salida esperado:**
> ```
> CONTRADICCIONES Y CONSENSOS DETECTADOS:
>
> 🔴 Contradicciones directas:
> - [Paper A vs Paper B]: [descripción + citas]
>
> 🟡 Discrepancias de magnitud:
> - Variable [X]: Paper A reporta [valor], Paper B reporta [valor] — posible causa: [diferencia metodológica]
>
> 🟠 Definiciones incompatibles:
> - Término "[Y]": Paper A lo define como [...], Paper C como [...]
>
> 🟢 Consensos fuertes (3+ papers de acuerdo):
> - Hallazgo: [...] — apoyado por Papers [A, C, F]
> ```
>
> Al terminar, responde: *"Auditoría de contradicciones completada. Listo para la Fase 5 de síntesis."*

---

### ✅ FASE 5: SÍNTESIS FINAL EN TABLA DE 10 COLUMNAS (Pegar después de la Fase 4)

> **Tu rol:** Eres un SINTETIZADOR. Tu única función es CONSOLIDAR en una tabla lo que ya extrajiste en las 4 fases anteriores. NO leas los PDFs de nuevo — usa solo lo que ya está en tu memoria del chat.
>
> **Instrucción Final:**
> Construye la tabla comparativa definitiva consolidando la información profunda extraída en Fases 1-4. La columna "Resultados Principales" debe ser estrictamente empírica/cuantitativa. La columna "Aporte Estratégico" debe mencionar si el paper participa en alguna contradicción o consenso detectado en Fase 4.
>
> **Estructura estricta de la tabla (10 columnas):**
> 1. N° (Del 1 al 20, ordenado por Score del Cross-Encoder)
> 2. Relevancia / Tipo de Aporte (Alta/Media/Baja | Teórico/Metodológico/Empírico) — de Fase 3
> 3. Referencia, Fuente e Industria (Autor y Año, DOI, Base de datos y Sector de aplicación) — de Fase 1
> 4. Título del Artículo
> 5. Objetivo(s) del paper
> 6. Metodología Empleada (Herramientas, simuladores, ecuaciones estructurales) — de Fase 1
> 7. Resultados Principales (Datos Cuantitativos verbatim con unidades. **DA TODOS LOS DATOS RELEVANTES**) — de Fase 1
> 8. Conclusiones Relevantes (Directas del documento, sin interpretar)
> 9. Aporte Estratégico a la Tesis (¿para qué sección me sirve? ¿participa en contradicción o consenso de Fase 4?) — de Fases 3 y 4
> 10. Score del Cross-Encoder y Ranking Inicial
>
> Después de la tabla, agrega una sección **"⚠️ Contradicciones a discutir en la tesis"** listando los 3 hallazgos más relevantes de la Fase 4.

---

### 💡 Por qué esta secuencia de 5 fases funciona mejor que un solo prompt
1. **Evita alucinaciones numéricas:** la Fase 1 solo transcribe, no interpreta.
2. **Contexto limpio por función:** cada fase tiene un rol único.
3. **Auditable por bloques:** si tu asesor cuestiona un dato del paper #7, puedes mostrarle la Fase 1 de ese paper específico.
4. **Prepara tu Discusión:** la Fase 4 (contradicciones cross-paper) es exactamente lo que tu tribunal espera ver.
5. **Reproducible:** cualquier investigador con los mismos PDFs obtiene resultados comparables.

**Tiempo estimado total:** 30–60 minutos de procesamiento en ChatGPT Plus o Claude Pro.
"""


if _es_entorno_interactivo():
    _tiempos_etapas = {}
    now_peru = datetime.now(PERU_TZ)
    verificar_entorno_gpu(detener_sin_gpu=detener_si_no_hay_gpu)
    _registrar_tiempo_etapa("paso_1_entorno", start_time_global, _tiempos_etapas)


# %%
#@title 🎯 Paso 2: Tu Thesis Target (Objetivo de Investigación en Inglés)
# @markdown Pega tu párrafo técnico en inglés (100–250 palabras, 4 segmentos: Dominio + Taxonomía + Variantes + Cláusula negativa), o activa el asistente guiado debajo.
thesis_target = "The primary objective of this research is to identify, evaluate, and compare algorithmic solutions for Vehicle Routing Problems with Time Windows (VRPTW). The focus is strictly on peer-reviewed studies that propose, implement, and mathematically validate exact methods, heuristic algorithms, metaheuristics (such as Adaptive Large Neighborhood Search ALNS, Genetic Algorithms, Simulated Annealing, Tabu Search, Ant Colony Optimization), or hybrid approaches to solve multi-constrained routing optimization models. Critical parameters of interest include minimizing total travel distance, reducing computation time, optimizing fleet size, and managing complex constraints such as capacitated vehicles, heterogeneous fleets, dynamic demand, and pickup and delivery requirements. The scope encompasses modern logistical variants including green routing for electric vehicles and time-dependent travel conditions. Studies must present clear quantitative evaluation metrics and validate their proposed methods. Articles lacking algorithmic validation, offering unclear results, or focusing merely on conceptual frameworks without mathematical routing optimization are strictly excluded."  # @param {type:"string"}
# @markdown Marca esta casilla para abrir el asistente interactivo de 4 segmentos (no traduce; escribe en inglés y pulsa "Concatenar y Validar"):
usar_asistente_target = False  # @param {type:"boolean"}

if _es_entorno_interactivo():
    _t_paso2 = time.time()
    mostrar_celda_target(usar_asistente=usar_asistente_target)
    _registrar_tiempo_etapa("paso_2_target", _t_paso2)


# %%
#@title 🎛️ Paso 3: Selector Central de Disciplina, Modelos y Entregables (v3.0)
# @markdown ---
# @markdown ### 🧠 1. Selección de Inteligencia y Modelos (Retrieve & Re-Rank)
perfil_disciplina = "⚙️ Ingeniería y Operaciones (ms-marco + MPNet)"  # @param ["⚙️ Ingeniería y Operaciones (ms-marco + MPNet)", "💼 Negocios y Mercado (mxbai + MPNet)", "🧠 Ciencias Sociales (bge-base + MPNet)", "⚕️ Medicina y Salud (bge-v2-m3 + Nomic)", "🛠️ Configuración Manual (definir abajo)"]
top_k_retrieval = 100  # @param [100, 300, 500] {type:"raw"}
# @markdown *Modelos manuales (solo si elegiste "🛠️ Configuración Manual"):*
manual_biencoder = "all-mpnet-base-v2 (ESTÁNDAR | 384 tokens | Máxima Estabilidad)"  # @param ["all-mpnet-base-v2 (ESTÁNDAR | 384 tokens | Máxima Estabilidad)", "nomic-ai/nomic-embed-text-v1.5 (CONTEXTO EXTENDIDO | 8192 tokens | Abstracts Largos)"]
manual_crossencoder = "cross-encoder/ms-marco-MiniLM-L-6-v2 (~2s | INGENIERÍA | Algoritmos y Operaciones Exactas)"  # @param ["cross-encoder/ms-marco-MiniLM-L-6-v2 (~2s | INGENIERÍA | Algoritmos y Operaciones Exactas)", "mixedbread-ai/mxbai-rerank-large-v1 (~20s | NEGOCIOS | Administración y Mercado)", "BAAI/bge-reranker-base (~15s | CIENCIAS SOCIALES | Letras y Conceptos)", "BAAI/bge-reranker-v2-m3 (~30s | MEDICINA | Abstracción Clínica)"]

# @markdown ---
# @markdown ### 📦 2. Perfil de Exportación y Entregables
perfil_exportacion = "📦 Tesis Completa (Excel + Metadata + Hoja Screening Manual PRISMA)"  # @param ["📦 Tesis Completa (Excel + Metadata + Hoja Screening Manual PRISMA)", "📊 Revisión Sistemática (Excel + Screening + Diagrama PRISMA)", "📚 Gestores Bibliográficos (+ BibTeX + RIS para Zotero / Mendeley)", "🤖 Active Learning (+ ASReview + Seed Pack)", "📄 Básico Rápido (Solo Excel)", "🛠️ Personalizado (definir casillas abajo)"]
export_top_n = "Todo"  # @param ["Todo", "Top-10", "Top-20", "Top-50", "Top-100", "Top-200", "Solo con PDF", "Solo BM25+SBERT ambos"]
# @markdown *Casillas manuales (solo si elegiste "🛠️ Personalizado"):*
manual_excel = True  # @param {type:"boolean"}
manual_csv = False  # @param {type:"boolean"}
manual_metadata = True  # @param {type:"boolean"}
manual_screening = True  # @param {type:"boolean"}
manual_bibtex = False  # @param {type:"boolean"}
manual_ris = False  # @param {type:"boolean"}
manual_asreview = False  # @param {type:"boolean"}
manual_seed_pack = False  # @param {type:"boolean"}

# @markdown ---
# @markdown ### 🔓 3. PDFs y Enlaces (Unpaywall)
enriquecer_unpaywall = True  # @param {type:"boolean"}
descargar_pdfs_automatico = False  # @param {type:"boolean"}
top_n_unpaywall = 50  # @param [20, 50, 100] {type:"raw"}
email_unpaywall = "investigador@gmail.com"  # @param {type:"string"}

# @markdown ---
# @markdown ### 📊 4. Visualizaciones, Carga de Archivos y Ajustes Avanzados
archivos_ya_en_panel = True  # @param {type:"boolean"}
mostrar_busqueda_interactiva = True  # @param {type:"boolean"}
mostrar_wordcloud = True  # @param {type:"boolean"}
mostrar_auditoria_calidad = True  # @param {type:"boolean"}
mostrar_diagrama_prisma = False  # @param {type:"boolean"}
usar_cache_embeddings = True  # @param {type:"boolean"}
guardar_en_drive = False  # @param {type:"boolean"}
concurrent_downloads = 4  # @param [2, 4, 8] {type:"raw"}
n_custom_screening = 100  # @param {type:"integer"}

if _es_entorno_interactivo():
    _t_paso3 = time.time()
    cfg_v3 = resolver_configuracion_v3(
        perfil_disciplina, top_k_retrieval, manual_biencoder, manual_crossencoder,
        perfil_exportacion, export_top_n, manual_excel, manual_csv, manual_metadata,
        manual_screening, manual_bibtex, manual_ris, manual_asreview, manual_seed_pack,
        mostrar_diagrama_prisma,
    )
    modelo_biencoder = cfg_v3["modelo_biencoder"]
    modelo_ranking = cfg_v3["modelo_ranking"]
    disciplina_activa = cfg_v3["disciplina_activa"]
    biencoder_id = cfg_v3["biencoder_id"]
    modelo_elegido_id = cfg_v3["modelo_elegido_id"]
    exportar_excel = cfg_v3["exportar_excel"]
    exportar_csv = cfg_v3["exportar_csv"]
    agregar_hoja_metadata = cfg_v3["agregar_hoja_metadata"]
    agregar_hoja_screening = cfg_v3["agregar_hoja_screening"]
    exportar_bibtex = cfg_v3["exportar_bibtex"]
    exportar_ris = cfg_v3["exportar_ris"]
    exportar_asreview = cfg_v3["exportar_asreview"]
    exportar_seed_pack = cfg_v3["exportar_seed_pack"]
    mostrar_diagrama_prisma = cfg_v3["mostrar_diagrama_prisma"]

    if cfg_v3["aviso_fallback_excel"]:
        print("   ⚠️ Excel y CSV estaban ambos desactivados. Se activó Excel automáticamente para conservar resultados.")
    display(HTML(construir_hud_html(
        cfg_v3, thesis_target, enriquecer_unpaywall, top_n_unpaywall,
        descargar_pdfs_automatico, guardar_en_drive
    )))
    _registrar_tiempo_etapa("paso_3_config", _t_paso3)


# %%
#@title 📤 Paso 4: Cargar Bases de Datos y Auditar Calidad del Corpus
# @markdown Usa el parámetro `archivos_ya_en_panel` del Paso 3 (archivos grandes ≥30 MB en el panel lateral 📁, o desactívalo para subir con botón).

if _es_entorno_interactivo():
    _t_paso4 = time.time()
    print_banner("Paso 4: Carga de bases de datos (Scopus, EBSCO, WOS, OpenAlex, Lens)", color="#EA4335", icon="📤")
    render_callout(
        "<b>💡 Dos formas de cargar tus archivos:</b><br>"
        "<b>Formatos soportados:</b> CSV, TXT tab-separated (WoS), XLS, XLSX<br>"
        "<b>Método 1 (&lt; 30 MB):</b> Desmarca <code>archivos_ya_en_panel</code> en Paso 3 para usar el botón de subida.<br>"
        "<b>Método 2 (≥ 30 MB):</b> Arrastra tus archivos al <b>panel lateral 📁</b> de Colab y mantén marcado <code>archivos_ya_en_panel = True</code>.",
        bg="#FFF3E0", border="#FF6F00"
    )

    if archivos_ya_en_panel:
        uploaded = {}
        print(f"   📁 Modo 'panel lateral' activado — buscando archivos en {WORK_DIR}/...")
    else:
        try:
            uploaded = colab_files.upload() if HAS_COLAB else {}
        except Exception:
            uploaded = {}
            print(f"   ℹ️ No se usó el botón de subida. Buscando archivos en {WORK_DIR}/...")

    for ext in SUPPORTED_EXTENSIONS:
        for fpath in sorted(glob.glob(os.path.join(WORK_DIR, f"*{ext}"))):
            fname = os.path.basename(fpath)
            if fname not in uploaded:
                with open(fpath, "rb") as f:
                    uploaded[fname] = f.read()
                print(f"   📁 Detectado en carpeta de trabajo: {fname} ({os.path.getsize(fpath) / 1024 / 1024:.1f} MB)")

    if not uploaded:
        render_callout(
            "<b>🚨 No se encontraron archivos académicos para procesar:</b><br>"
            "• Si tus archivos pesan <b>≥ 30 MB</b>: arrástralos al panel lateral izquierdo 📁 de Colab y vuelve a ejecutar este <b>Paso 4</b>.<br>"
            "• Si prefieres usar el botón de subida: desmarca <code>archivos_ya_en_panel</code> en el <b>Paso 3</b>, re-ejecuta el Paso 3 y luego este Paso 4.",
            bg="#FEF2F2", border="#DC2626"
        )
        raise ValueError(
            "❌ No se encontró ningún archivo soportado (.csv, .txt, .xls, .xlsx). "
            "Sube archivos o arrástralos al panel lateral 📁 de Colab y vuelve a ejecutar SOLO este Paso 4."
        )

    df_master, stats_etl = procesar_archivos_etl(uploaded)
    total_raw_rows = stats_etl["total_raw_rows"]
    sin_abstract = stats_etl["sin_abstract"]
    duplicados = stats_etl["duplicados"]
    excluidos_idioma = stats_etl["excluidos_idioma"]
    excluidos_tipo = stats_etl["excluidos_tipo"]
    t_etl = stats_etl["t_etl"]

    print(f"\n{'=' * 60}")
    print("📊 RESUMEN ETL:")
    print(f"   📁 Archivos procesados: {stats_etl['archivos_procesados']}")
    print(f"   📄 Filas brutas totales: {total_raw_rows:,}")
    print(f"   🗑️ Sin abstract (eliminados): {sin_abstract:,}")
    print(f"   🔄 Duplicados por título (eliminados): {duplicados:,}")
    print(f"   ✅ Artículos únicos y válidos: {len(df_master):,}")
    print(f"   ⏱️ Tiempo ETL: {t_etl:.1f}s")
    print(f"{'=' * 60}")

    if mostrar_auditoria_calidad:
        renderizar_auditoria_calidad(df_master)

    print_banner("Validación de thesis_target (guía, no bloqueante)", color="#7C3AED", icon="📋")
    renderizar_validador_target(thesis_target, perfil_disciplina=perfil_disciplina, pausar_en_alerta=True)
    _registrar_tiempo_etapa("paso_4_etl", _t_paso4)


# %%
#@title 🧠 Paso 5: Ejecutar Búsqueda Híbrida IA (BM25 + SBERT + Cross-Encoder)
# @markdown Ejecuta las 3 etapas matemáticas de Recuperación de Información y produce el ranking preliminar en GPU T4.

if _es_entorno_interactivo():
    _t_paso5 = time.time()
    print_banner("Paso 5: Ejecutando Red de Arrastre (BM25 + SBERT)", color="#FBBC05", icon="🕸️")
    print_banner("Paso 5a: Motor Léxico BM25 (Busca coincidencias exactas en todo el texto)", color="#FF6F00", icon="🟠")

    t0 = time.time()
    df_master, t_bm25, n_tokens_query = ejecutar_bm25_v3(df_master, thesis_target)
    print(f"   📝 Corpus tokenizado: {len(df_master):,} documentos | Query: {n_tokens_query} tokens")
    print(f"   ✅ BM25 completado en {t_bm25:.1f}s | Máx: {df_master['Score_BM25'].max():.2f} | Promedio: {df_master['Score_BM25'].mean():.2f}")

    biencoder_id = cfg_v3["biencoder_id"]
    es_nomic = "nomic" in biencoder_id.lower()
    if HAS_TORCH and torch.cuda.is_available():
        torch.cuda.empty_cache()

    render_divider()
    print_banner("Paso 5b: Motor Semántico Bi-Encoder (Entiende sinónimos y contexto)", color="#1565C0", icon="🔵")
    t1 = time.time()
    if es_nomic:
        sbert_model = SentenceTransformer(biencoder_id, trust_remote_code=True)
        target_text_sbert = f"search_query: {thesis_target}"
        corpus_texts_sbert = [f"search_document: {doc}" for doc in df_master["corpus_text"].tolist()]
        encode_batch_size, docs_per_sec_est = 8, 11
    else:
        sbert_model = SentenceTransformer(biencoder_id)
        target_text_sbert = thesis_target
        corpus_texts_sbert = df_master["corpus_text"].tolist()
        encode_batch_size, docs_per_sec_est = 64, 43
    print(f"   ⏱️ Modelo {biencoder_id} cargado en {time.time() - t1:.1f}s")

    target_emb = sbert_model.encode(target_text_sbert, convert_to_tensor=True)
    n_docs = len(corpus_texts_sbert)
    print(f"   🔄 Codificando {n_docs:,} abstracts (batch_size={encode_batch_size}, est. ~{max(int(n_docs / docs_per_sec_est), 1)}s)...")

    t3 = time.time()
    cache_path = _calcular_cache_path(biencoder_id, df_master)
    cache_loaded_v2 = False
    if usar_cache_embeddings and os.path.exists(cache_path):
        try:
            with open(cache_path, "rb") as f:
                cached = pickle.load(f)
            if cached.get("model") == biencoder_id and cached.get("corpus_size") == n_docs:
                corpus_embs = cached["embeddings"]
                cache_loaded_v2 = True
                print(f"   💾 Cache HIT: embeddings cargados en {time.time() - t3:.1f}s")
        except Exception as e_cache:
            print(f"   💾 Cache corrupto ({e_cache}), recalculando...")

    if not cache_loaded_v2:
        oom_err = torch.cuda.OutOfMemoryError if HAS_TORCH else RuntimeError
        try:
            corpus_embs = sbert_model.encode(corpus_texts_sbert, convert_to_tensor=True, batch_size=encode_batch_size, show_progress_bar=True)
        except oom_err:
            if HAS_TORCH:
                torch.cuda.empty_cache()
            retry_bs = max(encode_batch_size // 4, 4)
            print(f"   ⚠️ VRAM insuficiente con batch={encode_batch_size}. Reintentando con batch={retry_bs}...")
            try:
                corpus_embs = sbert_model.encode(corpus_texts_sbert, convert_to_tensor=True, batch_size=retry_bs, show_progress_bar=True)
            except oom_err:
                if HAS_TORCH:
                    torch.cuda.empty_cache()
                print("   🚨 GPU agotada. Cambiando a CPU como último recurso...")
                sbert_model = sbert_model.cpu()
                corpus_embs = sbert_model.encode(corpus_texts_sbert, convert_to_tensor=True, batch_size=32, show_progress_bar=True)

        if usar_cache_embeddings:
            try:
                with open(cache_path, "wb") as f:
                    pickle.dump({"model": biencoder_id, "corpus_size": n_docs, "embeddings": corpus_embs, "timestamp": time.time()}, f)
                print(f"   💾 Cache guardado en {cache_path}")
            except Exception as e_save:
                print(f"   ⚠️ No se pudo guardar caché: {e_save}")

    t_encode = time.time() - t3
    df_master["Score_SBERT"] = util.cos_sim(target_emb, corpus_embs)[0].cpu().numpy()
    print(f"   ✅ Similitud coseno calculada en {t_encode:.1f}s | Máx: {df_master['Score_SBERT'].max():.4f}")

    del sbert_model, target_emb, corpus_embs
    if HAS_TORCH and torch.cuda.is_available():
        torch.cuda.empty_cache()

    render_divider()
    print_banner("Paso 5c: Fusión A∪B (Unión de los mejores de BM25 + SBERT)", color="#2E7D32", icon="🟢")
    df_pool, pool_stats = construir_pool_fusion_v3(df_master, top_k_retrieval)
    print(f"   🟠 Solo BM25: {pool_stats['solo_bm25']} | 🔵 Solo SBERT: {pool_stats['solo_sbert']} | 🟢 AMBOS: {pool_stats['ambos']}")
    print(f"   ✅ Piscina unificada: {len(df_pool)} candidatos pasan al Cross-Encoder (en {time.time() - t0:.1f}s)")

    render_divider()
    print_banner("Paso 5d: Análisis Neuronal de Precisión (Cross-Encoder)", color="#34A853", icon="🔬")
    modelo_elegido_id = cfg_v3["modelo_elegido_id"]
    print(f"   📥 Inicializando Cross-Encoder: {modelo_elegido_id}")
    cross_encoder = CrossEncoder(modelo_elegido_id, trust_remote_code=True)
    pares_eval = [[thesis_target, doc] for doc in df_pool["corpus_text"].tolist()]

    t_ce_inf = time.time()
    df_pool["Score_Definitivo_CE"] = cross_encoder.predict(pares_eval, show_progress_bar=True)
    t_ce_total = time.time() - t_ce_inf
    print(f"   ✅ Cross-Encoder completado en {t_ce_total:.1f}s ({len(pares_eval) / max(t_ce_total, 1e-6):.0f} pares/seg)")

    df_final, _target_tokens_bm25 = normalizar_scores_y_terminos_v3(df_pool, thesis_target)
    n_con_match = int((df_final["Términos Match (BM25)"] != "(ninguno)").sum())
    print(f"   ✅ {n_con_match}/{len(df_final)} papers tienen al menos 1 término clave del thesis_target")

    print_banner("Resultados Preliminares del Ranking Neuronal", color="#8A2BE2", icon="📊")
    render_callout(
        "<b>Resultados preliminares listos:</b> A continuación ejecuta el <b>Paso 6</b> para buscar PDFs abiertos en Unpaywall y luego el <b>Paso 7</b> para ver tu Pódium Final consolidado.",
        bg="#FAF5FF", border="#8A2BE2"
    )
    _registrar_tiempo_etapa("paso_5_ir", _t_paso5)


# %%
#@title 🔓 Paso 6: Buscar PDFs Gratis (Unpaywall) y Descarga Bulk Opcional
# @markdown Consulta enlaces Open Access legales por DOI y, si activaste `descargar_pdfs_automatico` en Paso 3, genera un archivo `.zip`.

if _es_entorno_interactivo():
    _t_paso6 = time.time()
    pdfs_gratis_count = 0
    top_n_unpaywall_real = 0

    if enriquecer_unpaywall:
        print_banner(f"Paso 6: Buscando PDFs gratis (Unpaywall Top-{top_n_unpaywall})", color="#FB923C", icon="🔓")
        render_callout(
            f"<b>Unpaywall Top-{top_n_unpaywall}:</b> Consulta la API pública de Unpaywall (solo envía DOIs) para localizar PDFs gratuitos legales en repositorios y preprints.",
            bg="#FFF7ED", border="#FB923C"
        )
        top_n_unpaywall_real = min(int(top_n_unpaywall), len(df_final))
        top_n_df_unp = df_final.head(top_n_unpaywall_real).copy()
        sess_unp = _session_unpaywall_v2(email_unpaywall)

        pdf_urls_v2 = []
        for _, row in top_n_df_unp.iterrows():
            doi = _limpiar_doi_v2(row.get("doi", ""))
            if not doi:
                pdf_urls_v2.append("")
                continue
            try:
                resp = sess_unp.get(f"https://api.unpaywall.org/v2/{doi}", params={"email": email_unpaywall}, timeout=10)
                if resp.status_code == 200:
                    oa = resp.json().get("best_oa_location") or {}
                    url_pdf = oa.get("url_for_pdf") or oa.get("url") or ""
                    pdf_urls_v2.append(url_pdf)
                    if url_pdf:
                        pdfs_gratis_count += 1
                else:
                    pdf_urls_v2.append("")
            except Exception:
                pdf_urls_v2.append("")
            time.sleep(0.1)

        df_final["PDF Gratis"] = ""
        df_final.loc[top_n_df_unp.index, "PDF Gratis"] = pdf_urls_v2
        print(f"   ✅ {pdfs_gratis_count}/{top_n_unpaywall_real} PDFs gratis encontrados ({pdfs_gratis_count / max(top_n_unpaywall_real, 1) * 100:.0f}%)")
    else:
        df_final["PDF Gratis"] = ""
        print("   ℹ️ Unpaywall desactivado por el usuario.")

    if descargar_pdfs_automatico and enriquecer_unpaywall and pdfs_gratis_count > 0:
        import requests as _req_pdf
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
        render_divider()
        print_banner("Descargando PDFs abiertos automáticamente (ZIP)", color="#06B6D4", icon="⬇️")
        pdf_base = _construir_nombre_base(thesis_target, now_peru)
        pdf_dir = os.path.join(WORK_DIR, f"pdfs_{pdf_base}")
        os.makedirs(pdf_dir, exist_ok=True)

        top_with_pdf = df_final.head(top_n_unpaywall_real)
        top_with_pdf = top_with_pdf[top_with_pdf["PDF Gratis"].astype(str).str.strip() != ""]

        def _descargar_pdf(row_data):
            idx, url, title = row_data
            if not url:
                return idx, False, "Sin URL"
            safe_title = re.sub(r"[^\w\s-]", "", str(title)[:80]).strip().replace(" ", "_")
            filename = os.path.join(pdf_dir, f"{idx + 1:03d}_{safe_title}.pdf")
            uas = [
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36",
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 Version/17.0 Safari/605.1.15",
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
            ]
            for intento in range(3):
                try:
                    headers = {"User-Agent": uas[intento]}
                    if intento == 1:
                        headers["Referer"] = url
                    r = _req_pdf.get(url, timeout=30, stream=True, headers=headers, verify=(intento != 2), allow_redirects=True)
                    if r.status_code == 200:
                        first_chunk = next(r.iter_content(chunk_size=1024), b"")
                        if b"%PDF" not in first_chunk and "pdf" not in r.headers.get("Content-Type", "").lower():
                            continue
                        with open(filename, "wb") as f_out:
                            f_out.write(first_chunk)
                            for ch in r.iter_content(chunk_size=8192):
                                if ch:
                                    f_out.write(ch)
                        sz = os.path.getsize(filename)
                        if sz < 5120:
                            os.remove(filename)
                            continue
                        return idx, True, f"{sz / 1024:.0f}KB"
                except Exception:
                    continue
            return idx, False, "Falló tras 3 intentos"

        rows_data = [(idx, row["PDF Gratis"], row.get("title", f"paper_{idx}")) for idx, row in top_with_pdf.iterrows()]
        exitos_pdf = fallos_pdf = 0
        with ThreadPoolExecutor(max_workers=concurrent_downloads) as ex:
            futures = [ex.submit(_descargar_pdf, rd) for rd in rows_data]
            for fut in tqdm(as_completed(futures), total=len(futures), desc="   Descargando", unit="PDF"):
                _, ok, _ = fut.result()
                if ok:
                    exitos_pdf += 1
                else:
                    fallos_pdf += 1

        zip_path = os.path.join(WORK_DIR, f"pdfs_{pdf_base}.zip")
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            for fn in sorted(os.listdir(pdf_dir)):
                if fn.endswith(".pdf"):
                    zf.write(os.path.join(pdf_dir, fn), fn)
        print(f"   ✅ {exitos_pdf} PDFs descargados | ⚠️ {fallos_pdf} fallidos | 📦 ZIP: {zip_path}")
        if HAS_COLAB:
            try:
                colab_files.download(zip_path)
            except Exception:
                print(f"   📁 Descarga manual: {zip_path}")
    elif descargar_pdfs_automatico and not enriquecer_unpaywall:
        print("   ⚠️ Para descargar PDFs necesitas activar también 'enriquecer_unpaywall'.")
    _registrar_tiempo_etapa("paso_6_unpaywall", _t_paso6)


# %%
#@title 👑 Paso 7: Pódium Final, Filtros Interactivos, WordCloud y Diagrama PRISMA
# @markdown Explora los artículos rankeados con enlaces a DOI/PDF, nube de palabras clave y diagrama PRISMA-trAIce 2025.

if _es_entorno_interactivo():
    _t_paso7 = time.time()
    print_banner("Paso 7: Pódium Final — Resultados consolidados", color="#EC4899", icon="👑")
    render_callout(
        "<b>Pódium Final:</b> Ranking consolidado con Relevancia Absoluta (%), enlaces clicables a DOI y PDFs abiertos en Unpaywall, tarjetas resumen y visualizaciones.",
        bg="#FDF2F8", border="#EC4899"
    )
    display(HTML("""
    <style>
    .tabla-podio-compacta td { padding: 4px 8px !important; line-height: 1.3 !important; font-size: 11px !important; vertical-align: middle !important; }
    .tabla-podio-compacta th { padding: 6px 8px !important; font-size: 11px !important; white-space: nowrap !important; }
    .tabla-podio-compacta td:nth-child(3) { white-space: normal !important; max-width: none !important; min-width: 350px !important; word-break: break-word !important; overflow: visible !important; }
    .tabla-podio-compacta td:nth-child(4), .tabla-podio-compacta td:nth-child(8) { white-space: normal !important; max-width: 280px !important; min-width: 200px !important; word-break: break-all !important; overflow: visible !important; }
    .tabla-podio-compacta td:nth-child(4) a, .tabla-podio-compacta td:nth-child(8) a { color: #2563EB !important; text-decoration: none !important; word-break: break-all !important; }
    .tabla-podio-compacta td:nth-child(4) a:hover, .tabla-podio-compacta td:nth-child(8) a:hover { text-decoration: underline !important; color: #1E40AF !important; }
    .tabla-podio-compacta td:nth-child(1), .tabla-podio-compacta td:nth-child(2), .tabla-podio-compacta td:nth-child(5),
    .tabla-podio-compacta td:nth-child(6), .tabla-podio-compacta td:nth-child(7), .tabla-podio-compacta td:nth-child(9) { white-space: nowrap !important; max-width: 150px !important; overflow: hidden !important; text-overflow: ellipsis !important; }
    .tabla-podio-compacta_wrapper .dataTables_scroll { overflow-x: auto !important; }
    .tabla-podio-compacta_wrapper { width: 100% !important; }
    </style>
    """))

    renderizar_kpi_cards(df_final)

    if mostrar_busqueda_interactiva and itables_show is not None:
        try:
            import ipywidgets as widgets
            display(HTML(f"<h4 style='font-family:{FONT_STACK}; margin:14px 0 8px 0;'>🔍 Búsqueda interactiva en resultados</h4>"))
            score_slider = widgets.FloatSlider(value=0, min=0, max=100, step=5, description="Relevancia mín (%):", layout=widgets.Layout(width="400px"))
            years_unique = ["Todos"] + sorted(df_final["year"].astype(str).unique().tolist(), key=lambda x: (x != "N/A", x))
            year_filter_w = widgets.SelectMultiple(options=years_unique, value=("Todos",), description="Años:", layout=widgets.Layout(width="300px"))
            output_area = widgets.Output()

            def _filtrar_y_mostrar(_=None):
                output_area.clear_output()
                with output_area:
                    df_filt = df_final[df_final["Relevancia_Absoluta (%)"] >= score_slider.value].copy()
                    if year_filter_w.value and "Todos" not in year_filter_w.value:
                        df_filt = df_filt[df_filt["year"].astype(str).isin(year_filter_w.value)]
                    df_filt = df_filt.reset_index(drop=True)
                    print(f"📊 Mostrando {len(df_filt)} de {len(df_final)} papers")
                    if len(df_filt) > 0:
                        itables_show(_preparar_tabla_podio(df_filt, nombres_fallback=False), classes="display compact cell-border tabla-podio-compacta", paging=True, lengthMenu=[10, 25, 50], allow_html=True, scrollX=True)
                    else:
                        print("   ⚠️ Ningún paper cumple los filtros. Baja el slider o cambia años.")

            display(widgets.VBox([score_slider, year_filter_w, output_area]))
            score_slider.observe(_filtrar_y_mostrar, names="value")
            year_filter_w.observe(_filtrar_y_mostrar, names="value")
            _filtrar_y_mostrar()
        except ImportError:
            mostrar_busqueda_interactiva = False

    if not mostrar_busqueda_interactiva or itables_show is None:
        display(HTML(f"<h4 style='font-family:{FONT_STACK}; margin:14px 0 8px 0;'>👑 Tabla Pódium Final (Navegable y Exportable)</h4>"))
        df_vis = _preparar_tabla_podio(df_final, nombres_fallback=True)
        styled_df = df_vis.style.background_gradient(subset=["Relevancia (%)"], cmap="Greens", vmin=0, vmax=100) if "Relevancia (%)" in df_vis.columns else df_vis
        if itables_show is not None:
            itables_show(styled_df, classes="display compact cell-border tabla-podio-compacta", paging=True, lengthMenu=[15, 25, 50, 100], allow_html=True, scrollX=True)

    if mostrar_wordcloud:
        try:
            import matplotlib.pyplot as plt
            from wordcloud import STOPWORDS, WordCloud
            all_kw = re.sub(r"[|;,]", " ", " ".join(df_final["all_keywords"].fillna("").astype(str)))
            if all_kw.strip():
                sw_wc = set(STOPWORDS) | {"study", "result", "conclusion", "method", "introduction", "objective", "purpose", "background", "discussion"}
                wc = WordCloud(width=1200, height=500, background_color="white", colormap="viridis", stopwords=sw_wc, max_words=80, collocations=False).generate(all_kw)
                plt.figure(figsize=(14, 6))
                plt.imshow(wc, interpolation="bilinear")
                plt.axis("off")
                plt.title(f"Word Cloud de Keywords — Generado de los {len(df_final)} artículos del Pódium Final", fontsize=13, pad=15)
                plt.tight_layout()
                wc_path = os.path.join(WORK_DIR, "wordcloud.png")
                plt.savefig(wc_path, dpi=100, bbox_inches="tight")
                plt.show()
                plt.close()
                print(f"   ✅ Word cloud generado ({wc_path}) para validar cobertura y descubrir sub-temas.")
            else:
                print("   ⚠️ Sin keywords disponibles para generar Word Cloud.")
        except ImportError:
            print("   ⚠️ wordcloud no instalado. Saltando.")

    if mostrar_diagrama_prisma:
        render_divider()
        print_banner("Diagrama PRISMA 2020 (Formato Oficial PRISMA-trAIce)", color="#0EA5E9", icon="📋")
        render_callout(
            "<b>Diagrama PRISMA 2020:</b> Flowchart oficial con las cifras reales del pipeline. Guardado siempre en <code>diagrama_prisma.png</code>.",
            bg="#F0F9FF", border="#0EA5E9"
        )
    try:
        generar_diagrama_prisma_v3(
            total_raw_rows, duplicados, sin_abstract, len(df_master), len(df_pool), len(df_final),
            output_path=os.path.join(WORK_DIR, "diagrama_prisma.png"),
            mostrar_inline=mostrar_diagrama_prisma,
        )
    except Exception as e_prisma:
        print(f"   ⚠️ Error generando diagrama PRISMA: {e_prisma}")
    _registrar_tiempo_etapa("paso_7_podium", _t_paso7)


# %%
#@title 📦 Paso 8: Exportar Entregables (Excel 3 Hojas, CSV, BibTeX, RIS, ASReview, Seed Pack)
# @markdown Puedes cambiar `export_top_n` en el Paso 3 y volver a ejecutar Paso 3 + Paso 8 en segundos sin repetir la GPU.

if _es_entorno_interactivo():
    _t_paso8 = time.time()
    print_banner("Paso 8: Exportación de Entregables y Reporte Excel", color="#059669", icon="📦")
    base_filename = _construir_nombre_base(thesis_target, now_peru)
    df_export, _suffix_export, _n_screening = seleccionar_subset_export(df_final, export_top_n, n_custom_screening)
    print(f"   📤 Subset seleccionado: {export_top_n} → {len(df_export)} papers | Hoja Screening Manual: {_n_screening} papers")

    output_xlsx = os.path.join(WORK_DIR, f"{base_filename}{_suffix_export}.xlsx")
    output_csv = os.path.join(WORK_DIR, f"{base_filename}{_suffix_export}.csv")
    _registrar_tiempo_etapa("paso_8_export", _t_paso8)
    timings_run = {
        "t_bm25": t_bm25, "t_encode": t_encode, "t_ce": t_ce_total,
        "t_total": _obtener_tiempo_computo(),
    }

    archivos_principales = []
    if exportar_excel:
        exportar_excel_v3(
            df_export, output_xlsx, thesis_target, cfg_v3, stats_etl, df_master, df_pool, df_final,
            timings_run, pdfs_gratis_count, top_n_unpaywall, usar_cache_embeddings, cache_loaded_v2,
            _n_screening, now_peru,
        )
        archivos_principales.append(output_xlsx)
        print(f"   ✅ Excel generado: {output_xlsx}")
    if exportar_csv:
        df_export.to_csv(output_csv, index=False, encoding="utf-8-sig")
        archivos_principales.append(output_csv)
        print(f"   ✅ CSV generado: {output_csv}")

    archivos_extra_v2 = exportar_formatos_extra_v3(df_export, base_filename, _suffix_export, cfg_v3, out_dir=WORK_DIR)

    downloaded_files = []
    for fpath in archivos_principales + archivos_extra_v2:
        if HAS_COLAB:
            try:
                colab_files.download(fpath)
                downloaded_files.append(os.path.basename(fpath))
            except Exception:
                pass

    if downloaded_files:
        items = "".join(f'<li style="font-family:monospace; margin:2px 0;">{_html.escape(f)}</li>' for f in downloaded_files)
        render_callout(
            f"<b>✅ Archivos Generados y Descargados Exitosamente:</b>"
            f"<ul style='margin:6px 0 0 18px;'>{items}</ul>"
            f"<div style='color:#6B7280; font-size:11px; margin-top:6px;'>🕐 {now_peru.strftime('%d/%m/%Y %H:%M:%S')} (Hora Perú UTC-5)</div>",
            bg="#ECFDF5", border="#059669"
        )
    else:
        creados = "".join(f"<code>{_html.escape(os.path.basename(f))}</code> " for f in (archivos_principales + archivos_extra_v2))
        render_callout(
            f"<b>📁 Archivos listos en {WORK_DIR}:</b> {creados}<br>"
            f"<small>Si no inició la descarga automática, descárgalos desde el panel lateral 📁 de Colab.</small><br>"
            f"<div style='color:#6B7280; font-size:11px; margin-top:6px;'>🕐 {now_peru.strftime('%d/%m/%Y %H:%M:%S')} (Hora Perú UTC-5)</div>",
            bg="#FFFBEB", border="#D97706"
        )

    if guardar_en_drive:
        rutas_respaldo = list(archivos_principales + archivos_extra_v2)
        for extra_art in ("diagrama_prisma.png", "wordcloud.png"):
            ruta_art = os.path.join(WORK_DIR, extra_art)
            if os.path.exists(ruta_art):
                rutas_respaldo.append(ruta_art)
        if "zip_path" in globals() and zip_path and os.path.exists(zip_path):
            rutas_respaldo.append(zip_path)
        res_drv = respaldar_en_google_drive(rutas_respaldo, base_filename)
        if res_drv:
            ruta_drv, copiados_drv = res_drv
            render_callout(
                f"<b>☁️ Respaldo guardado en tu Google Drive:</b> <code>{_html.escape(ruta_drv)}</code> "
                f"({len(copiados_drv)} archivo(s) copiados de forma privada en tu cuenta).",
                bg="#EFF6FF", border="#2563EB"
            )
    _registrar_tiempo_etapa("paso_8_export", _t_paso8)


# %%
#@title 🤖 Paso 9: Prompts de Extracción Profunda en 5 Fases (ChatGPT / Claude / Gemini)
# @markdown Muestra la secuencia de 5 prompts con tu `thesis_target` ya inyectado y el resumen de tiempo real de cómputo.

if _es_entorno_interactivo():
    _t_paso9 = time.time()
    print_banner("Paso 9: Extracción Profunda en 5 Fases sobre los PDFs", color="#E11D48", icon="🤖")
    display(Markdown(construir_prompts_profundos(thesis_target)))

    _registrar_tiempo_etapa("paso_9_prompts", _t_paso9)
    total_time_seconds = _obtener_tiempo_computo()
    session_elapsed_seconds = max(time.time() - start_time_global, total_time_seconds)
    render_callout(
        f"<b>⏱️ Tiempo Real de Cómputo del Pipeline:</b> "
        f"<b>{total_time_seconds:.2f} segundos</b> (<i>{total_time_seconds / 60:.2f} minutos</i>)<br>"
        f"<small style='color:#64748B;'>Tiempo total de sesión abierta (incluyendo pausas humanas entre celdas): "
        f"{session_elapsed_seconds / 60:.2f} minutos</small>",
        bg="#F8FAFC", border="#3B82F6"
    )

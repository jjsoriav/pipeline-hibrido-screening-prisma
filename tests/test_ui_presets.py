# -*- coding: utf-8 -*-
"""Pruebas unitarias de presets, HUD, validadores y @params de v3.0."""

from pathlib import Path
import re

from src.hybrid_search_colab_v3 import (
    EXPORT_SUBSET_CONFIG,
    PERFILES_DISCIPLINA,
    PERFILES_EXPORTACION,
    construir_hud_html,
    resolver_configuracion_v3,
    seleccionar_subset_export,
    _validar_thesis_target,
)
import pandas as pd


def _resolver_base(**overrides):
    defaults = dict(
        perfil_disciplina="⚙️ Ingeniería y Operaciones (ms-marco + MPNet)",
        top_k_retrieval=100,
        manual_biencoder="all-mpnet-base-v2 (ESTÁNDAR | 384 tokens | Máxima Estabilidad)",
        manual_crossencoder="cross-encoder/ms-marco-MiniLM-L-6-v2 (~2s | INGENIERÍA | Algoritmos y Operaciones Exactas)",
        perfil_exportacion="📦 Tesis Completa (Excel + Metadata + Hoja Screening Manual PRISMA)",
        export_top_n="Todo",
        manual_excel=False,
        manual_csv=False,
        manual_metadata=False,
        manual_screening=False,
        manual_bibtex=False,
        manual_ris=False,
        manual_asreview=False,
        manual_seed_pack=False,
        mostrar_diagrama_prisma=False,
    )
    defaults.update(overrides)
    return resolver_configuracion_v3(**defaults)


def test_todos_los_perfiles_disciplina():
    esperados = {
        "⚙️ Ingeniería y Operaciones (ms-marco + MPNet)": ("all-mpnet-base-v2", "cross-encoder/ms-marco-MiniLM-L-6-v2"),
        "💼 Negocios y Mercado (mxbai + MPNet)": ("all-mpnet-base-v2", "mixedbread-ai/mxbai-rerank-large-v1"),
        "🧠 Ciencias Sociales (bge-base + MPNet)": ("all-mpnet-base-v2", "BAAI/bge-reranker-base"),
        "⚕️ Medicina y Salud (bge-v2-m3 + Nomic)": ("nomic-ai/nomic-embed-text-v1.5", "BAAI/bge-reranker-v2-m3"),
    }
    for perfil, (bi_exp, ce_exp) in esperados.items():
        res = _resolver_base(perfil_disciplina=perfil)
        assert res["biencoder_id"] == bi_exp
        assert res["modelo_elegido_id"] == ce_exp

    manual = _resolver_base(
        perfil_disciplina="🛠️ Configuración Manual (definir abajo)",
        manual_biencoder="nomic-ai/nomic-embed-text-v1.5 (CONTEXTO EXTENDIDO | 8192 tokens | Abstracts Largos)",
        manual_crossencoder="BAAI/bge-reranker-base (~15s | CIENCIAS SOCIALES | Letras y Conceptos)",
    )
    assert manual["disciplina_activa"] == "Personalizada"
    assert manual["biencoder_id"] == "nomic-ai/nomic-embed-text-v1.5"
    assert manual["modelo_elegido_id"] == "BAAI/bge-reranker-base"


def test_perfiles_exportacion_y_fallback_hud():
    prisma = _resolver_base(
        perfil_exportacion="📊 Revisión Sistemática (Excel + Screening + Diagrama PRISMA)",
        mostrar_diagrama_prisma=False,
    )
    assert prisma["mostrar_diagrama_prisma"] is True
    hud_prisma = construir_hud_html(prisma, "word " * 120)
    assert "Diagrama PRISMA" in hud_prisma

    manual_vacio = _resolver_base(
        perfil_exportacion="🛠️ Personalizado (definir casillas abajo)",
        manual_excel=False,
        manual_csv=False,
    )
    assert manual_vacio["exportar_excel"] is True
    assert manual_vacio["aviso_fallback_excel"] is True
    hud_fallback = construir_hud_html(manual_vacio, "word " * 120)
    assert "Excel" in hud_fallback

    manual_csv = _resolver_base(
        perfil_exportacion="🛠️ Personalizado (definir casillas abajo)",
        manual_excel=False,
        manual_csv=True,
    )
    assert manual_csv["exportar_csv"] is True
    assert "CSV" in construir_hud_html(manual_csv, "word " * 120)


def test_subset_export_y_n_custom():
    df = pd.DataFrame({
        "Rank": range(1, 31),
        "PDF Gratis": ["https://x.org/a.pdf" if i % 2 == 0 else "" for i in range(1, 31)],
        "Atrapado_Por": ["🟢 AMBOS Filtros" if i % 3 == 0 else "🟠 BM25 (Léxico)" for i in range(1, 31)],
    })
    for opcion, (lim, suf) in EXPORT_SUBSET_CONFIG.items():
        sub, s, n_scr = seleccionar_subset_export(df, opcion, n_custom_screening=100)
        assert len(sub) == min(lim, 30)
        assert s == suf
        assert n_scr == len(sub)

    sub_pdf, s_pdf, n_pdf = seleccionar_subset_export(df, "Solo con PDF", n_custom_screening=5)
    assert len(sub_pdf) == 15
    assert s_pdf == "_SOLO_PDF"
    assert n_pdf == 5

    sub_ambos, s_ambos, _ = seleccionar_subset_export(df, "Solo BM25+SBERT ambos", n_custom_screening=100)
    assert len(sub_ambos) == 10
    assert s_ambos == "_SOLO_AMBOS"


def test_validador_target_multidisciplina_sin_falso_positivo():
    target_medicina = (
        "Evaluate clinical efficacy of telemedicine interventions for heart failure patients using RCT "
        "trials and ROC curve analysis with HbA1c and BMI endpoints across hospital ICU cohorts. "
        "Studies lacking quantitative clinical outcomes or baseline comparison are strictly excluded. "
        + " ".join(f"clinicalterm{i}" for i in range(95))
    )
    reporte, n_alertas = _validar_thesis_target(target_medicina, "⚕️ Medicina y Salud (bge-v2-m3 + Nomic)")
    assert n_alertas == 0
    assert any("RCT" in r or "ICU" in r for r in reporte)

    target_vrptw = (
        "Vehicle Routing Problems with Time Windows (VRPTW) solved with ALNS for electric vehicles "
        "and approach to quantitative validation lacking conceptual frameworks are strictly excluded. "
        + " ".join(f"routingterm{i}" for i in range(95))
    )
    rep_ing, alertas_ing = _validar_thesis_target(target_vrptw, "⚙️ Ingeniería y Operaciones")
    assert alertas_ing == 0
    linea_siglas = next(r for r in rep_ing if "siglas técnicas" in r)
    assert "ALNS" in linea_siglas and "VRPTW" in linea_siglas
    assert "ROA" not in linea_siglas and "OR" not in linea_siglas


def test_sin_param_archivos_ya_en_panel_duplicado():
    src = Path("src/hybrid_search_colab_v3.py").read_text(encoding="utf-8")
    matches = re.findall(r"^\s*archivos_ya_en_panel\s*=", src, flags=re.MULTILINE)
    assert len(matches) == 1, f"Se esperaba 1 declaración de archivos_ya_en_panel y hay {len(matches)}"
    assert "guardar_en_drive = False" in src
    hud_drive = construir_hud_html(_resolver_base(), "word " * 120, guardar_en_drive=True)
    assert "Respaldo Drive (propio)" in hud_drive
    assert len(PERFILES_DISCIPLINA) == 4
    assert len(PERFILES_EXPORTACION) == 5

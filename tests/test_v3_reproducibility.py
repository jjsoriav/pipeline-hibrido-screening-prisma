# -*- coding: utf-8 -*-
"""Pruebas de reproducibilidad bit-a-bit de v3, fixes B1-B14 y ejecución del .ipynb."""

import ast
import os
import re
import subprocess
from pathlib import Path
from unittest.mock import MagicMock

import nbformat
import numpy as np
import openpyxl
import pandas as pd
import pytest

from rank_bm25 import BM25Okapi
from scripts.build_colab_notebook import main as build_nb_main
from src.hybrid_search_colab_v3 import (
    _RE_WORD,
    _RE_WORDS_3PLUS,
    _RE_YEAR,
    _STOPWORDS_BM25,
    _calcular_cache_path,
    _extraer_terminos_match,
    _preparar_tabla_podio,
    construir_pool_fusion_v3,
    ejecutar_bm25_v3,
    exportar_excel_v3,
    exportar_formatos_extra_v3,
    generar_diagrama_prisma_v3,
    normalizar_scores_y_terminos_v3,
    procesar_archivos_etl,
    respaldar_en_google_drive,
    resolver_configuracion_v3,
)
from datetime import datetime, timedelta, timezone


def _etl_y_bm25_referencia_v3_original(uploaded_dict, target_text, top_k=20):
    """Replica exacta del algoritmo de v3 original (commit snapshot base) para comparar equivalencia."""
    dfs = []
    for filename, content in uploaded_dict.items():
        ext = os.path.splitext(filename)[1].lower()
        if ext == ".txt":
            df_temp = pd.read_csv(pd.io.common.BytesIO(content), sep="\t", on_bad_lines="skip", low_memory=False)
        else:
            df_temp = pd.read_csv(pd.io.common.BytesIO(content), on_bad_lines="skip", low_memory=False)
        df_temp.columns = df_temp.columns.str.lower().str.strip()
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

        df_std = pd.DataFrame()
        df_std["title"] = df_temp[col_title] if col_title else "N/A"
        df_std["abstract"] = df_temp[col_abs].fillna("") if col_abs else ""
        df_std["doi"] = df_temp[col_doi] if col_doi else "N/A"
        df_std["authors"] = df_temp[col_authors] if col_authors else "N/A"
        df_std["year"] = df_temp[col_year].astype(str).str.extract(r"^(\d{4})", expand=False).fillna("N/A") if col_year else "N/A"
        mask_na = df_std["year"] == "N/A"
        if mask_na.any():
            df_std.loc[mask_na, "year"] = df_std.loc[mask_na, "abstract"].apply(
                lambda t: (_RE_YEAR.findall(str(t))[-1] if _RE_YEAR.findall(str(t)) else "N/A")
            )
        kw_synonyms = [
            "author keywords", "index keywords", "keywords", "keyword",
            "de", "id", "topic", "concept", "subfield", "field", "domain",
            "fields of study", "subject", "subjects", "subject terms", "mesh terms", "keywords plus",
        ]
        kw_cols = [c for c in kw_synonyms if c in df_temp.columns]
        if kw_cols:
            df_std["all_keywords"] = df_temp[kw_cols].fillna("").astype(str).agg(" ".join, axis=1).str.replace(r"\s+", " ", regex=True).str.strip()
        else:
            df_std["all_keywords"] = ""
        df_std["source_file"] = filename
        dfs.append(df_std)

    df_master = pd.concat(dfs, ignore_index=True)
    sin_abs = len(df_master[df_master["abstract"].str.strip() == ""])
    df_master = df_master[df_master["abstract"].str.strip() != ""]
    dups = len(df_master) - len(df_master.drop_duplicates(subset=["title"]))
    df_master = df_master.drop_duplicates(subset=["title"]).reset_index(drop=True)
    df_master["corpus_text"] = df_master["title"] + " " + df_master["abstract"] + " " + df_master["all_keywords"]

    bm25 = BM25Okapi([_RE_WORD.findall(doc.lower()) for doc in df_master["corpus_text"].tolist()])
    df_master["Score_BM25"] = bm25.get_scores(_RE_WORD.findall(target_text.lower()))
    return df_master, sin_abs, dups


def test_equivalencia_matematica_exacta_vs_v3_original():
    scopus_p = Path("data/GOLD SCOPUS.csv")
    wos_p = Path("data/GOLD WOS 2.txt")
    if not (scopus_p.exists() and wos_p.exists()):
        pytest.skip("Datasets de referencia no disponibles")

    uploaded = {
        "GOLD SCOPUS.csv": scopus_p.read_bytes(),
        "GOLD WOS 2.txt": wos_p.read_bytes(),
    }
    target = (
        "Vehicle routing problem with time windows VRPTW ALNS heuristic optimization "
        "electric vehicles fleet size quantitative validation"
    )

    df_ref, sin_abs_ref, dups_ref = _etl_y_bm25_referencia_v3_original(uploaded, target)
    df_new, stats_new = procesar_archivos_etl(uploaded)
    df_new, _, _ = ejecutar_bm25_v3(df_new, target)

    assert stats_new["sin_abstract"] == sin_abs_ref
    assert stats_new["duplicados"] == dups_ref
    assert len(df_new) == len(df_ref)
    assert df_new["title"].tolist() == df_ref["title"].tolist()
    assert df_new["corpus_text"].tolist() == df_ref["corpus_text"].tolist()
    assert np.allclose(df_new["Score_BM25"].to_numpy(), df_ref["Score_BM25"].to_numpy(), atol=1e-12)

    # Fusión A ∪ B idéntica
    rng = np.random.default_rng(42)
    sbert_scores = rng.uniform(0.1, 0.95, size=len(df_new))
    df_new["Score_SBERT"] = sbert_scores
    df_ref["Score_SBERT"] = sbert_scores

    pool_new, _ = construir_pool_fusion_v3(df_new, 20)
    top_b = df_ref.nlargest(20, "Score_BM25").copy()
    top_s = df_ref.nlargest(20, "Score_SBERT").copy()
    pool_ref = pd.concat([top_b, top_s]).drop_duplicates(subset=["title"]).reset_index(drop=True)
    assert pool_new["title"].tolist() == pool_ref["title"].tolist()

    ce_logits = rng.normal(0.0, 3.0, size=len(pool_new))
    pool_new["Score_Definitivo_CE"] = ce_logits
    df_final, _ = normalizar_scores_y_terminos_v3(pool_new, target)
    assert len(df_final) == len(pool_ref)
    assert df_final["Rank"].tolist() == list(range(1, len(pool_ref) + 1))


def test_fixes_b5_a_b14_unitarios(tmp_path):
    df_dummy = pd.DataFrame({"corpus_text": [f"paper {i} abstract text" for i in range(12)]})
    # B5: sin colisión por organización
    assert _calcular_cache_path("BAAI/bge-base-en-v1.5", df_dummy) != _calcular_cache_path("BAAI/bge-reranker-base", df_dummy)

    # B6: no menciona cuartil inexistente
    src_text = Path("src/hybrid_search_colab_v3.py").read_text(encoding="utf-8")
    assert "cuartil de revista" not in src_text.lower()

    # B8: tabla unificada escapa XSS y limpia N/A
    df_tab = pd.DataFrame({
        "Rank": [1],
        "Relevancia_Absoluta (%)": [91.2],
        "title": ["<script>alert(1)</script>Paper"],
        "doi": ["N/A"],
        "authors": ["A" * 60],
        "year": ["2025"],
        "PDF Gratis": ["https://example.org/p.pdf"],
        "Atrapado_Por": ["🟢 AMBOS Filtros"],
    })
    vis = _preparar_tabla_podio(df_tab, nombres_fallback=False)
    assert vis["DOI"].iloc[0] == ""
    assert vis["Autores"].iloc[0].endswith("...") and len(vis["Autores"].iloc[0]) == 43
    assert "📄 Abrir PDF" in vis["PDF"].iloc[0]

    # B10: corpus vacío lanza ValueError claro
    with pytest.raises(ValueError, match="abstract|válido"):
        procesar_archivos_etl({"vacio.csv": b"title,abstract\nPaper1,\n"})

    # B12: PRISMA PNG siempre se genera aunque mostrar_inline=False
    prisma_png = tmp_path / "diagrama_prisma.png"
    generar_diagrama_prisma_v3(100, 10, 5, 85, 20, 20, output_path=str(prisma_png), mostrar_inline=False)
    assert prisma_png.exists() and prisma_png.stat().st_size > 5000

    # B13 + B14: Excel 3 hojas con versión v3.0 y BibTeX con sufijo y claves únicas
    cfg = resolver_configuracion_v3(
        "⚙️ Ingeniería y Operaciones (ms-marco + MPNet)", 100, "", "",
        "📚 Gestores Bibliográficos (+ BibTeX + RIS para Zotero / Mendeley)", "Top-10",
        False, False, False, False, False, False, False, False, False,
    )
    df_exp = pd.DataFrame({
        "Rank": [1, 2],
        "title": ["Vehicle Routing Study", "Vehicle Routing Extension"],
        "authors": ["Garcia, A.", "Garcia, B."],
        "year": ["2024", "2024"],
        "abstract": ["Abstract 1", "Abstract 2"],
        "doi": ["10.1000/1", "10.1000/2"],
        "all_keywords": ["VRPTW; ALNS", "VRPTW; GA"],
        "source_file": ["Scopus.csv", "Scopus.csv"],
        "Score_Definitivo_CE": [4.5, 3.2],
        "Match_Score (%)": [100.0, 0.0],
        "Relevancia_Absoluta (%)": [98.9, 96.1],
        "PDF Gratis": ["https://example.org/1.pdf", ""],
        "Atrapado_Por": ["🟢 AMBOS Filtros", "🟠 BM25 (Léxico)"],
        "Términos Match (BM25)": ["vrptw, alns", "vrptw"],
    })
    xlsx_out = tmp_path / "reporte_TOP10.xlsx"
    stats = {"archivos_procesados": 1, "archivos_nombres": ["Scopus.csv"], "total_raw_rows": 10,
             "duplicados": 1, "sin_abstract": 0, "excluidos_idioma": 0, "excluidos_tipo": 0, "t_etl": 0.1}
    dt_peru = datetime(2026, 12, 5, 21, 0, tzinfo=timezone(timedelta(hours=-5)))
    exportar_excel_v3(
        df_exp, str(xlsx_out), "VRPTW ALNS", cfg, stats, df_exp, df_exp, df_exp,
        {"t_bm25": 0.1, "t_encode": 0.2, "t_ce": 0.3, "t_total": 0.8},
        1, 50, True, False, 2, dt_peru,
    )
    wb = openpyxl.load_workbook(xlsx_out)
    assert wb.sheetnames == ["Metadata", "Resultados IR Híbrido", "Screening_Manual"]
    meta_txt = " ".join(str(c.value) for r in wb["Metadata"].iter_rows() for c in r if c.value)
    assert "hybrid_search_colab_v3.0" in meta_txt
    assert "Candidatos en ranking final:" in meta_txt
    assert "Top-50 final:" not in meta_txt
    assert len(list(wb["Screening_Manual"][1])) == 17

    extras = exportar_formatos_extra_v3(df_exp, "IR_Hybrid_test", "_TOP10", cfg, out_dir=str(tmp_path))
    bib_path = next(p for p in extras if p.endswith(".bib"))
    assert bib_path.endswith("_TOP10.bib")
    bib_txt = Path(bib_path).read_text(encoding="utf-8")
    keys = re.findall(r"@article\{([^,]+),", bib_txt)
    assert len(keys) == 2 and len(set(keys)) == 2


def test_notebook_ipynb_sincronizado_y_ejecutable_por_celdas(tmp_path, monkeypatch):
    # 1. Validar sincronización .py <-> .ipynb
    assert build_nb_main(["--check"]) == 0

    nb = nbformat.read("hybrid_search_colab_v3.ipynb", as_version=4)
    assert nb["metadata"].get("accelerator") == "GPU"
    assert len(nb["cells"]) == 10
    assert nb["cells"][0]["cell_type"] == "markdown"

    for cell in nb["cells"][1:]:
        assert cell["cell_type"] == "code"
        ast.parse(cell["source"])
        assert cell["metadata"].get("cellView") == "form"

    # 2. Simular ejecución real de todas las celdas de código (1..9) en secuencia
    csv_sample = Path("data/GOLD SCOPUS.csv")
    if not csv_sample.exists():
        pytest.skip("data/GOLD SCOPUS.csv no encontrado")

    # Preparar WORK_DIR aislado con un CSV pequeño
    (tmp_path / "GOLD_MINI.csv").write_text(
        "\n".join(csv_sample.read_text(encoding="utf-8", errors="ignore").splitlines()[:25]),
        encoding="utf-8",
    )

    import torch
    import src.hybrid_search_colab_v3 as mod

    class FakeSBERT:
        def __init__(self, *a, **kw): pass
        def encode(self, texts, convert_to_tensor=True, **kw):
            if isinstance(texts, str):
                return torch.ones((1, 16), dtype=torch.float32)
            return torch.ones((len(texts), 16), dtype=torch.float32)
        def cpu(self): return self

    class FakeCE:
        def __init__(self, *a, **kw): pass
        def predict(self, pairs, **kw):
            return np.linspace(3.0, -1.0, len(pairs))

    import sentence_transformers as st_mod
    monkeypatch.setattr(st_mod, "SentenceTransformer", FakeSBERT)
    monkeypatch.setattr(st_mod, "CrossEncoder", FakeCE)

    # Ejecutar las 9 celdas de código simulando el kernel interactivo de Colab
    ns = {"get_ipython": lambda: True, "__name__": "__main__"}
    for idx, cell in enumerate(nb["cells"][1:], start=1):
        code = cell["source"]
        if idx == 1:
            code = code.replace("detener_si_no_hay_gpu = True", "detener_si_no_hay_gpu = False")
        elif idx == 3:
            code = code.replace("enriquecer_unpaywall = True", "enriquecer_unpaywall = False")
            code = code.replace("mostrar_busqueda_interactiva = True", "mostrar_busqueda_interactiva = False")
        exec(compile(code, f"cell_{idx}", "exec"), ns)
        if idx == 1:
            ns["WORK_DIR"] = str(tmp_path)
            ns["HAS_COLAB"] = False
            ns["itables_show"] = None
            ns["start_time_global"] -= 1200

    assert ns["total_time_seconds"] < 60.0
    assert ns["session_elapsed_seconds"] >= 1200.0
    assert (tmp_path / "diagrama_prisma.png").exists()
    assert any(p.suffix == ".xlsx" for p in tmp_path.iterdir())


def test_respaldar_en_google_drive_aislado_y_tolerante_a_fallos(tmp_path):
    f1 = tmp_path / "reporte.xlsx"
    f1.write_bytes(b"dummy-xlsx")

    drive_ok = MagicMock()
    res = respaldar_en_google_drive(
        [str(f1), str(tmp_path / "no_existe.png")],
        "IR_Hybrid_test_corrida",
        base_drive_dir=str(tmp_path / "MyDrive"),
        drive_module=drive_ok,
    )
    assert res is not None
    destino, copiados = res
    drive_ok.mount.assert_called_once_with("/content/drive", force_remount=False)
    assert copiados == ["reporte.xlsx"]
    assert (Path(destino) / "reporte.xlsx").read_bytes() == b"dummy-xlsx"

    drive_fail = MagicMock()
    drive_fail.mount.side_effect = PermissionError("Permiso denegado")
    assert respaldar_en_google_drive(
        [str(f1)],
        "IR_Hybrid_test_corrida",
        base_drive_dir=str(tmp_path / "MyDrive"),
        drive_module=drive_fail,
    ) is None

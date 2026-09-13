# -*- coding: utf-8 -*-
"""
Adversarial Stress Test Suite for Milestone 1 (Core ETL, Config & UI)
Target: pipeline_hibrido_prisma.py
Challenger: Challenger 1 M1 Gen 3
"""

import sys
import os
import pytest
import pandas as pd
import numpy as np

# Ensure root workspace is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from pipeline_hibrido_prisma import (
    cargar_y_limpiar_datos,
    _detectar_fuente_v2,
    _leer_con_encoding_cascada,
    _limpiar_texto_general,
    _calcular_pct_completitud,
    _semaforo,
    ejecutar_auditoria_calidad,
    _validar_thesis_target,
    print_banner,
    obtener_css_tabla_podio,
    mostrar_kpi_dashboard,
    _limpiar_doi_v2,
    _escapar_bibtex_v2,
    _generar_bibtex_key_v2,
    descargar_un_pdf_v2,
    generar_diagrama_prisma_v2,
    generar_nube_palabras_v2,
    generar_reporte_excel,
    exportar_formatos_adicionales,
    ejecutar_pipeline_hibrido,
    _RE_YEAR
)


# ==============================================================================
# GROUP 1: Ingesta ETL y Cascadas de Encoding (`cargar_y_limpiar_datos`)
# ==============================================================================

def test_etl_empty_dict_input():
    """Verify ValueError is raised when empty dict is passed."""
    with pytest.raises(ValueError, match="No se encontraron archivos válidos"):
        cargar_y_limpiar_datos({})

def test_etl_empty_file_content():
    """Verify handling when file contains 0 bytes."""
    with pytest.raises(ValueError, match="No se pudieron extraer datos válidos"):
        cargar_y_limpiar_datos({'empty.csv': b''})

def test_etl_unsupported_encoding_utf16_behavior():
    """Verify UTF-16 encoded CSV content is properly decoded without corruption."""
    text = "Title,Abstract,Year\nUTF16 Paper,Abstract for UTF16,2023"
    utf16_bytes = text.encode('utf-16')
    
    df, enc = _leer_con_encoding_cascada(utf16_bytes)
    assert enc in ['utf-16', 'utf-16-le', 'utf-16-be']
    assert "Title" in df.columns
    assert df.iloc[0]['Title'] == "UTF16 Paper"

def test_etl_missing_abstract_column_returns_empty_df():
    """
    Empirical Stress Test: CSV missing 'abstract' column completely.
    Findings: cargar_y_limpiar_datos processes the file, assigns empty string '' to abstract column,
    and then filters out all rows (since abstract.str.strip() != ''). It returns an empty DataFrame (0 rows).
    """
    csv_bytes = "Title,Authors,Year\nPaper Without Abstract,Author A,2023\n".encode('utf-8')
    df = cargar_y_limpiar_datos({'no_abstract.csv': csv_bytes})
    assert isinstance(df, pd.DataFrame)
    assert len(df) == 0

def test_etl_missing_title_column_handles_gracefully():
    """CSV missing title column fallback assignment."""
    csv_bytes = "Abstract,Authors,Year\nValid abstract text for paper without title,Author B,2023\n".encode('utf-8')
    df = cargar_y_limpiar_datos({'no_title.csv': csv_bytes})
    assert len(df) == 1
    assert 'title' in df.columns
    assert df.iloc[0]['abstract'] == 'Valid abstract text for paper without title'

def test_etl_numeric_non_string_values_in_abstract():
    """Verify numeric values in abstract column are converted to string."""
    csv_bytes = "Title,Abstract,Year\nNumeric Abs Paper,12345,2023\nValid Paper,Valid abstract text,2022\n".encode('utf-8')
    df = cargar_y_limpiar_datos({'numeric_abs.csv': csv_bytes})
    assert len(df) == 2
    assert '12345' in df['abstract'].values
    assert 'corpus_text' in df.columns

def test_etl_edge_year_formats():
    r"""Verify year regex r'(\d{4})' handles padded strings and text prefixes."""
    csv_bytes = (
        "Title,Abstract,Year\n"
        "Paper 1,Abstract 1 in year 2021, 2023\n"
        "Paper 2,Abstract 2 without year,Published 2022\n"
        "Paper 3,Abstract 3,2024.0\n"
        "Paper 4,Abstract 4,1850\n"
    ).encode('utf-8')
    df = cargar_y_limpiar_datos({'years.csv': csv_bytes})
    
    p1 = df[df['title'] == 'Paper 1'].iloc[0]
    assert p1['year'] == '2023'
    
    p2 = df[df['title'] == 'Paper 2'].iloc[0]
    assert p2['year'] == '2022'
    
    p3 = df[df['title'] == 'Paper 3'].iloc[0]
    assert p3['year'] == '2024'
    
    p4 = df[df['title'] == 'Paper 4'].iloc[0]
    assert p4['year'] == '1850'

def test_etl_corrupted_html_and_null_bytes():
    """Adversarial test: HTML tags, scripts, null bytes, and unicode in text."""
    csv_bytes = (
        "Title,Abstract,Year\n"
        "\"<script>alert('xss')</script><b>Title</b>\",\"<p>Abstract with <i>HTML</i> & null \x00 byte & emoji 🚀</p>\",2023\n"
    ).encode('utf-8')
    df = cargar_y_limpiar_datos({'html.csv': csv_bytes})
    assert len(df) == 1
    abs_clean = df.iloc[0]['abstract']
    assert "<p>" not in abs_clean
    assert "Abstract with HTML" in abs_clean

def test_etl_deduplication_case_insensitive():
    """Verify deduplication works on normalized title."""
    csv_bytes = (
        "Title,Abstract,Year\n"
        "SUPPLY CHAIN OPTIMIZATION,Abstract A,2023\n"
        "supply chain optimization!,Abstract B,2023\n"
    ).encode('utf-8')
    df = cargar_y_limpiar_datos({'dup.csv': csv_bytes})
    assert len(df) == 1

def test_etl_deduplication_preserves_records_without_titles():
    """Verify deduplication does not collapse multiple records missing titles."""
    csv_bytes = (
        "Title,Abstract,Year\n"
        "N/A,Abstract 1 without title,2023\n"
        "N/A,Abstract 2 without title,2023\n"
        "Valid Title,Abstract 3 with title,2022\n"
        "valid title,Abstract 4 duplicate title,2022\n"
    ).encode('utf-8')
    df = cargar_y_limpiar_datos({'dedup_no_title.csv': csv_bytes})
    assert len(df) == 3


# ==============================================================================
# GROUP 2: Validador de Thesis Target (`_validar_thesis_target`)
# ==============================================================================

def test_validar_target_none_graceful():
    """Verify passing None to _validar_thesis_target returns warning without crashing."""
    reporte, n_alertas = _validar_thesis_target(None)
    assert n_alertas == 1
    assert any("vacía" in r for r in reporte)

def test_validar_target_numeric_graceful():
    """Verify passing integer to _validar_thesis_target returns warning without crashing."""
    reporte, n_alertas = _validar_thesis_target(12345)
    assert n_alertas == 1
    assert any("no es un texto válido" in r for r in reporte)

def test_validar_target_empty_string():
    """Verify behavior on empty string."""
    reporte, n_alertas = _validar_thesis_target("")
    assert len(reporte) == 1
    assert n_alertas == 1
    assert any("vacía" in r for r in reporte)

def test_validar_target_optimal_text():
    """Verify behavior on high quality target of 100+ words."""
    target = (
        "Inventory management and production planning in metalworking SMEs using exact algorithms, ALNS heuristics, "
        "EOQ and MTO models to optimize total logistics costs, minimize stockout probability and lead times. "
        "The methodology incorporates mathematical programming and simulation models under demand volatility in manufacturing. "
        "Key operational parameters include safety stock levels, reorder points, batch sizes, setup costs, and storage limits. "
        "Empirical evaluation compares metaheuristics against exact solvers across benchmark instances from industrial datasets. "
        "This systematic literature review synthesizes research on inventory control policies, capacity planning, "
        "lot sizing, and scheduling strategies. Studies focusing strictly on perishable food, retail fashion, healthcare logistics, "
        "or service-only companies are explicitly omitted from the scope of this investigation."
    )
    reporte, n_alertas = _validar_thesis_target(target)
    assert len(reporte) == 6
    assert n_alertas == 0
    assert any("✅ Longitud óptima" in r for r in reporte)
    assert any("✅ Siglas técnicas detectadas" in r for r in reporte)


# ==============================================================================
# GROUP 3: Database Signature Detection (`_detectar_fuente_v2`)
# ==============================================================================

def test_detectar_fuente_all_signatures():
    """Verify all 14 database signatures."""
    assert _detectar_fuente_v2(pd.DataFrame(columns=['eid'])) == 'Scopus'
    assert _detectar_fuente_v2(pd.DataFrame(columns=['ut'])) == 'Web of Science'
    assert _detectar_fuente_v2(pd.DataFrame(columns=['lens id'])) == 'Lens.org Scholarly Works'
    assert _detectar_fuente_v2(pd.DataFrame(columns=['publication id', 'field of research'])) == 'Dimensions'
    assert _detectar_fuente_v2(pd.DataFrame(columns=['bibcode'])) == 'NASA ADS'
    assert _detectar_fuente_v2(pd.DataFrame(columns=['openalex_id'])) == 'OpenAlex (API)'
    assert _detectar_fuente_v2(pd.DataFrame(columns=['paperid'])) == 'Semantic Scholar'
    assert _detectar_fuente_v2(pd.DataFrame(columns=['authorstring'])) == 'Europe PMC'
    assert _detectar_fuente_v2(pd.DataFrame(columns=['pmid', 'mesh terms'])) == 'PubMed'
    assert _detectar_fuente_v2(pd.DataFrame(columns=['scielo_id'])) == 'SciELO'
    assert _detectar_fuente_v2(pd.DataFrame(columns=['accession number', 'author affiliations'])) == 'ERIC/IEEE Xplore'
    assert _detectar_fuente_v2(pd.DataFrame(columns=['categories', 'primary_category'])) == 'arXiv'
    assert _detectar_fuente_v2(pd.DataFrame(columns=['conceptdoi'])) == 'Zenodo'
    assert _detectar_fuente_v2(pd.DataFrame(columns=['license_slug'])) == 'Fatcat (Internet Archive)'
    assert _detectar_fuente_v2(pd.DataFrame(columns=['an', 'shortdbname'])) == 'EBSCO Host'
    assert _detectar_fuente_v2(pd.DataFrame(columns=['random_col'])) == 'Unknown (formato genérico)'


# ==============================================================================
# GROUP 4: Quality Audit & Traffic Light (`_calcular_pct_completitud`, `_semaforo`)
# ==============================================================================

def test_completitud_and_semaforo_thresholds():
    """Verify percentage calculation and traffic light colors."""
    df = pd.DataFrame({
        'abstract': ['Abs 1', 'Abs 2', 'N/A', None, ''],
        'doi': ['10.1000/1', '10.1000/2', '10.1000/3', '10.1000/4', '10.1000/5']
    })
    llenos, pct = _calcular_pct_completitud(df, 'abstract')
    assert llenos == 2
    assert pct == 40.0
    color, emoji = _semaforo(pct)
    assert color == '#EF4444'
    assert emoji == '🚨'
    
    # Test green boundary
    assert _semaforo(95.0)[1] == '✅'
    assert _semaforo(94.9)[1] == '⚠️'
    # Test yellow boundary
    assert _semaforo(80.0)[1] == '⚠️'
    assert _semaforo(79.9)[1] == '🚨'

def test_auditoria_calidad_empty_df():
    """Verify auditoria handles empty dataframe without crashing."""
    assert ejecutar_auditoria_calidad(None) is None
    assert ejecutar_auditoria_calidad(pd.DataFrame()) is None


# ==============================================================================
# GROUP 5: Helper Functions & Formatting
# ==============================================================================

def test_limpiar_doi_v2_variations():
    """Verify DOI cleaning logic."""
    assert _limpiar_doi_v2(None) == ""
    assert _limpiar_doi_v2(np.nan) == ""
    assert _limpiar_doi_v2("N/A") == ""
    assert _limpiar_doi_v2("https://doi.org/10.1016/j.ijpe.2023.108888") == "10.1016/j.ijpe.2023.108888"
    assert _limpiar_doi_v2("http://dx.doi.org/10.1016/j.ijpe.2023.108888") == "10.1016/j.ijpe.2023.108888"
    assert _limpiar_doi_v2("doi: 10.1016/j.ijpe.2023.108888\n") == "10.1016/j.ijpe.2023.108888"

def test_escapar_bibtex_v2_special_chars():
    """Verify BibTeX special character escaping."""
    assert _escapar_bibtex_v2(None) == ""
    assert _escapar_bibtex_v2("Costs & Benefits 100% #1 _test_ {bracket}") == r"Costs \& Benefits 100\% \#1 \_test\_ \{bracket\}"

def test_generar_bibtex_key_v2_accent_behavior():
    """Verify unicode accent normalization produces clean ASCII surname key."""
    key = _generar_bibtex_key_v2("An Optimal EOQ Model", "2023", "Pérez, Juan")
    assert key == "perez2023optimal"
    
    key_empty = _generar_bibtex_key_v2(None, None, None)
    assert key_empty == "anon2026paper"


# ==============================================================================
# GROUP 6: Exporters Integration & Diagram / WordCloud Generation
# ==============================================================================

def test_generar_diagrama_prisma_v2(tmp_path):
    """Verify PRISMA flowchart PNG creation."""
    output = os.path.join(tmp_path, "test_diagrama.png")
    res = generar_diagrama_prisma_v2(metadata={'total_raw_rows': 100, 'duplicados': 10}, output_path=output)
    assert os.path.exists(res)
    assert os.path.getsize(res) > 1000

def test_generar_nube_palabras_v2(tmp_path):
    """Verify Word Cloud PNG creation."""
    output = os.path.join(tmp_path, "test_nube.png")
    df = pd.DataFrame({'corpus_text': ['inventory management logistics optimization supply chain']})
    res = generar_nube_palabras_v2(df, output_path=output)
    assert os.path.exists(res)
    assert os.path.getsize(res) > 1000

def test_generar_reporte_excel(tmp_path):
    """Verify 3-Sheet Excel generation."""
    output = os.path.join(tmp_path, "reporte.xlsx")
    df_res = pd.DataFrame({
        'Rank': [1],
        'Title': ['Test Paper'],
        'Authors': ['Author 1'],
        'Year': ['2023'],
        'Abstract': ['Abstract text'],
        'DOI': ['10.1000/1'],
        'Source': ['Scopus'],
        'Relevancia_Absoluta (%)': [95.0],
        'PDF_Gratis': ['https://pdf.url'],
        'Atrapado_Por': ['🟢 AMBOS'],
        'Términos_Match': ['inventory']
    })
    res = generar_reporte_excel(df_res, df_metadata={'thesis_target': 'Test'}, output_path=output)
    assert os.path.exists(res)
    assert os.path.getsize(res) > 1000

def test_exportar_formatos_adicionales(tmp_path):
    """Verify exports for BibTeX, RIS, ASReview, Seed Pack, CSV."""
    df_res = pd.DataFrame({
        'Rank': [1],
        'Title': ['Test Paper'],
        'Authors': ['Author 1'],
        'Year': ['2023'],
        'Abstract': ['Abstract text'],
        'DOI': ['10.1000/1'],
        'Source': ['Scopus'],
        'Relevancia_Absoluta (%)': [95.0],
        'PDF_Gratis': ['https://pdf.url'],
        'Atrapado_Por': ['🟢 AMBOS'],
        'Términos_Match': ['inventory']
    })
    paths = exportar_formatos_adicionales(df_res, output_dir=str(tmp_path))
    for fmt, p in paths.items():
        assert os.path.exists(p)
        assert os.path.getsize(p) > 0

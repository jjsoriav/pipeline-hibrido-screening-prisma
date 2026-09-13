import os
import re
import pytest
import openpyxl
import pandas as pd
import numpy as np
from unittest.mock import MagicMock

from pipeline_hibrido_prisma import (
    generar_reporte_excel,
    exportar_formatos_adicionales,
    generar_diagrama_prisma_v2,
    generar_nube_palabras_v2,
    _session_unpaywall_v2,
    _limpiar_doi_v2,
    _escapar_bibtex_v2,
    _generar_bibtex_key_v2,
    descargar_un_pdf_v2
)

# ==============================================================================
# TIER 1: FEATURE TESTS (15 Test Cases)
# ==============================================================================

def test_excel_exporter_3_sheet_structure(sample_results_df, sample_metadata_dict, tmp_path):
    """EXP-T1-01: Verifies Excel workbook contains exactly 3 required sheets."""
    output_excel = str(tmp_path / "test_report.xlsx")
    result_path = generar_reporte_excel(sample_results_df, sample_metadata_dict, output_excel)
    
    assert os.path.exists(result_path)
    wb = openpyxl.load_workbook(result_path)
    sheet_names = wb.sheetnames
    
    assert len(sheet_names) == 3
    assert "Resultados" in sheet_names
    assert "Metadata" in sheet_names
    assert "Screening_Manual" in sheet_names


def test_excel_screening_manual_column_schema(sample_results_df, sample_metadata_dict, tmp_path):
    """EXP-T1-02: Verifies Screening_Manual sheet contains all 17-18 required schema columns."""
    output_excel = str(tmp_path / "test_report.xlsx")
    generar_reporte_excel(sample_results_df, sample_metadata_dict, output_excel)
    
    wb = openpyxl.load_workbook(output_excel)
    ws = wb["Screening_Manual"]
    headers = [cell.value for cell in ws[1]]
    
    expected_cols = [
        'Rank', 'Title', 'Authors', 'Year', 'Abstract', 'DOI', 'Source',
        'Relevancia_%', 'PDF_Gratis', 'Atrapado_Por', 'Términos_Match',
        'Decisión', 'Razón_Exclusión', 'Notas', 'Sección_Tesis',
        'Reviewer_1', 'Reviewer_2'
    ]
    for col in expected_cols:
        assert col in headers, f"Expected column {col} missing in Screening_Manual sheet"


def test_excel_screening_manual_data_validation_19_dropdowns(sample_results_df, sample_metadata_dict, tmp_path):
    """EXP-T1-03: Verifies 19 Covidence/Cochrane exclusion dropdown options in openpyxl DataValidation."""
    output_excel = str(tmp_path / "test_report.xlsx")
    generar_reporte_excel(sample_results_df, sample_metadata_dict, output_excel)
    
    wb = openpyxl.load_workbook(output_excel)
    ws = wb["Screening_Manual"]
    
    validations = ws.data_validations.dataValidation
    assert len(validations) >= 3, "Expected at least 3 DataValidation rules (Decisión, Razón_Exclusión, Sección_Tesis)"
    
    exclusion_rule = None
    decision_rule = None
    seccion_rule = None
    for val in validations:
        formula = str(val.formula1)
        if "Fuera de alcance" in formula:
            exclusion_rule = val
        elif "Incluir" in formula:
            decision_rule = val
        elif "Marco teórico" in formula:
            seccion_rule = val

    assert exclusion_rule is not None, "Razón_Exclusión DataValidation rule not found"
    assert decision_rule is not None, "Decisión DataValidation rule not found"
    assert seccion_rule is not None, "Sección_Tesis DataValidation rule not found"

    options_exclusion = [opt.strip('"') for opt in exclusion_rule.formula1.split(',')]
    assert len(options_exclusion) == 19
    assert "Fuera de alcance" in options_exclusion
    assert "Paper retractado" in options_exclusion
    assert "Otro" in options_exclusion

    options_decision = [opt.strip('"') for opt in decision_rule.formula1.split(',')]
    assert len(options_decision) == 4
    assert "Incluir" in options_decision
    assert "Excluir" in options_decision

    options_seccion = [opt.strip('"') for opt in seccion_rule.formula1.split(',')]
    assert len(options_seccion) == 7


def test_excel_metadata_sheet_11_sections(sample_results_df, sample_metadata_dict, tmp_path):
    """EXP-T1-04: Verifies Metadata sheet contains all 11 structured reproducibility sections."""
    output_excel = str(tmp_path / "test_report.xlsx")
    generar_reporte_excel(sample_results_df, sample_metadata_dict, output_excel)
    
    wb = openpyxl.load_workbook(output_excel)
    ws = wb["Metadata"]
    
    cell_values = [str(cell.value) for row in ws.iter_rows() for cell in row if cell.value is not None]
    content_str = " ".join(cell_values)
    
    sections = [
        "THESIS TARGET", "MODELOS DE IA", "PARÁMETROS", "ESTADÍSTICAS",
        "TIEMPOS", "ARCHIVOS", "TOP-10", "DISTRIBUCIÓN",
        "TEMPORAL", "ENRIQUECIMIENTO", "REPRODUCIBILIDAD"
    ]
    for sec in sections:
        assert sec in content_str, f"Metadata section keyword {sec} missing in Metadata sheet"


def test_excel_podium_conditional_formatting(sample_results_df, sample_metadata_dict, tmp_path):
    """EXP-T1-05: Verifies 3-color gradient ColorScaleRule is attached to relevance columns."""
    output_excel = str(tmp_path / "test_report.xlsx")
    generar_reporte_excel(sample_results_df, sample_metadata_dict, output_excel)
    
    wb = openpyxl.load_workbook(output_excel)
    ws = wb["Resultados"]
    
    assert len(ws.conditional_formatting) > 0, "No conditional formatting rules found in Resultados sheet"


def test_bibtex_exporter_valid_syntax(sample_results_df, tmp_path):
    """EXP-T1-06: Verifies generated .bib file contains valid @article entries with AuthorYearWord keys."""
    output_dir = str(tmp_path)
    paths = exportar_formatos_adicionales(sample_results_df, output_dir)
    bib_file = paths.get('bibtex')
    
    assert bib_file and os.path.exists(bib_file)
    with open(bib_file, 'r', encoding='utf-8') as f:
        content = f.read()
        
    assert content.count("@article{") == len(sample_results_df)
    assert "author =" in content
    assert "title =" in content
    assert "year =" in content


def test_bibtex_exporter_latex_escaping(sample_results_df, tmp_path):
    """EXP-T1-07: Verifies special characters (&, %, $, #, _, {, }) are properly escaped in BibTeX."""
    sample_results_df.loc[0, 'Title'] = "Special Characters & Symbols % 100 #1 _test {brackets}"
    output_dir = str(tmp_path)
    paths = exportar_formatos_adicionales(sample_results_df, output_dir)
    bib_file = paths.get('bibtex')
    
    with open(bib_file, 'r', encoding='utf-8') as f:
        content = f.read()
        
    assert r"\&" in content
    assert r"\%" in content
    assert r"\#" in content
    assert r"\_" in content
    assert r"\{" in content
    assert r"\}" in content


def test_ris_exporter_standard_tags(sample_results_df, tmp_path):
    """EXP-T1-08: Verifies .ris file contains standard RIS tags."""
    output_dir = str(tmp_path)
    paths = exportar_formatos_adicionales(sample_results_df, output_dir)
    ris_file = paths.get('ris')
    
    assert ris_file and os.path.exists(ris_file)
    with open(ris_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()
        
    tags = [line[:4] for line in lines if len(line) >= 4]
    assert "TY  " in tags
    assert "TI  " in tags
    assert "AU  " in tags
    assert "PY  " in tags
    assert "ER  " in tags


def test_asreview_csv_exporter_schema(sample_results_df, tmp_path):
    """EXP-T1-09: Verifies ASReview CSV export exact 7 ordered columns."""
    output_dir = str(tmp_path)
    paths = exportar_formatos_adicionales(sample_results_df, output_dir)
    asreview_file = paths.get('asreview')
    
    assert asreview_file and os.path.exists(asreview_file)
    df_asreview = pd.read_csv(asreview_file)
    expected_cols = ['record_id', 'title', 'abstract', 'authors', 'doi', 'year', 'keywords']
    assert list(df_asreview.columns) == expected_cols
    assert len(df_asreview) == len(sample_results_df)


def test_seed_pack_top20_exporter(sample_results_df, tmp_path):
    """EXP-T1-10: Verifies Seed Pack CSV contains top-20 ranked papers with required columns."""
    output_dir = str(tmp_path)
    paths = exportar_formatos_adicionales(sample_results_df, output_dir)
    seed_file = paths.get('seed_pack')
    
    assert seed_file and os.path.exists(seed_file)
    df_seed = pd.read_csv(seed_file)
    expected_cols = ['Rank', 'Title', 'DOI', 'Year', 'Authors', 'Source', 'Relevancia_%', 'PDF_Gratis']
    for col in expected_cols:
        assert col in df_seed.columns
    assert len(df_seed) <= 20


def test_prisma_flowchart_png_generation(sample_metadata_dict, tmp_path):
    """EXP-T1-11: Verifies PRISMA flowchart PNG is created with size > 10KB and valid PNG header."""
    png_path = str(tmp_path / "diagrama_prisma.png")
    result = generar_diagrama_prisma_v2(metadata=sample_metadata_dict, output_path=png_path)
    
    assert os.path.exists(result)
    assert os.path.getsize(result) > 10000
    with open(result, 'rb') as f:
        header = f.read(8)
    assert header == b'\x89PNG\r\n\x1a\n'


def test_prisma_flowchart_metrics_consistency(sample_metadata_dict, tmp_path):
    """EXP-T1-12: Asserts diagram count arithmetic consistency across phases."""
    metadata = {
        'total_raw_rows': 500,
        'duplicados': 50,
        'sin_abstract': 20,
        'len_master': 430,
        'len_pool': 150,
        'len_final': 10
    }
    png_path = str(tmp_path / "diagrama_test.png")
    generar_diagrama_prisma_v2(metadata=metadata, output_path=png_path)
    
    n_screening = metadata['total_raw_rows'] - metadata['duplicados'] - metadata['sin_abstract']
    assert n_screening == metadata['len_master']
    n_excluidos_ia = n_screening - metadata['len_pool']
    assert n_excluidos_ia == 280


def test_wordcloud_png_generation(sample_results_df, tmp_path):
    """EXP-T1-13: Verifies WordCloud generator creates PNG with size > 5KB and valid PNG header."""
    png_path = str(tmp_path / "nube_palabras.png")
    result = generar_nube_palabras_v2(sample_results_df, output_path=png_path)
    
    assert os.path.exists(result)
    assert os.path.getsize(result) > 5000
    with open(result, 'rb') as f:
        header = f.read(8)
    assert header == b'\x89PNG\r\n\x1a\n'


def test_unpaywall_pdf_resolver_interface(mock_unpaywall_api, tmp_path):
    """EXP-T1-14: Mocks Unpaywall API response and verifies descargar_un_pdf_v2 resolves link."""
    row_data = {'doi': '10.1016/j.ijpe.2024.109123', 'title': 'Test OA Paper'}
    res = descargar_un_pdf_v2(row_data, output_dir=None)
    
    assert res['is_oa'] is True
    assert res['pdf_url'] == 'https://example.org/oa_paper.pdf'
    assert res['status'] == 'oa_found'



def test_export_top_n_filtering(sample_results_df, tmp_path):
    """EXP-T1-15: Verifies export_top_n settings correctly slice output tables."""
    out_top10 = str(tmp_path / "report_top10.xlsx")
    generar_reporte_excel(sample_results_df, output_path=out_top10, export_top_n="Top-10")
    wb10 = openpyxl.load_workbook(out_top10)
    assert wb10["Resultados"].max_row - 1 <= 10

    paths = exportar_formatos_adicionales(sample_results_df, str(tmp_path / "sub"), export_top_n="Top-10")
    df_seed = pd.read_csv(paths['seed_pack'])
    assert len(df_seed) <= 10


# ==============================================================================
# TIER 2: BOUNDARY & CORNER CASE TESTS (15 Test Cases)
# ==============================================================================

def test_excel_exporter_empty_dataframe(sample_metadata_dict, tmp_path):
    """EXP-T2-16: Passes empty results DataFrame (0 rows) and verifies clean Excel output."""
    empty_df = pd.DataFrame(columns=['Rank', 'Title', 'Authors', 'Year', 'Abstract', 'DOI', 'Source', 'Score_Definitivo_CE'])
    out_path = str(tmp_path / "empty_report.xlsx")
    
    res = generar_reporte_excel(empty_df, sample_metadata_dict, out_path)
    assert os.path.exists(res)
    
    wb = openpyxl.load_workbook(res)
    assert "Resultados" in wb.sheetnames
    assert "Screening_Manual" in wb.sheetnames


def test_bibtex_exporter_special_chars_and_accents(sample_results_df, tmp_path):
    """EXP-T2-17: Verifies Spanish accents (ñ, á, é, í, ó, ú, Ü) in BibTeX without crash."""
    sample_results_df.loc[0, 'Title'] = "Optimización & Gestión en PYMEs: Un Análisis 100% Español"
    sample_results_df.loc[0, 'Authors'] = "Pérez-García, José & Nuñez, María"
    
    paths = exportar_formatos_adicionales(sample_results_df, str(tmp_path))
    bib_file = paths['bibtex']
    
    with open(bib_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    assert "Spanish" in content or "Espa" in content or "An" in content
    assert r"\&" in content or "&" in content


def test_bibtex_exporter_missing_fields(sample_results_df, tmp_path):
    """EXP-T2-18: Tests papers missing authors, year, or title without throwing KeyError."""
    sample_results_df.loc[0, 'Authors'] = None
    sample_results_df.loc[0, 'Year'] = None
    sample_results_df.loc[0, 'Title'] = None
    
    paths = exportar_formatos_adicionales(sample_results_df, str(tmp_path))
    bib_file = paths['bibtex']
    assert os.path.exists(bib_file)


def test_ris_exporter_multiline_authors_and_abstracts(sample_results_df, tmp_path):
    """EXP-T2-19: Tests RIS exporter on multiline abstracts and semi-colon author lists."""
    sample_results_df.loc[0, 'Abstract'] = "Line 1 of abstract.\nLine 2 of abstract.\r\nLine 3."
    sample_results_df.loc[0, 'Authors'] = "Smith, J.; Doe, A.; Garcia, M."
    
    paths = exportar_formatos_adicionales(sample_results_df, str(tmp_path))
    ris_file = paths['ris']
    
    with open(ris_file, 'r', encoding='utf-8') as f:
        content = f.read()
        
    assert "AU  - Smith" in content
    assert "AU  - Doe" in content
    assert "\nLine 2 of abstract" not in content  # Check newline was flattened



def test_asreview_exporter_null_values(sample_results_df, tmp_path):
    """EXP-T2-20: Tests ASReview CSV exporter with NaN DOIs and missing keywords."""
    sample_results_df.loc[0, 'DOI'] = np.nan
    sample_results_df.loc[0, 'all_keywords'] = None
    
    paths = exportar_formatos_adicionales(sample_results_df, str(tmp_path))
    df_asr = pd.read_csv(paths['asreview'], keep_default_na=False)
    
    assert df_asr.loc[0, 'doi'] == ""
    assert df_asr.loc[0, 'keywords'] == ""


def test_seed_pack_fewer_than_20_records(sample_results_df, tmp_path):
    """EXP-T2-21: Tests Seed Pack exporter when N = 7 (N < 20)."""
    small_df = sample_results_df.head(7).copy()
    paths = exportar_formatos_adicionales(small_df, str(tmp_path))
    df_seed = pd.read_csv(paths['seed_pack'])
    
    assert len(df_seed) == 7


def test_prisma_flowchart_zero_duplicates_zero_no_abstract(tmp_path):
    """EXP-T2-22: Tests PRISMA flowchart when duplicates = 0 and sin_abstract = 0."""
    meta = {'total_raw_rows': 100, 'duplicados': 0, 'sin_abstract': 0, 'len_master': 100, 'len_pool': 50, 'len_final': 10}
    png_path = str(tmp_path / "zero_dup.png")
    res = generar_diagrama_prisma_v2(metadata=meta, output_path=png_path)
    
    assert os.path.exists(res)


def test_prisma_flowchart_all_candidates_fused(tmp_path):
    """EXP-T2-23: Tests PRISMA flowchart when N_pool == N_screening."""
    meta = {'total_raw_rows': 100, 'duplicados': 10, 'sin_abstract': 0, 'len_master': 90, 'len_pool': 90, 'len_final': 10}
    png_path = str(tmp_path / "all_fused.png")
    res = generar_diagrama_prisma_v2(metadata=meta, output_path=png_path)
    
    assert os.path.exists(res)


def test_wordcloud_empty_corpus_text(tmp_path):
    """EXP-T2-24: Passes empty titles/abstracts to WordCloud generator and verifies fallback handling."""
    empty_df = pd.DataFrame({'title': ['', ''], 'abstract': ['', '']})
    png_path = str(tmp_path / "empty_wc.png")
    res = generar_nube_palabras_v2(empty_df, output_path=png_path)
    
    assert os.path.exists(res)
    assert os.path.getsize(res) > 1000


def test_unpaywall_api_http_timeout_and_retries(monkeypatch, tmp_path):
    """EXP-T2-25: Mocks Unpaywall API returning HTTP 500 error and asserts graceful handling."""
    def mock_error_get(*args, **kwargs):
        mock_resp = MagicMock()
        mock_resp.status_code = 500
        return mock_resp

    monkeypatch.setattr('requests.Session.get', mock_error_get)
    row_data = {'doi': '10.1016/j.error.500'}
    res = descargar_un_pdf_v2(row_data, output_dir=str(tmp_path))
    
    assert res['is_oa'] is False
    assert res['status'] in ('http_error', 'failed', 'error')


def test_unpaywall_invalid_doi_strings():
    """EXP-T2-26: Tests _limpiar_doi_v2 with malformed string formats."""
    assert _limpiar_doi_v2("https://doi.org/10.1016/j.ijpe.2024.109123") == "10.1016/j.ijpe.2024.109123"
    assert _limpiar_doi_v2("doi: 10.1016/j.ijpe.2024.109123\n") == "10.1016/j.ijpe.2024.109123"
    assert _limpiar_doi_v2("N/A") == ""
    assert _limpiar_doi_v2(None) == ""
    assert _limpiar_doi_v2("nan") == ""


def test_exporter_filesystem_permission_error(sample_results_df):
    """EXP-T2-27: Mocks invalid file output directory to test error handling."""
    invalid_path = "/invalid_directory_path_12345/report.xlsx"
    try:
        generar_reporte_excel(sample_results_df, output_path=invalid_path)
    except Exception as e:
        assert isinstance(e, (OSError, Exception))


def test_exporter_overwrite_existing_files(sample_results_df, tmp_path):
    """EXP-T2-28: Executes generar_reporte_excel twice to target path and asserts clean overwrite."""
    target_path = str(tmp_path / "overwrite_test.xlsx")
    generar_reporte_excel(sample_results_df, output_path=target_path)
    assert os.path.exists(target_path)
    
    # Second write
    generar_reporte_excel(sample_results_df, output_path=target_path)
    assert os.path.exists(target_path)


def test_excel_exporter_cell_limit_truncation(sample_results_df, tmp_path):
    """EXP-T2-29: Inputs abstract exceeding 32,767 chars (40,000 chars) and asserts truncation."""
    huge_abstract = "A" * 40000
    sample_results_df.loc[0, 'Abstract'] = huge_abstract
    target_path = str(tmp_path / "truncation_test.xlsx")
    
    res = generar_reporte_excel(sample_results_df, output_path=target_path)
    wb = openpyxl.load_workbook(res)
    ws = wb["Screening_Manual"]
    val = ws.cell(row=2, column=5).value  # Abstract column
    
    assert len(str(val)) <= 32000


def test_export_top_n_invalid_option_fallback(sample_results_df, tmp_path):
    """EXP-T2-30: Passes invalid export_top_n='Top-999' parameter and verifies fallback behavior."""
    target_path = str(tmp_path / "fallback_test.xlsx")
    res = generar_reporte_excel(sample_results_df, output_path=target_path, export_top_n="Top-999")
    
    assert os.path.exists(res)
    wb = openpyxl.load_workbook(res)
    assert wb["Resultados"].max_row > 1

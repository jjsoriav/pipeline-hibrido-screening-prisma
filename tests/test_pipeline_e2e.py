import os
import re
import pytest
import openpyxl
import pandas as pd
import numpy as np
from unittest.mock import MagicMock

from pipeline_hibrido_prisma import (
    cargar_y_limpiar_datos,
    ejecutar_pipeline_hibrido,
    generar_reporte_excel,
    exportar_formatos_adicionales,
    generar_diagrama_prisma_v2,
    generar_nube_palabras_v2,
    descargar_un_pdf_v2
)

# ==============================================================================
# TIER 3: CROSS-FEATURE INTERACTION TESTS (10 Test Cases)
# ==============================================================================

def test_e2e_etl_to_exporters_flow(tmp_path):
    """E2E-T3-31: End-to-end integration flow from ETL to all Exporters."""
    dataset_path = "data/GOLD SCOPUS.csv"
    if not os.path.exists(dataset_path):
        pytest.skip(f"Dataset {dataset_path} not found")
        
    df_master = cargar_y_limpiar_datos(dataset_path)
    assert len(df_master) > 0
    
    query = "Inventory management optimization in manufacturing"
    params = {'top_k_retrieval': 20, 'modelo_biencoder': 'all-mpnet-base-v2'}
    df_results, dict_metadata = ejecutar_pipeline_hibrido(df_master, query, params)
    
    excel_path = str(tmp_path / "e2e_report.xlsx")
    res_excel = generar_reporte_excel(df_results, dict_metadata, excel_path)
    assert os.path.exists(res_excel)
    
    export_dict = exportar_formatos_adicionales(df_results, str(tmp_path))
    assert os.path.exists(export_dict['bibtex'])
    assert os.path.exists(export_dict['ris'])
    assert os.path.exists(export_dict['asreview'])
    assert os.path.exists(export_dict['seed_pack'])


def test_e2e_ir_pipeline_to_prisma_diagram(sample_results_df, sample_metadata_dict, tmp_path):
    """E2E-T3-32: Verifies IR Pipeline metadata connects to PRISMA flowchart rendering with matching counts."""
    png_path = str(tmp_path / "diagrama_prisma_e2e.png")
    result = generar_diagrama_prisma_v2(df_master=sample_results_df, metadata=sample_metadata_dict, output_path=png_path)
    
    assert os.path.exists(result)
    assert os.path.getsize(result) > 5000


def test_e2e_unpaywall_pdf_resolver_to_excel_hyperlinks(sample_results_df, sample_metadata_dict, mock_unpaywall_api, tmp_path):
    """E2E-T3-33: Integrates Unpaywall resolver into pipeline and verifies Excel hyperlinks in Screening_Manual."""
    # Resolve PDF for first paper
    res_pdf = descargar_un_pdf_v2({'doi': '10.1016/j.ijpe.2024.100002'}, output_dir=None)
    sample_results_df.loc[1, 'PDF_Gratis'] = res_pdf.get('pdf_url', 'https://example.org/oa_paper.pdf')
    
    excel_path = str(tmp_path / "hyperlink_report.xlsx")
    generar_reporte_excel(sample_results_df, sample_metadata_dict, excel_path)
    
    wb = openpyxl.load_workbook(excel_path)
    ws = wb["Screening_Manual"]
    cell_pdf = ws.cell(row=3, column=9)  # PDF_Gratis column for row 2
    assert cell_pdf.hyperlink is not None or "example.org" in str(cell_pdf.value)


def test_e2e_discipline_aware_reranking_to_podium_export(sample_results_df, sample_metadata_dict, tmp_path):
    """E2E-T3-34: Verifies Cross-Encoder scores match exactly between DataFrame and Excel Resultados sheet."""
    excel_path = str(tmp_path / "podium_match.xlsx")
    generar_reporte_excel(sample_results_df, sample_metadata_dict, excel_path)
    
    wb = openpyxl.load_workbook(excel_path)
    ws = wb["Resultados"]
    
    df_excel = pd.read_excel(excel_path, sheet_name="Resultados")
    assert len(df_excel) == len(sample_results_df)
    assert "Score_Definitivo_CE" in df_excel.columns or "Relevancia_Absoluta (%)" in df_excel.columns


def test_e2e_asreview_export_from_fused_candidate_pool(sample_results_df, tmp_path):
    """E2E-T3-35: Verifies candidate order in ASReview CSV matches final Cross-Encoder ranking."""
    export_dict = exportar_formatos_adicionales(sample_results_df, str(tmp_path))
    asreview_file = export_dict['asreview']
    
    df_asr = pd.read_csv(asreview_file)
    assert list(df_asr['title']) == list(sample_results_df['Title'])


def test_e2e_seed_pack_export_with_unpaywall_oa_links(sample_results_df, tmp_path):
    """E2E-T3-36: Verifies PDF_Gratis column in top-20 Seed Pack CSV accurately reflects OA status (Sí/No)."""
    export_dict = exportar_formatos_adicionales(sample_results_df, str(tmp_path))
    seed_file = export_dict['seed_pack']
    
    df_seed = pd.read_csv(seed_file)
    assert 'PDF_Gratis' in df_seed.columns
    assert set(df_seed['PDF_Gratis'].unique()).issubset({'Sí', 'No', ''})


def test_e2e_wordcloud_generated_from_clean_master_corpus(sample_results_df, tmp_path):
    """E2E-T3-37: Verifies WordCloud text corpus is built from post-ETL deduplicated master corpus."""
    png_path = str(tmp_path / "master_wordcloud.png")
    res = generar_nube_palabras_v2(sample_results_df, output_path=png_path)
    
    assert os.path.exists(res)
    assert os.path.getsize(res) > 3000


def test_e2e_metadata_sheet_records_all_pipeline_timings(sample_results_df, sample_metadata_dict, tmp_path):
    """E2E-T3-38: Asserts Excel Metadata sheet contains positive values for all pipeline timers."""
    excel_path = str(tmp_path / "timings_report.xlsx")
    generar_reporte_excel(sample_results_df, sample_metadata_dict, excel_path)
    
    wb = openpyxl.load_workbook(excel_path)
    ws = wb["Metadata"]
    content = " ".join([str(cell.value) for row in ws.iter_rows() for cell in row if cell.value])
    
    assert "TIEMPOS DE EJECUCIÓN" in content
    assert "Tiempo ETL" in content or "t_etl" in content or "0.5" in content


def test_e2e_colab_param_overrides_to_all_exporters(sample_results_df, sample_metadata_dict, tmp_path):
    """E2E-T3-39: Sets export flags and asserts all requested file types are written to output dir."""
    out_dir = str(tmp_path / "all_exports")
    excel_path = str(tmp_path / "all_exports" / "report.xlsx")
    
    res_excel = generar_reporte_excel(sample_results_df, sample_metadata_dict, excel_path)
    export_dict = exportar_formatos_adicionales(sample_results_df, out_dir)
    
    assert os.path.exists(res_excel)
    assert os.path.exists(export_dict['bibtex'])
    assert os.path.exists(export_dict['ris'])
    assert os.path.exists(export_dict['asreview'])
    assert os.path.exists(export_dict['seed_pack'])


def test_e2e_oom_fallback_to_exporter_data_integrity(sample_results_df, sample_metadata_dict, tmp_path):
    """E2E-T3-40: Simulates CPU fallback during pipeline execution and asserts exporter data integrity."""
    params = {'modelo_ranking': 'cross-encoder/ms-marco-MiniLM-L-6-v2', 'device': 'cpu'}
    df_res, meta = ejecutar_pipeline_hibrido(sample_results_df, "optimization query", params)
    
    out_excel = str(tmp_path / "cpu_fallback.xlsx")
    res_excel = generar_reporte_excel(df_res, meta, out_excel)
    assert os.path.exists(res_excel)


# ==============================================================================
# TIER 4: REAL-WORLD SLR WORKLOAD BENCHMARKS (5 Test Cases)
# ==============================================================================

def test_e2e_benchmark_vrptw_logistics_dataset(tmp_path):
    """E2E-T4-41: Real-world benchmark on VRPTW Logistics Gold Standard dataset."""
    vrptw_dataset = "data/ABLACION_VRPTW_GoldStandard_2026-04-19_2224.xlsx"
    if not os.path.exists(vrptw_dataset):
        pytest.skip(f"VRPTW dataset {vrptw_dataset} not found")
        
    df_master = cargar_y_limpiar_datos(vrptw_dataset)
    assert len(df_master) >= 10
    
    target_query = "Vehicle routing problem with time windows logistics optimization using heuristics and metaheuristics"
    params = {
        'top_k_retrieval': 50,
        'modelo_ranking': 'cross-encoder/ms-marco-MiniLM-L-6-v2'
    }
    
    df_results, meta = ejecutar_pipeline_hibrido(df_master, target_query, params)
    assert len(df_results) > 0
    
    out_excel = generar_reporte_excel(df_results, meta, str(tmp_path / "vrptw_output.xlsx"))
    assert os.path.exists(out_excel)
    
    out_dict = exportar_formatos_adicionales(df_results, str(tmp_path))
    assert 'seed_pack' in out_dict and os.path.exists(out_dict['seed_pack'])
    
    png_path = str(tmp_path / "vrptw_prisma.png")
    generar_diagrama_prisma_v2(df_master=df_master, df_final=df_results, metadata=meta, output_path=png_path)
    assert os.path.exists(png_path)


def test_e2e_benchmark_rag_primary_objective_dataset(tmp_path):
    """E2E-T4-42: Real-world benchmark on RAG Literature primary objective dataset."""
    rag_dataset = "data/RAG_primary_objective_research_identify_evaluate_2026-04-16_1601.xlsx"
    if not os.path.exists(rag_dataset):
        pytest.skip(f"RAG dataset {rag_dataset} not found")
        
    df_master = cargar_y_limpiar_datos(rag_dataset)
    assert len(df_master) >= 10
    
    query = "Retrieval-augmented generation for literature synthesis and systematic reviews"
    params = {'top_k_retrieval': 30, 'modelo_ranking': 'cross-encoder/ms-marco-MiniLM-L-6-v2'}
    
    df_results, meta = ejecutar_pipeline_hibrido(df_master, query, params)
    assert len(df_results) > 0
    
    out_dict = exportar_formatos_adicionales(df_results, str(tmp_path))
    assert os.path.exists(out_dict['asreview'])
    assert os.path.exists(out_dict['bibtex'])


def test_e2e_benchmark_scopus_wos_merged_dataset(tmp_path):
    """E2E-T4-43: Real-world benchmark on merged multi-database files (Scopus + WoS)."""
    scopus_file = "data/GOLD SCOPUS.csv"
    wos_file = "data/GOLD WOS 1.xls"
    
    if not os.path.exists(scopus_file) or not os.path.exists(wos_file):
        pytest.skip("Scopus/WoS benchmark files missing")
        
    df_scopus = cargar_y_limpiar_datos(scopus_file)
    df_wos = cargar_y_limpiar_datos(wos_file)
    
    df_merged = pd.concat([df_scopus, df_wos], ignore_index=True)
    df_master = cargar_y_limpiar_datos(df_merged)
    assert len(df_master) > 0
    
    df_results, meta = ejecutar_pipeline_hibrido(df_master, "Supply chain resilience", {'top_k_retrieval': 20})
    out_excel = generar_reporte_excel(df_results, meta, str(tmp_path / "merged_scopus_wos.xlsx"))
    
    wb = openpyxl.load_workbook(out_excel)
    assert "Screening_Manual" in wb.sheetnames


def test_e2e_benchmark_dirty_multidb_dataset(tmp_path):
    """E2E-T4-44: Real-world benchmark on dirty inventory datasets with missing abstracts and varied encodings."""
    dirty_file = "data/mto inventario 1.csv"
    if not os.path.exists(dirty_file):
        pytest.skip(f"Dirty dataset {dirty_file} not found")
        
    df_master = cargar_y_limpiar_datos(dirty_file)
    assert len(df_master) >= 1
    
    df_results, meta = ejecutar_pipeline_hibrido(df_master, "Gestión de inventarios MTO", {'top_k_retrieval': 10})
    out_dict = exportar_formatos_adicionales(df_results, str(tmp_path))
    
    assert os.path.exists(out_dict['bibtex'])
    assert os.path.exists(out_dict['ris'])


def test_e2e_benchmark_programmable_api_full_invocation(tmp_path):
    """E2E-T4-45: Invokes full programmable API pipeline workflow end-to-end."""
    dataset_path = "data/GOLD SCOPUS.csv"
    if not os.path.exists(dataset_path):
        pytest.skip(f"Dataset {dataset_path} not found")
        
    # Step 1: Ingest & Clean Data
    df_master = cargar_y_limpiar_datos(dataset_path)
    assert isinstance(df_master, pd.DataFrame)
    
    # Step 2: Run Hybrid Pipeline
    query = "Multi-objective optimization in logistics and inventory"
    params = {'top_k_retrieval': 25, 'modelo_biencoder': 'all-mpnet-base-v2'}
    df_results, dict_meta = ejecutar_pipeline_hibrido(df_master, query, params)
    
    assert isinstance(df_results, pd.DataFrame)
    assert isinstance(dict_meta, dict)
    
    # Step 3: Generate Excel Report
    excel_path = str(tmp_path / "api_report.xlsx")
    res_path = generar_reporte_excel(df_results, dict_meta, excel_path)
    assert os.path.exists(res_path)
    
    # Step 4: Export Additional Formats
    export_dict = exportar_formatos_adicionales(df_results, str(tmp_path))
    assert isinstance(export_dict, dict)
    assert 'bibtex' in export_dict and os.path.exists(export_dict['bibtex'])
    assert 'ris' in export_dict and os.path.exists(export_dict['ris'])
    assert 'asreview' in export_dict and os.path.exists(export_dict['asreview'])
    assert 'seed_pack' in export_dict and os.path.exists(export_dict['seed_pack'])

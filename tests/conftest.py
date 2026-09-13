"""
Shared Pytest Fixtures for E2E Testing Track (PRISMA Hybrid SLR Pipeline)
File: tests/conftest.py
"""

import matplotlib
matplotlib.use('Agg')
import pytest
import io
import os
import pandas as pd
import numpy as np
import torch
from unittest.mock import MagicMock



@pytest.fixture
def temp_dir(tmp_path):
    """Fixture returning temporary directory Path object."""
    return tmp_path


@pytest.fixture
def sample_academic_corpus():
    """Generates a realistic synthetic DataFrame of academic papers for testing."""
    return pd.DataFrame({
        'title': [
            "Inventory management in metalworking SME using (R,s,S) policy",
            "Vehicle routing problem with time windows (VRPTW) in reverse logistics",
            "Deep learning approaches for medical image classification",
            "Supply chain risk management and financial resilience in SMEs",
            "Gestión de inventarios MTO y control de stock en PyMEs metalmecánicas",
            "Fleet scheduling and vehicle routing using genetic algorithms",
            "Telemedicina y monitoreo de insuficiencia cardíaca",
            "Optimization of production planning in manufacturing systems"
        ],
        'abstract': [
            "This paper presents an inventory control model with (R,s,S) policy for MTO metalworking SMEs.",
            "We study the VRPTW with time windows and heterogeneous fleet in reverse logistics context.",
            "A comprehensive review of convolutional neural networks for clinical medical image analysis.",
            "Analyzing supply chain disruptions, inventory buffers, and corporate financial performance.",
            "Estudio de la gestión de inventarios Make-To-Order (MTO) aplicando algoritmos genéticos en PyMEs.",
            "Heuristic methods for fleet scheduling and vehicle routing problems under dynamic demand.",
            "Evaluación de sistemas de telemedicina para el seguimiento de pacientes con insuficiencia cardíaca.",
            "Mathematical models for production planning, capacity constraints, and inventory replenishment."
        ],
        'doi': [f"10.1016/j.ijpe.2026.10000{i}" for i in range(1, 9)],
        'authors': [f"Author {i} et al." for i in range(1, 9)],
        'year': ["2024", "2025", "2023", "2024", "2025", "2026", "2024", "2023"],
        'all_keywords': [
            "inventory management, (R,s,S), MTO, SME",
            "VRPTW, reverse logistics, time windows",
            "deep learning, medical image, CNN",
            "supply chain, risk management, SME",
            "gestión de inventarios, MTO, PyMEs, algoritmos genéticos",
            "fleet scheduling, vehicle routing, GA",
            "telemedicina, insuficiencia cardíaca, monitoreo",
            "production planning, optimization, manufacturing"
        ],
        'source_file': ["Scopus.csv"] * 8,
        'corpus_text': [
            "Inventory management in metalworking SME using (R,s,S) policy. This paper presents an inventory control model with (R,s,S) policy for MTO metalworking SMEs. inventory management, (R,s,S), MTO, SME",
            "Vehicle routing problem with time windows (VRPTW) in reverse logistics. We study the VRPTW with time windows and heterogeneous fleet in reverse logistics context. VRPTW, reverse logistics, time windows",
            "Deep learning approaches for medical image classification. A comprehensive review of convolutional neural networks for clinical medical image analysis. deep learning, medical image, CNN",
            "Supply chain risk management and financial resilience in SMEs. Analyzing supply chain disruptions, inventory buffers, and corporate financial performance. supply chain, risk management, SME",
            "Gestión de inventarios MTO y control de stock en PyMEs metalmecánicas. Estudio de la gestión de inventarios Make-To-Order (MTO) aplicando algoritmos genéticos en PyMEs. gestión de inventarios, MTO, PyMEs, algoritmos genéticos",
            "Fleet scheduling and vehicle routing using genetic algorithms. Heuristic methods for fleet scheduling and vehicle routing problems under dynamic demand. fleet scheduling, vehicle routing, GA",
            "Telemedicina y monitoreo de insuficiencia cardíaca. Evaluación de sistemas de telemedicina para el seguimiento de pacientes con insuficiencia cardíaca. telemedicina, insuficiencia cardíaca, monitoreo",
            "Optimization of production planning in manufacturing systems. Mathematical models for production planning, capacity constraints, and inventory replenishment. production planning, optimization, manufacturing"
        ]
    })


@pytest.fixture
def mock_scopus_csv_bytes():
    """Returns UTF-8 CSV bytes with Scopus signature columns."""
    csv_text = (
        '"Authors","Title","Year","Source title","DOI","Abstract","Author Keywords","EID"\n'
        '"Zhang Q.","Vehicle Routing in SMEs","2022","Trans Res B","10.1016/j.trb.2022.03.004",'
        '"This paper investigates VRPTW in manufacturing SMEs.","Vehicle routing; Time windows","2-s2.0-85127889612"\n'
        '"Fadila U.","GVNS Algorithm for CVRPTW","2022","AIP Conf","10.1063/5.0111257",'
        '"CVRPTW is solved using General Variable Neighborhood Search.","GVNS; VNS","2-s2.0-85142300918"\n'
    )
    return csv_text.encode('utf-8')


@pytest.fixture
def mock_wos_txt_bytes():
    """Returns UTF-8-SIG tab-separated TXT bytes with Web of Science signature columns."""
    txt_text = (
        "PT\tAU\tTI\tSO\tDE\tAB\tPY\tDI\tUT\n"
        "J\tSaksuriya, P\tHybrid Heuristic for VRPTW\tAPPL SCI\tvehicle routing; time windows\t"
        "This work involves a heuristic for VRPTW.\t2022\t10.3390/app12136486\tWOS:000824022200001\n"
    )
    return txt_text.encode('utf-8-sig')


@pytest.fixture
def mock_utf8_sig_csv_bytes():
    """Returns UTF-8 file with Byte Order Mark (BOM)."""
    csv_text = "Title,Abstract,DOI,Authors,Year\nBOM Paper,Abstract with BOM,10.1000/bom,BOM Author,2024\n"
    return csv_text.encode('utf-8-sig')


@pytest.fixture
def mock_latin1_csv_bytes():
    """Returns Latin-1 encoded CSV bytes with Spanish accents and diacritics."""
    latin1_text = (
        "Title;Abstract;DOI;Authors;Year\n"
        "Optimización de la cadena de suministro en PYMES;Gestión de inventarios y producción Make-To-Order en metalmecánica;10.1000/lat1;Pérez & Gómez;2023\n"
    )
    return latin1_text.encode('latin-1')


@pytest.fixture
def mock_cp1252_csv_bytes():
    """Returns CP1252 encoded CSV bytes with special characters."""
    cp1252_text = (
        "Title,Abstract,DOI,Authors,Year\n"
        "Diseño de modelos logísticos,Evaluación y comprobación empírica en industrias,10.1000/cp1,Muñoz,2022\n"
    )
    return cp1252_text.encode('cp1252')


@pytest.fixture
def mock_ebsco_csv_bytes():
    """Returns CSV bytes with EBSCO signature columns."""
    ebsco_text = (
        "Accession Number,Title,Abstract,Author Keywords,Authors,Year\n"
        "AN12345,EBSCO Routing Study,Research on vehicle routing problems,VRP; Logistics,Smith J.,2023\n"
    )
    return ebsco_text.encode('utf-8')


@pytest.fixture
def mock_openalex_xlsx_bytes():
    """Returns BytesIO stream of a mock OpenAlex XLSX file."""
    df = pd.DataFrame({
        'title': ['OpenAlex Paper 1'],
        'abstract': ['OpenAlex abstract content'],
        'author': ['OpenAlex Author'],
        'year': ['2023'],
        'doi': ['https://doi.org/10.1000/oa1'],
        'open access': ['True'],
        'cited by': [15],
        'topic': ['Supply Chain'],
        'concept': ['Optimization'],
        'subfield': ['Industrial Engineering'],
        'domain': ['Engineering'],
        'keyword': ['VRP, Inventory']
    })
    bio = io.BytesIO()
    with pd.ExcelWriter(bio, engine='openpyxl') as writer:
        df.to_excel(writer, index=False)
    bio.seek(0)
    return bio.getvalue()


@pytest.fixture
def mock_gpu_oom():
    """Fixture returning CUDA OutOfMemoryError class for testing fallback exception handlers."""
    return torch.cuda.OutOfMemoryError


@pytest.fixture
def mock_biencoder_model():
    """Mock SentenceTransformer bi-encoder model."""
    model = MagicMock()
    model.encode.return_value = np.random.randn(8, 768)
    return model


@pytest.fixture
def mock_crossencoder_model():
    """Mock CrossEncoder model."""
    model = MagicMock()
    model.predict.return_value = np.array([1.5, -0.5, 3.2, 0.1, -1.2, 2.0, 0.8, -0.1])
    return model


@pytest.fixture
def sample_results_df():
    """Provides a synthetic 10-row results DataFrame with full pipeline metadata."""
    data = []
    for i in range(1, 11):
        data.append({
            'Rank': i,
            'Title': f'Study on Optimization Algorithm Variant {i}',
            'Authors': f'Author, A. {i}; Smith, B.',
            'Year': '2024',
            'Abstract': f'This is a comprehensive abstract describing empirical results for algorithm variant {i}.',
            'DOI': f'10.1016/j.ijpe.2024.10000{i}',
            'Source': 'Scopus_Gold.csv',
            'Score_Definitivo_CE': float(5.0 - i * 0.4),
            'Relevancia_Absoluta (%)': round(float(95.0 - i * 5.0), 1),
            'Match_Score (%)': round(float(100.0 - i * 8.0), 1),
            'PDF_Gratis': 'https://example.org/pdf/paper.pdf' if i % 2 == 0 else 'No disponible',
            'Atrapado_Por': '🟢 AMBOS' if i % 2 == 0 else '🟠 BM25',
            'Términos_Match': 'optimization, algorithm',
            'corpus_text': f'study on optimization algorithm variant {i} abstract description',
            'all_keywords': 'optimization, algorithm, inventory'
        })
    return pd.DataFrame(data)


@pytest.fixture
def sample_metadata_dict():
    """Provides a sample metadata dictionary matching pipeline run outputs."""
    return {
        'thesis_target': 'Inventory optimization in manufacturing SMEs using ALNS',
        'modelo_biencoder': 'sentence-transformers/all-mpnet-base-v2',
        'modelo_ranking': 'cross-encoder/ms-marco-MiniLM-L-6-v2',
        'top_k_retrieval': 100,
        'total_raw_rows': 500,
        'duplicados': 50,
        'sin_abstract': 20,
        'len_master': 430,
        'len_pool': 150,
        'len_final': 10,
        'pdfs_gratis_count': 5,
        't_etl': 0.5,
        't_bm25': 0.2,
        't_encode': 1.1,
        't_ce_total': 1.3,
        'uploaded_files': ['Scopus_Gold.csv', 'WoS_Gold.txt']
    }


@pytest.fixture(autouse=True)
def mock_sentence_transformers(monkeypatch):
    """Automatically mocks SentenceTransformer and CrossEncoder to avoid HF hub network calls in unit tests."""
    class DummyBiEncoder:
        def __init__(self, *args, **kwargs): pass
        def to(self, device): return self
        def cpu(self): return self
        def encode(self, sentences, convert_to_tensor=False, batch_size=32, **kwargs):
            if isinstance(sentences, str):
                mat = np.random.randn(1, 768).astype(np.float32)
                return torch.tensor(mat) if convert_to_tensor else mat
            n = len(sentences)
            mat = np.random.randn(n, 768).astype(np.float32)
            return torch.tensor(mat) if convert_to_tensor else mat

    class DummyCrossEncoder:
        def __init__(self, *args, **kwargs): pass
        def predict(self, pairs, batch_size=32, **kwargs):
            n = len(pairs)
            return np.linspace(4.5, 0.5, n).astype(np.float32)

    try:
        import sentence_transformers
        monkeypatch.setattr(sentence_transformers, 'SentenceTransformer', DummyBiEncoder)
        monkeypatch.setattr(sentence_transformers, 'CrossEncoder', DummyCrossEncoder)
        import sys
        if 'sentence_transformers' in sys.modules:
            monkeypatch.setattr(sys.modules['sentence_transformers'], 'SentenceTransformer', DummyBiEncoder)
            monkeypatch.setattr(sys.modules['sentence_transformers'], 'CrossEncoder', DummyCrossEncoder)
    except ImportError:
        pass


@pytest.fixture
def mock_unpaywall_api(monkeypatch):
    """Mocks Unpaywall API HTTP requests."""
    def mock_get(*args, **kwargs):
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {
            'is_oa': True,
            'best_oa_location': {'url_for_pdf': 'https://example.org/oa_paper.pdf'}
        }
        return mock_resp
    monkeypatch.setattr('requests.Session.get', mock_get)





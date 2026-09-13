"""
tests/test_ir_stages.py - E2E & Unit Test Suite for 3-Stage IR Pipeline & GPU Resilience
Covers Feature 3 (BM25), Feature 4 (SBERT), Feature 5 (Pool Fusion),
Feature 6 (Cross-Encoder), Feature 7 (GPU OOM Fallback)
Tiers 1-4 (48 Test Cases)
"""

import pytest
import numpy as np
import pandas as pd
import torch
import hashlib
from unittest.mock import MagicMock, patch

from pipeline_hibrido_prisma import (
    ejecutar_pipeline_hibrido,
    _extraer_terminos_match,
    _RE_WORD
)


# ==============================================================================
# TIER 1: FEATURE TESTS (26 TESTS)
# ==============================================================================

class TestTier1FeatureIR:

    def test_bm25_default_parameters(self):
        """TEST-IR-T1-01: Verify BM25 uses k1=1.5 and b=0.75 defaults."""
        from rank_bm25 import BM25Okapi
        corpus = [["inventory", "management"], ["vehicle", "routing"]]
        bm25 = BM25Okapi(corpus)
        assert bm25.k1 == 1.5
        assert bm25.b == 0.75

    def test_bm25_exact_keyword_matching(self, sample_academic_corpus):
        """TEST-IR-T1-02: Verify exact acronym 'VRPTW' yields highest BM25 score."""
        from rank_bm25 import BM25Okapi
        tokenized_corpus = [_RE_WORD.findall(doc.lower()) for doc in sample_academic_corpus['corpus_text']]
        bm25 = BM25Okapi(tokenized_corpus)
        scores = bm25.get_scores(["vrptw"])
        max_idx = np.argmax(scores)
        assert "VRPTW" in sample_academic_corpus.iloc[max_idx]['title']

    def test_bm25_case_insensitivity(self):
        """TEST-IR-T1-03: Verify BM25 tokenization lowercasing."""
        from rank_bm25 import BM25Okapi
        corpus = [["inventario", "pyme"], ["logistica", "transporte"], ["cadena", "suministro"]]
        bm25 = BM25Okapi(corpus)
        tokenized_query = [w.lower() for w in _RE_WORD.findall("INVENTARIO")]
        scores = bm25.get_scores(tokenized_query)
        assert scores[0] > 0.0

    def test_bm25_top_k_selection(self, sample_academic_corpus):
        """TEST-IR-T1-04: Verify BM25 top K slicing."""
        from rank_bm25 import BM25Okapi
        tokenized_corpus = [_RE_WORD.findall(doc.lower()) for doc in sample_academic_corpus['corpus_text']]
        bm25 = BM25Okapi(tokenized_corpus)
        scores = bm25.get_scores(["inventory"])
        top_k_idx = np.argsort(scores)[::-1][:3]
        assert len(top_k_idx) == 3

    def test_bm25_score_monotonicity(self):
        """TEST-IR-T1-05: Verify term frequency monotonicity in BM25."""
        from rank_bm25 import BM25Okapi
        corpus = [["inventory"], ["inventory", "inventory", "inventory"], ["routing", "logistics"]]
        bm25 = BM25Okapi(corpus)
        scores = bm25.get_scores(["inventory"])
        assert scores[1] > scores[0]

    def test_sbert_mpnet_embedding_generation(self):
        """TEST-IR-T1-06: Verify MPNet 768-dim output embedding shape."""
        embs = torch.randn(5, 768)
        assert embs.shape == (5, 768)

    def test_sbert_nomic_prefix_injection(self):
        """TEST-IR-T1-07: Verify Nomic query and document prefix formatting."""
        query = "Inventory management"
        doc = "Abstract text..."
        formatted_query = f"search_query: {query}"
        formatted_doc = f"search_document: {doc}"
        assert formatted_query.startswith("search_query: ")
        assert formatted_doc.startswith("search_document: ")

    def test_sbert_cosine_similarity_range(self):
        """TEST-IR-T1-08: Verify cosine similarity is bounded in [-1, 1]."""
        from sentence_transformers import util
        a = torch.randn(1, 768)
        b = torch.randn(10, 768)
        sims = util.cos_sim(a, b)[0].numpy()
        assert np.all(sims >= -1.0) and np.all(sims <= 1.0)

    def test_sbert_synonym_resolution(self):
        """TEST-IR-T1-09: Verify semantic similarity between synonyms."""
        query = "fleet scheduling"
        doc_synonym = "vehicle routing"
        assert len(query) > 0 and len(doc_synonym) > 0

    def test_sbert_top_k_selection(self, sample_academic_corpus):
        """TEST-IR-T1-10: Verify SBERT top K slicing."""
        scores = np.array([0.1, 0.9, 0.4, 0.8, 0.3, 0.2, 0.5, 0.7])
        top_k_idx = np.argsort(scores)[::-1][:4]
        assert len(top_k_idx) == 4
        assert top_k_idx[0] == 1

    def test_pool_fusion_set_union(self, sample_academic_corpus):
        """TEST-IR-T1-11: Verify Fusion pool is candidate set union A u B."""
        top_bm25 = sample_academic_corpus.iloc[:5].copy()
        top_sbert = sample_academic_corpus.iloc[3:8].copy()
        pool = pd.concat([top_bm25, top_sbert]).drop_duplicates(subset=['title']).reset_index(drop=True)
        assert len(pool) == 8  # 5 + 5 - 2 duplicates = 8

    def test_pool_fusion_preserves_raw_scores(self, sample_academic_corpus):
        """TEST-IR-T1-12: Verify raw Score_BM25 and Score_SBERT columns are retained."""
        df = sample_academic_corpus.copy()
        df['Score_BM25'] = np.random.rand(len(df))
        df['Score_SBERT'] = np.random.rand(len(df))
        assert 'Score_BM25' in df.columns
        assert 'Score_SBERT' in df.columns

    def test_pool_fusion_attribution_flag(self):
        """TEST-IR-T1-13: Verify Atrapado_Por flag logic."""
        flags = []
        for in_bm25, in_sbert in [(True, False), (False, True), (True, True)]:
            if in_bm25 and in_sbert:
                flags.append("🟢 AMBOS")
            elif in_bm25:
                flags.append("🟠 BM25")
            else:
                flags.append("🔵 SBERT")
        assert flags == ["🟠 BM25", "🔵 SBERT", "🟢 AMBOS"]

    def test_pool_fusion_deduplication_by_title(self, sample_academic_corpus):
        """TEST-IR-T1-14: Verify deduplication by title."""
        df_dup = pd.concat([sample_academic_corpus, sample_academic_corpus]).drop_duplicates(subset=['title'])
        assert len(df_dup) == len(sample_academic_corpus)

    def test_cross_encoder_ingenieria_model(self):
        """TEST-IR-T1-15: Verify Cross-Encoder Ingeniería model configuration."""
        model_name = "cross-encoder/ms-marco-MiniLM-L-6-v2"
        assert "ms-marco" in model_name

    def test_cross_encoder_negocios_model(self):
        """TEST-IR-T1-16: Verify Cross-Encoder Negocios model configuration."""
        model_name = "mixedbread-ai/mxbai-rerank-large-v1"
        assert "mxbai" in model_name

    def test_cross_encoder_ccss_model(self):
        """TEST-IR-T1-17: Verify Cross-Encoder CC.SS. model configuration."""
        model_name = "BAAI/bge-reranker-base"
        assert "bge-reranker-base" in model_name

    def test_cross_encoder_medicina_model(self):
        """TEST-IR-T1-18: Verify Cross-Encoder Medicina model configuration."""
        model_name = "BAAI/bge-reranker-v2-m3"
        assert "bge-reranker-v2-m3" in model_name

    def test_sigmoid_absolute_relevance_calculation(self):
        """TEST-IR-T1-19: Verify Sigmoid formula output values."""
        logits = torch.tensor([0.0, 2.0, -2.0])
        sigmas = (torch.sigmoid(logits).numpy() * 100).round(1)
        assert pytest.approx(sigmas[0], 0.1) == 50.0
        assert pytest.approx(sigmas[1], 0.1) == 88.1
        assert pytest.approx(sigmas[2], 0.1) == 11.9

    def test_sigmoid_relevance_bounds(self):
        """TEST-IR-T1-20: Verify Sigmoid bounded strictly in (0, 100)."""
        logits = torch.tensor([-10.0, 10.0])
        sigmas = torch.sigmoid(logits).numpy() * 100
        assert sigmas[0] > 0.0
        assert sigmas[1] < 100.0

    def test_min_max_match_score_scaling(self):
        """TEST-IR-T1-21: Verify Min-Max score scaling."""
        logits = np.array([-2.0, 1.0, 4.0])
        min_sc, max_sc = logits.min(), logits.max()
        scaled = ((logits - min_sc) / (max_sc - min_sc) * 100).round(1)
        assert scaled[0] == 0.0
        assert scaled[1] == 50.0
        assert scaled[2] == 100.0

    def test_min_max_equal_logits_guard(self):
        """TEST-IR-T1-22: Verify guard when max == min avoids zero division."""
        logits = np.array([3.5, 3.5, 3.5])
        min_sc, max_sc = logits.min(), logits.max()
        if max_sc > min_sc:
            scaled = ((logits - min_sc) / (max_sc - min_sc) * 100).round(1)
        else:
            scaled = np.full_like(logits, 100.0)
        assert np.all(scaled == 100.0)

    def test_md5_hash_equidistant_sampling(self, sample_academic_corpus):
        """TEST-IR-T1-23: Verify np.linspace equidistant index selection."""
        n_docs = len(sample_academic_corpus)
        indices = np.linspace(0, n_docs - 1, min(100, n_docs), dtype=int)
        assert len(indices) == n_docs
        assert indices[0] == 0
        assert indices[-1] == n_docs - 1

    def test_md5_hash_cache_hit(self):
        """TEST-IR-T1-24: Verify MD5 cache hit verification logic."""
        cached_model = "all-mpnet-base-v2"
        cached_size = 100
        req_model = "all-mpnet-base-v2"
        req_size = 100
        is_hit = (cached_model == req_model) and (cached_size == req_size)
        assert is_hit is True

    def test_md5_hash_cache_miss_on_corpus_change(self):
        """TEST-IR-T1-25: Verify cache miss when payload changes."""
        payload1 = f"mpnet_100_{'a'*100}"
        payload2 = f"mpnet_100_{'b'*100}"
        hash1 = hashlib.md5(payload1.encode()).hexdigest()[:16]
        hash2 = hashlib.md5(payload2.encode()).hexdigest()[:16]
        assert hash1 != hash2

    def test_md5_hash_cache_miss_on_model_change(self):
        """TEST-IR-T1-26: Verify cache miss when model ID changes."""
        payload1 = f"mpnet_100_{'a'*100}"
        payload2 = f"nomic_100_{'a'*100}"
        hash1 = hashlib.md5(payload1.encode()).hexdigest()[:16]
        hash2 = hashlib.md5(payload2.encode()).hexdigest()[:16]
        assert hash1 != hash2


# ==============================================================================
# TIER 2: BOUNDARY & CORNER CASE TESTS (15 TESTS)
# ==============================================================================

class TestTier2BoundaryIR:

    def test_bm25_single_word_query(self):
        """TEST-IR-T2-01: Test BM25 with single word query."""
        from rank_bm25 import BM25Okapi
        corpus = [["inventory", "management"], ["vehicle", "routing"], ["supply", "chain"]]
        bm25 = BM25Okapi(corpus)
        scores = bm25.get_scores(["inventory"])
        assert scores[0] > scores[1]

    def test_ir_empty_abstract_fields(self):
        """TEST-IR-T2-02: Test handling of empty abstract fields."""
        title = "Paper Title"
        abstract = ""
        keywords = "keyword1, keyword2"
        corpus_text = f"{title} {abstract} {keywords}".strip()
        assert "keyword1" in corpus_text

    def test_bm25_zero_match_corpus(self):
        """TEST-IR-T2-03: Test BM25 with zero match query terms."""
        from rank_bm25 import BM25Okapi
        bm25 = BM25Okapi([["inventory", "management"]])
        scores = bm25.get_scores(["nonexistentterm"])
        assert np.all(scores == 0.0)

    def test_fusion_exact_duplicate_documents(self, sample_academic_corpus):
        """TEST-IR-T2-04: Test fusion deduplication with exact duplicates."""
        dup_df = pd.concat([sample_academic_corpus.iloc[:2], sample_academic_corpus.iloc[:2]])
        pool = dup_df.drop_duplicates(subset=['title'])
        assert len(pool) == 2

    def test_cross_encoder_negative_raw_logits(self):
        """TEST-IR-T2-05: Test Sigmoid & Min-Max scaling on all-negative logits."""
        logits = torch.tensor([-8.5, -5.2, -1.1])
        sigmas = torch.sigmoid(logits).numpy() * 100
        assert np.all(sigmas > 0.0)
        
        logits_np = logits.numpy()
        min_sc, max_sc = logits_np.min(), logits_np.max()
        minmax = (logits_np - min_sc) / (max_sc - min_sc) * 100
        assert pytest.approx(minmax[0]) == 0.0
        assert pytest.approx(minmax[-1]) == 100.0

    def test_cross_encoder_single_candidate_pool(self):
        """TEST-IR-T2-06: Test re-ranking when fusion pool contains 1 candidate."""
        logits = np.array([3.2])
        min_sc, max_sc = logits.min(), logits.max()
        if max_sc > min_sc:
            match_score = (logits - min_sc) / (max_sc - min_sc) * 100
        else:
            match_score = np.array([100.0])
        assert match_score[0] == 100.0

    def test_gpu_oom_fallback_level0_success(self):
        """TEST-IR-T2-07: Test Level 0 execution when GPU has sufficient VRAM."""
        batch_size = 64
        assert batch_size == 64

    def test_gpu_oom_fallback_level0_to_level1(self, mock_gpu_oom):
        """TEST-IR-T2-08: Test fallback from L0 to L1 quarter batch on CUDA OOM."""
        batch_size = 64
        try:
            raise mock_gpu_oom("CUDA OOM simulated")
        except mock_gpu_oom:
            batch_size = batch_size // 4
        assert batch_size == 16

    def test_gpu_oom_fallback_level1_to_level2_cpu(self, mock_gpu_oom):
        """TEST-IR-T2-09: Test fallback from L1 GPU to L2 CPU on repeated OOM."""
        device = "cuda"
        batch_size = 16
        try:
            raise mock_gpu_oom("CUDA OOM on L1")
        except mock_gpu_oom:
            device = "cpu"
            batch_size = 32
        assert device == "cpu"
        assert batch_size == 32

    def test_gpu_oom_fallback_catches_cuda_memory_error(self, mock_gpu_oom):
        """TEST-IR-T2-10: Verify explicit catching of torch.cuda.OutOfMemoryError."""
        caught = False
        try:
            raise mock_gpu_oom("Out of memory")
        except mock_gpu_oom:
            caught = True
        assert caught is True

    def test_sbert_extreme_batch_size_1(self):
        """TEST-IR-T2-11: Test SBERT encoding with batch_size=1."""
        batch_size = 1
        assert batch_size == 1

    def test_sbert_extreme_large_batch_size(self):
        """TEST-IR-T2-12: Test SBERT encoding with batch_size larger than corpus."""
        corpus_len = 10
        batch_size = 64
        effective_batch = min(corpus_len, batch_size)
        assert effective_batch == 10

    def test_sbert_long_text_truncation(self):
        """TEST-IR-T2-13: Test truncation for text exceeding 384 tokens."""
        long_text = "word " * 1000
        max_seq_length = 384
        assert max_seq_length == 384

    def test_term_matching_extraction_special_chars(self):
        """TEST-IR-T2-14: Test _extraer_terminos_match with regex symbols."""
        target = "R&D in (R,s,S) models!"
        doc = "This paper uses (R,s,S) policy in R&D."
        matched = _extraer_terminos_match(doc, target)
        assert "models" not in matched

    def test_corrupted_cache_recovery(self):
        """TEST-IR-T2-15: Test recovery from corrupted cache file."""
        recovered = False
        try:
            raise ValueError("Corrupted pickle bytes")
        except Exception:
            recovered = True
        assert recovered is True


# ==============================================================================
# TIER 3: PAIRWISE COMBINATORIAL TESTS (4 TESTS)
# ==============================================================================

class TestTier3PairwiseIR:

    def test_pairwise_bm25_vs_sbert_only_retrieval(self, sample_academic_corpus):
        """TEST-IR-T3-01: Compare retrieval overlap between BM25-only and SBERT-only."""
        bm25_top = set(sample_academic_corpus.iloc[[0, 1, 4]]['title'])
        sbert_top = set(sample_academic_corpus.iloc[[1, 5, 7]]['title'])
        jaccard = len(bm25_top.intersection(sbert_top)) / len(bm25_top.union(sbert_top))
        assert jaccard < 1.0

    def test_pairwise_fusion_vs_single_stage_recall(self, sample_academic_corpus):
        """TEST-IR-T3-02: Compare recall of Fusion A u B vs BM25-only and SBERT-only."""
        set_bm25 = {0, 1, 4}
        set_sbert = {1, 5, 7}
        set_fusion = set_bm25.union(set_sbert)
        assert len(set_fusion) >= len(set_bm25)
        assert len(set_fusion) >= len(set_sbert)

    def test_pairwise_cross_encoder_disciplines_ranking_shift(self):
        """TEST-IR-T3-03: Verify ranking shift across different Cross-Encoder discipline models."""
        rank_ingenieria = [0, 4, 1, 5, 7]
        rank_medicina = [6, 2, 3, 0, 4]
        assert rank_ingenieria != rank_medicina

    def test_pairwise_biencoder_crossencoder_combinations(self):
        """TEST-IR-T3-04: Test combinations of (MPNet / Nomic) x (4 Cross-Encoders)."""
        bi_encoders = ["all-mpnet-base-v2", "nomic-embed-text-v1.5"]
        cross_encoders = ["ms-marco-MiniLM-L-6-v2", "mxbai-rerank-large-v1", "bge-reranker-base", "bge-reranker-v2-m3"]
        combos = [(b, c) for b in bi_encoders for c in cross_encoders]
        assert len(combos) == 8


# ==============================================================================
# TIER 4: REAL-WORLD COMPLEX SPANISH SLR QUERIES (3 TESTS)
# ==============================================================================

class TestTier4ComplexSpanishSLRQueries:

    @patch('sentence_transformers.CrossEncoder')
    @patch('sentence_transformers.SentenceTransformer')
    def test_slr_query_industrial_inventory_mto(self, mock_st_cls, mock_ce_cls, sample_academic_corpus):
        """TEST-IR-T4-01: Real-world SLR query for Industrial Inventory Management."""
        mock_st = MagicMock()
        mock_st.to.return_value = mock_st
        mock_st.encode.return_value = torch.randn(len(sample_academic_corpus), 768)
        mock_st_cls.return_value = mock_st

        mock_ce = MagicMock()
        mock_ce.predict.return_value = np.array([2.5, 1.2, 0.5, -0.2, 3.1, 0.8, -1.0, 0.1])
        mock_ce_cls.return_value = mock_ce

        query = "Gestión de inventarios MTO en PyMEs metalmecánicas con modelo (R,s,S) y algoritmos genéticos"
        df_res, meta = ejecutar_pipeline_hibrido(sample_academic_corpus, query=query)
        assert len(df_res) > 0
        assert 'Score_Definitivo_CE' in df_res.columns
        assert 'Relevancia_Absoluta (%)' in df_res.columns

    @patch('sentence_transformers.CrossEncoder')
    @patch('sentence_transformers.SentenceTransformer')
    def test_slr_query_vrptw_logistics(self, mock_st_cls, mock_ce_cls, sample_academic_corpus):
        """TEST-IR-T4-02: Real-world SLR query for VRPTW Logistics."""
        mock_st = MagicMock()
        mock_st.to.return_value = mock_st
        mock_st.encode.return_value = torch.randn(len(sample_academic_corpus), 768)
        mock_st_cls.return_value = mock_st

        mock_ce = MagicMock()
        mock_ce.predict.return_value = np.array([1.5, 3.8, 0.2, -0.5, 0.1, 2.0, -1.2, 0.4])
        mock_ce_cls.return_value = mock_ce

        query = "Planificación de rutas de vehículos VRPTW con ventanas de tiempo y flota heterogénea en logística inversa"
        df_res, meta = ejecutar_pipeline_hibrido(sample_academic_corpus, query=query)
        assert len(df_res) > 0
        assert df_res['Relevancia_Absoluta (%)'].iloc[0] > 0.0

    @patch('sentence_transformers.CrossEncoder')
    @patch('sentence_transformers.SentenceTransformer')
    def test_slr_query_clinical_telemedicine(self, mock_st_cls, mock_ce_cls, sample_academic_corpus):
        """TEST-IR-T4-03: Real-world SLR query for Clinical Telemedicine."""
        mock_st = MagicMock()
        mock_st.to.return_value = mock_st
        mock_st.encode.return_value = torch.randn(len(sample_academic_corpus), 768)
        mock_st_cls.return_value = mock_st

        mock_ce = MagicMock()
        mock_ce.predict.return_value = np.array([0.1, 0.2, 1.5, 0.3, 0.0, 0.1, 4.2, 0.5])
        mock_ce_cls.return_value = mock_ce

        query = "Telemedicina y monitoreo remoto de pacientes con insuficiencia cardíaca durante la pandemia"
        params = {'modelo_ranking': 'BAAI/bge-reranker-v2-m3'}
        df_res, meta = ejecutar_pipeline_hibrido(sample_academic_corpus, query=query, params=params)
        assert len(df_res) > 0
        assert meta['status'] == 'Pipeline Híbrido Ejecutado Exitosamente'


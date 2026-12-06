# Test UI generation and parameter resolution
import sys

def resolve_parameters(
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
    mostrar_diagrama_prisma
):
    # 1. Resolver Modelos
    if "Ingeniería" in perfil_disciplina:
        modelo_biencoder = "all-mpnet-base-v2 (ESTÁNDAR | 384 tokens | Máxima Estabilidad)"
        modelo_ranking = "cross-encoder/ms-marco-MiniLM-L-6-v2 (~2s | INGENIERÍA | Algoritmos y Operaciones Exactas)"
    elif "Negocios" in perfil_disciplina:
        modelo_biencoder = "all-mpnet-base-v2 (ESTÁNDAR | 384 tokens | Máxima Estabilidad)"
        modelo_ranking = "mixedbread-ai/mxbai-rerank-large-v1 (~20s | NEGOCIOS | Administración y Mercado)"
    elif "Ciencias Sociales" in perfil_disciplina:
        modelo_biencoder = "all-mpnet-base-v2 (ESTÁNDAR | 384 tokens | Máxima Estabilidad)"
        modelo_ranking = "BAAI/bge-reranker-base (~15s | CIENCIAS SOCIALES | Letras y Conceptos)"
    elif "Medicina" in perfil_disciplina:
        modelo_biencoder = "nomic-ai/nomic-embed-text-v1.5 (CONTEXTO EXTENDIDO | 8192 tokens | Abstracts Largos)"
        modelo_ranking = "BAAI/bge-reranker-v2-m3 (~30s | MEDICINA | Abstracción Clínica)"
    else:
        modelo_biencoder = manual_biencoder
        modelo_ranking = manual_crossencoder

    # 2. Resolver Exportaciones
    if "Tesis Completa" in perfil_exportacion:
        exportar_excel = True
        exportar_csv = False
        agregar_hoja_metadata = True
        agregar_hoja_screening = True
        exportar_bibtex = False
        exportar_ris = False
        exportar_asreview = False
        exportar_seed_pack = False
    elif "Revisión Sistemática" in perfil_exportacion:
        exportar_excel = True
        exportar_csv = False
        agregar_hoja_metadata = True
        agregar_hoja_screening = True
        exportar_bibtex = False
        exportar_ris = False
        exportar_asreview = False
        exportar_seed_pack = False
        mostrar_diagrama_prisma = True
    elif "Gestores Bibliográficos" in perfil_exportacion:
        exportar_excel = True
        exportar_csv = False
        agregar_hoja_metadata = True
        agregar_hoja_screening = True
        exportar_bibtex = True
        exportar_ris = True
        exportar_asreview = False
        exportar_seed_pack = False
    elif "Active Learning" in perfil_exportacion:
        exportar_excel = True
        exportar_csv = False
        agregar_hoja_metadata = True
        agregar_hoja_screening = True
        exportar_bibtex = False
        exportar_ris = False
        exportar_asreview = True
        exportar_seed_pack = True
    elif "Básico Rápido" in perfil_exportacion:
        exportar_excel = True
        exportar_csv = False
        agregar_hoja_metadata = False
        agregar_hoja_screening = False
        exportar_bibtex = False
        exportar_ris = False
        exportar_asreview = False
        exportar_seed_pack = False
    else:
        exportar_excel = manual_excel
        exportar_csv = manual_csv
        agregar_hoja_metadata = manual_metadata
        agregar_hoja_screening = manual_screening
        exportar_bibtex = manual_bibtex
        exportar_ris = manual_ris
        exportar_asreview = manual_asreview
        exportar_seed_pack = manual_seed_pack

    biencoder_id = modelo_biencoder.split(" ")[0]
    crossencoder_id = modelo_ranking.split(" ")[0]

    return {
        "modelo_biencoder": modelo_biencoder,
        "modelo_ranking": modelo_ranking,
        "biencoder_id": biencoder_id,
        "crossencoder_id": crossencoder_id,
        "exportar_excel": exportar_excel,
        "exportar_csv": exportar_csv,
        "agregar_hoja_metadata": agregar_hoja_metadata,
        "agregar_hoja_screening": agregar_hoja_screening,
        "exportar_bibtex": exportar_bibtex,
        "exportar_ris": exportar_ris,
        "exportar_asreview": exportar_asreview,
        "exportar_seed_pack": exportar_seed_pack,
        "mostrar_diagrama_prisma": mostrar_diagrama_prisma
    }

# Test standard profile
res = resolve_parameters(
    perfil_disciplina="⚙️ Ingeniería y Operaciones (ms-marco + MPNet)",
    top_k_retrieval=100,
    manual_biencoder="",
    manual_crossencoder="",
    perfil_exportacion="📦 Tesis Completa (Excel + Metadata + Hoja Screening Manual PRISMA)",
    export_top_n="Todo",
    manual_excel=False, manual_csv=False, manual_metadata=False, manual_screening=False,
    manual_bibtex=False, manual_ris=False, manual_asreview=False, manual_seed_pack=False,
    mostrar_diagrama_prisma=False
)
print("Standard Engineering Test:", res)
assert res["biencoder_id"] == "all-mpnet-base-v2"
assert res["crossencoder_id"] == "cross-encoder/ms-marco-MiniLM-L-6-v2"
assert res["exportar_excel"] is True
assert res["agregar_hoja_screening"] is True

print("ALL TESTS PASSED SUCCESSFULLY!")

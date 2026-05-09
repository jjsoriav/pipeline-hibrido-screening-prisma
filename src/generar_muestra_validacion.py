import pandas as pd
import json
import os

def extraer_muestra_ciega():
    """
    Extrae una muestra aleatoria reproducible de 10 'Falsos Positivos' 
    (artículos no pertenecientes al Gold Standard) del Top 50 de resultados 
    del pipeline híbrido RAG (BM25 + SBERT + Cross-Encoder).
    """
    # Ruta al archivo de resultados exportado por el estudio de ablación
    # Se debe ajustar la ruta según la ubicación local del archivo
    excel_path = '../data/ABLACION_VRPTW_GoldStandard_2026-04-19_2224.xlsx'
    
    if not os.path.exists(excel_path):
        print(f"Error: No se encontró el archivo en {excel_path}")
        return

    print("Cargando resultados de la variante 'Completo'...")
    df_completo = pd.read_excel(excel_path, sheet_name='Completo')
    
    # 1. Aislamiento del Top 50
    top50 = df_completo.head(50)
    
    # 2. Filtro de Falsos Positivos (excluir verdaderos positivos del Gold Standard)
    fps = top50[~top50['is_gs'].astype(bool)]
    
    # 3. Muestreo estocástico reproducible
    # random_state=42 garantiza que cualquier auditor obtenga los mismos 10 artículos
    num_muestras = min(10, len(fps))
    sampled_fps = fps.sample(n=num_muestras, random_state=42)
    
    print(f"\nSe extrajeron {num_muestras} artículos para validación ciega.")
    
    # Formateo de salida
    out = []
    for idx, row in sampled_fps.iterrows():
        out.append({
            'Rank': int(row.get('Rank', 0)),
            'Title': str(row.get('title', '')).strip(),
            'Year': str(row.get('year', '')).strip(),
            'DOI': str(row.get('doi', '')).strip(),
            'Captured_By': str(row.get('Atrapado_Por', '')).strip(),
            'Relevance_CE': float(row.get('Relevancia_Absoluta_Pct', 0.0))
        })
        
    print("\nResultados de la Extracción:")
    print(json.dumps(out, indent=2, ensure_ascii=False))
    
    # Opcional: Exportar a un Excel limpio para el evaluador (sin métricas de IA)
    eval_df = sampled_fps[['title', 'abstract', 'all_keywords', 'year', 'doi']].copy()
    eval_df.to_excel('../data/Muestra_Validacion_Ciega.xlsx', index=False)
    print("\nArchivo 'Muestra_Validacion_Ciega.xlsx' generado con éxito para el evaluador externo.")

if __name__ == '__main__':
    extraer_muestra_ciega()

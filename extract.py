import pandas as pd
import json

excel_path = r'C:\Users\jsori\Downloads\collab antecedentes\data\ABLACION_VRPTW_GoldStandard_2026-04-19_2224.xlsx'
# df_completo = pd.read_excel(excel_path, sheet_name=None)
# print(list(df_completo.keys()))
df_completo = pd.read_excel(excel_path, sheet_name='Completo')
top50 = df_completo.head(50)
fps = top50[~top50['is_gs'].astype(bool)]
sampled_fps = fps.sample(n=min(10, len(fps)), random_state=42)

out = []
for idx, row in sampled_fps.iterrows():
    out.append({
        'Rank': int(row.get('Rank', 0)),
        'Title': str(row.get('title', '')).strip(),
        'Abstract': str(row.get('abstract', '')).strip(),
        'Keywords': str(row.get('all_keywords', '')).strip(),
        'Year': str(row.get('year', '')).strip(),
        'DOI': str(row.get('doi', '')).strip(),
        'Captured_By': str(row.get('Atrapado_Por', '')).strip(),
        'Relevance_CE': float(row.get('Relevancia_Absoluta_Pct', 0.0))
    })

with open('output.json', 'w', encoding='utf-8') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)

print("SUCCESS")

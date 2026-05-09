import pandas as pd
import json
excel_path = r'C:\Users\jsori\Downloads\collab antecedentes\data\ABLACION_VRPTW_GoldStandard_2026-04-19_2224.xlsx'
df_completo = pd.read_excel(excel_path, sheet_name='Completo')
top50 = df_completo.head(50)
fps = top50[~top50['is_gs'].astype(bool)]
sampled_fps = fps.sample(n=min(10, len(fps)), random_state=42)
out = []
for idx, row in sampled_fps.iterrows():
    out.append({
        'Rank': int(row.get('Rank', 0)),
        'Authors': str(row.get('authors', '')).strip()
    })
print(json.dumps(out, indent=2))

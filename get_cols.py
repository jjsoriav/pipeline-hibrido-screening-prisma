import pandas as pd
excel_path = r'C:\Users\jsori\Downloads\collab antecedentes\data\ABLACION_VRPTW_GoldStandard_2026-04-19_2224.xlsx'
df_completo = pd.read_excel(excel_path, sheet_name='Completo')
print(df_completo.columns.tolist())

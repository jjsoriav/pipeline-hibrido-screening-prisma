import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'c:\Users\jsori\Downloads\collab antecedentes\articulo_LACCEI_RAG_PRISMA.md'
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

fixes = [
    # Abstract EN - fix stages listing
    ('stages: BM25 Okapi (lexical retrieval), SBERT all-mpnet-base-v2 (dense semantic retrieval), and a Cross-Encoder ms-marco-MiniLM-L-6-v2 (neural re-ranking): to automate',
     'stages (BM25 Okapi for lexical retrieval, SBERT all-mpnet-base-v2 for dense semantic retrieval, and a Cross-Encoder ms-marco-MiniLM-L-6-v2 for neural re-ranking) to automate'),
    
    # Abstract ES - fix stages listing
    ('(BM25 Okapi (recuperación léxica), SBERT all-mpnet-base-v2 (recuperación semántica densa) y un Cross-Encoder ms-marco-MiniLM-L-6-v2 (re-ranking neuronal): para automatizar',
     '(BM25 Okapi para recuperación léxica, SBERT all-mpnet-base-v2 para recuperación semántica densa, y un Cross-Encoder ms-marco-MiniLM-L-6-v2 para re-ranking neuronal) para automatizar'),
    
    # Line 33 - screening definition parenthetical
    ('la fase de *screening*: donde los investigadores evalúan títulos y resúmenes para determinar la elegibilidad de cada registro: se convirtió',
     'la fase de *screening*, donde los investigadores evalúan títulos y resúmenes para determinar la elegibilidad de cada registro, se convirtió'),
    
    # Line 35 - parenthetical about LA universities
    ('los equipos de investigación con recursos limitados: como los de universidades latinoamericanas: quedan excluidos',
     'los equipos de investigación con recursos limitados, como los de universidades latinoamericanas, quedan excluidos'),
    
    # Line 37 - parenthetical about boolean method
    ('del método booleano clásico: combinaciones de operadores AND/OR sobre palabras clave exactas: que adolece',
     'del método booleano clásico (combinaciones de operadores AND/OR sobre palabras clave exactas) que adolece'),
    
    # Line 39 - parenthetical about factor convergence
    ('La convergencia de estos factores: volumen inmanejable, fatiga cognitiva, herramientas inaccesibles y limitación léxica: configuró',
     'La convergencia de estos factores (volumen inmanejable, fatiga cognitiva, herramientas inaccesibles y limitación léxica) configuró'),
    
    # Line 41 - three layers parenthetical
    ('combina las tres capas de recuperación: léxica, semántica y neuronal: en un pipeline',
     'combina las tres capas de recuperación (léxica, semántica y neuronal) en un pipeline'),
    
    # Line 128 - bi-encoder parenthetical
    ('A diferencia de SBERT: que codifica consulta y documento de forma independiente (arquitectura *bi-encoder*): el Cross-Encoder',
     'A diferencia de SBERT, que codifica consulta y documento de forma independiente (arquitectura *bi-encoder*), el Cross-Encoder'),
    
    # Line 155 - corpus_text parenthetical
    ('concatenar título y abstract: en lugar de utilizar solo el título: se fundamenta',
     'concatenar título y abstract, en lugar de utilizar solo el título, se fundamenta'),
    
    # Line 168 - asymmetric jewels
    ('penaliza matemáticamente las "joyas asimétricas": artículos que solo un canal detecta: porque',
     'penaliza matemáticamente las "joyas asimétricas" (artículos que solo un canal detecta) porque'),
    
    # Line 276 - PRISMA diagram
    ('DEDUPLICACIÓN (Regla administrativa: NO IA)',
     'DEDUPLICACIÓN (Regla administrativa, NO IA)'),
    
    # Line 281 - PRISMA diagram
    ('SCREENING POR IA (Pipeline RAG: 3 fases)',
     'SCREENING POR IA (Pipeline RAG, 3 fases)'),
    
    # Line 302 - table title
    ('MÉTRICAS DE INFORMATION RETRIEVAL (C1: PIPELINE COMPLETO)',
     'MÉTRICAS DE INFORMATION RETRIEVAL, PIPELINE COMPLETO (C1)'),
    
    # Line 317 - table title
    ('ESTUDIO DE ABLACIÓN: COMPARATIVA COMPLETA DE CONFIGURACIONES',
     'ESTUDIO DE ABLACIÓN. COMPARATIVA COMPLETA DE CONFIGURACIONES'),
    
    # Line 330 - Hallazgo 1
    ('**Hallazgo 1: BM25 es indispensable',
     '**Hallazgo 1. BM25 es indispensable'),
    
    # Line 332 - Hallazgo 2
    ('**Hallazgo 2: SBERT aporta cobertura',
     '**Hallazgo 2. SBERT aporta cobertura'),
    
    # Line 332 - alternative terminology parenthetical
    ('terminología alternativa: "fleet scheduling", "logistics dispatching", "route optimization": sinónimos conceptuales',
     'terminología alternativa ("fleet scheduling", "logistics dispatching", "route optimization"), sinónimos conceptuales'),
    
    # Line 334 - Hallazgo 3
    ('**Hallazgo 3: El Cross-Encoder es el diferenciador',
     '**Hallazgo 3. El Cross-Encoder es el diferenciador'),
    
    # Line 334 - NDCG collapse
    ('el NDCG@10 colapsa de 0.4479 a 0.1799: una reducción del 59.8%',
     'el NDCG@10 colapsa de 0.4479 a 0.1799, una reducción del 59.8%'),
    
    # Line 395 - table title
    ('JUICIO DE EXPERTO: ESCALA DE RELEVANCIA (1–5)',
     'JUICIO DE EXPERTO. ESCALA DE RELEVANCIA (1 a 5)'),
    
    # Line 410 - case limit
    ('la variante OVRP sin ventanas de tiempo: un caso límite',
     'la variante OVRP sin ventanas de tiempo, un caso límite'),

    # Fix email on Spanish header (line 21 still has old emails)
    ('jsoria@usat.edu.pe, marroyou@usat.edu.pe',
     '72624280@usat.pe, marroyo@usat.edu.pe'),
]

for old, new in fixes:
    if old in content:
        content = content.replace(old, new)
        print(f'FIXED: {old[:70]}...')
    else:
        print(f'NOT FOUND: {old[:70]}...')

with open(path, 'w', encoding='utf-8') as f:
    f.write(content)

print('\nAll context-specific fixes applied.')

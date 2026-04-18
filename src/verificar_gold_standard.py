import pandas as pd
import os
import re
import warnings

warnings.filterwarnings('ignore')

# 1. Lista de 67 títulos proporcionados como Gold Standard
TITLES_GOLD_STANDARD = [
    "Algorithms for the vehicle routing and scheduling problems with time window constraints",
    "Investigation on biomedical waste management of hospitals using cohort intelligence algorithm",
    "A Variable Neighborhood Search-Based Hybrid Multiobjective Evolutionary Algorithm for HazMat Heterogeneous Vehicle Routing Problem With Time Windows",
    "Discretization of the firefly algorithm for home care",
    "A column generation-based gossip algorithm for home healthcare routing and scheduling problems",
    "A disruption recovery model for time-dependent vehicle routing problem with time windows in delivering perishable goods",
    "A Solution for the Full-Load Collection Vehicle Routing Problem With Multiple Trips and Demands: An Application in Beijing",
    "Last Mile Delivery With Stochastic Travel Times Considering Dual Services",
    "Data-Driven Bus Route Optimization Algorithm Under Sudden Interruption of Public Transport",
    "Ride-Sharing Matching Under Travel Time Uncertainty Through Data-Driven Robust Optimization",
    "Optimizing Multi-Terminal Customized Bus Service With Mixed Fleet",
    "Quality of service objectives for vehicle routing problem with time windows",
    "Vehicle routing problem with time windows having stochastic customers demands and stochastic service times: Modelling and solution",
    "Vehicle routing with arrival time diversification",
    "Metaheuristics for solving the vehicle routing problem with the time windows and energy consumption in cold chain logistics",
    "The vehicle routing problem with load-dependent travel times for cargo bicycles",
    "A Simulation-Optimization Approach for the Management of the On-Demand Parcel Delivery in Sharing Economy",
    "A Decision Support Tool for Urban Freight Transport Planning Based on a Multi-Objective Evolutionary Algorithm",
    "A hyper-heuristic with two guidance indicators for bi-objective mixed-shift vehicle routing problem with time windows",
    "Models and algorithms for the delivery and installation routing problem",
    "Measuring and evaluating the Home Health Care Scheduling Problem with Simultaneous Pick-up and Delivery with Time Window using a Tabu Search metaheuristic solution",
    "Discrete firefly algorithm with compound neighborhoods for asymmetric multi-depot vehicle routing problem in the maintenance of farm machinery",
    "An energy-efficient green-vehicle routing problem with mixed vehicle fleet, partial battery recharging and time windows",
    "The heterogeneous vehicle routing problem with time windows and a limited number of resources",
    "A hybrid of ant colony and firefly algorithms (HAFA) for solving vehicle routing problems",
    "Algorithms for the multi-objective vehicle routing problem with hard time windows and stochastic travel time and service time",
    "A lexicographic-based two-stage algorithm for vehicle routing problem with simultaneous pickup-delivery and time window",
    "A bio-inspired approach: Firefly algorithm for Multi-Depot Vehicle Routing Problem with Time Windows",
    "Optimization of capacitated vehicle routing problem with alternative delivery, pick-up and time windows: A modified hybrid approach",
    "A Vehicle Routing Problem Model With Multiple Fuzzy Windows Based on Time-Varying Traffic Flow",
    "Dynamic Memory Memetic Algorithm for VRPPD With Multiple Arrival Time and Traffic Congestion Constraints",
    "A Simulated Annealing Algorithm for the Vehicle Routing Problem With Parcel Lockers",
    "Decomposition Based Multi-Objective Variable Neighborhood Descent Algorithm for Logistics Dispatching",
    "Adaptive Elitist Genetic Algorithm With Improved Neighbor Routing Initialization for Electric Vehicle Routing Problems",
    "The robust vehicle routing problem with time windows: Solution by branch and price and cut",
    "An Improved Tabu Search Algorithm for the Stochastic Vehicle Routing Problem With Soft Time Windows",
    "Multi-trip time-dependent vehicle routing problem with time windows",
    "Collaborative multi-depot pickup and delivery vehicle routing problem with split loads and time windows",
    "A Two-Stage Multiobjective Evolutionary Algorithm for Multiobjective Multidepot Vehicle Routing Problem With Time Windows",
    "Brainstorming-Based Ant Colony optimization for Vehicle Routine With Soft Time Windows",
    "Dynamic Pick-Up and Delivery Optimization With Multiple Dynamic Events in Real-World Environment",
    "Solving multitrip pickup and delivery problem with time windows and manpower planning using multiobjective algorithms",
    "An Adaptive Variable Neighborhood Search Ant Colony Algorithm for Vehicle Routing Problem With Soft Time Windows",
    "A Hybrid Swarm Intelligence Algorithm for Vehicle Routing Problem With Time Windows",
    "An Evolutionary Scatter Search Particle Swarm Optimization Algorithm for the Vehicle Routing Problem With Time Windows",
    "A Two-Phase Distributed Ruin-and-Recreate Genetic Algorithm for Solving the Vehicle Routing Problem With Time Windows",
    "A Hybrid BSO-ACO for Dynamic Vehicle Routing Problem on Real-World Road Networks",
    "The Electric Vehicle Routing Problem With Time Windows and Multiple Recharging Options",
    "Solving open vehicle problem with time window by hybrid column generation algorithm",
    "Deep Reinforcement Learning for the Electric Vehicle Routing Problem With Time Windows",
    "Nested branch-and-price-and-cut for vehicle routing problems with multiple resource interdependencies",
    "Multi-type ant system algorithm for the time dependent vehicle routing problem with time windows",
    "A hybrid large-neighborhood search algorithm for the cumulative capacitated vehicle routing problem with time-window constraints",
    "A hybrid algorithm for time-dependent vehicle routing problem with soft time windows and stochastic factors",
    "An adaptive large neighborhood search heuristic for the vehicle routing problem with time windows and delivery robots",
    "Branch-price-and-cut for the Mixed Capacitated General Routing Problem with Time Windows",
    "Tabu search for the time-dependent vehicle routing problem with time windows on a road network",
    "An improved Particle Swarm Optimization Algorithm for the VRP with Simultaneous Pickup and Delivery and Time Windows",
    "Peak-Hour Vehicle Routing for First-Mile Transportation: Problem Formulation and Algorithms",
    "A bi-objective two-echelon pollution routing problem with simultaneous pickup and delivery under multiple time windows constraint",
    "Robust Multiobjective Optimization for Vehicle Routing Problem With Time Windows",
    "Coordinated routing of electric commercial vehicles with intra-route recharging and en-route battery swapping",
    "Heuristics for vehicle routing problems with backhauls, time windows, and 3D loading constraints",
    "Robust Electric Vehicle Routing Problem with Time Windows under Demand Uncertainty and Weight-Related Energy Consumption",
    "Time-dependent vehicle routing problem with time windows of city logistics with a congestion avoidance approach",
    "An improved estimation of distribution algorithm for multi-compartment electric vehicle routing problem",
    "Skill vehicle routing problem with time windows considering dynamic service times and time-skill-dependent costs"
]

# 2. Rutas relativas a la ubicacion esperada de la ejecución (asumiendo ejecución desde src/)
FILE_PATHS = [
    r"..\data\GOLD WOS 1.xls",
    r"..\data\GOLD WOS 2.xls",
    r"..\data\GOLD SCOPUS.csv",
    r"..\data\GOLD ALL B WOS 1.xls",
    r"..\data\GOLD ALL B WOS 2.xls"
]

def normalize_text(text: str) -> str:
    """Convierte a minúsculas y elimina todo caracter que no sea alfanumérico."""
    if not isinstance(text, str):
        return ""
    text = text.lower()
    return re.sub(r'[^a-z0-9]', '', text)

def get_prefix(text: str, num_words: int = 5) -> str:
    """Obtiene un prefijo del título, equivalente a las primeras N palabras normalizadas."""
    words = [w for w in re.split(r'[^a-zA-Z0-9]', text) if w]
    return normalize_text("".join(words[:num_words]))

def main():
    print("Iniciando Verificación de Población del Gold Standard...\n")
    # Estructuras de control y evaluación
    normalized_titles = [
        {
            "original": t, 
            "norm": normalize_text(t), 
            "prefix": get_prefix(t, num_words=5),
            "found": False,
            "match_type": None,
            "found_in": []
        } for t in TITLES_GOLD_STANDARD
    ]

    for file_path in FILE_PATHS:
        # Resolvemos el path relativo en caso se corra desde la raíz o dentro de src/
        abs_path = os.path.abspath(os.path.join(os.path.dirname(__file__), file_path))
        if not os.path.exists(abs_path):
            # Fallback en caso se esté corriendo desde un nivel arriba
            abs_path = os.path.abspath(file_path.replace('..\\', ''))
            if not os.path.exists(abs_path):
                print(f"[!] Archivo no encontrado en sistema de ficheros: {abs_path}")
                continue
            
        print(f"Procesando {os.path.basename(abs_path)}...")
        
        # 1. Estrategia de lectura múltiple para Pandas
        file_content_norm = ""
        try:
            if abs_path.endswith(".csv"):
                df = pd.read_csv(abs_path, on_bad_lines='skip', low_memory=False)
            else:
                try:
                    df = pd.read_excel(abs_path)
                except:
                    # Las exportaciones 'XLS' de bases académicas en ocasiones están tabuladas
                    df = pd.read_csv(abs_path, sep='\t', on_bad_lines='skip', low_memory=False)
            # Acoplamos todas las celdas y purificamos
            file_content_norm = normalize_text(" ".join(df.astype(str).values.flatten()))
        except Exception as e:
            pass # Si falla pandas, se respaldará vía File IO clásico
        
        # 2. Estrategia de respaldo: lectura de cadenas de texto crudo (Codificaciones mixtas UTF)
        raw_content = ""
        try:
             with open(abs_path, "r", encoding="utf-8", errors="ignore") as f:
                 raw_content += f.read()
        except: pass
        try:
             with open(abs_path, "r", encoding="utf-16", errors="ignore") as f:
                 raw_content += f.read()
        except: pass
             
        raw_content_norm = normalize_text(raw_content)
        
        # 3. Motor de validación exhaustivo con manejo de tolerancias
        for item in normalized_titles:
            # 3.1 Nivel 1: Match Robusto (Normalización Absoluta)
            if item["norm"] in file_content_norm or item["norm"] in raw_content_norm:
                item["found"] = True
                item["match_type"] = "Match Normalizado (Precisión Alta)"
                if os.path.basename(abs_path) not in item["found_in"]:
                   item["found_in"].append(os.path.basename(abs_path))
            
            # 3.2 Nivel 2: Match Parcial por Prefijo (Tolerancia Tipográfica - Top 5 Words)
            elif item["prefix"] and (item["prefix"] in file_content_norm or item["prefix"] in raw_content_norm):
                if not item["found"]:
                    item["found"] = True
                    item["match_type"] = "Match Parcial (Tolerancia Tipográfica Activa)"
                if os.path.basename(abs_path) not in item["found_in"]:
                   item["found_in"].append(os.path.basename(abs_path))

    # Analítica Integrativa
    print("\n" + "="*70)
    print("RESUMEN ESTADÍSTICO DE POBLACIÓN (VRP & TIME WINDOWS)")
    print("="*70)
    found_items = [t for t in normalized_titles if t["found"]]
    missing_items = [t for t in normalized_titles if not t["found"]]
    
    print(f"POBLACIÓN OBJETIVO SOLICITADA : {len(normalized_titles)} Artículos")
    print(f"POBLACIÓN DEMOSTRADA (EXISTE): {len(found_items)} Artículos")
    print(f"AUSENCIA DATASET (NO EXISTE) : {len(missing_items)} Artículos")
    
    if missing_items:
        print("\n[!] DETALLE DE OUTLIERS ABSOLUTOS (NO DETECTADOS EN LA FUENTE):")
        for idx, t in enumerate(missing_items, 1):
            print(f"   {idx}. {t['original']}")

if __name__ == '__main__':
    main()

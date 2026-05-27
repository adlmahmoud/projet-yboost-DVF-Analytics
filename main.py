"""
Stack : Python (Orchestrator).
Logique : Point d'entrée principal du projet. Coordonne le pipeline ETL en séquentiel : 
initialisation de la base, collecte DVF, Feature Engineering, et collecte INSEE.
"""
import sys
import os

sys.path.append(os.path.dirname(__file__))

from src.setup_database import init_db
from src.collect_dvf import fetch_raw_data, clean_data, load_to_database, COMMUNE_CODE, PAGES_TO_FETCH
from src.feature_engineering import generate_features
from src.collect_insee import collect_insee_data

def main():
    print("=== Démarrage du projet DVF ===")
    
    print("\n[1/5] Initialisation de la base de données...")
    init_db()
    
    print("\n[2/5] Collecte des données DVF (API)")
    raw_file = fetch_raw_data(COMMUNE_CODE, PAGES_TO_FETCH)
    clean_file = clean_data(raw_file, COMMUNE_CODE)
    load_to_database(clean_file)
    
    print("\n[3/5] Création d'indicateurs analytiques fiables")
    generate_features()
    
    print("\n[4/5] Collecte des données INSEE")
    collect_insee_data(COMMUNE_CODE)
    
    print("\n[5/5] Processus de collecte et de transformation terminé.")
    print("Vous pouvez maintenant ouvrir le Dashboard.")
    print("=== Fin du traitement ===")

if __name__ == "__main__":
    main()

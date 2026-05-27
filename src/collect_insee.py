"""
Stack : Python, Requests, JSON.
Logique : Collecte des données socio-démographiques (population) depuis l'API Geo. 
Ces données servent de contexte pour enrichir les statistiques immobilières.
"""
import os
import json
import requests
from src.setup_database import insert_insee_data

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
CLEAN_DIR = os.path.join(BASE_DIR, "data", "clean")

def collect_insee_data(commune_code):
    print(f"--- 1. Récupération des données contextuelles (INSEE) pour la commune {commune_code} ---")
    
    url = f"https://geo.api.gouv.fr/communes/{commune_code}?fields=nom,code,population"
    print(f"Requete API: {url}")
    
    try:
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            
            raw_filepath = os.path.join(RAW_DIR, f"insee_{commune_code}_raw.json")
            with open(raw_filepath, "w", encoding="utf-8") as f:
                json.dump([data], f, ensure_ascii=False, indent=4)
            print(f"=> Données brutes sauvegardées dans : {raw_filepath}")
            
            print(f"--- 2. Nettoyage des données ---")
            clean_filepath = os.path.join(CLEAN_DIR, f"insee_{commune_code}_clean.json")
            with open(clean_filepath, "w", encoding="utf-8") as f:
                json.dump([data], f, ensure_ascii=False, indent=4)
            print(f"=> Données nettoyées sauvegardées dans : {clean_filepath}")
            
            print(f"--- 3. Chargement des données dans la base de données ---")
            insert_insee_data([data])
            print(f"=> Données INSEE insérées pour {data.get('nom')} (Population: {data.get('population')}) dans 'dvf.db'.\n")
            
        else:
            print(f"Erreur API (Code {response.status_code}) pour la commune {commune_code}")
    except Exception as e:
        print(f"Erreur lors de l'appel API INSEE: {e}")

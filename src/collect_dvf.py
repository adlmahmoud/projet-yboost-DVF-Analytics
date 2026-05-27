"""
Stack : Python, Requests, JSON.
Logique : Collecte des données depuis l'API DVF du gouvernement, nettoyage initial 
(suppression des transactions invalides ou sans prix), et sauvegarde.
"""
import os
import json
import requests
import datetime
from src.setup_database import init_db, insert_mutations

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
CLEAN_DIR = os.path.join(BASE_DIR, "data", "clean")
COMMUNE_CODE = "13001"
PAGES_TO_FETCH = 200

def fetch_raw_data(commune_code, pages=1):
    print(f"--- 1. Récupération des données brutes pour la commune {commune_code} ---")
    all_data = []
    
    for page in range(1, pages + 1):
        url = f"https://dvf-api.data.gouv.fr/dvf?com={commune_code}&page={page}"
        print(f"Requete API: {url}")
        try:
            response = requests.get(url)
            if response.status_code == 200:
                data = response.json().get("data", [])
                all_data.extend(data)
                print(f"Page {page}: {len(data)} enregistrements recuperes.")
            else:
                print(f"Erreur API (Code {response.status_code}) sur la page {page}")
        except Exception as e:
            print(f"Erreur lors de l'appel API: {e}")
            
    raw_filepath = os.path.join(RAW_DIR, f"mutations_{commune_code}_raw.json")
    with open(raw_filepath, "w", encoding="utf-8") as f:
        json.dump(all_data, f, ensure_ascii=False, indent=4)
    print(f"=> Donnees brutes sauvegardees dans : {raw_filepath} ({len(all_data)} enregistrements)\n")
    return raw_filepath

def clean_data(raw_filepath, commune_code):
    print(f"--- 2. Nettoyage des donnees depuis {raw_filepath} ---")
    with open(raw_filepath, "r", encoding="utf-8") as f:
        raw_data = json.load(f)
        
    cleaned_data = []
    
    for row in raw_data:
        if row.get("valeur_fonciere") is None:
            continue
            
        try:
            val_fonciere = float(row["valeur_fonciere"])
            if val_fonciere <= 0:
                continue
            row["valeur_fonciere"] = val_fonciere
        except ValueError:
            continue
            
        for key, value in row.items():
            if isinstance(value, str) and value.strip() == "":
                row[key] = None
                
        date_mut = row.get("date_mutation")
        if date_mut:
            try:
                datetime.datetime.strptime(date_mut, "%Y-%m-%d")
            except ValueError:
                row["date_mutation"] = None
                
        cleaned_data.append(row)
        
    clean_filepath = os.path.join(CLEAN_DIR, f"mutations_{commune_code}_clean.json")
    with open(clean_filepath, "w", encoding="utf-8") as f:
        json.dump(cleaned_data, f, ensure_ascii=False, indent=4)
        
    print(f"=> Donnees nettoyees sauvegardees dans : {clean_filepath} ({len(cleaned_data)} enregistrements conserves)\n")
    return clean_filepath

def load_to_database(clean_filepath):
    print(f"--- 3. Chargement des donnees dans la base de donnees ---")
    init_db()
    
    with open(clean_filepath, "r", encoding="utf-8") as f:
        cleaned_data = json.load(f)
        
    insert_mutations(cleaned_data)
    print(f"=> {len(cleaned_data)} enregistrements insérés (ou mis à jour) dans la base SQLite 'dvf.db'.\n")

if __name__ == "__main__":
    print("Debout du processus ETL (Extract, Transform, Load)\n")
    raw_file = fetch_raw_data(COMMUNE_CODE, PAGES_TO_FETCH)
    clean_file = clean_data(raw_file, COMMUNE_CODE)
    load_to_database(clean_file)
    print("Processus termine avec succes.")

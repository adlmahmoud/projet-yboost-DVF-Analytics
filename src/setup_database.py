"""
Stack : Python, SQLite.
Logique : Configuration et initialisation de la base de données. Crée les tables 
pour les mutations DVF, les statistiques, le DPE et les données INSEE.
"""
import sqlite3
import requests
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_NAME = os.path.join(BASE_DIR, "dvf.db")

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS mutations (
        id_mutation TEXT PRIMARY KEY,
        date_mutation DATE,
        numero_disposition INTEGER,
        nature_mutation TEXT,
        valeur_fonciere REAL,
        adresse_numero INTEGER,
        adresse_suffixe TEXT,
        adresse_nom_voie TEXT,
        adresse_code_voie TEXT,
        code_postal TEXT,
        code_commune TEXT,
        nom_commune TEXT,
        code_departement TEXT,
        ancien_code_commune TEXT,
        ancien_nom_commune TEXT,
        id_parcelle TEXT,
        ancien_id_parcelle TEXT,
        numero_volume TEXT,
        lot1_numero TEXT,
        lot1_surface_carrez REAL,
        lot2_numero TEXT,
        lot2_surface_carrez REAL,
        lot3_numero TEXT,
        lot3_surface_carrez REAL,
        lot4_numero TEXT,
        lot4_surface_carrez REAL,
        lot5_numero TEXT,
        lot5_surface_carrez REAL,
        nombre_lots INTEGER,
        code_type_local TEXT,
        type_local TEXT,
        surface_reelle_bati REAL,
        nombre_pieces_principales INTEGER,
        code_nature_culture TEXT,
        nature_culture TEXT,
        code_nature_culture_speciale TEXT,
        nature_culture_speciale TEXT,
        surface_terrain REAL,
        longitude REAL,
        latitude REAL,
        section_prefixe TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS statistiques (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        niveau_geo TEXT, 
        code_geo TEXT, 
        nom_geo TEXT, 
        parent_geo TEXT, 
        periode TEXT, 
        nb_locaux INTEGER, 
        nb_appartements INTEGER, 
        mediane_prix_appartements REAL, 
        nb_maisons INTEGER, 
        mediane_prix_maisons REAL, 
        nb_apt_maisons INTEGER, 
        mediane_prix_apt_maisons REAL, 
        mediane_prix_locaux REAL, 
        UNIQUE(niveau_geo, code_geo, periode)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS dpe (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        parcelle_id TEXT,
        batiment_groupe_id TEXT,
        periode_construction_dpe TEXT,
        nombre_niveau_immeuble INTEGER,
        surface_habitable_immeuble REAL,
        classe_bilan_dpe TEXT,
        classe_emission_ges TEXT,
        UNIQUE(parcelle_id, batiment_groupe_id)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS insee_data (
        code_commune TEXT PRIMARY KEY,
        nom_commune TEXT,
        population INTEGER
    )
    """)

    conn.commit()
    conn.close()
    print(f"Base de données '{DB_NAME}' initialisée avec succès.")

def insert_insee_data(insee_list):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    query = """
    INSERT OR REPLACE INTO insee_data (
        code_commune, nom_commune, population
    ) VALUES (?, ?, ?)
    """
    
    formatted = [(item["code"], item["nom"], item["population"]) for item in insee_list if "code" in item and "population" in item]
    cursor.executemany(query, formatted)
    conn.commit()
    conn.close()

def insert_mutations(mutations_data):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    query = """
    INSERT OR IGNORE INTO mutations (
        id_mutation, date_mutation, numero_disposition, nature_mutation, valeur_fonciere,
        adresse_numero, adresse_suffixe, adresse_nom_voie, adresse_code_voie, code_postal,
        code_commune, nom_commune, code_departement, ancien_code_commune, ancien_nom_commune,
        id_parcelle, ancien_id_parcelle, numero_volume, lot1_numero, lot1_surface_carrez,
        lot2_numero, lot2_surface_carrez, lot3_numero, lot3_surface_carrez, lot4_numero,
        lot4_surface_carrez, lot5_numero, lot5_surface_carrez, nombre_lots, code_type_local,
        type_local, surface_reelle_bati, nombre_pieces_principales, code_nature_culture,
        nature_culture, code_nature_culture_speciale, nature_culture_speciale, surface_terrain,
        longitude, latitude, section_prefixe
    ) VALUES (
        :id_mutation, :date_mutation, :numero_disposition, :nature_mutation, :valeur_fonciere,
        :adresse_numero, :adresse_suffixe, :adresse_nom_voie, :adresse_code_voie, :code_postal,
        :code_commune, :nom_commune, :code_departement, :ancien_code_commune, :ancien_nom_commune,
        :id_parcelle, :ancien_id_parcelle, :numero_volume, :lot1_numero, :lot1_surface_carrez,
        :lot2_numero, :lot2_surface_carrez, :lot3_numero, :lot3_surface_carrez, :lot4_numero,
        :lot4_surface_carrez, :lot5_numero, :lot5_surface_carrez, :nombre_lots, :code_type_local,
        :type_local, :surface_reelle_bati, :nombre_pieces_principales, :code_nature_culture,
        :nature_culture, :code_nature_culture_speciale, :nature_culture_speciale, :surface_terrain,
        :longitude, :latitude, :section_prefixe
    )
    """
    
    cursor.executemany(query, mutations_data)
    conn.commit()
    conn.close()

def insert_statistiques(niveau_geo, stats_data):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    formatted_data = []
    for item in stats_data:
        nb_locaux = item.get("l")
        if isinstance(nb_locaux, str) and not nb_locaux.isdigit():
            nb_locaux = None

        formatted_data.append((
            niveau_geo,
            item.get("c"),
            item.get("n"),
            item.get("p"),
            item.get("d"), 
            nb_locaux,
            item.get("a"),
            item.get("m_a"),
            item.get("m"),
            item.get("m_m"),
            item.get("am"),
            item.get("m_am"),
            item.get("m_l")
        ))
        
    query = """
    INSERT OR REPLACE INTO statistiques (
        niveau_geo, code_geo, nom_geo, parent_geo, periode, nb_locaux,
        nb_appartements, mediane_prix_appartements, nb_maisons, mediane_prix_maisons,
        nb_apt_maisons, mediane_prix_apt_maisons, mediane_prix_locaux
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """
    
    cursor.executemany(query, formatted_data)
    conn.commit()
    conn.close()

def fetch_and_store_example():
    init_db()
    
    print("\n[Exemple] Récupération des statistiques nationales...")
    try:
        response = requests.get("https://dvf-api.data.gouv.fr/nation")
        if response.status_code == 200:
            data = response.json().get("data", [])
            insert_statistiques("nation", data)
            print(f"> {len(data)} statistiques nationales inserees.")
    except Exception as e:
        print("Erreur de recuperation:", e)
        
    print("\n[Exemple] Recuperation des mutations brutes pour la commune 13001 (Aix-en-Provence)...")
    try:
        response = requests.get("https://dvf-api.data.gouv.fr/dvf?com=13001")
        if response.status_code == 200:
            data = response.json().get("data", [])
            insert_mutations(data)
            print(f"> {len(data)} mutations immobilieres inserees pour Aix-en-Provence.")
    except Exception as e:
        print("Erreur de récupération:", e)

if __name__ == "__main__":
    fetch_and_store_example()

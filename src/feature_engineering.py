"""
Stack : Python, Pandas, SQLite.
Logique : Nettoie, agrège et filtre les données brutes pour ne conserver que les indicateurs fiables.
Calcule les prix au mètre carré et écarte les statistiques basées sur moins de 3 transactions.
"""
import sqlite3
import pandas as pd
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_NAME = os.path.join(BASE_DIR, "dvf.db")

def generate_features():
    print("--- Démarrage de l'Ingénierie des Caractéristiques (Feature Engineering) ---")
    
    conn = sqlite3.connect(DB_NAME)
    
    query = """
    SELECT 
        date_mutation,
        code_commune,
        nom_commune,
        type_local,
        valeur_fonciere,
        surface_reelle_bati
    FROM mutations
    WHERE valeur_fonciere IS NOT NULL 
    """
    
    df = pd.read_sql_query(query, conn)
    
    if df.empty:
        print("Aucune donnée disponible pour l'ingénierie.")
        conn.close()
        return

    df['date_mutation'] = pd.to_datetime(df['date_mutation'], errors='coerce')
    df['annee'] = df['date_mutation'].dt.year
    
    df['type_local'] = df['type_local'].fillna('Inconnu')
    
    df['prix_m2'] = df.apply(
        lambda row: row['valeur_fonciere'] / row['surface_reelle_bati'] 
        if pd.notnull(row['surface_reelle_bati']) and row['surface_reelle_bati'] > 0 else None, 
        axis=1
    )
    
    indicateurs = df.groupby(['code_commune', 'nom_commune', 'annee', 'type_local']).agg(
        nb_transactions=('valeur_fonciere', 'count'),
        moyenne_valeur=('valeur_fonciere', 'mean'),
        mediane_valeur=('valeur_fonciere', 'median'),
        moyenne_prix_m2=('prix_m2', 'mean'),
        mediane_prix_m2=('prix_m2', 'median')
    ).reset_index()
    
    SEUIL_MIN_TRANSACTIONS = 3  
    
    indicateurs_fiables = indicateurs[indicateurs['nb_transactions'] >= SEUIL_MIN_TRANSACTIONS].copy()
    
    indicateurs_fiables['moyenne_valeur'] = indicateurs_fiables['moyenne_valeur'].round(2)
    indicateurs_fiables['mediane_valeur'] = indicateurs_fiables['mediane_valeur'].round(2)
    indicateurs_fiables['moyenne_prix_m2'] = indicateurs_fiables['moyenne_prix_m2'].round(2)
    indicateurs_fiables['mediane_prix_m2'] = indicateurs_fiables['mediane_prix_m2'].round(2)
    
    nb_rejetes = len(indicateurs) - len(indicateurs_fiables)
    
    print(f"-> {len(indicateurs)} groupes agrégés formés.")
    print(f"-> {nb_rejetes} groupes rejetés par manque de fiabilité (moins de {SEUIL_MIN_TRANSACTIONS} transactions).")
    print(f"-> {len(indicateurs_fiables)} indicateurs fiables produits.")
    
    indicateurs_fiables.to_sql('indicateurs_fiables', conn, if_exists='replace', index=False)
    print("-> Features fiables sauvegardées dans la table 'indicateurs_fiables' de SQLite.\n")
    
    conn.close()

if __name__ == "__main__":
    generate_features()

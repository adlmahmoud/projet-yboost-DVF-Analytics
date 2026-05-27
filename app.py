"""
Stack : Python, Flask, SQLite, Pandas.
Logique : Serveur Backend qui connecte la base de données SQLite au Frontend HTML/JS via une API JSON. 
Il récupère les données fusionnées (DVF + INSEE), gère les valeurs nulles, et les sert au client.
"""
from flask import Flask, render_template, jsonify
import sqlite3
import pandas as pd
import os

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_NAME = os.path.join(BASE_DIR, "dvf.db")

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/informations')
def informations():
    return render_template('informations.html')

@app.route('/api/data')
def get_data():
    try:
        conn = get_db_connection()
        query = """
        SELECT 
            i.nom_commune,
            i.annee,
            i.type_local,
            i.nb_transactions,
            i.mediane_prix_m2,
            i.moyenne_valeur,
            p.population
        FROM indicateurs_fiables i
        LEFT JOIN insee_data p ON i.code_commune = p.code_commune
        ORDER BY i.annee DESC, i.nom_commune ASC
        """
        df = pd.read_sql_query(query, conn)
        conn.close()
        
        df = df.astype(object).where(pd.notnull(df), None)
        
        data = df.to_dict(orient='records')
        return jsonify({"status": "success", "data": data})

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/carte')
def carte():
    return render_template('carte.html')

@app.route('/api/map_data')
def get_map_data():
    try:
        conn = get_db_connection()
        # On limite à 2000 points pour ne pas faire ralentir le navigateur
        query = """
        SELECT 
            latitude, 
            longitude, 
            valeur_fonciere, 
            surface_reelle_bati, 
            type_local,
            date_mutation
        FROM mutations 
        WHERE latitude IS NOT NULL AND longitude IS NOT NULL
        ORDER BY date_mutation DESC
        LIMIT 2000
        """
        df = pd.read_sql_query(query, conn)
        conn.close()
        
        df = df.astype(object).where(pd.notnull(df), None)
        return jsonify({"status": "success", "data": df.to_dict(orient='records')})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/advanced_data')
def get_advanced_data():
    try:
        conn = get_db_connection()
        query = """
        SELECT 
            nom_commune,
            strftime('%Y', date_mutation) as annee,
            strftime('%m', date_mutation) as mois,
            type_local,
            valeur_fonciere,
            surface_reelle_bati,
            nombre_pieces_principales,
            surface_terrain,
            nature_mutation
        FROM mutations 
        WHERE valeur_fonciere IS NOT NULL 
        AND date_mutation IS NOT NULL
        """
        df = pd.read_sql_query(query, conn)
        conn.close()
        
        # Convertir mois/année en entiers si possible
        df['annee'] = pd.to_numeric(df['annee'], errors='coerce')
        df['mois'] = pd.to_numeric(df['mois'], errors='coerce')
        
        df = df.astype(object).where(pd.notnull(df), None)
        return jsonify({"status": "success", "data": df.to_dict(orient='records')})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

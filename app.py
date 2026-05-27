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

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

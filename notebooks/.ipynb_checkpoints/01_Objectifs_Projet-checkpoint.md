# 🎯 Objectifs du Projet : Analyse et Visualisation des Données Foncières (DVF)

## 📌 Contexte
Ce projet s'articule autour de l'exploitation de l'API gouvernementale **Demandes de Valeurs Foncières (DVF)** (`https://dvf-api.data.gouv.fr`). Cette API fournit des informations détaillées sur l'ensemble des transactions immobilières réalisées en France (prix de vente, surface, géolocalisation, type de bien, etc.).

## 🚀 Le But du Projet
L'objectif principal de ce projet est de **récupérer les données immobilières brutes via l'API, de les structurer, puis de créer un Dashboard (tableau de bord) interactif** pour les présenter de manière visuelle et compréhensible.

Pour atteindre cet objectif, le projet est divisé en **3 grandes étapes** :

### 1️⃣ Extraction et Nettoyage des Données (Pipeline ETL)
Avant de pouvoir visualiser les données, il faut les récupérer et les fiabiliser.
* **Extraction (Raw)** : Interrogation automatisée de l'API DVF pour télécharger les historiques de transactions immobilières.
* **Nettoyage (Clean)** : Traitement des données pour corriger les erreurs (prix manquants, dates invalides, valeurs aberrantes).
* **Stockage** : Sauvegarde des données dans des fichiers structurés (`.json`) pour l'archivage, répartis dans le dossier `data/`.

### 2️⃣ Structuration dans une Base de Données
Pour analyser efficacement des milliers de transactions, un simple fichier de données ne suffit pas.
* Création d'une base de données locale **SQLite** (`dvf.db`).
* Insertion des données nettoyées dans des tables relationnelles bien structurées (`mutations`, `statistiques`, `dpe`).
* Cette étape garantit des requêtes rapides pour filtrer et alimenter la future interface visuelle.

### 3️⃣ Création du Dashboard (Interface de Présentation)
C'est la finalité du projet. Le tableau de bord permettra à un utilisateur final de :
* 📊 **Visualiser les tendances** : Évolution des prix au mètre carré dans le temps, volume de ventes par type de bien (maison vs appartement).
* 🗺️ **Cartographier les transactions** : Afficher les ventes sur une carte interactive grâce aux coordonnées GPS fournies par l'API.
* 🔍 **Filtrer intelligemment** : Rechercher des informations par ville, département, ou par budget spécifique.

## 📂 Architecture du Projet (En cours)
* `/src` : Contient les scripts Python métiers (extraction de l'API, nettoyage et gestion de la base de données).
* `/data` : Stocke les données extraites réparties en `raw/` (pures) et `clean/` (traitées).
* `/notebooks` : Documentation et carnets d'analyses exploratoires détaillant l'avancement.

---
*Ce document sert de fil conducteur au projet : il vise à démontrer une chaîne complète de la donnée (Data Engineering & Data Analysis) depuis sa source distante (API) jusqu'à sa valorisation finale pour l'utilisateur (Dashboard).*

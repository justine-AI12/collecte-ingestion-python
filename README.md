\# Collecte et ingestion de données — Python



\## Présentation du projet



Ce dépôt s'inscrit dans le cadre du module Collecte et ingestion de données du Master 1 Data Engineering.



Il regroupe les scripts Python permettant de collecter des données depuis différentes sources et de les ingérer dans une base Oracle.



\## Technologies utilisées



\- Python

\- Requests

\- OracleDB

\- Python-dotenv

\- Oracle Database Free

\- Docker

\- Git et GitHub



\## Structure du projet



```text

collecte-ingestion-python/

├── ingest\_meteo.py

├── test\_connexion.py

├── requirements.txt

├── .env.example

├── .gitignore

└── README.md

```



\## Installation



Créer un environnement virtuel :



```bash

python -m venv .venv

```



Activer l'environnement sous Windows avec Git Bash :



```bash

source .venv/Scripts/activate

```



Installer les dépendances :



```bash

pip install -r requirements.txt

```



\## Configuration



Créer un fichier `.env` à partir du modèle fourni :



```bash

cp .env.example .env

```



Renseigner les variables suivantes avec les identifiants Oracle locaux :



\- DB\_USER

\- DB\_PASSWORD

\- DB\_DSN



Le fichier `.env` ne doit jamais être versionné.



\## Exécution



Vérifier la connexion à Oracle :



```bash

python test\_connexion.py

```



Lancer l'ingestion des données météorologiques :



```bash

python ingest\_meteo.py

```



\## Fonctionnement du pipeline



1\. Collecte des données depuis l'API Open-Meteo.

2\. Récupération de la réponse JSON.

3\. Calcul de l'empreinte SHA-256.

4\. Connexion au schéma staging.

5\. Insertion des données dans la table meteo\_raw.

6\. Gestion des doublons et validation de la transaction.



\## Bonnes pratiques



\- Séparation de la collecte et de l'ingestion.

\- Externalisation des secrets.

\- Isolation des dépendances Python.

\- Conservation des données brutes.

\- Traçabilité des exécutions.

\- Idempotence du pipeline.

\- Séparation des migrations SQL et des scripts Python.



\## Dépôt associé



`collecte-ingestion-sql` : création des schémas Oracle, des tables et gestion des migrations SQL.



\## Évolution du projet

## TP1 — Collecte et ingestion des données CoinGecko

### Objectif

Développer un pipeline Python permettant de collecter les données d'une API publique et de les ingérer dans une table Oracle du schéma staging, en garantissant la traçabilité et l'idempotence des insertions.

### 1. Source de données

- Fournisseur : CoinGecko
- Endpoint : https://api.coingecko.com/api/v3/coins/markets?vs_currency=eur
- Méthode HTTP : GET
- Format : JSON
- Devise : EUR
- Authentification : aucune clé nécessaire lors des tests du 3 décembre 2026.
- Chemin de la liste d'objets : racine du JSON (`$`).
- Identifiant externe : champ `id`.
- Table cible : `staging.coingecko_raw`.

La réponse de l'API contient une liste d'objets représentant des cryptomonnaies et leurs données de marché.

Exemple simplifié de structure JSON :

```json
[
    {
        "id": "bitcoin",
        "symbol": "btc",
        "name": "Bitcoin",
        "current_price": 48770
    }
]
```

L'intégralité de chaque objet est conservée dans la colonne `payload`, sans transformation métier.

### 2. Architecture du pipeline

```text
API CoinGecko
      |
      v
   fetch()
      |
      v
Liste de dictionnaires Python
      |
      v
   store()
      |
      v
Oracle - staging.coingecko_raw
```

Le script `ingest_coingecko.py` repose sur deux fonctions principales :

**fetch()**

- Envoi d'une requête HTTP GET.
- Vérification du statut HTTP.
- Conversion de la réponse JSON.
- Vérification de la présence d'une liste.

**store()**

- Extraction de l'identifiant externe.
- Sérialisation du JSON avec tri des clés.
- Calcul de l'empreinte SHA-256.
- Insertion des objets dans Oracle.
- Gestion des doublons avec ORA-00001.
- Validation de la transaction à la fin de la boucle.

Un identifiant `run_id` unique est généré pour chaque exécution.

Une seule connexion Oracle et un seul curseur sont utilisés pendant l'ingestion.

### 3. Configuration et exécution

Prérequis : Oracle doit être démarré et la migration SQL `002_init_coingecko.sql` doit avoir été exécutée.

Activer l'environnement virtuel :

```bash
source .venv/Scripts/activate
```

Installer les dépendances si nécessaire :

```bash
pip install -r requirements.txt
```

Configurer les variables DB_USER, DB_PASSWORD et DB_DSN dans le fichier `.env`, à partir du fichier `.env.example`.

Exécuter le pipeline :

```bash
python ingest_coingecko.py
```

Les identifiants Oracle ne sont pas enregistrés dans le code source.

### 4. Tests d'idempotence

Tests réalisés le 3 décembre 2026.

| Heure UTC | Collectés | Insérés | Doublons | Statut |
|---|---:|---:|---:|---|
| 11:46:44 | 100 | 100 | 0 | Réussite |
| 11:50:55 | 100 | 100 | 0 | Réussite |
| 11:51:18 | 100 | 0 | 100 | Réussite |
| 11:51:37 | 100 | 0 | 100 | Réussite |
| 12:02:23 | — | 0 | — | Panne simulée |
| 12:04:53 | 100 | 100 | 0 | Reprise réussie |
| Total | 500 | 300 | 200 | |

La deuxième exécution a inséré 100 nouvelles lignes car les données de l'API avaient évolué.

Les troisième et quatrième exécutions n'ont ajouté aucune ligne, car les objets collectés étaient déjà présents dans Oracle.

Le pipeline conserve ainsi les différents états des données sans réinsérer des contenus identiques.

### 5. Vérifications SQL

Après les quatre premières exécutions :

- Nombre total de lignes : 200.
- Deux exécutions ayant inséré chacune 100 lignes.
- Aucun doublon détecté.
- Lecture des données JSON avec JSON_VALUE réussie.

Après la simulation de panne et la reprise :

- Nombre total de lignes : 300.
- Trois exécutions ayant inséré chacune 100 lignes.
- Aucun doublon détecté.

### 6. Simulation d'une panne

L'endpoint CoinGecko a été temporairement remplacé par une adresse locale inaccessible sur le port 1.

Erreur obtenue :

```text
ConnectionRefusedError: [WinError 10061]
requests.exceptions.ConnectionError
```

L'erreur est survenue dans la fonction fetch(), avant l'appel à store().

Le programme s'est arrêté sans effectuer d'insertion pendant cette exécution.

L'endpoint initial a ensuite été restauré et le pipeline a de nouveau fonctionné, avec 100 nouvelles insertions.

Le nombre de lignes n'a pas été mesuré directement entre la panne et la reprise. La vérification finale confirme néanmoins la cohérence du nombre total de lignes avec les insertions enregistrées.

### 7. Sécurité et bonnes pratiques

- Externalisation des identifiants dans `.env`.
- Exclusion de `.env` et `.venv` du versionnement Git.
- Séparation des migrations SQL et des scripts Python.
- Conservation des données brutes.
- Séparation des fonctions de collecte et d'ingestion.
- Calcul du hash indépendamment du run_id.
- Gestion des doublons par une contrainte Oracle.
- Traçabilité des exécutions.
- Respect des frontières des schémas.

### 8. Bilan du TP1

Le pipeline CoinGecko est opérationnel.

Sur 500 objets collectés, 300 ont été insérés et 200 doublons ont été ignorés.

Les tests confirment l'idempotence du pipeline, l'historisation des données, l'absence de doublons en base et la capacité de reprendre l'ingestion après une panne.

### 9. Dépôt SQL associé

https://github.com/justine-AI12/collecte-ingestion-sql

Branche de livraison : `tp-1`.

Ce dépôt sera progressivement enrichi avec de nouvelles sources de données et de nouveaux mécanismes d'ingestion au fil des travaux pratiques.


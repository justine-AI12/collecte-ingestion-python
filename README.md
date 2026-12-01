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



Ce dépôt sera progressivement enrichi avec de nouvelles sources de données et de nouveaux mécanismes d'ingestion au fil des travaux pratiques.


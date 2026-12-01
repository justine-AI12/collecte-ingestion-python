import os
import oracledb
from dotenv import load_dotenv

load_dotenv()

DB = dict(
    user=os.environ["DB_USER"],
    password=os.environ["DB_PASSWORD"],
    dsn=os.environ["DB_DSN"]
)

with oracledb.connect(**DB) as conn:
    print("Connexion à Oracle réussie !")
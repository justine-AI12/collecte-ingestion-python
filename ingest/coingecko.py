
import os
import json
import hashlib
import uuid
from datetime import datetime, timezone

import requests
import oracledb
from dotenv import load_dotenv

load_dotenv()

SOURCE = "coingecko"

ENDPOINT = (
    "https://api.coingecko.com/api/v3/coins/markets"
    "?vs_currency=eur"
)

DB = dict(
    user=os.environ["DB_USER"],
    password=os.environ["DB_PASSWORD"],
    dsn=os.environ["DB_DSN"]
)


# 1. Collecte des données
def fetch() -> list[dict]:
    response = requests.get(ENDPOINT, timeout=30)
    response.raise_for_status()

    items = response.json()

    if not isinstance(items, list):
        raise ValueError("La réponse doit être une liste.")

    return items


# 2. Ingestion dans Oracle
def store(items: list[dict], run_id: str) -> tuple[int, int]:

    inserted = 0
    duplicates = 0

    sql = """
        INSERT INTO coingecko_raw (
            source,
            endpoint,
            external_id,
            run_id,
            payload,
            payload_hash
        )
        VALUES (
            :source,
            :endpoint,
            :external_id,
            :run_id,
            :payload,
            :payload_hash
        )
    """

    with oracledb.connect(**DB) as conn:
        with conn.cursor() as cursor:

            cursor.setinputsizes(
                payload=oracledb.DB_TYPE_JSON
            )

            for item in items:

                external_id = item["id"]

                payload_text = json.dumps(
                    item,
                    sort_keys=True,
                    ensure_ascii=False
                )

                payload_hash = hashlib.sha256(
                    payload_text.encode("utf-8")
                ).hexdigest()

                try:
                    cursor.execute(
                        sql,
                        source=SOURCE,
                        endpoint=ENDPOINT,
                        external_id=external_id,
                        run_id=run_id,
                        payload=item,
                        payload_hash=payload_hash
                    )

                    inserted += 1

                except oracledb.IntegrityError as exc:
                    error = exc.args[0]

                    if error.code == 1:
                        duplicates += 1
                    else:
                        raise

            conn.commit()

    return inserted, duplicates


# 3. Exécution du pipeline
if __name__ == "__main__":

    run_id = (
        datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        + "_"
        + uuid.uuid4().hex
    )

    print(f"Run ID : {run_id}")

    items = fetch()

    print(f"Objets collectés : {len(items)}")

    inserted, duplicates = store(items, run_id)

    print(f"Lignes insérées : {inserted}")
    print(f"Doublons ignorés : {duplicates}")
    print("Ingestion terminée.")

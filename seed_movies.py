import pandas as pd
from google.cloud import firestore

db = firestore.Client.from_service_account_json("keys.json")
movies_col = db.collection("movies")

df = pd.read_csv("movies_seed.csv")

for _, row in df.iterrows():
    movies_col.add({
        "name": row["name"],
        "genre": row["genre"],
        "director": row["director"],
        "company": row["company"],
    })
    print(f"Insertado: {row['name']}")

print(f"\nTotal insertado: {len(df)} películas")
import json
from constants import *
import pandas as pd
from tqdm import tqdm
import chromadb
from chromadb.utils.embedding_functions import OllamaEmbeddingFunction, OpenAIEmbeddingFunction

def load_mtg_data(filepath: str):
    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)["data"]
    card_list = []
    for set_code in data:
        for card in data[set_code]["cards"]:
            set_code = card.get("setCode")
            if set_code in STANDARD_SETS:
                card_list.append(
                    {
                        "name": card.get("name"),
                        "artist": card.get("artist"),
                        "colors": card.get("colors"),
                        "keywords": card.get("keywords"),
                        "manaCost": card.get("manaCost", ""),
                        "manaValue": card.get("manaValue", 0),
                        "power": card.get("power", ""),
                        "toughness": card.get("toughness", ""),
                        "rarity": card.get("rarity", ""),
                        "type": card.get("type"),
                        "types": card.get("types"),
                        "text": card.get("text"),
                        "setCode": set_code,
                        "uuid": card.get("uuid"),
                    }
                )
    return card_list


def build_card_document(row: pd.Series) -> str:
    colors = row.get("colors", "") or ""
    keywords = row.get("keywords", "") or ""

    if isinstance(colors, (list, set)):
        colors = ", ".join(colors)
    if isinstance(keywords, (list, set)):
        keywords = ", ".join(keywords)

    parts = [
        str(row.get("name", "")),
        f"Type: {row.get('type', '')}",
        f"Cost: {row.get('manaCost', '')} (CMC {row.get('manaValue', '')})",
        f"Colors: {colors}",
        f"Power/Toughness: {row.get('power', '-')}/{row.get('toughness', '-')}",
        f"Keywords: {keywords}",
        f"Text: {row.get('text', '')}",
    ]
    return " | ".join(p for p in parts if p)

def ingest(collection: chromadb.Collection, df: pd.DataFrame, batch_size: int = 150):
    for i in tqdm(range(0, len(df), batch_size), desc="Ingestion"):
        batch = df.iloc[i : i + batch_size]
        try:
            collection.add(
                ids=[str(row["uuid"]) for _, row in batch.iterrows()],
                documents=[str(row.get("summary")) for _, row in batch.iterrows()],
                metadatas=[
                    {
                        "name": row["name"],
                        "artist": str(row.get("artist", "")),
                        "keywords": ",".join(row.get("keywords") or []),
                        "colors": ",".join(row.get("colors") or []),
                        "manaCost": str(row.get("manaCost", "")),
                        "manaValue": float(row.get("manaValue", 0)),
                        "power": str(row.get("power", "")),
                        "toughness": str(row.get("toughness", "")),
                        "rarity": str(row.get("rarity", "")),
                        "type": str(row.get("type", "")),
                        "text": str(row.get("text", "")),
                        "setCode": str(row.get("setCode", "")),
                        "uuid": str(row.get("uuid", "")),
                        **{
                            f"color_{c}": (c in (row.get("colors") or []))
                            for c in COLORS
                        },
                        **{
                            f"type_{t.lower()}": (t in ",".join(row.get("types")))
                            for t in TYPES
                        },
                    }
                    for _, row in batch.iterrows()
                ],
            )
        except Exception as e:
            print(f"could not add {batch.loc[['name', 'uuid']]}: {e}")
            exit(1)


def populate_database(collection: chromadb.Collection):
    data = load_mtg_data("AllPrintings.json")
    print(f"Loaded {len(data)} cards from dataset")

    vectors = pd.DataFrame(data).drop_duplicates(subset=["name"])
    vectors["summary"] = vectors.apply(build_card_document, axis=1)

    print(f"Unique cards: {len(vectors)}")
    print("Populating database...")

    ingest(collection, vectors)
    print(f"✅ {collection.count()} cards indexed")

if __name__ ==  "__main__":
    embedding_fn = OllamaEmbeddingFunction(
        model_name="nomic-embed-text",
    )
    client = chromadb.HttpClient(host="localhost", port=8000)
    collection = client.get_or_create_collection(
        name="mtg_cards",
        embedding_function=embedding_fn,  # type: ignore[arg-type]
        metadata={"hnsw:space": "cosine"},
    )

    populate_database(collection=collection)

import chromadb
from typing import Optional, Any, List

def build_where_filter(
    colors: Optional[list[str]] = None,
    max_mana_value: Optional[float] = None,
    min_mana_value: Optional[float] = None,
    types: Optional[list[str]] = None,
    rarity: Optional[list[str]] = None,
    sets: Optional[list[str]] = None,
    keywords: Optional[list[str]] = None,
) -> chromadb.Where:
    conditions = []

    if colors:
        for c in colors:
            conditions.append({f"color_{c}": {"$eq": True}})

    if keywords:
        for k in keywords:
            conditions.append({f"type_{k}": {"$eq": True}})

    if max_mana_value:
        conditions.append({"manaValue": {"$lte": max_mana_value}})

    if min_mana_value:
        conditions.append({"manaValue": {"$gte": min_mana_value}})

    if types:
        for t in types:
            conditions.append({f"type_{t.lower()}": {"$eq": True}})

    if rarity:
        conditions.append({"rarity": {"$in": rarity}})

    if sets:
        conditions.append({"setCode": {"$in": sets}})

    if len(conditions) == 0:
        return {}
    elif len(conditions) == 1:
        return conditions[0]
    else:
        return {"$and": conditions}

class ChromaAdapterError(Exception):
    def __init__(self, message: str = "ChromaAdapter error") -> None:
        super().__init__(message)

class ChromaAdapter:
    cards = List 

    def __init__(
        self, 
        chroma_host: str = "127.0.0.1", 
        chroma_host_port: int = 8000, 
        collection_name: str = 'mtg_collection'
    ):
        self.chroma_host = chroma_host
        self.chroma_port = chroma_host_port

        try:
            self.client = chromadb.HttpClient(host=self.chroma_host, port=self.chroma_port)
        except Exception as e:
            raise ChromaAdapterError(f"Failed to create chroma httpClient: {e}")

        try:
            self.collection = self.client.get_collection(name=collection_name)
        except Exception as e:
            raise ChromaAdapterError(f"Failed to get chroma collection: {e}")


    def fetch_card(self, 
       query: str,
       n_results: int = 5,
       colors: Optional[list[str]] = None, 
       keywords: Optional[list[str]] = None, 
       max_mana_value: Optional[float] = None,
       min_mana_value: Optional[float] = None,
       rarity: Optional[list[str]] = None,
       sets: Optional[list[str]] = None, 
       types: Optional[list[str]] = None,
    ) -> dict[str, Any]:
        where = build_where_filter(
            colors=colors,
            keywords=keywords,
            max_mana_value=max_mana_value,
            min_mana_value=min_mana_value,
            types=types,
            rarity=rarity,
            sets=sets,
        )

        results = self.collection.query(
            query_texts=[query],
            n_results=n_results,
            where=where,
            include=["metadatas", "distances", "documents"],
        )
        formatted_results = []
        metadatas = (results.get("metadatas") or [[]])[0] or []
        distances = (results.get("distances") or [[]])[0] or []
        documents = (results.get("documents") or [[]])[0] or []

        for i, (meta, dist, doc) in enumerate(zip(metadatas, distances, documents)):
            formatted_results.append(
                {
                    "rank": i + 1,
                    "name": meta["name"],
                    "type": meta["type"],
                    "colors": meta.get("colors", ""),
                    "manaCost": meta.get("manaCost", ""),
                    "manaValue": meta.get("manaValue"),
                    "power": meta.get("power", ""),
                    "toughness": meta.get("toughness", ""),
                    "rarity": meta.get("rarity", ""),
                    "setCode": meta.get("setCode", ""),
                    "text": meta.get("text", ""),
                    "keywords": meta.get("keywords", ""),
                    "score": round(1 - dist, 3),
                    "doc": doc,
                }
            )

        for card in formatted_results:
            cards = self.cards.append(cards, card)

        return {
            "query": query,
            "total": len(formatted_results),
            "cards": formatted_results,
        }

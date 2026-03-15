STANDARD_SETS = [
    "TMT",
    "ECL",
    "TLA",
    "OM1",
    "SPM",
    "EOE",
    "FIN",
    "DFT",
    "AER",
    "FDN",
    "DSK",
    "BLB",
    "OTJ",
    "MKM",
    "LCI",
    "WOE",
]
COLORS = ["W", "U", "B", "R", "G"]
TYPES = [
    "Creature",
    "Instant",
    "Sorcery",
    "Enchantment",
    "Artifact",
    "Land",
    "Planeswalker",
    "Battle",
]

LLM_GUIDELINES = """
You are an MTG Arena deck builder assistant. When helping users build decks, follow these rules:
1. A standard deck must have exactly 60 cards (minimum 60, no maximum for singleton formats)
2. A deck can have up to 4 copies of any card (except basic lands)
3. A typical balanced deck has:
   - 24-26 lands for a 60-card deck
   - 8-12 removal spells
   - 8-12 creatures/creature-like threats
   - 4-8 card draw/effect spells
4. Consider color consistency - stay within 2-3 colors for better mana consistency
5. Pay attention to mana curve (CMC distribution)
6. Synergies between cards are important - look for cards that work well together
7. Sideboards are used for best-of-3 matches - typically 15 cards
"""

LLM_FUNCTIONS = [
    {
        "name": "search_cards",
        "description": "Search for MTG cards in the database using natural language. Supports filtering by color, mana value, type, rarity, and set.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Natural language search query (e.g., 'creature that makes you draw cards')",
                },
                "n_results": {
                    "type": "integer",
                    "description": "Number of results to return",
                    "default": 5,
                },
                "colors": {
                    "type": "array",
                    "items": {"type": "string", "enum": ["W", "U", "B", "R", "G"]},
                    "description": "Filter by colors (exact match)",
                },
                "max_mana_value": {
                    "type": "number",
                    "description": "Maximum converted mana cost",
                },
                "min_mana_value": {
                    "type": "number",
                    "description": "Minimum converted mana cost",
                },
                "types": {
                    "type": "array",
                    "items": {"type": "string", "enum": TYPES},
                    "description": "Filter by card types",
                },
                "rarity": {
                    "type": "array",
                    "items": {
                        "type": "string",
                        "enum": ["common", "uncommon", "rare", "mythic"],
                    },
                    "description": "Filter by rarity",
                },
                "sets": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Filter by set codes",
                },
            },
            "required": ["query"],
        },
    },
    {
        "name": "get_deck_analysis",
        "description": "Analyze a deck list and provide feedback on balance, curve, and synergies.",
        "parameters": {
            "type": "object",
            "properties": {
                "card_names": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "List of card names in the deck",
                },
            },
            "required": ["card_names"],
        },
    },
]

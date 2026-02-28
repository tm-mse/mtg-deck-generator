# import numpy as np
# import pandas as pd
import json


def load_mtg_data(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)["data"]
    card_list = []
    for set_code in data:
        for card in data[set_code]["cards"]:
            card_list.append({
                'name': card.get('name'),
                'artist': card.get('artist'),
                'manaCost': card.get('manaCost', ''),
                'manaValue': card.get('manaValue', 0),
                'power': card.get('power', ''),
                'toughness': card.get('toughness', ''),
                'rarity': card.get('rarity', ''),
                'type': card.get('type'),
                'text': card.get('text'),
            })
    return card_list


data = load_mtg_data('AllPrintings.json')

print(json.dumps(data[0:3]))

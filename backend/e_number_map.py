"""
e_number_map.py — Maps E-numbers to canonical substance names.
Extend this dict as needed. Used in ocr.py to normalise OCR output.
"""

E_NUMBER_MAP: dict[str, str] = {
    # Colours
    "E100": "Curcumin",
    "E101": "Riboflavin",
    "E102": "Tartrazine",
    "E104": "Quinoline Yellow",
    "E110": "Sunset Yellow FCF",
    "E120": "Cochineal / Carmine",
    "E122": "Carmoisine",
    "E123": "Amaranth",
    "E124": "Ponceau 4R",
    "E127": "Erythrosine",
    "E129": "Allura Red AC",
    "E131": "Patent Blue V",
    "E132": "Indigotine",
    "E133": "Brilliant Blue FCF",
    "E140": "Chlorophylls",
    "E150a": "Plain Caramel",
    "E150d": "Sulphite Ammonia Caramel",
    "E160a": "Beta-Carotene",
    "E171": "Titanium Dioxide",
    "E172": "Iron Oxides",
    # Preservatives
    "E200": "Sorbic Acid",
    "E202": "Potassium Sorbate",
    "E210": "Benzoic Acid",
    "E211": "Sodium Benzoate",
    "E212": "Potassium Benzoate",
    "E220": "Sulphur Dioxide",
    "E221": "Sodium Sulphite",
    "E250": "Sodium Nitrite",
    "E251": "Sodium Nitrate",
    "E260": "Acetic Acid",
    "E270": "Lactic Acid",
    "E280": "Propionic Acid",
    "E282": "Calcium Propionate",
    "E297": "Fumaric Acid",
    # Antioxidants
    "E300": "Ascorbic Acid (Vitamin C)",
    "E306": "Tocopherols (Vitamin E)",
    "E319": "TBHQ",
    "E320": "BHA",
    "E321": "BHT",
    # Emulsifiers & stabilisers
    "E322": "Lecithins",
    "E400": "Alginic Acid",
    "E401": "Sodium Alginate",
    "E406": "Agar",
    "E407": "Carrageenan",
    "E410": "Locust Bean Gum",
    "E412": "Guar Gum",
    "E414": "Acacia Gum",
    "E415": "Xanthan Gum",
    "E420": "Sorbitol",
    "E421": "Mannitol",
    "E422": "Glycerol",
    "E440": "Pectin",
    "E450": "Diphosphates",
    "E471": "Mono- and Diglycerides of Fatty Acids",
    "E472e": "DATEM",
    "E476": "Polyglycerol Polyricinoleate",
    "E481": "Sodium Stearoyl-2-Lactylate",
    # Acidity regulators
    "E330": "Citric Acid",
    "E331": "Sodium Citrate",
    "E332": "Potassium Citrate",
    "E333": "Calcium Citrate",
    "E334": "Tartaric Acid",
    "E338": "Phosphoric Acid",
    # Sweeteners
    "E420": "Sorbitol",
    "E950": "Acesulfame K",
    "E951": "Aspartame",
    "E952": "Cyclamates",
    "E954": "Saccharin",
    "E955": "Sucralose",
    "E960": "Steviol Glycosides",
    "E965": "Maltitol",
    # Flavour enhancers
    "E620": "Glutamic Acid",
    "E621": "MSG (Monosodium Glutamate)",
    "E627": "Disodium Guanylate",
    "E631": "Disodium Inosinate",
    "E635": "Disodium 5-Ribonucleotides",
    # Raising agents
    "E500": "Sodium Carbonates",
    "E501": "Potassium Carbonates",
    "E503": "Ammonium Carbonates",
    "E516": "Calcium Sulphate",
    # Anti-caking agents
    "E551": "Silicon Dioxide",
    "E552": "Calcium Silicate",
    "E553b": "Talc",
    "E570": "Fatty Acids",
}


def normalise_e_number(e_number: str) -> str | None:
    """
    Returns the canonical substance name for a given E-number string.
    Returns None if not found.
    """
    key = e_number.strip().upper().replace(" ", "")
    return E_NUMBER_MAP.get(key)

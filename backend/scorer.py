"""
scorer.py — Evidence-based health score (0–100).

Scoring philosophy:
- Start at 100, deduct for risks
- Additives, sugar, salt, processing level all penalise
- Natural whole ingredients give no penalty
- Score bands: ≥75 Good, 50-74 Moderate, 25-49 Poor, <25 Avoid
"""

# ── Additive penalties ───────────────────────────────────────────────
HARMFUL_ADDITIVE_PENALTY  = 18   # per confirmed harmful additive (e.g. Tartrazine)
MODERATE_ADDITIVE_PENALTY =  6   # per moderate concern additive

# ── Preservative penalties ───────────────────────────────────────────
PRESERVATIVE_HARMFUL      = 14
PRESERVATIVE_MODERATE     =  5

# ── Nutrition penalties (per 100g) ───────────────────────────────────
# WHO guidelines: <5g sugar/day free sugars, <5g salt/day total
SUGAR_THRESHOLDS = [
    (5,  0),   # ≤5g per 100g  → no penalty (naturally occurring)
    (10, 5),   # ≤10g          → mild
    (20, 12),  # ≤20g          → moderate
    (30, 20),  # ≤30g          → high
    (999, 28), # >30g          → very high (sweets, sodas)
]
SALT_THRESHOLDS = [
    (0.3, 0),   # ≤0.3g per 100g → low (green)
    (0.6, 5),   # ≤0.6g          → medium
    (1.0, 12),  # ≤1.0g          → high
    (1.5, 18),  # ≤1.5g          → very high
    (999, 24),  # >1.5g          → extreme
]
FAT_THRESHOLDS = [
    (5,  0),
    (15, 4),
    (25, 8),
    (999, 13),
]
SATURATED_FAT_THRESHOLDS = [
    (2,  0),
    (5,  6),
    (10, 12),
    (999, 18),
]

# ── Processing penalty ───────────────────────────────────────────────
NOVA_PENALTIES = {
    1: 0,   # Unprocessed / minimally processed
    2: 3,   # Processed culinary ingredients
    3: 8,   # Processed foods
    4: 16,  # Ultra-processed
}

# ── Ingredient count penalty ─────────────────────────────────────────
# More than 10 ingredients usually = more processing
LONG_INGREDIENTS_PENALTY = 5

# ── Clean label bonus ────────────────────────────────────────────────
CLEAN_LABEL_BONUS = 8


def _threshold_penalty(value, thresholds):
    for limit, penalty in thresholds:
        if value <= limit:
            return penalty
    return thresholds[-1][1]


def compute_health_score(analysis: dict) -> int:
    score = 100

    harmful_additives = analysis.get("harmful_additives", [])
    preservatives     = analysis.get("preservatives", [])
    ingredients       = analysis.get("ingredients", [])
    nutrition         = analysis.get("nutrition_per_100g", {})
    nova              = analysis.get("nova_group")

    # ── Additives ────────────────────────────────────────────────────
    score -= len(harmful_additives) * HARMFUL_ADDITIVE_PENALTY

    moderate_additives = [
        i for i in ingredients
        if i.get("concern_level") == "moderate"
        and i.get("category") not in ("Sweetener", "Mineral", "Base ingredient", "Fat")
    ]
    score -= min(len(moderate_additives), 4) * MODERATE_ADDITIVE_PENALTY

    # ── Preservatives ────────────────────────────────────────────────
    for p in preservatives:
        level = p.get("concern_level", "safe")
        if level == "harmful":
            score -= PRESERVATIVE_HARMFUL
        elif level == "moderate":
            score -= PRESERVATIVE_MODERATE

    # ── Nutrition ────────────────────────────────────────────────────
    if nutrition:
        sugar = nutrition.get("sugars_g")
        salt  = nutrition.get("salt_g") or (
            (nutrition.get("sodium_mg") or 0) * 0.0025  # sodium → salt conversion
        )
        fat   = nutrition.get("fat_g")
        sat_fat = nutrition.get("saturated_fat_g")

        if sugar is not None:
            score -= _threshold_penalty(float(sugar), SUGAR_THRESHOLDS)
        if salt is not None:
            score -= _threshold_penalty(float(salt), SALT_THRESHOLDS)
        if fat is not None:
            score -= _threshold_penalty(float(fat), FAT_THRESHOLDS)
        if sat_fat is not None:
            score -= _threshold_penalty(float(sat_fat), SATURATED_FAT_THRESHOLDS)

    # ── Processing level ─────────────────────────────────────────────
    if nova and str(nova).isdigit():
        score -= NOVA_PENALTIES.get(int(nova), 0)

    # ── Ingredient list length ───────────────────────────────────────
    if len(ingredients) > 10:
        score -= LONG_INGREDIENTS_PENALTY

    # ── Clean label bonus ────────────────────────────────────────────
    no_harmful = not harmful_additives
    no_harmful_preservatives = all(
        p.get("concern_level") != "harmful" for p in preservatives
    )
    if no_harmful and no_harmful_preservatives:
        score += CLEAN_LABEL_BONUS

    return max(0, min(100, score))


def score_for_kids(analysis: dict) -> int:
    """
    Stricter scoring for children — additives linked to hyperactivity
    carry extra penalty, sugar threshold is tighter.
    """
    base = compute_health_score(analysis)

    # Extra penalty for additives known to affect children
    KID_CONCERN_ADDITIVES = {
        "tartrazine", "e102",
        "sunset yellow fcf", "e110",
        "carmoisine", "e122",
        "allura red ac", "e129",
        "quinoline yellow", "e104",
        "ponceau 4r", "e124",
        "sodium benzoate", "e211",
        "aspartame", "e951",
        "msg", "monosodium glutamate", "e621",
        "bha", "e320",
        "bht", "e321",
        "tbhq", "e319",
        "caffeine",
        "saccharin", "e954",
        "cyclamate", "e952",
    }

    harmful_additives = analysis.get("harmful_additives", [])
    ingredients       = analysis.get("ingredients", [])
    all_items = harmful_additives + ingredients

    extra_penalty = 0
    for item in all_items:
        name = (item.get("name") or "").lower()
        e_num = (item.get("e_number") or "").lower()
        if name in KID_CONCERN_ADDITIVES or e_num in KID_CONCERN_ADDITIVES:
            extra_penalty += 12

    # Tighter sugar penalty for kids (WHO: <25g/day for children)
    nutrition = analysis.get("nutrition_per_100g", {})
    sugar = nutrition.get("sugars_g")
    if sugar is not None:
        if float(sugar) > 15:
            extra_penalty += 10
        elif float(sugar) > 8:
            extra_penalty += 5

    return max(0, min(100, base - extra_penalty))
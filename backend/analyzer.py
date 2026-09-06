import json
import re
from core import groq_client, GROQ_TEXT_MODEL

ANALYSIS_PROMPT_TEMPLATE = """You are a senior food safety scientist and registered nutritionist with expertise in food additives, EFSA regulations, and FSSAI (India) standards.

Your job is to produce a thorough, accurate ingredient analysis of a food product.

── OCR RESULT (what was read from the label) ────────────────────────
{ocr_json}

── EFSA SAFETY DATABASE (retrieved knowledge) ───────────────────────
{rag_context}

── YOUR TASK ────────────────────────────────────────────────────────
Analyse every ingredient carefully. Consider:
1. Is it a synthetic additive, preservative, colour, flavour enhancer?
2. What is its known health concern if any?
3. What is the safe daily intake limit?
4. Is it specifically concerning for children?
5. What is the nutritional content per 100g if visible on the label?

Return ONLY a valid JSON object (absolutely no markdown, no explanation, no preamble) in this exact shape:

{{
  "summary": "2-sentence plain-English verdict. First sentence: overall assessment. Second sentence: most important specific concern.",

  "nutrition_per_100g": {{
    "energy_kcal": null,
    "fat_g": null,
    "saturated_fat_g": null,
    "carbohydrates_g": null,
    "sugars_g": null,
    "protein_g": null,
    "salt_g": null,
    "sodium_mg": null,
    "fibre_g": null
  }},

  "harmful_additives": [
    {{
      "name": "exact substance name",
      "e_number": "E102 or null if none",
      "why_harmful": "specific mechanism of harm, cite EFSA data if available. Max 80 words.",
      "safe_limit_per_day": "e.g. 7.5 mg/kg body weight/day (EFSA) or Not established",
      "kids_concern": true,
      "kids_note": "Why this is especially bad for children. Only include if kids_concern is true."
    }}
  ],

  "preservatives": [
    {{
      "name": "substance name",
      "e_number": "E211 or null",
      "concern_level": "safe | moderate | harmful",
      "note": "brief factual note about this preservative. Max 60 words.",
      "safe_limit_per_day": "e.g. 5 mg/kg bw/day or No ADI needed"
    }}
  ],

  "ingredients": [
    {{
      "name": "ingredient name as on label",
      "category": "exactly one of: Base ingredient | Fat | Sweetener | Mineral | Synthetic colour | Natural colour | Preservative | Flavouring | Emulsifier | Acidity regulator | Antioxidant | Thickener | Raising agent | Flavour enhancer | Humectant | Anti-caking agent | Bleaching agent | Other additive",
      "concern_level": "safe | moderate | harmful",
      "safe_limit": "specific daily limit with source e.g. '<25g/day free sugars (WHO)' or 'No established limit' or '7.5 mg/kg bw/day (EFSA)'",
      "kids_safe": true,
      "note": "one sentence about this specific ingredient's health impact. Be specific, not generic."
    }}
  ],

  "nova_group": 1,

  "overall_concerns": ["list of 2-4 most important health concerns as short strings"],

  "good_points": ["list of 1-3 positive aspects if any, e.g. 'No artificial colours', 'Good source of protein'"],

  "kids_verdict": "One sentence verdict specifically for children — is this product safe for kids?"
}}

CRITICAL RULES:
- concern_level MUST be exactly one of: safe, moderate, harmful — no other values
- Fill nutrition_per_100g from the label if visible, otherwise leave as null
- nova_group: 1=unprocessed, 2=culinary ingredient, 3=processed, 4=ultra-processed
- Be SPECIFIC in safe_limit — always include the source (WHO, EFSA, FSSAI, ICMR)
- Sugar: WHO recommends <25g/day free sugars for adults, <12g/day for children
- Salt: WHO recommends <5g/day for adults, <3g/day for children  
- Saturated fat: <20g/day for adults
- Do NOT include ingredients in harmful_additives unless there is genuine peer-reviewed concern
- Natural ingredients like flour, oil, spices = safe unless nutritionally excessive
- Synthetic dyes (E102, E110, E122, E124, E129) → harmful, kids_concern: true
- Sodium benzoate (E211) + Vitamin C together → can form benzene → harmful
- MSG (E621) → moderate for most, note sensitivity in some people
- Trans fats / partially hydrogenated oils → harmful
- High fructose corn syrup / glucose-fructose syrup → harmful
- Carrageenan (E407) → moderate concern
- BHA (E320), BHT (E321), TBHQ (E319) → moderate to harmful
"""


def build_analysis(ocr_result: dict, rag_chunks: list) -> dict:
    rag_context = "\n\n".join([
        f"Substance: {c['name']}\n{c['document'][:300]}"   # was [:500]
        for c in rag_chunks if c.get("document")
    ]) or "No specific EFSA data found for these ingredients."

    prompt = ANALYSIS_PROMPT_TEMPLATE.format(
        ocr_json=json.dumps(ocr_result, indent=2),
        rag_context=rag_context
    )

    response = groq_client.chat.completions.create(
        model=GROQ_TEXT_MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a food safety scientist. "
                    "Always respond with a single valid JSON object only. "
                    "No markdown fences, no explanation, no text before or after the JSON."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.1,
        max_tokens=4096,
    )

    raw = response.choices[0].message.content.strip()
    # Strip any accidental markdown fences
    raw = re.sub(r"^```json\s*", "", raw)
    raw = re.sub(r"^```\s*", "", raw)
    raw = re.sub(r"```$", "", raw).strip()

    return json.loads(raw)
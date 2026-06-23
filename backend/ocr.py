import base64
import json
import re
from core import groq_client, GROQ_VISION_MODEL
from e_number_map import normalise_e_number

OCR_PROMPT = """You are a food label OCR and parsing assistant.

Analyse this food product label image and extract the ingredient list.

Return ONLY valid JSON (no markdown, no explanation) in this exact shape:
{
  "raw_text": "full ingredients text as read from the label",
  "ingredients": [
    {
      "name": "ingredient name as written",
      "normalised_name": "clean common name",
      "e_number": "E102 if present, else null",
      "category": "one of: Base ingredient | Fat | Sweetener | Mineral | Synthetic colour | Preservative | Flavouring | Emulsifier | Acidity regulator | Antioxidant | Thickener | Other additive",
      "concern_level": "safe | moderate | harmful"
    }
  ]
}

Rules:
- List every ingredient you can read, even partial text
- If an E-number is present, always include it
- concern_level is your initial assessment
- If the image does not contain a food label, return {"error": "no_label_detected"}"""


def extract_ingredients(image_bytes: bytes, content_type: str) -> dict:
    b64 = base64.b64encode(image_bytes).decode("utf-8")
    mime = content_type or "image/jpeg"

    response = groq_client.chat.completions.create(
        model=GROQ_VISION_MODEL,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:{mime};base64,{b64}"
                        }
                    },
                    {
                        "type": "text",
                        "text": OCR_PROMPT
                    }
                ]
            }
        ],
        temperature=0.1,
        max_tokens=2048,
    )

    raw = response.choices[0].message.content.strip()
    raw = re.sub(r"^```json\s*", "", raw)
    raw = re.sub(r"```$", "", raw).strip()

    result = json.loads(raw)

    if "error" in result:
        return {"ingredients": [], "raw_text": "", "error": result["error"]}

    for ing in result.get("ingredients", []):
        if ing.get("e_number"):
            canonical = normalise_e_number(ing["e_number"])
            if canonical:
                ing["normalised_name"] = canonical

    return result
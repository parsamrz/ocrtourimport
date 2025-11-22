import base64
import json
import re
from typing import Any, Dict, Union
from openai import OpenAI

JsonDict = Dict[str, Any]


class VisionExtractor:
    def __init__(self, api_key: str):
        self.client = OpenAI(
            base_url=(
                "https://arvancloudai.ir/gateway/models/"
                "GPT-5-Mini/IU8vnNYqzB8GVImll0gCZRFpdZ65QCbFXwfEnIZCJ8DYXcY2ZF1kMgcBCD_jpOkozAX1HiXM5uHrkMb9G6g9VaCnmzFWjAHynZWe25Kv0EMmIBoO8fH3jCwE0NpCNhZR8DGCZcDJ0Sv8Jh92_OZEpq6NgqbcAYs6iLLAGQYAexIv4qs6PaHU9dIFmVGfDYE5mvQ2uj1KZkwm59u2mGKk6ft_-yDWGYH0AGXqDQ9ONQVmZWV-huDPxMox/v1"
            ),
            api_key=api_key,
        )
        self.model = "GPT-5-Mini"

    def encode_image(self, file_path: str) -> str:
        with open(file_path, "rb") as f:
            return base64.b64encode(f.read()).decode()

    # ---------------- Internal helpers ---------------- #
    def _extract_json_string(self, payload: Union[str, Dict[str, Any], list]) -> str:
        """Return a JSON string from various SDK message content layouts.
        Accepts:
          - direct JSON string
          - dict with key 'content' holding JSON string
          - list of parts [{'type': 'text','text': '...'}] etc.
        """
        if isinstance(payload, str):
            return payload.strip()
        if isinstance(payload, dict):
            # Common gateway shape: {'content': 'json-string', ...}
            if isinstance(payload.get('content'), str):
                return payload['content'].strip()
            # Some variants may store list under 'content'
            inner = payload.get('content')
            if isinstance(inner, list):
                joined = '\n'.join(
                    part.get('text', '') for part in inner if isinstance(part, dict)
                ).strip()
                return joined
        if isinstance(payload, list):
            # Iterate parts and join text segments
            joined = '\n'.join(
                part.get('text', '') for part in payload if isinstance(part, dict)
            ).strip()
            return joined
        raise TypeError(f"Unsupported payload type for JSON extraction: {type(payload)}")

    def _parse_json(self, raw: str) -> JsonDict:
        """Parse a JSON object from a string possibly containing extra text.
        Heuristic: take substring from first '{' to last '}'."""
        # Replace N/A with null (common issue with AI models)
        raw = re.sub(r'\bN/A\b', 'null', raw)

        # Replace ?? or ? with null (unknown values)
        raw = re.sub(r':\s*\?\?', ': null', raw)
        raw = re.sub(r':\s*\?(?=[,}\]])', ': null', raw)

        # Remove underscores from numbers (thousand separators not valid in JSON)
        raw = re.sub(r'(\d)_(\d)', r'\1\2', raw)

        # Quick exact parse
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            # Strip code fences if present
            if raw.startswith('```'):  # remove markdown fences
                raw = re.sub(r'^```.*?\n', '', raw, flags=re.DOTALL)
                raw = raw.rstrip('`')
            start = raw.find('{')
            end = raw.rfind('}')
            if start != -1 and end != -1 and end > start:
                candidate = raw[start:end+1]
                try:
                    return json.loads(candidate)
                except json.JSONDecodeError:
                    pass
            raise ValueError("Model response was not valid JSON")

    # ---------------- Public API ---------------- #
    def extract_table(self, image_path: str) -> JsonDict:
        img_b64 = self.encode_image(image_path)

        prompt = (
            "You are a precise data extraction expert. Extract the hotel pricing table from this image.\n\n"
            "Return ONLY a JSON object with this exact schema:\n"
            "{\n"
            '  "hotels": [\n'
            "    {\n"
            '      "name": "Hotel Name",\n'
            '      "stars": 3,\n'
            '      "services": "BB",\n'
            '      "price_single_toman": 75900000,\n'
            '      "price_double_toman": 66500000,\n'
            '      "third_person_toman": 69300000,\n'
            '      "child_with_bed_toman": 59800000,\n'
            '      "child_no_bed_toman": 50500000,\n'
            '      "price_single_usd": null,\n'
            '      "price_double_usd": null,\n'
            '      "third_person_usd": null,\n'
            '      "child_with_bed_usd": null,\n'
            '      "child_no_bed_usd": null\n'
            "    }\n"
            "  ]\n"
            "}\n\n"
            "═══════════════════════════════════════════════════════════════\n"
            "CRITICAL COLUMN MAPPING RULES (READ CAREFULLY):\n"
            "═══════════════════════════════════════════════════════════════\n\n"
            "1. SINGLE ROOM (One person occupancy) → price_single_toman:\n"
            "   Persian: اتاق سینگل / یک نفره / تک نفره / 1نفره / سینگل\n"
            "   English: SINGLE / SNG / Single Room / 1 Person\n"
            "   This is usually the HIGHEST price for room types.\n\n"
            
            "2. DOUBLE ROOM (Per person in double occupancy) → price_double_toman:\n"
            "   Persian: هر نفر اتاق دبل / دو نفره / 2نفره / دبل / هر نفر در اتاق دو تخته\n"
            "   English: DOUBLE / DBL / Double Room / Per Person Double / 2 Person\n"
            "   This is price per person when 2 adults share a room. Usually lower than single.\n\n"
            
            "3. THIRD PERSON (Extra adult/child in room) → third_person_toman:\n"
            "   Persian: نفر سوم / نفر سوم با تخت / سوم\n"
            "   English: Third Person / 3rd Person / Extra Bed / Third\n"
            "   This is for adding a THIRD person (adult or child) to the room.\n"
            "   Usually between Double and Child prices.\n"
            "   Example: If Single=75.9M, Double=66.5M, this might be 69.3M\n\n"
            
            "4. CHILD WITH BED (Child needs extra bed) → child_with_bed_toman:\n"
            "   Persian: کودک با تخت / کودک با تخت اضافه\n"
            "   English: Child With Bed / CHD WB / CHDWB / Child Extra Bed\n"
            "   This is specifically for a CHILD needing an extra bed.\n"
            "   Usually lower than third_person but higher than child_no_bed.\n"
            "   Example: If Double=66.5M, Third=69.3M, ChildNoBed=50.5M, this might be 59.8M\n"
            "   NOTE: If table has ONLY 'نفر سوم' and no separate 'کودک با تخت', use third_person_toman.\n\n"
            
            "5. CHILD WITHOUT BED (Child shares parents' bed) → child_no_bed_toman:\n"
            "   Persian: کودک بدون تخت / کودک بی تخت\n"
            "   English: Child No Bed / Child Without Bed / CHD NB / CHDNB\n"
            "   This is ALWAYS the LOWEST price - child sharing parents' existing bed.\n"
            "   Example: If Single=75.9M, Double=66.5M, ChildWithBed=59.8M, this is ~50.5M\n\n"
            
            "═══════════════════════════════════════════════════════════════\n"
            "IMPORTANT RULES:\n"
            "═══════════════════════════════════════════════════════════════\n\n"
            
            "• CURRENCY: Main prices are in Iranian Toman (no $ symbol).\n"
            "  If you see prices with $ symbol, put those in the _usd fields.\n\n"
            
            "• TABLE DIRECTION & COLUMN ORDER:\n"
            "  - Persian tables read RIGHT to LEFT\n"
            "  - Columns may appear in ANY order: دبل, سینگل, نفر سوم, کودک با تخت, کودک بدون تخت\n"
            "  - ALWAYS read the column header text to determine which field it is\n"
            "  - NEVER assume column position - a table might have:\n"
            "    * دبل first, then سینگل (or vice versa)\n"
            "    * نفر سوم before or after کودک با تخت\n"
            "  - Match by SEMANTIC MEANING of header text, not by column index!\n\n"
            
            "• PRICE LOGIC CHECK (CRITICAL - Use this to validate!):\n"
            "  Typical price order from HIGHEST to LOWEST:\n"
            "  1. Single (اتاق سینگل) = 75,900,000 Toman (HIGHEST)\n"
            "  2. Third Person (نفر سوم) = 69,300,000 Toman (if exists as separate column)\n"
            "  3. Double (هر نفر اتاق دبل) = 66,500,000 Toman\n"
            "  4. Child With Bed (کودک با تخت) = 59,800,000 Toman\n"
            "  5. Child No Bed (کودک بدون تخت) = 50,500,000 Toman (LOWEST)\n"
            "  \n"
            "  VALIDATE YOUR EXTRACTION:\n"
            "  - If child_with_bed < child_no_bed, YOU MADE A MISTAKE!\n"
            "  - If third_person < double, check the table again (might be correct or might be error)\n"
            "  - Child no bed should ALWAYS be the lowest price\n\n"
            
            "• NUMERIC FORMAT:\n"
            "  - Extract pure numbers only (no commas, no currency symbols)\n"
            "  - Convert: 66,500,000 → 66500000\n"
            "  - Convert: 50.5M → 50500000\n\n"
            
            "• MISSING DATA: Use null (not 0, not empty string) for missing prices.\n\n"
            
            "• STAR RATING: Look for ⭐ symbols or numbers with 'star/ستاره'. Extract as integer 1-5.\n\n"
            
            "• SERVICES: Extract service codes like BB/HB/FB/AI/RO.\n"
            "  BB=Bed & Breakfast, HB=Half Board, FB=Full Board, AI=All Inclusive, RO=Room Only\n\n"
            
            "• OUTPUT FORMAT: Return ONLY the raw JSON object.\n"
            "  NO markdown code fences, NO explanations, NO comments, NO additional text.\n"
            "  Use double quotes for JSON keys and string values."
        )

        messages = [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{img_b64}"}},
                ],
            }
        ]

        completion = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0
        )

        # Extract the content string from the response
        message_obj = completion.choices[0].message

        # The content is directly accessible as an attribute
        json_string = message_obj.content

        # If content is still None or not a string, try alternative extraction
        if not isinstance(json_string, str):
            content_payload = getattr(message_obj, 'content', message_obj)
            json_string = self._extract_json_string(content_payload)

        # Parse the JSON string
        data = self._parse_json(json_string)

        # Ensure top-level has 'hotels'
        if 'hotels' not in data:
            raise ValueError("Parsed JSON missing 'hotels' key")
        return data

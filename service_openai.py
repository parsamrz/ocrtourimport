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
            "You are a precise data extraction expert. Extract ALL hotel pricing tables visible in this image.\n\n"
            "Return ONLY a single JSON object with this exact schema (merge rows from all tables into one list):\n"
            "{\n"
            '  "hotels": [\n'
            "    {\n"
            '      "name": "KINGSTON BUKIT BINTANG+FLAMINGO",\n'
            '      "hotel_1": "KINGSTON BUKIT BINTANG",\n'
            '      "hotel_2": "FLAMINGO",\n'
            '      "hotel_3": null,\n'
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
            "CRITICAL: MULTIPLE TABLES IN ONE IMAGE\n"
            "═══════════════════════════════════════════════════════════════\n"
            "• The image may contain two or more separate tables (e.g., different sections, side-by-side tables, or tables split by headings).\n"
            "• You MUST scan the entire image and extract rows from ALL tables that correspond to hotel pricing.\n"
            "• Merge all extracted rows from every table into a single array under the 'hotels' key.\n"
            "• Do not stop after the first table. Do not output multiple JSON objects. Only one object with a single 'hotels' array.\n"
            "• If tables use different column orders or languages, apply the mapping rules below for each table independently.\n\n"
            "═══════════════════════════════════════════════════════════════\n"
            "CRITICAL COLUMN MAPPING RULES (READ CAREFULLY):\n"
            "═══════════════════════════════════════════════════════════════\n\n"
            "1. HOTEL NAME EXTRACTION → name, hotel_1, hotel_2, hotel_3:\n"
            "   Column headers: hotel / Hotel / HOTEL / نام هتل / هتل\n"
            "   \n"
            "   CRITICAL: Tours may include multiple hotels separated by '+' OR '/' signs.\n"
            "   Both separators are valid and commonly used:\n"
            "   - '+' indicates hotels used sequentially in a tour (e.g., 'HOTEL A+HOTEL B')\n"
            "   - '/' indicates hotel alternatives or combinations (e.g., 'HOTEL A / HOTEL B')\n"
            "   \n"
            "   EXTRACTION RULES:\n"
            "   - 'name': Extract the FULL combined hotel name exactly as shown, preserving separators\n"
            "     Example: 'KINGSTON BUKIT BINTANG+FLAMINGO' or 'SK KLYDE / LA NEW DELHI'\n"
            "   \n"
            "   - 'hotel_1': Extract the FIRST hotel name (before first '+' or '/')\n"
            "     Example: 'KINGSTON BUKIT BINTANG' or 'SK KLYDE'\n"
            "   \n"
            "   - 'hotel_2': Extract the SECOND hotel name (between first and second separator)\n"
            "     Example: 'FLAMINGO' or 'LA NEW DELHI'\n"
            "     Use null if there's no second hotel\n"
            "   \n"
            "   - 'hotel_3': Extract the THIRD hotel name (after second separator)\n"
            "     Use null if there's no third hotel\n"
            "   \n"
            "   Examples:\n"
            "   • 'LAZDANA+RAINBOW PARADISE' → \n"
            "     name='LAZDANA+RAINBOW PARADISE', hotel_1='LAZDANA', hotel_2='RAINBOW PARADISE', hotel_3=null\n"
            "   \n"
            "   • 'SK KLYDE / LA NEW DELHI' → \n"
            "     name='SK KLYDE / LA NEW DELHI', hotel_1='SK KLYDE', hotel_2='LA NEW DELHI', hotel_3=null\n"
            "   \n"
            "   • 'REGAL VISTA / RETREAT AGRA' → \n"
            "     name='REGAL VISTA / RETREAT AGRA', hotel_1='REGAL VISTA', hotel_2='RETREAT AGRA', hotel_3=null\n"
            "   \n"
            "   • 'KINGSTON+FLAMINGO' → \n"
            "     name='KINGSTON+FLAMINGO', hotel_1='KINGSTON', hotel_2='FLAMINGO', hotel_3=null\n"
            "   \n"
            "   • 'HOTEL A / HOTEL B / HOTEL C' → \n"
            "     name='HOTEL A / HOTEL B / HOTEL C', hotel_1='HOTEL A', hotel_2='HOTEL B', hotel_3='HOTEL C'\n"
            "   \n"
            "   • 'ROYAL' (single hotel) → \n"
            "     name='ROYAL', hotel_1='ROYAL', hotel_2=null, hotel_3=null\n"
            "   \n"
            "   Formatting rules:\n"
            "   - Trim whitespace from each hotel name (but preserve spaces between words)\n"
            "   - Preserve capitalization and special characters\n"
            "   - Recognize separators: '+', '/', ' + ', ' / ' (with or without spaces)\n"
            "   - For mixed separators, split on both '+' and '/' characters\n\n"
            
            "2. SINGLE ROOM (One person occupancy) → price_single_toman / price_single_usd:\n"
            "   Persian: اتاق سینگل / یک نفره / تک نفره / 1نفره / سینگل\n"
            "   English: SINGLE / SNG / SGL / Single Room / 1 Person\n"
            "   This is usually the HIGHEST price for room types.\n"
            "   \n"
            "   Special cases:\n"
            "   - If column shows 'SGL: 750 USD + BASE: 20,000,000' → price_single_usd=750, price_single_toman=20000000\n"
            "   - If only BASE column exists → use BASE amount for all _toman fields (flat rate)\n\n"
            
            "3. DOUBLE ROOM (Per person in double occupancy) → price_double_toman / price_double_usd:\n"
            "   Persian: هر نفر اتاق دبل / دو نفره / 2نفره / دبل / هر نفر در اتاق دو تخته\n"
            "   English: DOUBLE / DBL / DBL-pp / Double Room / Per Person Double / 2 Person\n"
            "   Note: 'DBL-pp' means 'Double - per person'\n"
            "   This is price per person when 2 adults share a room. Usually lower than single.\n"
            "   \n"
            "   Special cases:\n"
            "   - If column shows 'DBL-pp: 590 USD + BASE: 20,000,000' → price_double_usd=590, price_double_toman=20000000\n\n"
            
            "4. EXTRA ADULT / THIRD PERSON → third_person_toman:\n"
            "   Persian: نفر سوم / نفر سوم با تخت / سوم / بزرگسال اضافه\n"
            "   English: Extra Adult / EXT ADL / EXTADL / Third Person / 3rd Person / Extra Bed / Third\n"
            "   This is for adding a THIRD person (adult or older child) to the room.\n"
            "   Usually falls between Single and Double, or between Double and Child With Bed.\n"
            "   Example: Single=91.9M, Double=79M, EXT ADL=79M, Child WB=72M\n"
            "   NOTE: EXT ADL and Third Person are the SAME field - both map to third_person_toman.\n\n"
            
            "5. CHILD WITH BED (Child needs extra bed) → child_with_bed_toman / child_with_bed_usd:\n"
            "   Persian: کودک با تخت / کودک با تخت اضافه\n"
            "   English: Child With Bed / CHD WB / CHDWB / CHD W/B / CHD (06-12 WB) / Child Extra Bed\n"
            "   Note: Age ranges like '(06-12 WB)' mean ages 6-12 with bed\n"
            "   This is specifically for a CHILD needing an extra bed.\n"
            "   Usually lower than third_person/extra_adult but higher than child_no_bed.\n"
            "   Example: If Double=66.5M, Third=69.3M, ChildNoBed=50.5M, this might be 59.8M\n\n"
            
            "6. CHILD WITHOUT BED (Child shares parents' bed) → child_no_bed_toman / child_no_bed_usd:\n"
            "   Persian: کودک بدون تخت / کودک بی تخت\n"
            "   English: Child No Bed / Child Without Bed / CHD NB / CHDNB / CHD N/B / CHD (02-06 NB)\n"
            "   Note: Age ranges like '(02-06 NB)' mean ages 2-6 no bed\n"
            "   This is ALWAYS the LOWEST price - child sharing parents' existing bed.\n"
            "   Example: If Single=91.9M, Double=79M, ChildWithBed=72M, this is ~63M\n\n"
            
            "═══════════════════════════════════════════════════════════════\n"
            "IMPORTANT RULES:\n"
            "═══════════════════════════════════════════════════════════════\n\n"
            
            "• CURRENCY & PRICING MODELS:\n"
            "  \n"
            "  Model 1 - SEPARATE CURRENCIES:\n"
            "  - Main prices in Iranian Toman (numbers without $, like 66500000 or 30,000,000)\n"
            "  - If you see prices with $ symbol, put those in the _usd fields\n"
            "  - Both currencies have separate columns\n"
            "  \n"
            "  Model 2 - BASE + USD SUPPLEMENT:\n"
            "  - One BASE price column in Toman (e.g., 20,000,000 or 30,000,000)\n"
            "  - Additional columns show USD SUPPLEMENTS (e.g., 590 USD, 750 USD, 640$)\n"
            "  - In this case:\n"
            "    * Put the BASE Toman amount in the appropriate _toman field based on column header\n"
            "    * Put the USD supplement in the corresponding _usd field\n"
            "    * Example: If BASE column shows 20,000,000 and DBL-pp column shows 590 USD:\n"
            "      → price_double_toman = 20000000\n"
            "      → price_double_usd = 590\n"
            "  \n"
            "  Model 3 - SINGLE PRICE FOR ALL ROOM TYPES:\n"
            "  - If table shows only ONE price column (no separate Single/Double/Child columns)\n"
            "  - This means the price is the SAME for all room types (per person)\n"
            "  - In this case:\n"
            "    * Put the price in price_double_toman (as it's the standard per-person rate)\n"
            "    * Set price_single_toman = same value (since no premium for single occupancy)\n"
            "    * Set third_person_toman = same value\n"
            "    * Set child_with_bed_toman = same value\n"
            "    * Set child_no_bed_toman = same value\n"
            "    * This indicates a flat-rate pricing model\n\n"
            
            "• TABLE DIRECTION & COLUMN ORDER:\n"
            "  Tables can be in ANY order - columns may read LEFT-TO-RIGHT or RIGHT-TO-LEFT:\n"
            "  - English LTR: hotel | STAR | DBL | SNG | EXT ADL | CHD WB | CHD NB\n"
            "  - English RTL: CHD NB | CHD WB | EXT ADL | SNG | DBL | STAR | hotel\n"
            "  - Persian RTL: هتل | ستاره | دبل | سینگل | نفر سوم | کودک با تخت | کودک بدون تخت\n"
            "  \n"
            "  CRITICAL: ALWAYS read the column header text to determine which field it is.\n"
            "  NEVER assume column position or order.\n"
            "  Match by SEMANTIC MEANING of header text, not by column index!\n\n"
            
            "• PRICE LOGIC CHECK (CRITICAL - Use this to validate!):\n"
            "  Typical price order from HIGHEST to LOWEST:\n"
            "  1. Single (SNG/سینگل) = Usually HIGHEST (e.g., 91,900,000 Toman)\n"
            "  2. Extra Adult (EXT ADL/نفر سوم) = Often same as Double or between Single/Double\n"
            "  3. Double (DBL/دبل) = Per person in double room (e.g., 79,000,000 Toman)\n"
            "  4. Child With Bed (CHD WB/کودک با تخت) = Lower than adult prices (e.g., 72,000,000)\n"
            "  5. Child No Bed (CHD NB/کودک بدون تخت) = LOWEST (e.g., 63,000,000 Toman)\n"
            "  \n"
            "  VALIDATE YOUR EXTRACTION:\n"
            "  - If child_with_bed < child_no_bed, YOU MADE A MISTAKE!\n"
            "  - Child no bed should ALWAYS be the lowest price\n"
            "  - If prices seem inverted, re-read the column headers carefully\n\n"
            
            "• NUMERIC FORMAT:\n"
            "  - Extract pure numbers only (no commas, no currency symbols, no spaces)\n"
            "  - Convert: 66,500,000 → 66500000\n"
            "  - Convert: 50.5M → 50500000\n"
            "  - Convert: 76 500 000 → 76500000\n\n"
            
            "• MISSING DATA / N/A VALUES:\n"
            "  - Use null (not 0, not empty string, not 'N/A') for missing prices\n"
            "  - Common indicators: N/A, -, --, empty cell, ?, ??\n"
            "  - Example: If you see 'N/A' in a cell, output null in JSON\n\n"
            
            "• STAR RATING & SERVICES:\n"
            "  - May appear in separate columns or combined (e.g., '3*BB', '5*BB', '4*BB')\n"
            "  - If combined: extract number before * as stars, text after * as services\n"
            "  - Column headers: STAR / Stars / ⭐ / ستاره\n"
            "  - Extract star rating as integer 1-5 (or 2, 3, 4 star - common values)\n"
            "  - Services codes: BB=Bed & Breakfast, HB=Half Board, FB=Full Board, AI=All Inclusive, RO=Room Only\n"
            "  - If no service code found, use null\n\n"
            
            "• ROW EXTRACTION:\n"
            "  - Extract ALL visible hotel rows from ALL tables in the image.\n"
            "  - Each row represents one hotel entry.\n"
            "  - Skip header rows and empty rows.\n"
            "  - Maintain the overall reading order: top-to-bottom, then left-to-right for separate tables.\n\n"
            
            "• OUTPUT FORMAT:\n"
            "  - Return ONLY the raw JSON object\n"
            "  - NO markdown code fences (no ```json or ``` )\n"
            "  - NO explanations, NO comments, NO additional text before or after\n"
            "  - Use double quotes for all JSON keys and string values\n"
            "  - Use null for missing values (not 'null' string)"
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

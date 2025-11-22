from service_openai import VisionExtractor

sample_message = {
    "content": "{\"hotels\":[{\"name\":\"The Verandah\",\"stars\":4,\"services\":\"BB\",\"price_single\":735,\"price_double\":560,\"child_with_bed\":570,\"child_no_bed\":460}]}",
    "refusal": None,
    "role": "assistant",
    "annotations": [],
    "audio": None,
    "function_call": None,
    "tool_calls": None
}

# We won't actually call the API; just exercise the parsing helpers.
ve = VisionExtractor(api_key="DUMMY")
json_string = ve._extract_json_string(sample_message)
parsed = ve._parse_json(json_string)
print("Extracted keys:", list(parsed.keys()))
print("Hotels count:", len(parsed.get("hotels", [])))
print(parsed)


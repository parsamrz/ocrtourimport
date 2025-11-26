from service_openai import VisionExtractor
from parser import normalize_table
from preprocess import preprocess_image
import json
from pathlib import Path


def extract_from_image(image_path: str):
    cleaned = preprocess_image(image_path)

    extractor = VisionExtractor(api_key="")
    data = extractor.extract_table(cleaned)



    # data is guaranteed dict with 'hotels'
    return normalize_table(data)


def export_hotels_to_json(hotel_table, output_path: str) -> None:
    """Export hotels from a HotelTable into a JSON file.

    Args:
        hotel_table: schema.HotelTable instance returned by extract_from_image.
        output_path: Path to the JSON file to write.
    """
    path = Path(output_path)
    # Convert Pydantic model to plain dict, preserving field names
    payload = {"hotels": [h.model_dump() for h in hotel_table.hotels]}
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    image_path = "images/img_2.png"
    result = extract_from_image(image_path)

    print("\n=== Extracted Hotels ===\n")
    for h in result.hotels:
        print(h)

    # Export to JSON file in the current directory
    export_path = "hotels_export.json"
    export_hotels_to_json(result, export_path)
    print(f"\nHotel data exported to {export_path}")

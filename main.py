from service_openai import VisionExtractor
from parser import normalize_table
from preprocess import preprocess_image


def extract_from_image(image_path: str):
    cleaned = preprocess_image(image_path)

    extractor = VisionExtractor(api_key="apikey 8ac8a282-4e05-5b15-8b49-79191d43f8fc")
    data = extractor.extract_table(cleaned)

    # data is guaranteed dict with 'hotels'
    return normalize_table(data)


if __name__ == "__main__":
    image_path = "images/img2.png"
    result = extract_from_image(image_path)

    print("\n=== Extracted Hotels ===\n")
    for h in result.hotels:
        print(h)

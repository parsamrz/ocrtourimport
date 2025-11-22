from service_openai import VisionExtractor
from parser import normalize_table
from preprocess import preprocess_image


def extract_from_image(image_path: str):
    cleaned = preprocess_image(image_path)

    extractor = VisionExtractor(api_key="apikey eaa349e7-869f-5f5f-9562-46112055d4e3")
    data = extractor.extract_table(cleaned)

    # data is guaranteed dict with 'hotels'
    return normalize_table(data)


if __name__ == "__main__":
    image_path = "img2.jpg"
    result = extract_from_image(image_path)

    print("\n=== Extracted Hotels ===\n")
    for h in result.hotels:
        # Format Toman prices
        toman_prices = (
            f"Single: {h.price_single_toman if h.price_single_toman else 'N/A'} | "
            f"Double: {h.price_double_toman if h.price_double_toman else 'N/A'} | "
            f"3rd Person: {h.third_person_toman if h.third_person_toman else 'N/A'} | "
            f"Child w/ bed: {h.child_with_bed_toman if h.child_with_bed_toman else 'N/A'} | "
            f"Child no bed: {h.child_no_bed_toman if h.child_no_bed_toman else 'N/A'}"
        )

        # Format USD prices if available
        usd_prices = ""
        if any([h.price_single_usd, h.price_double_usd, h.third_person_usd, h.child_with_bed_usd, h.child_no_bed_usd]):
            usd_prices = (
                f"\n  USD: Single: ${h.price_single_usd if h.price_single_usd else 'N/A'} | "
                f"Double: ${h.price_double_usd if h.price_double_usd else 'N/A'} | "
                f"3rd Person: ${h.third_person_usd if h.third_person_usd else 'N/A'} | "
                f"Child w/ bed: ${h.child_with_bed_usd if h.child_with_bed_usd else 'N/A'} | "
                f"Child no bed: ${h.child_no_bed_usd if h.child_no_bed_usd else 'N/A'}"
            )

        print(f"{h.name} | ⭐ {h.stars} | {h.services}")
        print(f"  Toman: {toman_prices}{usd_prices}")
        print()

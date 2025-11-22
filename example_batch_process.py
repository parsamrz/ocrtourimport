"""
Example: Batch process multiple images and export to CSV
"""
import csv
import glob
from main import extract_from_image


def export_to_csv(result, filename):
    """Export extracted hotel data to CSV file"""
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        fieldnames = [
            'name', 'stars', 'services',
            'price_single_toman', 'price_double_toman', 'third_person_toman',
            'child_with_bed_toman', 'child_no_bed_toman',
            'price_single_usd', 'price_double_usd', 'third_person_usd',
            'child_with_bed_usd', 'child_no_bed_usd'
        ]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        for hotel in result.hotels:
            writer.writerow(hotel.dict())

    print(f"✓ Exported to {filename}")


def process_multiple_images(image_pattern="*.jpg"):
    """Process all images matching the pattern"""
    all_hotels = []

    for image_path in glob.glob(image_pattern):
        print(f"\n📸 Processing: {image_path}")
        try:
            result = extract_from_image(image_path)
            print(f"   ✓ Extracted {len(result.hotels)} hotels")
            all_hotels.extend(result.hotels)
        except Exception as e:
            print(f"   ✗ Error: {e}")

    return all_hotels


if __name__ == "__main__":
    # Example 1: Process a single image and export
    print("=== Example 1: Single Image ===")
    result = extract_from_image("img.jpg")
    export_to_csv(result, "hotels_output.csv")

    # Example 2: Process multiple images
    # print("\n=== Example 2: Multiple Images ===")
    # all_hotels = process_multiple_images("images/*.jpg")
    # print(f"\n✓ Total hotels extracted: {len(all_hotels)}")


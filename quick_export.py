"""
Quick Extract & Export Script
Extract hotel data from an image and export to CSV/Excel
"""
from main import extract_from_image
from export_data import export_hotels

def quick_export(image_path: str, output_name: str = "hotels"):
    """
    Extract data from image and export to CSV and Excel

    Args:
        image_path: Path to the hotel table image
        output_name: Base name for output files (without extension)
    """
    print(f"📸 Processing image: {image_path}")
    print("⏳ Extracting data...")

    try:
        # Extract data
        result = extract_from_image(image_path)

        print(f"✓ Extracted {len(result.hotels)} hotels\n")

        # Export to files
        files = export_hotels(
            result,
            csv_file=f"{output_name}.csv",
            excel_file=f"{output_name}.xlsx",
            show_summary=True
        )

        print("\n" + "="*60)
        print("✓ EXPORT COMPLETE!")
        print("="*60)
        for format_type, filepath in files.items():
            print(f"  {format_type.upper()}: {filepath}")
        print("="*60)

    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    import sys

    # Check if image path provided as argument
    if len(sys.argv) > 1:
        image_path = sys.argv[1]
        output_name = sys.argv[2] if len(sys.argv) > 2 else "hotels"
    else:
        # Default values
        image_path = "img2.jpg"
        output_name = "hotels_export"

    quick_export(image_path, output_name)


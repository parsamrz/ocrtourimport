"""
Batch Process Multiple Images
Extract hotel data from multiple images and combine into one export file
"""
import glob
import os
from typing import List
from main import extract_from_image
from export_data import DataExporter
from schema import HotelTable, HotelEntry


def batch_extract(image_pattern: str = "*.jpg", output_name: str = "hotels_batch"):
    """
    Process multiple images and combine results into single export

    Args:
        image_pattern: Glob pattern for images (e.g., "*.jpg", "images/*.png")
        output_name: Base name for output files
    """
    print("="*60)
    print("BATCH HOTEL DATA EXTRACTION")
    print("="*60)

    # Find all matching images
    image_files = glob.glob(image_pattern)

    if not image_files:
        print(f"✗ No images found matching pattern: {image_pattern}")
        return

    print(f"Found {len(image_files)} images to process\n")

    all_hotels = []
    successful = 0
    failed = 0

    for idx, image_path in enumerate(image_files, 1):
        print(f"[{idx}/{len(image_files)}] Processing: {image_path}")

        try:
            result = extract_from_image(image_path)
            hotel_count = len(result.hotels)

            # Add source image info to hotel names (optional)
            image_name = os.path.basename(image_path)
            for hotel in result.hotels:
                all_hotels.append(hotel)

            print(f"  ✓ Extracted {hotel_count} hotels")
            successful += 1

        except Exception as e:
            print(f"  ✗ Error: {e}")
            failed += 1

        print()

    # Summary
    print("="*60)
    print("BATCH PROCESSING COMPLETE")
    print("="*60)
    print(f"Successfully processed: {successful}/{len(image_files)} images")
    print(f"Failed: {failed}/{len(image_files)} images")
    print(f"Total hotels extracted: {len(all_hotels)}")
    print("="*60 + "\n")

    if all_hotels:
        # Create combined HotelTable
        combined_data = HotelTable(hotels=all_hotels)

        # Export
        print("Exporting combined data...\n")
        exporter = DataExporter(combined_data)

        exporter.print_summary()

        csv_file = exporter.to_csv(f"{output_name}.csv")

        try:
            excel_file = exporter.to_excel(f"{output_name}.xlsx")
        except ImportError:
            print("⚠ Excel export skipped (openpyxl not installed)")

        print("\n✓ Batch export complete!")
    else:
        print("✗ No hotels extracted. Nothing to export.")


def batch_extract_separate(image_pattern: str = "*.jpg", output_dir: str = "exports"):
    """
    Process multiple images and create separate export for each

    Args:
        image_pattern: Glob pattern for images
        output_dir: Directory to save exports
    """
    import os

    # Create output directory
    os.makedirs(output_dir, exist_ok=True)

    print("="*60)
    print("BATCH HOTEL DATA EXTRACTION (SEPARATE FILES)")
    print("="*60)

    image_files = glob.glob(image_pattern)

    if not image_files:
        print(f"✗ No images found matching pattern: {image_pattern}")
        return

    print(f"Found {len(image_files)} images to process\n")

    successful = 0
    failed = 0

    for idx, image_path in enumerate(image_files, 1):
        print(f"[{idx}/{len(image_files)}] Processing: {image_path}")

        try:
            result = extract_from_image(image_path)

            # Generate output filename
            base_name = os.path.splitext(os.path.basename(image_path))[0]
            output_base = os.path.join(output_dir, base_name)

            # Export
            exporter = DataExporter(result)
            exporter.to_csv(f"{output_base}.csv")

            try:
                exporter.to_excel(f"{output_base}.xlsx")
            except ImportError:
                pass

            print(f"  ✓ Exported {len(result.hotels)} hotels")
            successful += 1

        except Exception as e:
            print(f"  ✗ Error: {e}")
            failed += 1

        print()

    print("="*60)
    print(f"Successfully processed: {successful}/{len(image_files)}")
    print(f"Failed: {failed}/{len(image_files)}")
    print(f"Exports saved to: {output_dir}/")
    print("="*60)


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        mode = sys.argv[1]

        if mode == "combined":
            # Combine all extractions into one file
            pattern = sys.argv[2] if len(sys.argv) > 2 else "*.jpg"
            output = sys.argv[3] if len(sys.argv) > 3 else "hotels_batch"
            batch_extract(pattern, output)

        elif mode == "separate":
            # Create separate file for each image
            pattern = sys.argv[2] if len(sys.argv) > 2 else "*.jpg"
            output_dir = sys.argv[3] if len(sys.argv) > 3 else "exports"
            batch_extract_separate(pattern, output_dir)

        else:
            print("Usage:")
            print("  python batch_export.py combined [pattern] [output_name]")
            print("  python batch_export.py separate [pattern] [output_dir]")
    else:
        # Default: combined mode
        print("Running in COMBINED mode (default)")
        print("To process separately, run: python batch_export.py separate\n")
        batch_extract("*.jpg", "hotels_batch")


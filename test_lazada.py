"""
Test script to extract all hotels and find Lazada Hotel
"""
from main import extract_from_image

print("Testing with img.jpg...")
result = extract_from_image("img.jpg")

print(f"\nTotal hotels found: {len(result.hotels)}\n")

# Find Lazada Hotel
for h in result.hotels:
    if "Lazada" in h.name or "lazada" in h.name.lower():
        print(f"FOUND LAZADA HOTEL:")
        print(f"  Name: {h.name}")
        print(f"  Stars: {h.stars}")
        print(f"  Services: {h.services}")
        print(f"  Single (Toman): {h.price_single_toman}")
        print(f"  Double (Toman): {h.price_double_toman}")
        print(f"  Child with bed (Toman): {h.child_with_bed_toman}")
        print(f"  Child no bed (Toman): {h.child_no_bed_toman}")
        print()

        # Check if prices are in correct order
        prices = [
            ("Single", h.price_single_toman),
            ("Double", h.price_double_toman),
            ("Child with bed", h.child_with_bed_toman),
            ("Child no bed", h.child_no_bed_toman)
        ]

        print("  Price validation:")
        if h.price_single_toman and h.price_double_toman:
            if h.price_single_toman > h.price_double_toman:
                print("    ✓ Single > Double: CORRECT")
            else:
                print("    ✗ Single < Double: WRONG!")

        if h.child_with_bed_toman and h.child_no_bed_toman:
            if h.child_with_bed_toman > h.child_no_bed_toman:
                print("    ✓ Child with bed > Child no bed: CORRECT")
            else:
                print("    ✗ Child with bed < Child no bed: WRONG!")

# If not found, list all hotels
if not any("Lazada" in h.name or "lazada" in h.name.lower() for h in result.hotels):
    print("\nLazada Hotel not found. All hotels:")
    for idx, h in enumerate(result.hotels, 1):
        print(f"{idx}. {h.name}")


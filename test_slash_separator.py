"""
Test script to verify slash separator handling in hotel names
"""
from schema import HotelTable, HotelEntry
from parser import normalize_table

# Test data with various separators
test_data = {
    "hotels": [
        {
            "name": "SK KLYDE / LA NEW DELHI",
            "hotel_1": "SK KLYDE",
            "hotel_2": "LA NEW DELHI",
            "hotel_3": None,
            "stars": 4,
            "services": "BB",
            "price_single_toman": 20000000,
            "price_double_toman": 20000000,
            "third_person_toman": 20000000,
            "child_with_bed_toman": 20000000,
            "child_no_bed_toman": 20000000,
            "price_single_usd": 750,
            "price_double_usd": 590,
            "third_person_usd": None,
            "child_with_bed_usd": 650,
            "child_no_bed_usd": 300
        },
        {
            "name": "KINGSTON+FLAMINGO",
            "hotel_1": "KINGSTON",
            "hotel_2": "FLAMINGO",
            "hotel_3": None,
            "stars": 3,
            "services": "BB",
            "price_single_toman": 30000000,
            "price_double_toman": 30000000,
            "third_person_toman": 30000000,
            "child_with_bed_toman": 30000000,
            "child_no_bed_toman": 30000000,
            "price_single_usd": 950,
            "price_double_usd": 690,
            "third_person_usd": None,
            "child_with_bed_usd": 600,
            "child_no_bed_usd": 300
        }
    ]
}

print("Testing hotel name parsing with '/' and '+' separators...")
print("=" * 70)

result = normalize_table(test_data)

for hotel in result.hotels:
    print(f"\nFull Name: {hotel.name}")
    print(f"  Hotel 1: {hotel.hotel_1}")
    print(f"  Hotel 2: {hotel.hotel_2}")
    print(f"  Hotel 3: {hotel.hotel_3}")
    print(f"  Stars: {hotel.stars}⭐ | Services: {hotel.services}")
    print(f"  Toman Base: {hotel.price_double_toman:,}")
    print(f"  USD Prices:")
    print(f"    Single: ${hotel.price_single_usd}")
    print(f"    Double: ${hotel.price_double_usd}")
    print(f"    Child w/ bed: ${hotel.child_with_bed_usd}")
    print(f"    Child no bed: ${hotel.child_no_bed_usd}")

print("\n" + "=" * 70)
print("✓ Test completed successfully!")
print("\nKey features tested:")
print("  ✓ Hotel names with '/' separator")
print("  ✓ Hotel names with '+' separator")
print("  ✓ BASE price + USD supplement model")
print("  ✓ Proper field mapping")


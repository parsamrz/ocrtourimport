"""
Test script to verify multi-hotel extraction from hotel tables
"""
import json
import os
from service_openai import VisionExtractor
from schema import HotelTable

def test_extraction():
    # Get API key from environment
    # api_key = os.getenv("OPENAI_API_KEY")
    # if not api_key:
    #     print("ERROR: OPENAI_API_KEY environment variable not set")
    #     return

    # Initialize extractor
    extractor = VisionExtractor(api_key="apikey 8ac8a282-4e05-5b15-8b49-79191d43f8fc")

    # Test with image 2 (has clear multi-hotel examples)
    image_path = "images/img2.jpg"

    if not os.path.exists(image_path):
        print(f"ERROR: Image not found at {image_path}")
        return

    print(f"Extracting hotels from {image_path}...")
    print("=" * 80)

    try:
        # Extract data
        result = extractor.extract_table(image_path)

        # Validate with Pydantic schema
        hotel_table = HotelTable(**result)

        print(f"\n✅ Successfully extracted {len(hotel_table.hotels)} hotel entries\n")

        # Display results
        for idx, hotel in enumerate(hotel_table.hotels, 1):
            print(f"Hotel Entry #{idx}")
            print("-" * 80)
            print(f"Full Name:    {hotel.name}")
            print(f"Hotel 1:      {hotel.hotel_1}")
            print(f"Hotel 2:      {hotel.hotel_2 if hotel.hotel_2 else 'N/A'}")
            print(f"Hotel 3:      {hotel.hotel_3 if hotel.hotel_3 else 'N/A'}")
            print(f"Stars:        {hotel.stars}*")
            print(f"Services:     {hotel.services}")
            print(f"Single:       {hotel.price_single_toman:,} Toman" if hotel.price_single_toman else "Single:       N/A")
            print(f"Double:       {hotel.price_double_toman:,} Toman" if hotel.price_double_toman else "Double:       N/A")
            print(f"Extra Adult:  {hotel.third_person_toman:,} Toman" if hotel.third_person_toman else "Extra Adult:  N/A")
            print(f"Child w/Bed:  {hotel.child_with_bed_toman:,} Toman" if hotel.child_with_bed_toman else "Child w/Bed:  N/A")
            print(f"Child no Bed: {hotel.child_no_bed_toman:,} Toman" if hotel.child_no_bed_toman else "Child no Bed: N/A")
            print()

        # Save to JSON file
        output_file = "extracted_hotels_multi.json"
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, ensure_ascii=False)

        print(f"✅ Results saved to {output_file}")

        # Validation checks
        print("\n" + "=" * 80)
        print("VALIDATION CHECKS:")
        print("=" * 80)

        multi_hotel_count = sum(1 for h in hotel_table.hotels if h.hotel_2 is not None)
        single_hotel_count = len(hotel_table.hotels) - multi_hotel_count

        print(f"✅ Single hotel entries:  {single_hotel_count}")
        print(f"✅ Multi-hotel entries:   {multi_hotel_count}")

        # Check for proper hotel splitting
        for hotel in hotel_table.hotels:
            if '+' in hotel.name:
                if not hotel.hotel_2:
                    print(f"⚠️  WARNING: '{hotel.name}' has '+' but hotel_2 is None")
                else:
                    print(f"✅ '{hotel.name}' → hotel_1='{hotel.hotel_1}', hotel_2='{hotel.hotel_2}'")

    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_extraction()


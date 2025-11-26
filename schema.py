from pydantic import BaseModel
from typing import List, Optional

class HotelEntry(BaseModel):
    name: str  # Full combined name (e.g., "KINGSTON BUKIT BINTANG+FLAMINGO")
    hotel_1: str  # First hotel name (e.g., "KINGSTON BUKIT BINTANG")
    hotel_2: Optional[str] = None  # Second hotel name (e.g., "FLAMINGO")
    hotel_3: Optional[str] = None  # Third hotel name (if exists)
    stars: int
    # Allow services to be missing/null in model responses
    services: Optional[str] = None

    # Prices in Iranian Toman (main currency)
    price_single_toman: Optional[float] = None
    price_double_toman: Optional[float] = None
    third_person_toman: Optional[float] = None  # نفر سوم (third person/extra adult)
    child_with_bed_toman: Optional[float] = None
    child_no_bed_toman: Optional[float] = None

    # Optional prices in US Dollars
    price_single_usd: Optional[float] = None
    price_double_usd: Optional[float] = None
    third_person_usd: Optional[float] = None  # نفر سوم in USD
    child_with_bed_usd: Optional[float] = None
    child_no_bed_usd: Optional[float] = None
    description: Optional[str] = None

class HotelTable(BaseModel):
    hotels: List[HotelEntry]

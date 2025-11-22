from schema import HotelTable, HotelEntry

def normalize_table(raw_json: dict) -> HotelTable:
    """
    Convert model output to validated structure.
    """

    return HotelTable(**raw_json)

"""
Export extracted hotel data to Excel or CSV format
"""
import csv
import json
from typing import List
from datetime import datetime
from schema import HotelTable, HotelEntry

try:
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    EXCEL_AVAILABLE = True
except ImportError:
    EXCEL_AVAILABLE = False
    print("Warning: openpyxl not installed. Excel export will not be available.")
    print("Install with: pip install openpyxl")


class DataExporter:
    """Export hotel data to various formats"""

    def __init__(self, hotel_data: HotelTable):
        self.hotel_data = hotel_data

    def to_csv(self, filename: str = None) -> str:
        """
        Export hotel data to CSV file

        Args:
            filename: Output CSV filename (default: hotels_YYYYMMDD_HHMMSS.csv)

        Returns:
            Path to the created CSV file
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"hotels_{timestamp}.csv"

        # Define all fields
        fieldnames = [
            'name',
            'hotel_1',
            'hotel_2',
            'hotel_3',
            'stars',
            'services',
            'price_single_toman',
            'price_double_toman',
            'third_person_toman',
            'child_with_bed_toman',
            'child_no_bed_toman',
            'price_single_usd',
            'price_double_usd',
            'third_person_usd',
            'child_with_bed_usd',
            'child_no_bed_usd'
        ]

        with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()

            for hotel in self.hotel_data.hotels:
                writer.writerow(hotel.model_dump())

        print(f"✓ CSV exported to: {filename}")
        return filename

    def to_excel(self, filename: str = None) -> str:
        """
        Export hotel data to Excel file with formatting

        Args:
            filename: Output Excel filename (default: hotels_YYYYMMDD_HHMMSS.xlsx)

        Returns:
            Path to the created Excel file
        """
        if not EXCEL_AVAILABLE:
            raise ImportError("openpyxl is required for Excel export. Install with: pip install openpyxl")

        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"hotels_{timestamp}.xlsx"

        # Create workbook
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Hotels"

        # Define headers
        headers = [
            'Hotel Name (Full)',
            'Hotel 1',
            'Hotel 2',
            'Hotel 3',
            'Stars',
            'Services',
            'Single (Toman)',
            'Double (Toman)',
            '3rd Person (Toman)',
            'Child w/ Bed (Toman)',
            'Child No Bed (Toman)',
            'Single (USD)',
            'Double (USD)',
            '3rd Person (USD)',
            'Child w/ Bed (USD)',
            'Child No Bed (USD)'
        ]

        # Style definitions
        header_font = Font(bold=True, color="FFFFFF", size=11)
        header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        header_alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

        border_thin = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )

        # Write headers
        for col_num, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col_num, value=header)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_alignment
            cell.border = border_thin

        # Write data
        for row_num, hotel in enumerate(self.hotel_data.hotels, 2):
            data = [
                hotel.name,
                hotel.hotel_1,
                hotel.hotel_2,
                hotel.hotel_3,
                hotel.stars,
                hotel.services,
                hotel.price_single_toman,
                hotel.price_double_toman,
                hotel.third_person_toman,
                hotel.child_with_bed_toman,
                hotel.child_no_bed_toman,
                hotel.price_single_usd,
                hotel.price_double_usd,
                hotel.third_person_usd,
                hotel.child_with_bed_usd,
                hotel.child_no_bed_usd
            ]

            for col_num, value in enumerate(data, 1):
                cell = ws.cell(row=row_num, column=col_num, value=value)
                cell.border = border_thin
                cell.alignment = Alignment(vertical="center")

                # Format numbers
                if col_num >= 7 and value is not None:
                    if col_num <= 11:  # Toman columns
                        cell.number_format = '#,##0'
                    else:  # USD columns
                        cell.number_format = '$#,##0.00'

        # Adjust column widths
        column_widths = {
            'A': 35,  # Hotel Name (Full)
            'B': 25,  # Hotel 1
            'C': 25,  # Hotel 2
            'D': 25,  # Hotel 3
            'E': 8,   # Stars
            'F': 10,  # Services
            'G': 15,  # Single Toman
            'H': 15,  # Double Toman
            'I': 15,  # 3rd Person Toman
            'J': 18,  # Child w/ Bed Toman
            'K': 18,  # Child No Bed Toman
            'L': 12,  # Single USD
            'M': 12,  # Double USD
            'N': 12,  # 3rd Person USD
            'O': 15,  # Child w/ Bed USD
            'P': 15,  # Child No Bed USD
        }

        for col, width in column_widths.items():
            ws.column_dimensions[col].width = width

        # Freeze header row
        ws.freeze_panes = 'A2'

        # Save workbook
        wb.save(filename)
        print(f"✓ Excel exported to: {filename}")
        return filename

    def to_json(self, filename: str = None, pretty: bool = True) -> str:
        """
        Export hotel data to JSON file

        Args:
            filename: Output JSON filename (default: hotels_YYYYMMDD_HHMMSS.json)
            pretty: Whether to format JSON with indentation

        Returns:
            Path to the created JSON file
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"hotels_{timestamp}.json"

        with open(filename, 'w', encoding='utf-8') as f:
            if pretty:
                json.dump(self.hotel_data.model_dump(), f, indent=2, ensure_ascii=False)
            else:
                json.dump(self.hotel_data.model_dump(), f, ensure_ascii=False)

        print(f"✓ JSON exported to: {filename}")
        return filename

    def print_summary(self):
        """Print a summary of the extracted data"""
        print(f"\n{'='*60}")
        print(f"EXTRACTION SUMMARY")
        print(f"{'='*60}")
        print(f"Total Hotels: {len(self.hotel_data.hotels)}")

        # Count hotels with USD pricing
        hotels_with_usd = sum(
            1 for h in self.hotel_data.hotels
            if any([h.price_single_usd, h.price_double_usd, h.third_person_usd,
                   h.child_with_bed_usd, h.child_no_bed_usd])
        )
        print(f"Hotels with USD pricing: {hotels_with_usd}")

        # Star rating distribution
        star_counts = {}
        for h in self.hotel_data.hotels:
            star_counts[h.stars] = star_counts.get(h.stars, 0) + 1

        print(f"\nStar Rating Distribution:")
        for stars in sorted(star_counts.keys()):
            print(f"  {stars}⭐: {star_counts[stars]} hotels")

        # Price ranges (Toman)
        valid_singles = [h.price_single_toman for h in self.hotel_data.hotels if h.price_single_toman]
        valid_doubles = [h.price_double_toman for h in self.hotel_data.hotels if h.price_double_toman]

        if valid_singles:
            print(f"\nSingle Room Price Range (Toman):")
            print(f"  Min: {min(valid_singles):,.0f}")
            print(f"  Max: {max(valid_singles):,.0f}")
            print(f"  Avg: {sum(valid_singles)/len(valid_singles):,.0f}")

        if valid_doubles:
            print(f"\nDouble Room Price Range (Toman):")
            print(f"  Min: {min(valid_doubles):,.0f}")
            print(f"  Max: {max(valid_doubles):,.0f}")
            print(f"  Avg: {sum(valid_doubles)/len(valid_doubles):,.0f}")

        print(f"{'='*60}\n")


def export_hotels(hotel_data: HotelTable,
                  csv_file: str = None,
                  excel_file: str = None,
                  json_file: str = None,
                  show_summary: bool = True):
    """
    Convenience function to export hotel data to multiple formats

    Args:
        hotel_data: HotelTable object with extracted data
        csv_file: CSV filename (if None, will auto-generate)
        excel_file: Excel filename (if None, will auto-generate)
        json_file: JSON filename (if None, will auto-generate)
        show_summary: Whether to print data summary

    Returns:
        Dictionary with paths to created files
    """
    exporter = DataExporter(hotel_data)
    results = {}

    if show_summary:
        exporter.print_summary()

    # Export CSV (always available)
    if csv_file is not None or csv_file != False:
        results['csv'] = exporter.to_csv(csv_file)

    # Export Excel (if openpyxl available)
    if excel_file is not None or excel_file != False:
        try:
            results['excel'] = exporter.to_excel(excel_file)
        except ImportError as e:
            print(f"⚠ Skipping Excel export: {e}")

    # Export JSON (if requested)
    if json_file is not None:
        results['json'] = exporter.to_json(json_file)

    return results


if __name__ == "__main__":
    # Example usage
    from main import extract_from_image

    print("Extracting data from image...")
    result = extract_from_image("img.jpg")

    print("\nExporting data...")
    files = export_hotels(
        result,
        csv_file="hotels_output.csv",
        excel_file="hotels_output.xlsx",
        json_file="hotels_output.json",
        show_summary=True
    )

    print("\n✓ Export complete!")
    print(f"Files created: {list(files.values())}")


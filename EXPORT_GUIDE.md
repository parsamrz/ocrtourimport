# Export Data Guide

## Quick Start

### Install Required Packages

```bash
# For CSV export (already available)
# No additional packages needed

# For Excel export (recommended)
pip install openpyxl
```

### Export Single Image

```bash
# Extract and export (creates CSV and Excel)
python quick_export.py img.jpg hotels_output
```

This will create:
- `hotels_output.csv` - CSV file
- `hotels_output.xlsx` - Excel file (if openpyxl installed)

### Export Multiple Images

```bash
# Combine all images into one file
python batch_export.py combined *.jpg hotels_all

# Create separate file for each image
python batch_export.py separate *.jpg exports/
```

## Usage Examples

### 1. Simple CSV Export

```python
from main import extract_from_image
from export_data import DataExporter

# Extract data
result = extract_from_image("hotel_table.jpg")

# Export to CSV
exporter = DataExporter(result)
exporter.to_csv("my_hotels.csv")
```

### 2. Excel Export with Formatting

```python
from main import extract_from_image
from export_data import DataExporter

# Extract data
result = extract_from_image("hotel_table.jpg")

# Export to Excel (with nice formatting)
exporter = DataExporter(result)
exporter.to_excel("my_hotels.xlsx")
```

### 3. Export to Multiple Formats

```python
from main import extract_from_image
from export_data import export_hotels

# Extract data
result = extract_from_image("hotel_table.jpg")

# Export to all formats
files = export_hotels(
    result,
    csv_file="hotels.csv",
    excel_file="hotels.xlsx",
    json_file="hotels.json",
    show_summary=True
)

print(files)  # {'csv': 'hotels.csv', 'excel': 'hotels.xlsx', 'json': 'hotels.json'}
```

### 4. Auto-Generated Filenames with Timestamps

```python
from main import extract_from_image
from export_data import DataExporter

result = extract_from_image("hotel_table.jpg")
exporter = DataExporter(result)

# Auto-generate filename with timestamp
# Creates: hotels_20250122_143022.csv
csv_file = exporter.to_csv()

# Creates: hotels_20250122_143022.xlsx
excel_file = exporter.to_excel()
```

### 5. Process Multiple Images (Combined)

```python
from batch_export import batch_extract

# Process all JPG images and combine into one file
batch_extract("*.jpg", "all_hotels")
```

### 6. Process Multiple Images (Separate Files)

```python
from batch_export import batch_extract_separate

# Create separate CSV/Excel for each image
batch_extract_separate("images/*.jpg", "exports")
```

## Output Formats

### CSV Format

```csv
name,stars,services,price_single_toman,price_double_toman,third_person_toman,child_with_bed_toman,child_no_bed_toman,price_single_usd,price_double_usd,third_person_usd,child_with_bed_usd,child_no_bed_usd
Best Western Patong,4,BB,30000000,30000000,30000000,30000000,30000000,1365,880,,,585
Heritage Krabi,4,BB,30000000,30000000,30000000,30000000,30000000,1400,895,,,595
```

### Excel Format

The Excel export includes:
- ✅ **Formatted headers** (blue background, white text, bold)
- ✅ **Number formatting** (Toman with thousands separator, USD with $ symbol)
- ✅ **Frozen header row** (stays visible when scrolling)
- ✅ **Borders** around all cells
- ✅ **Auto-sized columns** for readability
- ✅ **Center-aligned** headers

Example:
| Hotel Name | Stars | Services | Single (Toman) | Double (Toman) | 3rd Person (Toman) | Child w/ Bed (Toman) | Child No Bed (Toman) |
|------------|-------|----------|----------------|----------------|--------------------|--------------------|---------------------|
| Best Western Patong | 4 | BB | 30,000,000 | 30,000,000 | 30,000,000 | 30,000,000 | 30,000,000 |

### JSON Format

```json
{
  "hotels": [
    {
      "name": "Best Western Patong",
      "stars": 4,
      "services": "BB",
      "price_single_toman": 30000000.0,
      "price_double_toman": 30000000.0,
      "third_person_toman": 30000000.0,
      "child_with_bed_toman": 30000000.0,
      "child_no_bed_toman": 30000000.0,
      "price_single_usd": 1365.0,
      "price_double_usd": 880.0,
      "third_person_usd": null,
      "child_with_bed_usd": null,
      "child_no_bed_usd": 585.0
    }
  ]
}
```

## Command Line Usage

### Quick Export Script

```bash
# Extract from specific image
python quick_export.py img.jpg output_name

# Extract from default image (img.jpg)
python quick_export.py
```

### Batch Export Script

```bash
# Combine all JPG images
python batch_export.py combined *.jpg combined_output

# Combine all PNG images
python batch_export.py combined *.png combined_output

# Separate files for each image
python batch_export.py separate *.jpg exports/

# Process images from specific folder
python batch_export.py combined "images/*.jpg" all_hotels
```

## Export Features

### DataExporter Class Methods

```python
exporter = DataExporter(hotel_data)

# Export to CSV
exporter.to_csv("output.csv")

# Export to Excel with formatting
exporter.to_excel("output.xlsx")

# Export to JSON (pretty formatted)
exporter.to_json("output.json", pretty=True)

# Print data summary
exporter.print_summary()
```

### Data Summary

The `print_summary()` method shows:
- Total number of hotels
- Number of hotels with USD pricing
- Star rating distribution
- Price ranges (min, max, average)

Example output:
```
============================================================
EXTRACTION SUMMARY
============================================================
Total Hotels: 27
Hotels with USD pricing: 25

Star Rating Distribution:
  3⭐: 8 hotels
  4⭐: 15 hotels
  5⭐: 4 hotels

Single Room Price Range (Toman):
  Min: 30,000,000
  Max: 183,400,000
  Avg: 65,555,556

Double Room Price Range (Toman):
  Min: 30,000,000
  Max: 120,400,000
  Avg: 52,222,222
============================================================
```

## Integration Examples

### Flask Web App Integration

```python
from flask import Flask, request, send_file
from main import extract_from_image
from export_data import DataExporter
import os

app = Flask(__name__)

@app.route('/upload', methods=['POST'])
def upload_and_export():
    file = request.files['image']
    
    # Save uploaded file
    filepath = f"uploads/{file.filename}"
    file.save(filepath)
    
    # Extract data
    result = extract_from_image(filepath)
    
    # Export to Excel
    exporter = DataExporter(result)
    excel_file = exporter.to_excel("output.xlsx")
    
    # Send file to user
    return send_file(excel_file, as_attachment=True)
```

### Django View Integration

```python
from django.http import HttpResponse
from main import extract_from_image
from export_data import DataExporter

def extract_and_download(request):
    # Handle uploaded image
    image = request.FILES['hotel_image']
    
    # Save temporarily
    with open('temp.jpg', 'wb+') as f:
        for chunk in image.chunks():
            f.write(chunk)
    
    # Extract and export
    result = extract_from_image('temp.jpg')
    exporter = DataExporter(result)
    csv_file = exporter.to_csv('output.csv')
    
    # Return as download
    with open(csv_file, 'rb') as f:
        response = HttpResponse(f.read(), content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="hotels.csv"'
        return response
```

## Tips & Best Practices

### 1. Always Use UTF-8 Encoding

The CSV exporter uses `utf-8-sig` encoding to ensure proper display of Persian text in Excel:

```python
exporter.to_csv("hotels.csv")  # Automatically uses utf-8-sig
```

### 2. Handle Large Batches

For processing many images:

```python
import time
from batch_export import batch_extract

# Add delay between requests to avoid rate limiting
batch_extract("images/*.jpg", "batch_output")
```

### 3. Error Handling

```python
from main import extract_from_image
from export_data import DataExporter

try:
    result = extract_from_image("hotel.jpg")
    exporter = DataExporter(result)
    exporter.to_csv("output.csv")
    print("✓ Export successful")
except Exception as e:
    print(f"✗ Export failed: {e}")
```

### 4. Validate Data Before Export

```python
result = extract_from_image("hotel.jpg")

# Check if any hotels were extracted
if len(result.hotels) == 0:
    print("Warning: No hotels found in image")
else:
    exporter = DataExporter(result)
    exporter.to_csv("output.csv")
```

## Troubleshooting

### Issue: Excel export not working

**Solution:** Install openpyxl
```bash
pip install openpyxl
```

### Issue: Persian text showing as ??? in CSV

**Solution:** Open CSV with proper encoding
- Excel: Data → From Text → UTF-8 encoding
- Or use the Excel export instead (handles encoding automatically)

### Issue: Numbers formatted incorrectly in Excel

**Solution:** The Excel exporter automatically formats:
- Toman prices with thousands separator (e.g., 30,000,000)
- USD prices with $ symbol (e.g., $585.00)

### Issue: Batch processing too slow

**Solution:** Process images in parallel (advanced):
```python
from concurrent.futures import ThreadPoolExecutor

def process_image(image_path):
    return extract_from_image(image_path)

with ThreadPoolExecutor(max_workers=3) as executor:
    results = list(executor.map(process_image, image_files))
```

## API Reference

See `export_data.py` for full API documentation.

Key classes:
- `DataExporter`: Main export class
- `export_hotels()`: Convenience function for multiple formats


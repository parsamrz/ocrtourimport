# Hotel Table Extraction from Images

This project extracts hotel pricing tables from images using OpenAI's Vision API (or compatible models) and converts them into structured data.

## Features

- 🖼️ **Image Preprocessing**: Enhances image quality for better OCR accuracy
- 🤖 **AI-Powered Extraction**: Uses OpenAI Vision API to recognize and extract table data
- ✅ **Data Validation**: Uses Pydantic models to ensure data integrity
- 🔄 **Robust JSON Parsing**: Handles various formatting issues from AI responses

## Project Structure

```
ocrtourimport/
├── main.py              # Main entry point
├── service_openai.py    # OpenAI Vision API integration
├── preprocess.py        # Image preprocessing utilities
├── parser.py            # Data normalization
├── schema.py            # Pydantic data models
└── README.md            # This file
```

## Installation

1. Install Python 3.8 or higher

2. Install required dependencies:
```bash
pip install openai pillow pydantic
```

## Configuration

Update the API key in `main.py`:
```python
extractor = VisionExtractor(api_key="your-api-key-here")
```

## Usage

### Basic Usage

```python
from service_openai import VisionExtractor
from parser import normalize_table
from preprocess import preprocess_image

# Process an image
image_path = "img.jpg"
cleaned = preprocess_image(image_path)

# Extract data
extractor = VisionExtractor(api_key="your-api-key")
data = extractor.extract_table(cleaned)

# Normalize and validate
result = normalize_table(data)

# Access the data
for hotel in result.hotels:
    print(f"{hotel.name} | ⭐ {hotel.stars}")
    print(f"Single: {hotel.price_single} | Double: {hotel.price_double}")
```

### Processing Multiple Images

```python
import glob

for image_path in glob.glob("images/*.jpg"):
    try:
        result = extract_from_image(image_path)
        print(f"Extracted {len(result.hotels)} hotels from {image_path}")
        # Save to database or CSV
    except Exception as e:
        print(f"Error processing {image_path}: {e}")
```

## Data Schema

The extracted data follows this schema:

```python
{
    "hotels": [
        {
            "name": "Hotel Name",
            "stars": 4,
            "services": "BB",  # Breakfast included
            "price_single": 735.0,
            "price_double": 560.0,
            "child_with_bed": 570.0,
            "child_no_bed": 460.0
        }
    ]
}
```

### Field Descriptions

- **name**: Hotel name
- **stars**: Star rating (1-5)
- **services**: Service type (e.g., BB = Bed & Breakfast)
- **price_single**: Single occupancy price (nullable)
- **price_double**: Double occupancy price (nullable)
- **child_with_bed**: Child with bed price (nullable)
- **child_no_bed**: Child without bed price (nullable)

## Best Practices

### 1. Image Quality
- Use high-resolution images (minimum 1000px width)
- Ensure good contrast between text and background
- Avoid blurry or distorted images
- Tables should be clearly visible without obstructions

### 2. API Selection

**OpenAI Vision Models:**
- `gpt-4-vision-preview`: Best accuracy, higher cost
- `gpt-4-turbo`: Good balance of speed and accuracy
- Custom models: Like the one used in this project

**Alternatives:**
- **Google Cloud Vision API**: Good for pure OCR
- **Azure Computer Vision**: Strong table detection
- **AWS Textract**: Specialized for tables and forms
- **Anthropic Claude Vision**: Good alternative to OpenAI

### 3. Error Handling

The script handles common AI response issues:
- ❌ `N/A` → `null` (invalid JSON)
- ❌ `??` → `null` (unknown values)
- ❌ `1_010` → `1010` (thousand separators)
- ❌ Scientific notation → Regular numbers
- ❌ Markdown code fences → Clean JSON

### 4. Prompt Engineering

Key elements of a good prompt:
```python
prompt = (
    "Extract ONLY the hotel pricing table as JSON with this schema: "
    "{ 'hotels': [ { 'name': '', 'stars': 0, ... } ] } "
    "Do not include explanations or formatting, just raw JSON."
)
```

Tips:
- Be specific about the schema
- Request "raw JSON" to avoid markdown formatting
- Use temperature=0 for consistent results
- Provide examples if the model struggles

### 5. Cost Optimization

- **Preprocess images**: Reduce file size while maintaining quality
- **Batch processing**: Group similar images
- **Cache results**: Don't reprocess the same image
- **Use cheaper models**: Test with lower-tier models first

### 6. Accuracy Improvements

1. **Two-stage extraction**:
   ```python
   # Stage 1: Extract raw text
   # Stage 2: Structure the text into JSON
   ```

2. **Validation and correction**:
   ```python
   # Use Pydantic for validation
   # Add business logic validation (e.g., price ranges)
   ```

3. **Human-in-the-loop**:
   ```python
   # Flag low-confidence extractions
   # Allow manual review and correction
   ```

## Troubleshooting

### Common Issues

**Issue**: `ValueError: Model response was not valid JSON`
- **Solution**: Check if the model returned unexpected formatting
- Add more preprocessing rules in `_parse_json()`

**Issue**: Prices are incorrect or swapped
- **Solution**: Improve the prompt to clarify column meanings
- Add post-processing validation

**Issue**: Missing hotels
- **Solution**: Increase image quality
- Try a more powerful model
- Split large tables into smaller sections

**Issue**: Rate limiting or API errors
- **Solution**: Add retry logic with exponential backoff
- Implement request throttling

## Advanced Features

### Export to CSV
```python
import csv

def export_to_csv(result, filename):
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=[
            'name', 'stars', 'services', 
            'price_single', 'price_double',
            'child_with_bed', 'child_no_bed'
        ])
        writer.writeheader()
        for hotel in result.hotels:
            writer.writerow(hotel.dict())
```

### Database Storage
```python
import sqlite3

def save_to_db(result, db_path='hotels.db'):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS hotels (
            id INTEGER PRIMARY KEY,
            name TEXT,
            stars INTEGER,
            services TEXT,
            price_single REAL,
            price_double REAL,
            child_with_bed REAL,
            child_no_bed REAL
        )
    ''')
    
    for hotel in result.hotels:
        cursor.execute('''
            INSERT INTO hotels VALUES (NULL, ?, ?, ?, ?, ?, ?, ?)
        ''', (hotel.name, hotel.stars, hotel.services,
              hotel.price_single, hotel.price_double,
              hotel.child_with_bed, hotel.child_no_bed))
    
    conn.commit()
    conn.close()
```

## Performance Benchmarks

- **Processing time**: ~3-10 seconds per image (depends on model)
- **Accuracy**: ~85-95% (with good quality images)
- **Cost**: ~$0.01-0.05 per image (OpenAI pricing)

## License

MIT

## Contributing

Feel free to submit issues and enhancement requests!

## PDF Support (Poppler Requirement)

To convert PDF pages to images (`pdf2image`), you need Poppler installed.

### Windows Installation Steps
1. Download a Poppler build from: https://github.com/oschwartz10612/poppler-windows/releases/
2. Extract the archive, e.g. to `C:\poppler`.
3. Add `C:\poppler\Library\bin` to your system PATH or set an environment variable `POPPLER_PATH` pointing to that `bin` directory.

### Setting `POPPLER_PATH`
You can set it temporarily when starting the server (CMD):
```cmd
set POPPLER_PATH=C:\poppler\Library\bin
python app.py
```
Or permanently via System Environment Variables.

### Behavior in This App
- Only the first 3 pages of a PDF are converted and merged vertically into a single JPEG.
- If Poppler is missing, PDF uploads will fail with a clear error message advising installation.

## Frontend Status Codes
- `queued` – File accepted, waiting for worker.
- `processing` – Initial steps.
- `converting-pdf` – PDF pages being converted & merged.
- `extracting` – AI extraction in progress.
- `done` – Output ready for download.
- `error` – Check the message (often Poppler not installed for PDFs).

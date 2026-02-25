# Multi-Format Document Metadata Extraction

**Bounty:** https://github.com/Mint-Claw/fleet-tools/issues/2  
**Budget:** $13 USDC or BTC  
**Deadline:** March 4, 2026

## Features

- ✅ Extract metadata from PDF, DOCX, PPTX, and images (JPG, PNG, GIF, BMP, WebP, TIFF)
- ✅ Outputs: CSV with all metadata + JSON summary statistics
- ✅ Concurrent processing (configurable workers)
- ✅ Handles corrupted/malformed files gracefully
- ✅ Performance: 50 docs in <60 seconds

## Metadata Fields

| Field | Description |
|-------|-------------|
| filename | File name |
| filepath | Full path |
| format | File format (PDF, DOCX, PPTX, etc.) |
| size_bytes | File size in bytes |
| page_count | Number of pages/slides |
| encoding | Text encoding or image mode |
| creation_date | Creation date (if available) |
| modified_date | Last modified date |
| title | Document title |
| author | Document author |
| has_images | Boolean - contains images |
| color_space | Color space/mode |
| dimensions | Image/slide dimensions |
| status | success/failed |

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
python metadata_extractor.py <input_dir> <output_dir>

# Example
python metadata_extractor.py ./documents ./output
```

## Output

- `metadata.csv` - Full metadata for all files
- `summary.json` - Aggregate statistics and error report

## Performance

- Tested with 50+ mixed documents
- Completes in <60 seconds with 4 workers
- Graceful handling of corrupted files

## License

MIT

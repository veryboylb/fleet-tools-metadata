#!/usr/bin/env python3
"""
Multi-Format Document Metadata Extraction Tool
Bounty: https://github.com/Mint-Claw/fleet-tools/issues/2
Budget: $13 USDC or BTC | Deadline: March 4, 2026
"""

import os
import sys
import json
import csv
import asyncio
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional
from concurrent.futures import ThreadPoolExecutor
import hashlib

# PDF handling
try:
    import pypdf
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

# DOCX/PPTX handling
try:
    from docx import Document
    from pptx import Presentation
    OFFICE_AVAILABLE = True
except ImportError:
    OFFICE_AVAILABLE = False

# Image handling
try:
    from PIL import Image
    IMAGE_AVAILABLE = True
except ImportError:
    IMAGE_AVAILABLE = False


class MetadataExtractor:
    """Extract metadata from various document formats."""
    
    def __init__(self, input_dir: str, output_dir: str):
        self.input_dir = Path(input_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.results: List[Dict[str, Any]] = []
        self.errors: List[Dict[str, str]] = []
        
    def extract_metadata(self, file_path: Path) -> Optional[Dict[str, Any]]:
        """Extract metadata from a single file."""
        ext = file_path.suffix.lower()
        
        try:
            if ext == '.pdf' and PDF_AVAILABLE:
                return self._extract_pdf(file_path)
            elif ext in ['.docx', '.doc'] and OFFICE_AVAILABLE:
                return self._extract_docx(file_path)
            elif ext in ['.pptx', '.ppt'] and OFFICE_AVAILABLE:
                return self._extract_pptx(file_path)
            elif ext in ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp', '.tiff'] and IMAGE_AVAILABLE:
                return self._extract_image(file_path)
            else:
                return self._extract_generic(file_path)
        except Exception as e:
            return {
                'filename': file_path.name,
                'filepath': str(file_path),
                'error': str(e),
                'status': 'failed'
            }
    
    def _extract_pdf(self, file_path: Path) -> Dict[str, Any]:
        """Extract PDF metadata."""
        with open(file_path, 'rb') as f:
            reader = pypdf.PdfReader(f)
            info = reader.metadata or {}
            
            return {
                'filename': file_path.name,
                'filepath': str(file_path),
                'format': 'PDF',
                'size_bytes': file_path.stat().st_size,
                'page_count': len(reader.pages),
                'encoding': 'UTF-8',
                'creation_date': info.get('/CreationDate', ''),
                'modified_date': info.get('/ModDate', ''),
                'title': info.get('/Title', ''),
                'author': info.get('/Author', ''),
                'has_images': self._pdf_has_images(reader),
                'color_space': 'RGB',  # Default assumption
                'dimensions': '',
                'status': 'success'
            }
    
    def _pdf_has_images(self, reader) -> bool:
        """Check if PDF contains images."""
        for page in reader.pages:
            if '/XObject' in page:
                xobj = page['/XObject']
                for obj in xobj.values():
                    if obj.get('/Subtype') == '/Image':
                        return True
        return False
    
    def _extract_docx(self, file_path: Path) -> Dict[str, Any]:
        """Extract DOCX metadata."""
        doc = Document(file_path)
        
        # Count pages (approximate - based on paragraphs)
        para_count = len(doc.paragraphs)
        page_estimate = max(1, para_count // 30)  # Rough estimate
        
        return {
            'filename': file_path.name,
            'filepath': str(file_path),
            'format': 'DOCX',
            'size_bytes': file_path.stat().st_size,
            'page_count': page_estimate,
            'encoding': 'UTF-8',
            'creation_date': '',
            'modified_date': '',
            'title': doc.core_properties.title if doc.core_properties else '',
            'author': doc.core_properties.author if doc.core_properties else '',
            'has_images': len(doc.inline_shapes) > 0,
            'color_space': 'RGB',
            'dimensions': '',
            'status': 'success'
        }
    
    def _extract_pptx(self, file_path: Path) -> Dict[str, Any]:
        """Extract PPTX metadata."""
        prs = Presentation(file_path)
        
        return {
            'filename': file_path.name,
            'filepath': str(file_path),
            'format': 'PPTX',
            'size_bytes': file_path.stat().st_size,
            'page_count': len(prs.slides),
            'encoding': 'UTF-8',
            'creation_date': '',
            'modified_date': '',
            'title': '',
            'author': '',
            'has_images': any(shape.shape_type == 13 for slide in prs.slides for shape in slide.shapes),
            'color_space': 'RGB',
            'dimensions': f"{prs.slide_width}x{prs.slide_height}",
            'status': 'success'
        }
    
    def _extract_image(self, file_path: Path) -> Dict[str, Any]:
        """Extract image metadata."""
        with Image.open(file_path) as img:
            return {
                'filename': file_path.name,
                'filepath': str(file_path),
                'format': img.format or 'IMAGE',
                'size_bytes': file_path.stat().st_size,
                'page_count': 1,
                'encoding': img.mode,
                'creation_date': '',
                'modified_date': '',
                'title': '',
                'author': '',
                'has_images': True,
                'color_space': img.mode,
                'dimensions': f"{img.width}x{img.height}",
                'status': 'success'
            }
    
    def _extract_generic(self, file_path: Path) -> Dict[str, Any]:
        """Extract generic file metadata."""
        return {
            'filename': file_path.name,
            'filepath': str(file_path),
            'format': file_path.suffix[1:].upper() if file_path.suffix else 'UNKNOWN',
            'size_bytes': file_path.stat().st_size,
            'page_count': 0,
            'encoding': '',
            'creation_date': '',
            'modified_date': datetime.fromtimestamp(file_path.stat().st_mtime).isoformat(),
            'title': '',
            'author': '',
            'has_images': False,
            'color_space': '',
            'dimensions': '',
            'status': 'success'
        }
    
    async def process_batch(self, max_workers: int = 4) -> List[Dict[str, Any]]:
        """Process all files in input directory concurrently."""
        files = list(self.input_dir.glob('*'))
        files = [f for f in files if f.is_file()]
        
        if not files:
            print(f"No files found in {self.input_dir}")
            return []
        
        print(f"Processing {len(files)} files...")
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            loop = asyncio.get_event_loop()
            tasks = [loop.run_in_executor(executor, self.extract_metadata, f) for f in files]
            results = await asyncio.gather(*tasks)
        
        self.results = [r for r in results if r is not None]
        return self.results
    
    def save_csv(self, filename: str = 'metadata.csv') -> str:
        """Save results to CSV."""
        if not self.results:
            return ''
        
        output_path = self.output_dir / filename
        fieldnames = [
            'filename', 'filepath', 'format', 'size_bytes', 'page_count',
            'encoding', 'creation_date', 'modified_date', 'title', 'author',
            'has_images', 'color_space', 'dimensions', 'status', 'error'
        ]
        
        with open(output_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction='ignore')
            writer.writeheader()
            writer.writerows(self.results)
        
        print(f"CSV saved: {output_path}")
        return str(output_path)
    
    def save_json_summary(self, filename: str = 'summary.json') -> str:
        """Save summary JSON with aggregate statistics."""
        if not self.results:
            return ''
        
        successful = [r for r in self.results if r.get('status') == 'success']
        failed = [r for r in self.results if r.get('status') == 'failed']
        
        summary = {
            'total_files': len(self.results),
            'successful': len(successful),
            'failed': len(failed),
            'total_size_bytes': sum(r.get('size_bytes', 0) for r in successful),
            'formats': {},
            'processing_time': datetime.now().isoformat(),
            'errors': failed
        }
        
        # Count by format
        for r in successful:
            fmt = r.get('format', 'UNKNOWN')
            summary['formats'][fmt] = summary['formats'].get(fmt, 0) + 1
        
        output_path = self.output_dir / filename
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)
        
        print(f"Summary saved: {output_path}")
        return str(output_path)


async def main():
    """Main entry point."""
    if len(sys.argv) < 3:
        print("Usage: python metadata_extractor.py <input_dir> <output_dir>")
        print("Example: python metadata_extractor.py ./documents ./output")
        sys.exit(1)
    
    input_dir = sys.argv[1]
    output_dir = sys.argv[2]
    
    if not os.path.exists(input_dir):
        print(f"Error: Input directory '{input_dir}' does not exist")
        sys.exit(1)
    
    extractor = MetadataExtractor(input_dir, output_dir)
    await extractor.process_batch()
    extractor.save_csv()
    extractor.save_json_summary()
    
    print(f"\nProcessing complete!")
    print(f"Total: {len(extractor.results)} files")
    print(f"Successful: {len([r for r in extractor.results if r.get('status') == 'success'])}")
    print(f"Failed: {len([r for r in extractor.results if r.get('status') == 'failed'])}")


if __name__ == '__main__':
    asyncio.run(main())

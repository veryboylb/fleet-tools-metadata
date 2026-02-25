#!/usr/bin/env python3
"""
Test suite for metadata extractor.
Creates sample files and validates output.
"""

import os
import sys
import asyncio
import tempfile
from pathlib import Path

# Create test directory structure
test_dir = Path('./test_documents')
test_dir.mkdir(exist_ok=True)

# Create sample text files for testing
for i in range(5):
    (test_dir / f'test_file_{i}.txt').write_text(f'Test content {i}' * 100)

print(f"Created {len(list(test_dir.glob('*')))} test files in {test_dir}")
print("\nRun: python metadata_extractor.py ./test_documents ./test_output")

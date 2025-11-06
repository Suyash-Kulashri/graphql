#!/usr/bin/env python3
"""
Script to process URLs from urls.txt and store PDFs in Milvus
Run this script from terminal: python process_urls.py
"""

import os
from rag_processor import PDFProcessor
import rag_config as config

def process_urls_from_file():
    """Process all URLs from urls.txt file"""
    if not os.path.exists(config.URLS_FILE):
        print(f"Creating {config.URLS_FILE} file...")
        with open(config.URLS_FILE, 'w') as f:
            f.write("# Add PDF URLs here, one per line\n")
        print(f"Please add URLs to {config.URLS_FILE} and run again.")
        return
    
    processor = PDFProcessor()
    
    with open(config.URLS_FILE, 'r') as f:
        urls = [line.strip() for line in f if line.strip() and not line.startswith('#')]
    
    if not urls:
        print(f"No URLs found in {config.URLS_FILE}")
        return
    
    print(f"Found {len(urls)} URLs to process...")
    
    successful = 0
    failed = 0
    
    for i, url in enumerate(urls, 1):
        print(f"\n[{i}/{len(urls)}] Processing: {url}")
        try:
            if processor.process_url(url):
                print(f"✓ Successfully processed: {url}")
                successful += 1
            else:
                print(f"✗ Failed to process: {url}")
                failed += 1
        except Exception as e:
            print(f"✗ Error processing {url}: {e}")
            failed += 1
    
    print(f"\n{'='*60}")
    print(f"Processing complete!")
    print(f"Successful: {successful}")
    print(f"Failed: {failed}")
    print(f"{'='*60}")

if __name__ == "__main__":
    print("PDF URL Processor")
    print("="*60)
    process_urls_from_file()

#!/usr/bin/env python3
"""
Test script to check PDF image extraction
"""
import fitz  # PyMuPDF
import os
import sys

def test_pdf_images(pdf_path):
    """Test if a PDF has extractable images"""
    print(f"\n{'='*80}")
    print(f"Testing PDF: {pdf_path}")
    print(f"{'='*80}\n")
    
    if not os.path.exists(pdf_path):
        print(f"❌ ERROR: File not found: {pdf_path}")
        return
    
    try:
        # Open the PDF
        doc = fitz.open(pdf_path)
        print(f"✅ PDF opened successfully")
        print(f"   Pages: {len(doc)}")
        print(f"   File size: {os.path.getsize(pdf_path) / 1024:.2f} KB\n")
        
        total_images = 0
        
        # Check each page
        for page_num in range(len(doc)):
            page = doc[page_num]
            
            # Method 1: get_images()
            image_list = page.get_images()
            
            # Method 2: get_image_info() - more detailed
            image_info = page.get_image_info()
            
            if image_list:
                print(f"📄 Page {page_num + 1}:")
                print(f"   Images found (get_images): {len(image_list)}")
                print(f"   Images found (get_image_info): {len(image_info)}")
                
                for img_index, img in enumerate(image_list):
                    try:
                        xref = img[0]
                        base_image = doc.extract_image(xref)
                        
                        print(f"   Image {img_index + 1}:")
                        print(f"      Format: {base_image['ext']}")
                        print(f"      Width: {base_image['width']}px")
                        print(f"      Height: {base_image['height']}px")
                        print(f"      Color space: {base_image['colorspace']}")
                        print(f"      Size: {len(base_image['image']) / 1024:.2f} KB")
                        
                        total_images += 1
                    except Exception as e:
                        print(f"   ⚠️  Could not extract image {img_index}: {e}")
                
                print()
        
        doc.close()
        
        print(f"\n{'='*80}")
        print(f"📊 Summary:")
        print(f"   Total images extracted: {total_images}")
        
        if total_images == 0:
            print(f"\n⚠️  No images found!")
            print(f"   Possible reasons:")
            print(f"   1. PDF has no embedded images")
            print(f"   2. Images are vector graphics (not extractable as raster)")
            print(f"   3. Images are part of forms/annotations")
            print(f"   4. PDF uses special compression/encoding")
        else:
            print(f"   ✅ Images can be extracted!")
        
        print(f"{'='*80}\n")
        
    except Exception as e:
        print(f"❌ ERROR: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    # Test with a sample PDF
    if len(sys.argv) > 1:
        pdf_path = sys.argv[1]
    else:
        # Look for PDFs in current directory
        pdfs = [f for f in os.listdir('.') if f.endswith('.pdf')]
        if pdfs:
            pdf_path = pdfs[0]
            print(f"No PDF specified, testing first PDF found: {pdf_path}")
        else:
            print("Usage: python test_image_extraction.py <pdf_file>")
            print("\nOr place a PDF in the current directory")
            sys.exit(1)
    
    test_pdf_images(pdf_path)


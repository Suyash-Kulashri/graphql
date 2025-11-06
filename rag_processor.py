import requests
from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from io import BytesIO
import rag_config as config
from rag_database import MilvusDB
import sys
from datetime import datetime
import fitz  # PyMuPDF
import os
from PIL import Image

class PDFProcessor:
    def __init__(self, verbose=True):
        self.verbose = verbose
        self.embeddings = OpenAIEmbeddings(
            model=config.EMBEDDING_MODEL,
            openai_api_key=config.OPENAI_API_KEY
        )
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=config.CHUNK_SIZE,
            chunk_overlap=config.CHUNK_OVERLAP,
            length_function=len,
        )
        self.milvus_db = MilvusDB()
    
    def log(self, message, level="INFO"):
        """Log message to console if verbose is enabled"""
        if self.verbose:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print(f"[{timestamp}] [{level}] {message}", file=sys.stdout, flush=True)
    
    def extract_images_from_pdf(self, pdf_bytes, source_name):
        """Extract images from PDF bytes and save them to disk"""
        images_data = []
        
        try:
            # Open PDF with PyMuPDF from bytes
            doc = fitz.open(stream=pdf_bytes, filetype="pdf")
            
            # Create images directory if it doesn't exist (use absolute path)
            images_dir = os.path.join(os.getcwd(), "images")
            os.makedirs(images_dir, exist_ok=True)
            
            self.log(f"Extracting images from PDF...")
            total_images = 0
            total_pages_with_images = 0
            
            for page_num in range(len(doc)):
                page = doc[page_num]
                
                # Try both methods to get images
                image_list = page.get_images(full=True)
                
                if image_list:
                    total_pages_with_images += 1
                    self.log(f"Found {len(image_list)} image(s) on page {page_num + 1}")
                
                for img_index, img in enumerate(image_list):
                    try:
                        xref = img[0]
                        base_image = doc.extract_image(xref)
                        image_bytes = base_image["image"]
                        image_ext = base_image["ext"]
                        
                        # Skip very small images (likely logos/icons < 5KB)
                        if len(image_bytes) < 5000:
                            self.log(f"Skipping small image on page {page_num + 1} ({len(image_bytes)} bytes)", "DEBUG")
                            continue
                        
                        # Create safe filename
                        safe_source_name = "".join(c for c in source_name if c.isalnum() or c in (' ', '-', '_')).rstrip()
                        safe_source_name = safe_source_name.replace(' ', '_')[:50]  # Limit length
                        
                        image_filename = f"{safe_source_name}_page_{page_num + 1}_img_{img_index}.{image_ext}"
                        image_path = os.path.join(images_dir, image_filename)
                        
                        # Save image
                        with open(image_path, "wb") as img_file:
                            img_file.write(image_bytes)
                        
                        self.log(f"Saved image: {image_filename} ({len(image_bytes) / 1024:.1f} KB)")
                        
                        images_data.append({
                            "filename": image_filename,
                            "path": image_path,
                            "source": source_name,
                            "page": page_num + 1,
                            "image_index": img_index
                        })
                        
                        total_images += 1
                    except Exception as img_error:
                        self.log(f"Warning: Could not extract image {img_index} from page {page_num + 1}: {img_error}", "WARNING")
                        continue
            
            doc.close()
            self.log(f"Extracted {total_images} images from {total_pages_with_images} pages")
            return images_data
            
        except Exception as e:
            self.log(f"Error extracting images from PDF: {e}", "ERROR")
            return []
    
    def extract_text_from_pdf(self, pdf_file, source_name):
        """Extract text from PDF file or bytes"""
        try:
            if isinstance(pdf_file, bytes):
                pdf_reader = PdfReader(BytesIO(pdf_file), strict=False)
            else:
                pdf_reader = PdfReader(pdf_file, strict=False)
            
            documents = []
            total_pages = len(pdf_reader.pages)
            self.log(f"Extracting text from {total_pages} pages...")
            
            for page_num, page in enumerate(pdf_reader.pages):
                try:
                    text = page.extract_text()
                    if text.strip():
                        documents.append({
                            "text": text,
                            "source": source_name,
                            "page": page_num + 1
                        })
                except Exception as page_error:
                    self.log(f"Warning: Could not extract text from page {page_num + 1}: {page_error}", "WARNING")
                    continue
            
            self.log(f"Successfully extracted text from {len(documents)}/{total_pages} pages")
            return documents
        except Exception as e:
            self.log(f"Error extracting text from PDF: {e}", "ERROR")
            return []
    
    def download_pdf_from_url(self, url):
        """Download PDF from URL"""
        try:
            self.log(f"Downloading PDF from URL...")
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            response = requests.get(url, timeout=30, headers=headers, allow_redirects=True)
            response.raise_for_status()
            
            # Check if content is actually a PDF
            content_type = response.headers.get('content-type', '').lower()
            if 'pdf' not in content_type and not url.lower().endswith('.pdf'):
                self.log(f"Warning: Content-Type is '{content_type}', might not be a PDF", "WARNING")
            
            content_length = len(response.content)
            self.log(f"Downloaded {content_length / 1024:.2f} KB")
            return response.content
        except requests.exceptions.HTTPError as e:
            self.log(f"HTTP Error downloading PDF: {e.response.status_code} - {e.response.reason}", "ERROR")
            return None
        except requests.exceptions.Timeout:
            self.log(f"Timeout downloading PDF (exceeded 30 seconds)", "ERROR")
            return None
        except requests.exceptions.RequestException as e:
            self.log(f"Network error downloading PDF: {e}", "ERROR")
            return None
        except Exception as e:
            self.log(f"Unexpected error downloading PDF: {e}", "ERROR")
            return None
    
    def process_pdf(self, pdf_file, source_name, extract_images=True):
        """Process a single PDF and store in Milvus"""
        try:
            # Store the PDF bytes first to reuse for both text and image extraction
            if hasattr(pdf_file, 'read'):
                pdf_bytes = pdf_file.read()
                pdf_file.seek(0)  # Reset for any other operations
            elif isinstance(pdf_file, bytes):
                pdf_bytes = pdf_file
            else:
                # It's a file path, read it
                with open(pdf_file, 'rb') as f:
                    pdf_bytes = f.read()
            
            # Extract text
            self.log(f"Processing PDF: {source_name}")
            documents = self.extract_text_from_pdf(pdf_bytes, source_name)
            
            if not documents:
                self.log(f"No text extracted from PDF", "ERROR")
                return False
            
            # Extract images (use the same pdf_bytes)
            images_data = []
            if extract_images:
                images_data = self.extract_images_from_pdf(pdf_bytes, source_name)
            
            # Split into chunks
            self.log(f"Splitting text into chunks...")
            all_chunks = []
            for doc in documents:
                chunks = self.text_splitter.split_text(doc["text"])
                for chunk in chunks:
                    all_chunks.append({
                        "text": chunk,
                        "source": doc["source"],
                        "page": doc["page"]
                    })
            
            self.log(f"Created {len(all_chunks)} chunks from {len(documents)} pages")
            
            # Generate embeddings
            self.log(f"Generating embeddings...")
            texts = [chunk["text"] for chunk in all_chunks]
            embeddings = self.embeddings.embed_documents(texts)
            
            # Prepare data for Milvus
            data = [
                embeddings,
                texts,
                [chunk["source"] for chunk in all_chunks],
                [chunk["page"] for chunk in all_chunks]
            ]
            
            # Insert into Milvus
            self.log(f"Storing in vector database...")
            collection = self.milvus_db.get_collection()
            collection.insert(data)
            collection.flush()
            
            self.log(f"✓ Successfully processed and stored PDF", "SUCCESS")
            
            # Return both success status and images data
            return {"success": True, "images": images_data}
        except Exception as e:
            self.log(f"Error processing PDF: {e}", "ERROR")
            return {"success": False, "images": []}
    
    def process_url(self, url):
        """Process PDF from URL"""
        self.log(f"Starting to process URL: {url}")
        pdf_content = self.download_pdf_from_url(url)
        if pdf_content:
            result = self.process_pdf(pdf_content, url)
            if result:
                self.log(f"✓ URL successfully processed: {url}", "SUCCESS")
            else:
                self.log(f"✗ Failed to process URL: {url}", "ERROR")
            return result
        else:
            self.log(f"✗ Failed to download from URL: {url}", "ERROR")
            return False
    
    def search_similar(self, query, top_k=5):
        """Search for similar documents"""
        # Generate query embedding
        query_embedding = self.embeddings.embed_query(query)
        
        # Search in Milvus
        collection = self.milvus_db.get_collection()
        collection.load()
        
        search_params = {"metric_type": "L2", "params": {"nprobe": 10}}
        results = collection.search(
            data=[query_embedding],
            anns_field="embedding",
            param=search_params,
            limit=top_k,
            output_fields=["text", "source", "page"]
        )
        
        documents = []
        if results:
            for hit in results[0]:
                documents.append({
                    "text": hit.entity.get("text"),
                    "source": hit.entity.get("source"),
                    "page": hit.entity.get("page"),
                    "score": hit.distance
                })
        
        return documents
    
    def get_images_for_page(self, source, page):
        """Get all images from a specific page of a document"""
        images = []
        images_dir = os.path.join(os.getcwd(), "images")
        
        # Create safe source name for matching
        safe_source_name = "".join(c for c in source if c.isalnum() or c in (' ', '-', '_')).rstrip()
        safe_source_name = safe_source_name.replace(' ', '_')[:50]
        
        # Check if images directory exists
        if not os.path.exists(images_dir):
            return images
        
        # List files matching pattern: source_page_X_img_*.ext
        try:
            for filename in os.listdir(images_dir):
                # Match files for this specific source and page
                if filename.startswith(f"{safe_source_name}_page_{page}_img_"):
                    image_path = os.path.join(images_dir, filename)
                    if os.path.exists(image_path):
                        images.append({
                            "filename": filename,
                            "path": image_path,
                            "page": page,
                            "source": source
                        })
        except Exception as e:
            self.log(f"Error getting images for page: {e}", "WARNING")
        
        return images
    
    def get_images_for_sources(self, sources_pages):
        """Get images for multiple source-page combinations"""
        all_images = []
        seen_images = set()
        
        for source_page in sources_pages:
            source = source_page.get('source')
            page = source_page.get('page')
            
            if source and page:
                images = self.get_images_for_page(source, page)
                for img in images:
                    # Avoid duplicates
                    img_key = f"{img['filename']}"
                    if img_key not in seen_images:
                        all_images.append(img)
                        seen_images.add(img_key)
        
        return all_images

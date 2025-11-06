# Image Retrieval Feature - Implementation Guide

## Overview
This document describes the **Approach 1: Image Storage + Metadata Linking** implementation for retrieving images alongside text responses in the RAG PDF Assistant.

## How It Works

### 1. **PDF Processing with Image Extraction**
When a PDF is uploaded:
1. Text is extracted using `pypdf` (existing)
2. **NEW**: Images are extracted using `PyMuPDF` (fitz)
3. Images are saved to local filesystem (`images/` directory)
4. Image metadata is stored in Neo4j linked to the document

### 2. **Image Storage Structure**
```
images/
  ├─ document1_page_1_img_0.png
  ├─ document1_page_2_img_0.jpg
  ├─ document2_page_1_img_0.png
  └─ ...
```

**Filename Format**: `{safe_source_name}_page_{page_num}_img_{img_index}.{ext}`

### 3. **Neo4j Graph Structure**
```
(:User)-[:UPLOADED]->(:Document)-[:CONTAINS_IMAGE]->(:Image)
```

**Image Node Properties**:
- `filename`: Image filename
- `path`: Full path to image file
- `page`: Page number where image appears
- `source`: Source document name
- `created_at`: Timestamp

### 4. **Retrieval Flow**
```
User Query
    ↓
Text Vector Search (Milvus) → Get relevant chunks with page numbers
    ↓
For each page: Get images from `images/` directory
    ↓
Return {answer, sources, images}
    ↓
Display in Streamlit: Text + Sources + Images
```

## Implementation Details

### Modified Files

#### 1. `requirements.txt`
**Added dependencies**:
- `PyMuPDF` - PDF image extraction
- `Pillow` - Image processing support

#### 2. `rag_processor.py`
**New Methods**:
- `extract_images_from_pdf()` - Extracts images from PDF and saves to disk
- `get_images_for_page()` - Retrieves images for a specific page
- `get_images_for_sources()` - Gets images for multiple source-page combinations

**Modified Methods**:
- `process_pdf()` - Now returns `{"success": bool, "images": list}` instead of just `bool`

#### 3. `rag_database.py`
**Modified Methods**:
- `track_document_upload()` - Now accepts `images_data` parameter and stores image metadata in Neo4j

#### 4. `rag_qa_chain.py`
**Modified Methods**:
- `get_answer()` - Now returns `{"answer": str, "sources": list, "images": list}`

#### 5. `app.py`
**Modified Sections**:
- PDF upload processing - Handles new return format from `process_pdf()`
- Chat response display - Shows images in expandable section
- Chat history display - Shows images from historical messages

## Usage

### For Users
1. Upload a PDF with images
2. Ask a question
3. Get response with:
   - Text answer
   - Source citations
   - **🖼️ Related Images** (expandable section)

### Example
**Question**: "What does the architecture diagram show?"

**Response**:
- Text: "The architecture shows three main components..."
- Sources: document.pdf (Page 5)
- Images: [diagram from page 5]

## Storage Considerations

### Local Filesystem
- **Location**: `images/` directory at project root
- **Auto-created**: Directory is created automatically on first use
- **Gitignored**: Images are excluded from version control
- **Cleanup**: Manual cleanup required (images persist after app restart)

### Image File Sizes
- Depends on original PDF images
- No compression applied (preserves quality)
- Consider implementing cleanup for old images if storage becomes an issue

## Limitations & Future Enhancements

### Current Limitations (Approach 1)
1. **Not content-searchable**: Images retrieved by proximity to text, not by visual content
2. **May show irrelevant images**: All images from a page are shown, even if not relevant
3. **No image description**: Images displayed as-is without AI-generated captions

### Potential Upgrades (Approach 2 - Multimodal)
If you want to make images searchable by content:
1. Use **OpenAI Vision API** or **CLIP** to create image embeddings
2. Store image embeddings in Milvus alongside text embeddings
3. Search by image content (e.g., "show me charts about revenue")
4. Generate image descriptions with GPT-4 Vision

**Cost/Complexity Trade-off**:
- Approach 1 (current): Simple, fast, low cost
- Approach 2 (future): Complex, higher API costs, content-searchable images

## Testing

### Test Checklist
- [ ] Upload PDF with images
- [ ] Verify images saved to `images/` directory
- [ ] Ask question about page with images
- [ ] Verify images appear in response
- [ ] Check image display in chat history
- [ ] Verify image metadata in Neo4j

### Sample Test Query
```python
# After uploading a technical document with diagrams:
"Explain the system architecture"
# Should return text + images from architecture diagram pages
```

## Troubleshooting

### Images Not Showing
1. **Check images directory exists**: `ls images/`
2. **Verify image files were extracted**: Check filenames match pattern
3. **Check file permissions**: Ensure app can read `images/` directory
4. **Inspect response object**: Check if `response["images"]` contains data

### Images Not Extracting
1. **PDF format**: Some PDFs embed images differently
2. **PyMuPDF version**: Ensure `PyMuPDF` is installed correctly
3. **File format**: Some image formats might not be supported

### Performance Issues
1. **Too many images**: Limit display to first N images
2. **Large image files**: Consider resizing images on extraction
3. **Slow retrieval**: Cache frequently accessed images

## Configuration

### Optional Tweaks

**Disable Image Extraction**:
```python
result = st.session_state.pdf_processor.process_pdf(
    pdf_file,
    filename,
    extract_images=False  # Set to False to skip images
)
```

**Change Images Directory**:
Edit `rag_processor.py`:
```python
images_dir = "my_custom_images_folder"
```

**Limit Images Displayed**:
Edit `app.py` (image display section):
```python
for idx, img_data in enumerate(response["images"][:6]):  # Show max 6
```

## Maintenance

### Cleanup Old Images
```bash
# Remove all extracted images
rm -rf images/

# Remove images older than 30 days
find images/ -type f -mtime +30 -delete
```

### Database Cleanup
```cypher
// Remove orphaned image nodes (images without files)
MATCH (i:Image)
WHERE NOT exists(i.path)
DETACH DELETE i
```

## Summary

**Implemented**: Approach 1 - Image Storage + Metadata Linking
- ✅ Simple and fast
- ✅ Works for page-level context
- ✅ Low API costs
- ❌ Images not content-searchable

**Benefits**:
- Users get visual context with text responses
- Supports charts, diagrams, screenshots, tables
- Minimal performance overhead

**Next Steps** (Optional):
- Implement image resizing for storage efficiency
- Add image caching for faster retrieval
- Upgrade to Approach 2 for content-based image search


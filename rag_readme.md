# RAG PDF Assistant with Streamlit

A comprehensive RAG (Retrieval-Augmented Generation) application built with Streamlit, LangChain, Milvus, and Neo4j.

## Features

- 📚 **PDF Processing**: Upload PDFs directly or provide URLs in a text file
- 🔍 **Semantic Search**: Powered by OpenAI embeddings and Milvus vector database
- 💬 **Conversational AI**: Chat interface with context-aware responses
- 🔐 **User Authentication**: Login/Register functionality with password hashing
- 📊 **Chat History**: Persistent storage in Neo4j database
- 🔄 **Memory Management**: Maintains conversation context using LangChain
- 🎯 **Source Attribution**: Shows which documents were used to generate answers

## Architecture

```
├── app.py                 # Main Streamlit application
├── config.py             # Configuration settings
├── database.py           # Milvus and Neo4j database handlers
├── pdf_processor.py      # PDF processing and embedding generation
├── qa_chain.py           # Question-answering chain with LangChain
├── process_urls.py       # Standalone script to process URLs
├── requirements.txt      # Python dependencies
├── .env                  # Environment variables (create from .env.example)
└── urls.txt              # PDF URLs (auto-created)
```

## Prerequisites

1. **Milvus** (Vector Database)
   ```bash
   # Using Docker
   docker pull milvusdb/milvus:latest
   docker run -d --name milvus_standalone \
     -p 19530:19530 -p 9091:9091 \
     milvusdb/milvus:latest
   ```

2. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Create and configure .env file**
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` and add your credentials:
   ```
   OPENAI_API_KEY=sk-your-actual-api-key
   MILVUS_HOST=localhost
   MILVUS_PORT=19530
   NEO4J_URI=bolt://localhost:7687
   NEO4J_USER=neo4j
   NEO4J_PASSWORD=your_neo4j_password
   ```

4. **Create urls.txt file** (optional)
   ```bash
   touch urls.txt
   ```

## Usage

### 1. Running the Streamlit App

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

### 2. Processing URLs from Terminal

To process PDFs from URLs without using the UI:

1. Add URLs to `urls.txt` (one per line):
   ```
   https://example.com/document1.pdf
   https://example.com/document2.pdf
   ```

2. Run the processing script:
   ```bash
   python process_urls.py
   ```

### 3. Using the Application

#### First Time Setup:
1. **Register**: Create an account with username and password
2. **Login**: Use your credentials to access the app

#### Upload Documents:
- **Option 1**: Upload PDF files directly through the sidebar
- **Option 2**: Upload a text file containing PDF URLs

#### Ask Questions:
- Type your question in the chat input
- The AI will search relevant documents and provide detailed answers
- Source citations are shown below each response

#### Manage Chat:
- Chat history is automatically saved to Neo4j
- Click "Clear Chat History" to reset
- History persists across sessions

## How It Works

### 1. Document Processing Pipeline

```
PDF Upload/URL → Text Extraction → Text Chunking → Embedding Generation → Milvus Storage
```

- PDFs are split into chunks (1000 characters with 200 overlap)
- Each chunk is converted to embeddings using OpenAI's `text-embedding-3-small`
- Embeddings are stored in Milvus with metadata (source, page number)

### 2. Question Answering Pipeline

```
User Question → Embedding → Similarity Search → Context Retrieval → LLM Response
```

- User question is embedded
- Top 5 similar document chunks are retrieved from Milvus
- Context + question + chat history sent to GPT-4
- Response generated with source attribution

### 3. Data Persistence

- **Milvus**: Stores document embeddings (persists even after restart)
- **Neo4j**: Stores user data and chat history
- **urls.txt**: Tracks processed URLs

## Key Features Explained

### ✅ Persistent Storage
- Once PDFs are processed, they remain in Milvus
- No need to re-upload on app restart
- Can query existing documents immediately

### ✅ User Sessions
- Each user has separate chat history
- Password-protected accounts with bcrypt hashing
- Chat history stored as graph relationships in Neo4j

### ✅ URL Management
- User-uploaded URLs are appended to `urls.txt`
- Can be bulk-processed via terminal script
- Prevents duplicate processing

### ✅ Context-Aware Responses
- Maintains conversation memory
- Uses last 5 messages for context
- Detailed answers with source citations

## API Models Used

- **Embeddings**: `text-embedding-3-small` (1536 dimensions)
- **LLM**: `gpt-4-turbo-preview`
- Both can be configured in `config.py`

## Troubleshooting

### Milvus Connection Error
```bash
# Check if Milvus is running
docker ps | grep milvus

# Restart Milvus
docker restart milvus_standalone
```

### Neo4j Connection Error
```bash
# Check if Neo4j is running
docker ps | grep neo4j

# Restart Neo4j
docker restart neo4j
```

### OpenAI API Error
- Verify your API key in `.env`
- Check API quota: https://platform.openai.com/usage
- Ensure billing is set up

### PDF Processing Fails
- Check if PDF is text-based (not scanned images)
- Verify URL is accessible
- Check internet connection for URL downloads

## File Structure Details

### `app.py`
- Main Streamlit interface
- Handles authentication
- Manages chat interface
- Coordinates document upload

### `database.py`
- `MilvusDB`: Vector database operations
- `Neo4jDB`: User auth and chat history

### `pdf_processor.py`
- PDF text extraction
- URL downloading
- Embedding generation
- Milvus insertion

### `qa_chain.py`
- Question answering logic
- Context retrieval
- LLM prompting
- Response formatting

### `process_urls.py`
- Standalone script
- Batch URL processing
- Progress tracking

## Security Notes

- Passwords are hashed with bcrypt
- Never commit `.env` file
- API keys stored in environment variables
- Neo4j connection uses authentication

## Extending the Application

### Add More Document Types
Modify `pdf_processor.py` to support:
- Word documents (.docx)
- Text files (.txt)
- Markdown files (.md)

### Custom Embedding Models
Change in `config.py`:
```python
EMBEDDING_MODEL = "text-embedding-3-large"  # Better quality, higher cost
```

### Different LLM
Change in `config.py`:
```python
LLM_MODEL = "gpt-3.5-turbo"  # Faster, cheaper
```

## Performance Tips

1. **Chunk Size**: Adjust `CHUNK_SIZE` in config for better/worse context
2. **Top K Results**: Modify `top_k=5` in `qa_chain.py` for more/less context
3. **Memory Limit**: Change chat history limit in Neo4j queries

## License

MIT License - feel free to modify and use for your projects!

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review logs in terminal
3. Verify all services are running
4. Check environment variables

---

**Note**: This application requires active Milvus and Neo4j instances. Make sure both are running before starting the Streamlit app.Neo4j** (Graph Database)
   ```bash
   # Using Docker
   docker pull neo4j:latest
   docker run -d --name neo4j \
     -p 7474:7474 -p 7687:7687 \
     -e NEO4J_AUTH=neo4j/your_password \
     neo4j:latest
   ```

3. **OpenAI API Key**
   - Get your API key from https://platform.openai.com/api-keys

## Installation

1. **Clone or create project directory**
   ```bash
   mkdir rag_pdf_assistant
   cd rag_pdf_assistant
   ```

2. **
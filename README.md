# RAG Chatbot: Local LLM + Vector Database

A **Retrieval-Augmented Generation (RAG)** chatbot that answers questions based on research papers using entirely **local, offline LLM and embedding models** via Ollama.

## Features

✨ **Fully Local & Private**

- Runs completely on your machine
- No external API calls
- Your data never leaves your computer

🚀 **Easy Setup**

- Minimal dependencies
- Works with Ollama (free, open-source)
- CLI and optional web UI

📚 **Smart Retrieval**

- FAISS vector database for efficient similarity search
- Semantic understanding via embeddings
- Context-aware answer generation

## Architecture

```
Research Papers (PDFs)
    ↓
[Document Loading & Chunking]
    ↓
[Ollama Embeddings Model]
    ↓
[FAISS Vector Database]
    ↓
[Semantic Search]
    ↓
[Retrieved Context + Query]
    ↓
[Ollama LLM (qwen2.5:7b)]
    ↓
[Generated Answer]
```

## Prerequisites

### 1. Install Ollama

- Download from: https://ollama.ai
- Install and run: `ollama serve`

### 2. Pull Required Models

```bash
# Embedding model (used for semantic search)
ollama pull nomic-embed-text
# or for better quality (larger):
# ollama pull mxbai-embed-large

# LLM for answer generation
ollama pull qwen2.5:7b
```

Verify models are running:

```bash
curl http://localhost:11434/api/tags
```

### 3. Prepare Your Papers

Create a `papers` directory in the project root and add PDF files:

```
./papers/
├── paper1.pdf
├── paper2.pdf
└── paper3.pdf
```

## Installation

### 1. Clone/Setup Project

```bash
cd f:\Python\LLM
```

### 2. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 3. Initialize RAG Index

This processes all PDFs and builds the vector database:

```bash
python cli.py init
```

Output:

```
============================================================
Building RAG Index
============================================================
✓ Connected to Ollama at http://localhost:11434
1. Loading papers...
Successfully loaded 3 documents from ./papers
2. Chunking documents...
Split documents into 250 chunks
3. Generating embeddings...
Embedded 10/250 documents...
4. Building FAISS index...
✓ Index built successfully!
  - Total chunks: 250
  - Index size: 250 vectors
```

## Usage

### Interactive Chat Mode

```bash
python cli.py chat
```

Example:

```
============================================================
RAG Chatbot - Interactive Mode
============================================================
Type 'exit' or 'quit' to end the conversation.

You: What are the key findings of the papers?

📚 Retrieving context for: What are the key findings of the papers?
🤔 Generating answer...

Bot:
Based on the research papers, the key findings include...

Sources: paper1.pdf, paper2.pdf
```

### Ask Single Question

```bash
python cli.py ask "What is the methodology used?"
```

### Check Index Status

```bash
python cli.py status
```

Output:

```
✓ Index is ready!
  Vector DB: ./faiss_index
  Total vectors: 250
```

## Configuration

Edit `config.py` to customize:

```python
# Ollama Settings
OLLAMA_BASE_URL = "http://localhost:11434"
EMBEDDING_MODEL = "nomic-embed-text"      # Change embedding model
LLM_MODEL = "qwen2.5:7b"                  # Change LLM

# Document Processing
CHUNK_SIZE = 1000                         # Characters per chunk
CHUNK_OVERLAP = 200                       # Overlap between chunks
TOP_K_RETRIEVAL = 5                       # Retrieved chunks per query
TEMPERATURE = 0.3                         # LLM creativity (0=factual, 1=creative)
```

## Advanced: Web UI (Optional)

Coming soon! This will add a Streamlit-based web interface.

## Troubleshooting

### "Error connecting to Ollama"

- Verify Ollama is running: `ollama serve`
- Check URL: `curl http://localhost:11434/api/tags`

### "Model not found"

```bash
ollama pull nomic-embed-text
ollama pull qwen2.5:7b
```

### "No PDF files found"

- Ensure PDFs are in `./papers/` directory
- Check file paths and permissions

### Slow Embedding Generation

- Larger models take longer
- Try `nomic-embed-text` (faster, smaller) instead of `mxbai-embed-large`

### Out of Memory

- Reduce `CHUNK_SIZE` in `config.py`
- Use smaller LLM like `qwen2.5:7b` or `mistral`

## Performance Tips

1. **Faster Inference**: Use smaller models
   - Embedding: `nomic-embed-text` (fast) → `mxbai-embed-large` (better quality)
   - LLM: `qwen2.5:7b` (balanced) → `neural-chat` (faster)

2. **Better Quality**: Use larger models
   - Takes longer but generates more accurate answers

3. **Tune Retrieval**: Adjust in `config.py`
   - `TOP_K_RETRIEVAL`: More chunks = more context but slower
   - `CHUNK_SIZE`: Larger chunks = less precise retrieval
   - `TEMPERATURE`: Lower = more factual, Higher = more creative

## Project Structure

```
./
├── cli.py                 # CLI entry point (Typer)
├── rag_pipeline.py        # Main RAG orchestration
├── data_loader.py         # PDF loading & chunking
├── embedding_handler.py   # Ollama embeddings
├── vector_db.py           # FAISS vector store
├── llm_handler.py         # Ollama LLM
├── config.py              # Configuration constants
├── requirements.txt       # Python dependencies
├── papers/                # Your PDF files (create this)
├── faiss_index/           # Generated vector DB (auto-created)
└── README.md              # This file
```

## Next Steps

- [ ] Add more papers to `./papers/`
- [ ] Re-run `python cli.py init` to rebuild index
- [ ] Try different embedding models for quality
- [ ] Switch to different LLMs (`mistral`, `neural-chat`, etc.)
- [ ] Add web UI with Streamlit (Phase 2)

## License

MIT

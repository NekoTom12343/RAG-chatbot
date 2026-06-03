"""Configuration and constants for RAG Chatbot."""
from pathlib import Path

# Ollama Configuration
OLLAMA_BASE_URL = "http://localhost:11434"
EMBEDDING_MODEL = "nomic-embed-text"  # or "mxbai-embed-large" for better quality
LLM_MODEL = "qwen2.5:7b"

# Directory Configuration
PAPERS_DIR = Path("./papers")
VECTOR_DB_PATH = Path("./faiss_index")

# Document Chunking
CHUNK_SIZE = 1000  # Characters per chunk
CHUNK_OVERLAP = 200  # Overlap between chunks

# RAG Pipeline Configuration
TOP_K_RETRIEVAL = 5  # Number of chunks to retrieve for context
MAX_CONTEXT_LENGTH = 4000  # Maximum characters of context to include
TEMPERATURE = 0.3  # LLM temperature (0 = deterministic, 1 = creative)

# Create necessary directories
PAPERS_DIR.mkdir(exist_ok=True)
VECTOR_DB_PATH.mkdir(exist_ok=True)

# Prompt template for RAG
RAG_PROMPT_TEMPLATE = """You are a helpful assistant answering questions based on provided research papers.

Use the following context from the papers to answer the question. If you cannot find relevant information in the context, say so clearly.

Context:
{context}

Question: {question}

Answer:"""

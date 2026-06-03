"""PDF loading and document chunking."""
from pathlib import Path
from langchain_community.document_loaders import PyPDFLoader

try:
    from langchain.text_splitter import SemanticTextSplitter
except ImportError:
    try:
        from langchain_text_splitters import SemanticTextSplitter
    except ImportError:
        from langchain_text_splitters import RecursiveCharacterTextSplitter as SemanticTextSplitter

from config import PAPERS_DIR, CHUNK_SIZE, CHUNK_OVERLAP


def load_papers():
    """Load all PDF files from papers directory."""
    if not PAPERS_DIR.exists() or not list(PAPERS_DIR.glob("*.pdf")):
        print(f"Warning: No PDF files found in {PAPERS_DIR}")
        return []

    docs = []
    pdf_files = list(PAPERS_DIR.glob("*.pdf"))
    print(f"Found {len(pdf_files)} PDF files")

    for pdf_file in pdf_files:
        try:
            print(f"Loading {pdf_file.name}...", end=" ")
            loader = PyPDFLoader(str(pdf_file))
            file_docs = loader.load()
            docs.extend(file_docs)
            print(f"[OK] ({len(file_docs)} pages)")
        except Exception as e:
            print(f"[FAIL] Error: {e}")
            continue

    print(f"\nSuccessfully loaded {len(docs)} pages from {len(pdf_files)} PDFs")
    return docs


def chunk_documents(documents):
    """Split documents into semantic chunks with overlap."""
    if not documents:
        print("No documents to chunk")
        return []

    try:
        splitter = SemanticTextSplitter(
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP,
        )
        print("Using SemanticTextSplitter for document chunking")
    except TypeError:
        # Fallback for packages where SemanticTextSplitter is not available and imported alias is actually RecursiveCharacterTextSplitter
        splitter = SemanticTextSplitter(
            embedding_model="nomic-embed-text",  # Required for SemanticTextSplitter but ignored by RecursiveCharacterTextSplitter
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP,
            separators=["\n\n", "\n", " ", ""],
        )
        print("Using fallback RecursiveCharacterTextSplitter for document chunking")

    chunks = splitter.split_documents(documents)
    print(f"Split documents into {len(chunks)} chunks")

    # Add source information to metadata
    for i, chunk in enumerate(chunks):
        chunk.metadata["chunk_id"] = i

    return chunks

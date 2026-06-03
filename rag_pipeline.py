"""Main RAG pipeline orchestration."""
from typing import List, Dict, Tuple, Any
from data_loader import load_papers, chunk_documents
from embedding_handler import OllamaEmbedder
from vector_db import VectorStore
from llm_handler import OllamaLLM
from config import (
    RAG_PROMPT_TEMPLATE,
    TOP_K_RETRIEVAL,
    MAX_CONTEXT_LENGTH,
    TEMPERATURE,
)


class RAGChatbot:
    """RAG Chatbot combining retrieval and generation."""

    def __init__(self):
        self.embedder = OllamaEmbedder()
        self.vector_store = VectorStore()
        self.llm = OllamaLLM()
        self.chunks = []

    def build_index(self):
        """Load papers, chunk them, embed, and build FAISS index."""
        print("\n" + "=" * 60)
        print("Building RAG Index")
        print("=" * 60)

        # Load and chunk documents
        print("\n1. Loading papers...")
        documents = load_papers()
        if not documents:
            print("No documents loaded. Exiting.")
            return False

        print("\n2. Chunking documents...")
        self.chunks = chunk_documents(documents)
        if not self.chunks:
            print("No chunks created. Exiting.")
            return False

        # Extract text from chunks
        chunk_texts = [chunk.page_content for chunk in self.chunks]

        # Generate embeddings
        print("\n3. Generating embeddings...")
        embeddings = self.embedder.embed_documents(chunk_texts)

        # Build FAISS index
        print("\n4. Building FAISS index...")
        metadata = [
            {
                "text": chunk.page_content,
                "source": chunk.metadata.get("source", "unknown"),
                "chunk_id": chunk.metadata.get("chunk_id", i),
            }
            for i, chunk in enumerate(self.chunks)
        ]
        self.vector_store.build_index(embeddings, metadata)

        print("\n[OK] Index built successfully!")
        print(f"  - Total chunks: {len(self.chunks)}")
        print(f"  - Index size: {self.vector_store.index.ntotal} vectors")
        return True

    def load_index(self):
        """Load existing FAISS index from disk."""
        print("Loading existing index...")
        return self.vector_store.load()

    def add_new_papers(self):
        """Add new papers without re-embedding existing ones (incremental indexing)."""
        print("\n" + "=" * 60)
        print("Adding New Papers to Index")
        print("=" * 60)

        # Load existing index
        if not self.load_index():
            print("[WARNING] No existing index found. Building from scratch instead.")
            return self.build_index()

        # Get currently indexed sources
        print("\n1. Identifying new papers...")
        current_sources = set([m.get("source", "") for m in self.vector_store.metadata])
        print(f"   Currently indexed: {len(current_sources)} sources")

        # Load all papers
        documents = load_papers()
        if not documents:
            print("No papers found.")
            return False

        # Chunk documents
        all_chunks = chunk_documents(documents)

        # Identify new chunks (from papers not yet indexed)
        new_chunks = [c for c in all_chunks if c.metadata.get("source", "") not in current_sources]

        if not new_chunks:
            print("[INFO] No new papers found. Index is up to date.")
            return True

        print(f"\n2. Found {len(new_chunks)} new chunks from papers:")
        new_sources = set([c.metadata.get("source", "unknown") for c in new_chunks])
        for source in new_sources:
            print(f"   - {source}")

        # Generate embeddings for new chunks only
        print("\n3. Generating embeddings for new papers...")
        new_chunk_texts = [chunk.page_content for chunk in new_chunks]
        new_embeddings = self.embedder.embed_documents(new_chunk_texts)

        # Create metadata for new chunks
        new_metadata = [
            {
                "text": chunk.page_content,
                "source": chunk.metadata.get("source", "unknown"),
                "chunk_id": chunk.metadata.get("chunk_id", i),
            }
            for i, chunk in enumerate(new_chunks)
        ]

        # Add new embeddings to existing FAISS index
        print("\n4. Adding to existing index...")
        import numpy as np
        new_embeddings_array = np.array(new_embeddings, dtype=np.float32)
        self.vector_store.index.add(new_embeddings_array)

        # Merge metadata
        self.vector_store.metadata.extend(new_metadata)

        # Save updated index
        self.vector_store.save()

        print(f"\n[OK] Index updated successfully!")
        print(f"  - New chunks added: {len(new_chunks)}")
        print(f"  - Total index size: {self.vector_store.index.ntotal} vectors")
        return True

    def retrieve(self, query: str, k: int = TOP_K_RETRIEVAL) -> List[Tuple[Dict[str, Any], float]]:
        """Retrieve top-k relevant chunks for query."""
        if not self.vector_store.is_built():
            print("Index not built. Building now...")
            if not self.build_index():
                return []

        # Embed query
        query_embedding = self.embedder.embed_query(query)

        # Search vector store
        results = self.vector_store.search(query_embedding, k=k)
        return results

    def format_context(self, results: List[Tuple[Dict[str, Any], float]]) -> str:
        """Format retrieved chunks into context string."""
        context_parts = []
        total_length = 0

        for i, (metadata, distance) in enumerate(results):
            text = metadata.get("text", "")
            source = metadata.get("source", "unknown")

            # Truncate if context gets too long
            if total_length + len(text) > MAX_CONTEXT_LENGTH:
                break

            context_parts.append(f"[Source: {source}]\n{text}\n")
            total_length += len(text)

        return "\n---\n".join(context_parts) if context_parts else "No relevant context found."

    def answer_question(self, question: str, k: int = TOP_K_RETRIEVAL) -> Dict[str, Any]:
        """Answer question using RAG pipeline."""
        print(f"\n[RETRIEVE] Getting context for: {question}")

        # Retrieve relevant chunks
        results = self.retrieve(question, k=k)

        if not results:
            print("No relevant documents found.")
            return {
                "question": question,
                "answer": "I could not find relevant information in the papers to answer this question.",
                "sources": [],
            }

        # Format context
        context = self.format_context(results)

        # Generate answer
        print("[GENERATE] Creating answer...")
        answer = self.llm.generate_answer(
            RAG_PROMPT_TEMPLATE, context, question, temperature=TEMPERATURE
        )

        # Extract sources
        sources = list(set([r[0].get("source", "unknown") for r in results]))

        return {
            "question": question,
            "answer": answer.strip(),
            "sources": sources,
            "num_retrieved": len(results),
        }

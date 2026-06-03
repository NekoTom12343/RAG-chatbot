"""FAISS vector database management."""
import pickle
from pathlib import Path
from typing import List, Tuple, Dict, Any
import faiss
import numpy as np
from config import VECTOR_DB_PATH


class VectorStore:
    """FAISS-based vector store for document embeddings."""

    def __init__(self, index_path: Path = VECTOR_DB_PATH):
        self.index_path = Path(index_path)
        self.index_path.mkdir(exist_ok=True)
        self.faiss_index_file = self.index_path / "faiss_index.bin"
        self.metadata_file = self.index_path / "metadata.pkl"
        self.index = None
        self.metadata = []

    def build_index(self, embeddings: List[List[float]], metadata: List[Dict[str, Any]]):
        """Build FAISS index from embeddings."""
        if not embeddings:
            print("No embeddings to index")
            return

        # Convert to numpy array and ensure it's float32
        embeddings_array = np.array(embeddings, dtype=np.float32)
        print(f"Building FAISS index with {len(embeddings)} embeddings")
        print(f"Embedding dimension: {embeddings_array.shape[1]}")

        # Create index (L2 distance)
        dimension = embeddings_array.shape[1]
        self.index = faiss.IndexFlatL2(dimension)
        self.index.add(embeddings_array)
        self.metadata = metadata

        # Save index and metadata
        self.save()
        print(f"[OK] Index saved to {self.index_path}")

    def search(self, query_embedding: List[float], k: int = 5) -> List[Tuple[Dict[str, Any], float]]:
        """Search index for top-k nearest neighbors."""
        if self.index is None or not self.metadata:
            print("Index not loaded. Call load() or build_index() first.")
            return []

        query_array = np.array([query_embedding], dtype=np.float32)

        # Search
        distances, indices = self.index.search(query_array, min(k, len(self.metadata)))

        # Return results with metadata
        results = []
        for idx, distance in zip(indices[0], distances[0]):
            if 0 <= idx < len(self.metadata):
                results.append((self.metadata[idx], float(distance)))

        return results

    def save(self):
        """Save index and metadata to disk."""
        if self.index is not None:
            faiss.write_index(self.index, str(self.faiss_index_file))
            with open(self.metadata_file, "wb") as f:
                pickle.dump(self.metadata, f)

    def load(self):
        """Load index and metadata from disk."""
        if self.faiss_index_file.exists() and self.metadata_file.exists():
            self.index = faiss.read_index(str(self.faiss_index_file))
            with open(self.metadata_file, "rb") as f:
                self.metadata = pickle.load(f)
            print(
                f"[OK] Loaded index with {self.index.ntotal} vectors from {self.index_path}"
            )
            return True
        else:
            print(f"No existing index found at {self.index_path}")
            return False

    def is_built(self) -> bool:
        """Check if index is built and loaded."""
        return self.index is not None and len(self.metadata) > 0

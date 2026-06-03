"""Ollama embeddings handler."""
import requests
from typing import List
from config import OLLAMA_BASE_URL, EMBEDDING_MODEL


class OllamaEmbedder:
    """Wrapper for Ollama embeddings API."""

    def __init__(self, model: str = EMBEDDING_MODEL, base_url: str = OLLAMA_BASE_URL):
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.embed_url = f"{self.base_url}/api/embeddings"
        self._verify_connection()

    def _verify_connection(self):
        """Verify Ollama is running and model is available."""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            if response.status_code != 200:
                raise RuntimeError("Failed to connect to Ollama")
            print(f"[OK] Connected to Ollama at {self.base_url}")

            # Check if embedding model is available
            tags = response.json().get("models", [])
            model_names = [m["name"].split(":")[0] for m in tags]
            if self.model not in model_names:
                print(f"[WARNING] {self.model} not found. Available models: {model_names}")
                print(f"Pull model with: ollama pull {self.model}")
        except Exception as e:
            print(f"[ERROR] Error connecting to Ollama: {e}")
            raise

    def embed_text(self, text: str) -> List[float]:
        """Get embedding for a single text."""
        try:
            response = requests.post(
                self.embed_url,
                json={"model": self.model, "prompt": text},
                timeout=60,
            )
            response.raise_for_status()
            return response.json()["embedding"]
        except Exception as e:
            print(f"Error embedding text: {e}")
            raise

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """Get embeddings for multiple texts."""
        embeddings = []
        for i, text in enumerate(texts):
            if (i + 1) % 10 == 0:
                print(f"Embedded {i + 1}/{len(texts)} documents")
            embeddings.append(self.embed_text(text))
        return embeddings

    def embed_query(self, query: str) -> List[float]:
        """Get embedding for a query."""
        return self.embed_text(query)

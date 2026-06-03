#!/usr/bin/env python
"""Quick test script to verify RAG setup."""

import sys
from pathlib import Path
import os

# Fix Windows console encoding for emojis
if sys.platform == "win32":
    os.environ["PYTHONIOENCODING"] = "utf-8"

def test_ollama_connection():
    """Test Ollama connection."""
    print("[TEST] Ollama connection...")
    from embedding_handler import OllamaEmbedder
    try:
        embedder = OllamaEmbedder()
        print("[OK] Ollama connection successful")
        return True
    except Exception as e:
        print(f"[FAIL] Ollama connection failed: {e}")
        return False


def test_pdf_loading():
    """Test PDF loading."""
    print("\n[TEST] PDF loading...")
    from config import PAPERS_DIR
    from data_loader import load_papers, chunk_documents

    if not list(PAPERS_DIR.glob("*.pdf")):
        print(f"[WARNING] No PDFs in {PAPERS_DIR}")
        print("   Add PDF files to ./papers/ directory")
        return False

    try:
        docs = load_papers()
        if not docs:
            print("[FAIL] No documents loaded")
            return False
        print(f"[OK] Loaded {len(docs)} documents")

        chunks = chunk_documents(docs)
        if not chunks:
            print("[FAIL] No chunks created")
            return False
        print(f"[OK] Created {len(chunks)} chunks")
        return True
    except Exception as e:
        print(f"[FAIL] PDF loading failed: {e}")
        return False


def test_embeddings():
    """Test embedding generation."""
    print("\n[TEST] Embeddings...")
    from embedding_handler import OllamaEmbedder

    try:
        embedder = OllamaEmbedder()
        test_text = "This is a test sentence for embedding."
        embedding = embedder.embed_text(test_text)
        print(f"[OK] Generated embedding (dimension: {len(embedding)})")
        return True
    except Exception as e:
        print(f"[FAIL] Embedding failed: {e}")
        return False


def test_llm():
    """Test LLM generation."""
    print("\n[TEST] LLM...")
    from llm_handler import OllamaLLM

    try:
        llm = OllamaLLM()
        response = llm.generate("Q: What is 2+2?\nA:", temperature=0.1)
        print(f"[OK] LLM response: {response[:50]}...")
        return True
    except Exception as e:
        print(f"[FAIL] LLM generation failed: {e}")
        return False


def main():
    """Run all tests."""
    print("=" * 60)
    print("RAG Chatbot - Verification Tests")
    print("=" * 60 + "\n")

    tests = [
        ("Ollama Connection", test_ollama_connection),
        ("PDF Loading", test_pdf_loading),
        ("Embeddings", test_embeddings),
        ("LLM Generation", test_llm),
    ]

    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n[ERROR] {name} test error: {e}")
            results.append((name, False))

    # Summary
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    passed = sum(1 for _, result in results if result)
    for name, result in results:
        status = "[PASS]" if result else "[FAIL]"
        print(f"{status}: {name}")

    print(f"\nPassed: {passed}/{len(results)}")

    if passed == len(results):
        print("\n[SUCCESS] All tests passed! Ready to use RAG chatbot.")
        print("\nNext steps:")
        print("1. Add PDF files to ./papers/")
        print("2. Run: python cli.py init")
        print("3. Run: python cli.py chat")
        return 0
    else:
        print("\n[ERROR] Some tests failed. Check above for details.")
        print("\nTroubleshooting:")
        print("- Ensure Ollama is running: ollama serve")
        print("- Verify models: ollama pull nomic-embed-text && ollama pull qwen2.5:7b")
        print("- Check connection: curl http://localhost:11434/api/tags")
        return 1


if __name__ == "__main__":
    sys.exit(main())

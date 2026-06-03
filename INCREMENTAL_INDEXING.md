# Incremental Indexing: Add Papers Without Re-embedding

This guide explains how to add new papers to your RAG chatbot without re-embedding all existing papers.

## Why Incremental Indexing?

- **Speed**: Only new papers are embedded (saves time)
- **Efficiency**: Reuses existing embeddings from disk
- **Flexibility**: Add papers anytime without rebuilding from scratch
- **Cost**: Saves computation and embedding API calls

## How It Works

### Initial Build (One-time)

```bash
# First time: builds index from all papers in ./papers/
python cli.py init
```

Creates:

- `./faiss_index/faiss_index.bin` - FAISS index with 239 vectors
- `./faiss_index/metadata.pkl` - Tracks which papers are indexed

### Add New Papers (Incremental)

1. **Add PDF files** to `./papers/` directory:

   ```
   ./papers/
   ├── paper1.pdf      (existing, already indexed)
   ├── paper2.pdf      (existing, already indexed)
   ├── paper3.pdf      (NEW - will be indexed)
   └── paper4.pdf      (NEW - will be indexed)
   ```

2. **Run add command** to index only the new papers:

   ```bash
   python cli.py add
   ```

3. **System automatically:**
   - Detects which papers are new
   - Loads and chunks only new papers
   - Generates embeddings for **only** new chunks
   - Adds to existing FAISS index (merges)
   - Saves updated index

### Result

```
[OK] Index updated successfully!
  - New chunks added: 45
  - Total index size: 284 vectors
```

Now `chat` and `ask` use the updated index with both old and new papers!

## Usage Examples

### Scenario 1: Add Single New Paper

```bash
# 1. Copy new paper to ./papers/
cp ~/Downloads/new_research.pdf ./papers/

# 2. Add to index (only embeds the new paper)
python cli.py add

# 3. Start chatting with all papers
python cli.py chat
```

### Scenario 2: Add Multiple Papers at Once

```bash
# 1. Copy batch of papers
cp ~/research/*.pdf ./papers/

# 2. Add all new papers to index
python cli.py add
Output:
  - Found 12 new chunks from papers:
    - paper1.pdf
    - paper2.pdf
    - paper3.pdf

# 3. Use immediately
python cli.py ask "What do the new papers say?"
```

### Scenario 3: Regular Workflow

```bash
# Week 1: Initial setup
python cli.py init      # Indexes 10 papers (50 chunks)

# Week 2: Add new research
cp ~/new_papers/*.pdf ./papers/
python cli.py add       # Adds 5 papers (25 chunks) - only embeds new ones!

# Week 3: Add more
cp ~/latest/*.pdf ./papers/
python cli.py add       # Adds 3 papers (15 chunks) - fast!

# Week 4: Chat with all papers
python cli.py chat      # 18 papers (90 chunks) total
```

## Commands Comparison

| Command | What It Does             | Embedding       | Use Case                 |
| ------- | ------------------------ | --------------- | ------------------------ |
| `init`  | Build index from scratch | All papers      | First time setup         |
| `add`   | Add new papers only      | Only NEW papers | Add papers incrementally |
| `chat`  | Use existing index       | None (loads)    | Daily use                |
| `ask`   | Single question          | None (loads)    | Quick questions          |

## How It Tracks Papers

The system tracks indexed papers in metadata:

- Each chunk stores `source` (filename)
- When running `add`, it compares current sources with new papers
- Only non-indexed sources are processed

```python
# Example metadata for each chunk:
{
    "text": "chunk content...",
    "source": "paper1.pdf",     # <-- Used to detect if paper was indexed
    "chunk_id": 0
}
```

## Re-embedding vs Incremental

### Full Re-build (when to use)

```bash
python cli.py init   # Deletes old index, rebuilds everything
```

**Use when:**

- You deleted some papers and want to clean up
- You changed `CHUNK_SIZE` or want different chunking
- You switched embedding models
- You want a fresh start

### Incremental Add (recommended)

```bash
python cli.py add    # Keeps old index, adds new papers
```

**Use when:**

- Adding new research papers
- Regular workflow to expand your knowledge base
- You want fast updates
- You don't need to modify existing papers

## Limitations & Notes

1. **Modifying existing papers**
   - If you update a `paper1.pdf`, the system won't detect it (same filename)
   - **Solution**: Rename it (`paper1_v2.pdf`) and run `add`

2. **Removing papers**
   - Deleting `paper.pdf` from `./papers/` doesn't remove it from index
   - **Solution**: Run `init` to rebuild index from scratch, or manually edit metadata

3. **Switching embedding models**
   - Old embeddings (with old model) won't mix well with new embeddings (new model)
   - **Solution**: Delete `./faiss_index/` and run `init` with new model

## Troubleshooting

### "No new papers found"

- Papers already indexed
- Check paper filenames match exactly
- Try `python cli.py status` to see current state

### Index grows slowly

- This is normal! Each paper might be 10-30 chunks
- Status shows total vectors: `python cli.py status`

### Want to restart

```bash
# Delete index and rebuild
rm -rf ./faiss_index
python cli.py init
```

## Advanced: Manual Control

You can also use the Python API directly:

```python
from rag_pipeline import RAGChatbot

rag = RAGChatbot()

# Initial build
rag.build_index()

# Later: add new papers
rag.add_new_papers()

# Check status
print(f"Index size: {rag.vector_store.index.ntotal} vectors")
```

## Performance Tips

**Fast incremental adding:**

```bash
# Just add a few papers - very fast!
python cli.py add    # ~30 seconds for 5 papers
```

**Batch updates:**

```bash
# Add 50 papers - takes longer but still efficient
cp ~/research_batch/*.pdf ./papers/
python cli.py add    # ~5 minutes for 50 papers
```

**Monitor progress:**

- Watch console output to see which papers are being processed
- Each embedding shows progress: "Embedded 10/45 documents..."

## Summary

| Task          | Command                                         |
| ------------- | ----------------------------------------------- |
| First time?   | `python cli.py init`                            |
| Add papers?   | `python cli.py add`                             |
| Use index?    | `python cli.py chat`                            |
| Check status? | `python cli.py status`                          |
| Rebuild?      | Delete `faiss_index/` then `python cli.py init` |

Happy expanding your knowledge base! 🚀

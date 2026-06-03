# RAG Chatbot - Complete Command Reference

## 🎯 Quick Command Summary

```bash
# ONE-TIME SETUP
python cli.py init          # Build index from papers in ./papers/

# ADD MORE PAPERS LATER
python cli.py add           # Add new papers (incremental, fast!)

# DAILY USE
python cli.py chat          # Interactive conversation
python cli.py ask "..."     # Single question
python cli.py status        # Check index status
```

---

## 📋 Detailed Commands

### 1️⃣ Initialize Index (First Time Only)

```bash
python cli.py init
```

**What it does:**

- Loads all PDFs from `./papers/`
- Splits into chunks
- Generates embeddings (using nomic-embed-text)
- Creates FAISS index
- Saves to `./faiss_index/`

**Output:**

```
============================================================
Building RAG Index
============================================================
1. Loading papers...
Successfully loaded 43 pages from 4 PDFs
2. Chunking documents...
Split documents into 239 chunks
3. Generating embeddings...
Embedded 239/239 documents
4. Building FAISS index...
[OK] Index built successfully!
  - Total chunks: 239
  - Index size: 239 vectors
```

**Time:** 3-5 minutes (depending on paper size)

---

### 2️⃣ Add New Papers (Incremental)

```bash
python cli.py add
```

**What it does:**

- Detects papers NOT already in index
- Loads and chunks only NEW papers
- Embeds ONLY new chunks (not old ones!)
- Adds to existing FAISS index
- Saves updated index

**Output:**

```
============================================================
Adding New Papers to Index
============================================================
1. Identifying new papers...
   Currently indexed: 4 sources
2. Found 2 new chunks from papers:
   - new_paper1.pdf
   - new_paper2.pdf
3. Generating embeddings for new papers...
Embedded 50/50 documents
4. Adding to existing index...
[OK] Index updated successfully!
  - New chunks added: 50
  - Total index size: 289 vectors
```

**Time:** ~30 seconds (much faster than `init`!)

**Use this:**

- After adding new PDFs to `./papers/`
- To expand knowledge base without rebuilding
- For regular paper collection updates

---

### 3️⃣ Interactive Chat

```bash
python cli.py chat
```

**What it does:**

- Loads existing index
- Enters interactive chat loop
- For each question:
  1. Retrieves relevant chunks (top-5)
  2. Generates answer using LLM
  3. Shows sources

**Example:**

```
============================================================
RAG Chatbot - Interactive Mode
============================================================
Type 'exit' or 'quit' to end the conversation.

You: What is reinforcement learning?

[RETRIEVE] Getting context for: What is reinforcement learning?
[GENERATE] Creating answer...

Bot:
Based on the papers, reinforcement learning is a machine learning
paradigm where an agent learns to make decisions by interacting
with an environment...

Sources: 2023. Conflict resolution strategy...pdf

You: How is it applied to traffic management?

Bot:
In traffic management, reinforcement learning is used to optimize
signal timing and routing decisions...

Sources: 2021. SD. Network-wide traffic signal...pdf

You: exit
Goodbye!
```

**Speed:** ~5-15 seconds per question

---

### 4️⃣ Single Question

```bash
python cli.py ask "Your question here"
```

**What it does:**

- Asks one question and exits
- Retrieves context
- Generates and displays answer
- Shows sources

**Examples:**

```bash
python cli.py ask "What are the key findings?"
python cli.py ask "Explain the methodology"
python cli.py ask "What models were used?"
```

**Output:**

```
Answer:
The key findings include several approaches to optimization
using deep reinforcement learning for traffic management...

Sources: 2021. SD. Network-wide traffic signal...pdf
```

---

### 5️⃣ Check Status

```bash
python cli.py status
```

**What it does:**

- Shows if index is built
- Displays index location
- Shows total vectors (chunks) in index

**Output:**

```
[OK] Index is ready!
  Vector DB: ./faiss_index
  Total vectors: 239
```

---

## 🔄 Typical Usage Workflow

### Workflow 1: One-Time Setup

```bash
# Step 1: Add papers to ./papers/
cp ~/my_papers/*.pdf ./papers/

# Step 2: Build index
python cli.py init

# Step 3: Start using
python cli.py chat
```

### Workflow 2: Incremental Growth

```bash
# Week 1: Initial setup
python cli.py init

# Week 2: Add new papers
cp ~/downloads/*.pdf ./papers/
python cli.py add           # Fast! Only new papers embedded

# Week 3: Use with all papers
python cli.py chat

# Week 4: Add more
cp ~/latest/*.pdf ./papers/
python cli.py add           # Add incrementally

# Continue using
python cli.py chat
```

---

## 📊 Performance Guide

### Time Estimates

| Operation             | Papers | Chunks | Time     |
| --------------------- | ------ | ------ | -------- |
| `init` (first time)   | 4      | 239    | 3-5 min  |
| `add` (5 papers)      | 5      | 50     | 30 sec   |
| `add` (10 papers)     | 10     | 100    | 1 min    |
| `chat` (per question) | -      | 239    | 5-15 sec |
| `ask` (single Q)      | -      | 239    | 5-15 sec |

### Space Requirements

| Item                     | Size  |
| ------------------------ | ----- |
| FAISS index (239 chunks) | ~5 MB |
| Metadata (239 chunks)    | ~1 MB |
| Total `./faiss_index/`   | ~6 MB |
| Scales: ~50 KB per chunk | -     |

---

## ⚙️ Configuration

Edit `config.py` to customize:

```python
# Models
EMBEDDING_MODEL = "nomic-embed-text"  # or "mxbai-embed-large"
LLM_MODEL = "qwen2.5:7b"

# Chunking
CHUNK_SIZE = 1000                    # Characters per chunk
CHUNK_OVERLAP = 200                  # Overlap for context

# Retrieval
TOP_K_RETRIEVAL = 5                  # Retrieved chunks per query
MAX_CONTEXT_LENGTH = 4000            # Max context for LLM
TEMPERATURE = 0.3                    # LLM creativity
```

---

## 🔧 Troubleshooting

### "No PDFs found"

```bash
# Check papers exist
ls ./papers/

# Copy some papers
cp ~/your_papers/*.pdf ./papers/

# Run init
python cli.py init
```

### "No index found"

```bash
# First run init
python cli.py init

# Then use chat/ask/add
python cli.py chat
```

### "Connection refused (Ollama)"

```bash
# Make sure Ollama is running
ollama serve

# In another terminal, verify models
curl http://localhost:11434/api/tags
```

### "Model not found"

```bash
# Pull models
ollama pull nomic-embed-text
ollama pull qwen2.5:7b

# Verify
ollama list
```

### Want to restart completely

```bash
# Delete index
rm -rf ./faiss_index/

# Delete papers (optional)
rm ./papers/*.pdf

# Add new papers
cp ~/new_papers/*.pdf ./papers/

# Rebuild
python cli.py init
```

---

## 💡 Pro Tips

1. **Use `add` instead of `init`** for adding papers
   - Much faster (only embeds new papers)
   - Preserves existing index

2. **Backup your index**

   ```bash
   cp -r ./faiss_index ./faiss_index_backup
   ```

3. **Share index with colleagues**

   ```bash
   # Send them faiss_index/ folder + papers/
   # They can run: python cli.py chat
   ```

4. **Tune chunk size** for better results

   ```python
   # In config.py:
   CHUNK_SIZE = 500   # Smaller = more precise retrieval
   CHUNK_SIZE = 2000  # Larger = more context per chunk
   ```

5. **Monitor progress**
   - Watch console output for embedding progress
   - Use `python cli.py status` to check current state

---

## 📚 Documentation Files

| File                              | Purpose                          |
| --------------------------------- | -------------------------------- |
| `README.md`                       | Full documentation               |
| `QUICKSTART.md`                   | 5-minute setup guide             |
| `INCREMENTAL_INDEXING.md`         | Detailed guide for adding papers |
| `FEATURE_INCREMENTAL_INDEXING.md` | Feature summary                  |
| `config.py`                       | Configuration options            |

---

## 🎯 Summary

```bash
# Remember these three commands:
python cli.py init       # One time: build index
python cli.py add        # Add papers anytime (incremental)
python cli.py chat       # Use index with papers
```

**That's it!** Your RAG chatbot is ready to use. 🚀

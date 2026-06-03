# Quick Start Guide

Get your RAG chatbot running in 5 minutes!

## Step 1: Install Ollama (5 min)

- Download from https://ollama.ai
- Install and run: `ollama serve` (keep running in background)

## Step 2: Pull Models (5-10 min)

```bash
ollama pull nomic-embed-text    # Embedding model
ollama pull qwen2.5:7b          # LLM for answers
```

## Step 3: Setup Project (2 min)

```bash
# Navigate to project
cd f:\Python\LLM

# Install dependencies
pip install -r requirements.txt
```

## Step 4: Add Papers (1 min)

```bash
# Create papers folder if needed
mkdir papers

# Add your PDF files to ./papers/
# Example: copy paper1.pdf to ./papers/paper1.pdf
```

## Step 5: Initialize Index (5-15 min depending on paper size)

```bash
python cli.py init
```

## Step 6: Start Chatting!

```bash
python cli.py chat
```

Example conversation:

```
You: What is the main topic of the papers?
Bot: Based on the papers, the main topics are...

You: Explain the methodology
Bot: The methodology used includes...

You: exit
```

## Single Question Mode

```bash
python cli.py ask "What are the key findings?"
```

## Verify Everything Works

```bash
python test_setup.py
```

## Next: Optional Web UI

Coming soon! For now, use CLI mode.

---

## Common Issues

| Issue                | Solution                               |
| -------------------- | -------------------------------------- |
| "Connection refused" | Start Ollama: `ollama serve`           |
| "Model not found"    | Pull it: `ollama pull qwen2.5:7b`      |
| "No PDFs found"      | Add PDFs to `./papers/` and rerun init |
| "Memory error"       | Reduce CHUNK_SIZE in config.py         |

## Need Help?

- See `README.md` for full documentation
- See `config.py` for configuration options
- Run `python cli.py --help` for CLI help

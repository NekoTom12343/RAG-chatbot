"""CLI interface for RAG Chatbot using Typer."""
import typer
from pathlib import Path
from typing import Optional
from rag_pipeline import RAGChatbot
from config import VECTOR_DB_PATH

app = typer.Typer(help="RAG Chatbot: Answer questions based on research papers")

# Global RAG instance
rag: Optional[RAGChatbot] = None


def ensure_rag_loaded():
    """Ensure RAG instance is loaded with index."""
    global rag
    if rag is None:
        rag = RAGChatbot()

    # Try to load existing index
    if not rag.vector_store.is_built():
        index_exists = rag.load_index()
        if not index_exists:
            typer.echo(
                typer.style(
                    "[WARNING] No index found. Run 'init' first to build the index.",
                    fg=typer.colors.YELLOW,
                ),
                err=True,
            )
            raise typer.Exit(code=1)


@app.command()
def add():
    """Add new papers to existing index (incremental, no re-embedding old papers)."""
    global rag
    rag = RAGChatbot()

    try:
        success = rag.add_new_papers()
        if success:
            typer.echo(
                typer.style("[OK] New papers added successfully!", fg=typer.colors.GREEN)
            )
        else:
            typer.echo(
                typer.style("[FAIL] Failed to add new papers.", fg=typer.colors.RED),
                err=True,
            )
            raise typer.Exit(code=1)
    except Exception as e:
        typer.echo(
            typer.style(f"[ERROR] Error: {e}", fg=typer.colors.RED),
            err=True,
        )
        raise typer.Exit(code=1)


@app.command()
def init():
    """Initialize and build the RAG index from papers."""
    global rag
    rag = RAGChatbot()

    try:
        success = rag.build_index()
        if success:
            typer.echo(
                typer.style("[OK] RAG index initialized successfully!", fg=typer.colors.GREEN)
            )
        else:
            typer.echo(
                typer.style("[FAIL] Failed to initialize RAG index.", fg=typer.colors.RED),
                err=True,
            )
            raise typer.Exit(code=1)
    except Exception as e:
        typer.echo(
            typer.style(f"[ERROR] Error: {e}", fg=typer.colors.RED),
            err=True,
        )
        raise typer.Exit(code=1)


@app.command()
def chat():
    """Start interactive chat mode."""
    ensure_rag_loaded()

    typer.echo("\n" + "=" * 60)
    typer.echo(typer.style("RAG Chatbot - Interactive Mode", fg=typer.colors.BLUE))
    typer.echo("=" * 60)
    typer.echo("Type 'exit' or 'quit' to end the conversation.\n")

    try:
        while True:
            question = typer.prompt("You")
            if question.lower() in ["exit", "quit"]:
                typer.echo(typer.style("Goodbye!", fg=typer.colors.GREEN))
                break

            result = rag.answer_question(question)

            typer.echo(
                typer.style("\nBot:", fg=typer.colors.CYAN, bold=True)
                + f"\n{result['answer']}"
            )
            typer.echo(
                f"\nSources: {', '.join(result['sources'])}"
            )
            typer.echo()

    except KeyboardInterrupt:
        typer.echo(
            typer.style("\n\nGoodbye!", fg=typer.colors.GREEN),
        )
    except Exception as e:
        typer.echo(
            typer.style(f"Error during chat: {e}", fg=typer.colors.RED),
            err=True,
        )
        raise typer.Exit(code=1)


@app.command()
def ask(
    question: str = typer.Argument(..., help="Question to ask about the papers"),
    show_sources: bool = typer.Option(
        True, "--sources/--no-sources", help="Show source documents"
    ),
):
    """Ask a single question about the papers."""
    ensure_rag_loaded()

    try:
        result = rag.answer_question(question)

        typer.echo(
            typer.style("\nAnswer:", fg=typer.colors.CYAN, bold=True)
            + f"\n{result['answer']}\n"
        )

        if show_sources:
            typer.echo(
                "Sources: " + f"{', '.join(result['sources'])}"
            )

    except Exception as e:
        typer.echo(
            typer.style(f"Error: {e}", fg=typer.colors.RED),
            err=True,
        )
        raise typer.Exit(code=1)


@app.command()
def status():
    """Check index status."""
    global rag
    rag = RAGChatbot()

    if not VECTOR_DB_PATH.exists():
        typer.echo(typer.style("[FAIL] Index not found.", fg=typer.colors.RED))
        typer.echo("Run 'init' to build the index.")
        return

    index_loaded = rag.load_index()
    if index_loaded:
        typer.echo(typer.style("[OK] Index is ready!", fg=typer.colors.GREEN))
        typer.echo(f"  Vector DB: {rag.vector_store.index_path}")
        typer.echo(f"  Total vectors: {rag.vector_store.index.ntotal}")
    else:
        typer.echo(typer.style("[FAIL] Index not found or corrupted.", fg=typer.colors.RED))
        typer.echo("Run 'init' to build a new index.")


if __name__ == "__main__":
    app()

"""
Main typer app for ConvFinQA
"""

import typer
from rich import print as rich_print
from src.conversation_agent import run_conversation_agent
from src.evaluate_dev import evaluate_dev

app = typer.Typer(
    name="main",
    help="Boilerplate app for ConvFinQA",
    add_completion=True,
    no_args_is_help=True,
)


@app.command()
def chat(
    record_id: str = typer.Argument(..., help="ID of the record to chat about"),
) -> None:
    """Ask questions about a specific record"""
    history = []
    while True:
        message = input(">>> ")

        if message.strip().lower() in {"exit", "quit"}:
            break

        # TODO: YOUR CODE HERE
        response = run_conversation_agent(record_id, message, history)
        rich_print(f"[blue][bold]assistant:[/bold] {response}[/blue]")
        # history.append({"user": message, "assistant": response})
        history.append({"role": "user", "content": message})
        history.append({"role": "assistant", "content": response})


@app.command()
def myfunc() -> None:
    """Evaluation function for ConvFinQA"""
    # TODO: YOUR CODE HERE
    evaluate_dev()


if __name__ == "__main__":
    app()

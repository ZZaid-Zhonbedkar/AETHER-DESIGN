
import typer

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from aether.cli.commands.config import config_app
from aether import __version__
from aether.cli.commands.database import database_app

app = typer.Typer(
    name="aether",
    help="AETHER - Personal AI Blender Studio OS",
    no_args_is_help=False,
)

app.add_typer(config_app, name="config")
app.add_typer(database_app, name="db")
console = Console()


@app.callback(invoke_without_command=True)
def main(ctx: typer.Context):
    """AETHER command-line interface."""

    if ctx.invoked_subcommand is None:
        show_dashboard()


def show_dashboard():
    console.print(
        Panel(
            "[bold cyan]AETHER[/bold cyan]\n"
            "[dim]Personal AI Blender Studio OS[/dim]\n\n"
            "Your AI production company starts here.",
            border_style="cyan",
        )
    )

    table = Table(title="System Information")

    table.add_column("Property", style="cyan")
    table.add_column("Value", style="white")

    table.add_row("Version", __version__)
    table.add_row("Status", "[green]Initialized[/green]")
    table.add_row("AI Provider", "Not configured")
    table.add_row("Agents", "0 / 10")

    console.print(table)

    console.print(
        "\n[dim]Run 'aether --help' to explore commands.[/dim]"
    )


@app.command()
def version():
    """Display AETHER version."""
    console.print(f"AETHER v{__version__}")


@app.command()
def info():
    """Display application information."""
    show_dashboard()


import typer

from rich.console import Console
from rich.table import Table

from aether.config import (
    get_config_path,
    initialize_config,
    load_config,
)

config_app = typer.Typer(
    help="Manage AETHER configuration."
)

console = Console()


@config_app.command("init")
def init_config(
    force: bool = typer.Option(
        False,
        "--force",
        help="Overwrite existing configuration."
    )
):
    path = initialize_config(force=force)

    console.print(
        f"[green]Configuration initialized:[/green] {path}"
    )


@config_app.command("show")
def show_config():
    try:
        config = load_config()
    except (ValueError, OSError) as error:
        console.print(f"[red]Configuration error:[/red] {error}")
        raise typer.Exit(code=1)

    table = Table(title="AETHER Configuration")

    table.add_column("Section", style="cyan")
    table.add_column("Setting")
    table.add_column("Value")

    for section, values in config.items():
        for key, value in values.items():
            table.add_row(section, key, str(value))

    console.print(table)


@config_app.command("path")
def config_path():
    console.print(str(get_config_path()))

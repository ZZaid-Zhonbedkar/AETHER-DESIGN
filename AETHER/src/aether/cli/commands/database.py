import typer

from rich.console import Console
from rich.table import Table

from aether.db import (
    SCHEMA_VERSION,
    connect_database,
    get_database_path,
    initialize_database,
)

database_app = typer.Typer(
    help="Manage AETHER's local database."
)

console = Console()


@database_app.command("init")
def init_database_command():
    try:
        path = initialize_database()
        console.print(
            f"[green]Database initialized:[/green] {path}"
        )
    except (OSError, RuntimeError) as error:
        console.print(f"[red]Database error:[/red] {error}")
        raise typer.Exit(code=1)


@database_app.command("status")
def database_status():
    path = get_database_path()

    try:
        initialize_database(path)
        connection = connect_database(path)

        try:
            version = connection.execute(
                "PRAGMA user_version"
            ).fetchone()[0]

            tables = connection.execute(
                """
                SELECT name
                FROM sqlite_master
                WHERE type = 'table'
                  AND name NOT LIKE 'sqlite_%'
                ORDER BY name
                """
            ).fetchall()

            table = Table(title="AETHER Database")

            table.add_column("Property", style="cyan")
            table.add_column("Value")

            table.add_row("Database", str(path))
            table.add_row("Schema version", str(version))
            table.add_row(
                "Supported version",
                str(SCHEMA_VERSION),
            )
            table.add_row("Tables", str(len(tables)))

            console.print(table)

            for item in tables:
                console.print(f"  • {item['name']}")

        finally:
            connection.close()

    except (OSError, RuntimeError) as error:
        console.print(f"[red]Database error:[/red] {error}")
        raise typer.Exit(code=1)
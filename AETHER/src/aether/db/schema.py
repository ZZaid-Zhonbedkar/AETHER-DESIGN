import sqlite3

from pathlib import Path

from aether.db.connection import (
    connect_database,
    get_database_path,
)

SCHEMA_VERSION = 1


def apply_migrations(connection: sqlite3.Connection) -> None:
    current_version = connection.execute(
        "PRAGMA user_version"
    ).fetchone()[0]

    if current_version > SCHEMA_VERSION:
        raise RuntimeError(
            f"Database version {current_version} is newer than "
            f"this AETHER version supports ({SCHEMA_VERSION})."
        )

    if current_version < 1:
        connection.executescript(
            """
            CREATE TABLE companies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE agents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company_id INTEGER NOT NULL,
                agent_key TEXT NOT NULL,
                name TEXT NOT NULL,
                role TEXT NOT NULL,
                super_prompt TEXT NOT NULL DEFAULT '',
                model TEXT NOT NULL DEFAULT '',
                temperature REAL NOT NULL DEFAULT 0.7,
                status TEXT NOT NULL DEFAULT 'active',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (company_id)
                    REFERENCES companies(id)
                    ON DELETE CASCADE,
                UNIQUE (company_id, agent_key),
                CHECK (temperature >= 0 AND temperature <= 2),
                CHECK (status IN ('active', 'disabled'))
            );

            CREATE TABLE tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company_id INTEGER NOT NULL,
                assigned_agent_id INTEGER,
                title TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                status TEXT NOT NULL DEFAULT 'pending',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (company_id)
                    REFERENCES companies(id)
                    ON DELETE CASCADE,
                FOREIGN KEY (assigned_agent_id)
                    REFERENCES agents(id)
                    ON DELETE SET NULL,
                CHECK (
                    status IN (
                        'pending',
                        'in_progress',
                        'completed',
                        'failed',
                        'cancelled'
                    )
                )
            );

            CREATE TABLE agent_memory (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                agent_id INTEGER NOT NULL,
                memory_key TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (agent_id)
                    REFERENCES agents(id)
                    ON DELETE CASCADE,
                UNIQUE (agent_id, memory_key)
            );

            CREATE TABLE executions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id INTEGER,
                agent_id INTEGER,
                status TEXT NOT NULL DEFAULT 'running',
                input_text TEXT NOT NULL DEFAULT '',
                output_text TEXT NOT NULL DEFAULT '',
                error_text TEXT NOT NULL DEFAULT '',
                started_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                finished_at TEXT,
                FOREIGN KEY (task_id)
                    REFERENCES tasks(id)
                    ON DELETE SET NULL,
                FOREIGN KEY (agent_id)
                    REFERENCES agents(id)
                    ON DELETE SET NULL,
                CHECK (
                    status IN (
                        'running',
                        'completed',
                        'failed',
                        'cancelled'
                    )
                )
            );

            CREATE TABLE events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company_id INTEGER,
                agent_id INTEGER,
                event_type TEXT NOT NULL,
                details TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (company_id)
                    REFERENCES companies(id)
                    ON DELETE SET NULL,
                FOREIGN KEY (agent_id)
                    REFERENCES agents(id)
                    ON DELETE SET NULL
            );

            CREATE INDEX idx_agents_company
                ON agents(company_id);

            CREATE INDEX idx_tasks_company_status
                ON tasks(company_id, status);

            CREATE INDEX idx_memory_agent
                ON agent_memory(agent_id);

            CREATE INDEX idx_executions_agent
                ON executions(agent_id);

            CREATE INDEX idx_events_company
                ON events(company_id);
            """
        )

        connection.execute("PRAGMA user_version = 1")

    connection.commit()

def initialize_database(
    path: Path | None = None,
) -> Path:
    database_path = path or get_database_path()
    connection = connect_database(database_path)

    try:
        apply_migrations(connection)
    finally:
        connection.close()

    return database_path
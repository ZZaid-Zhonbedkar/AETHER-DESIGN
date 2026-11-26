import sqlite3

import pytest

from aether.db import (
    SCHEMA_VERSION,
    connect_database,
    initialize_database,
)


def test_database_is_created(tmp_path):
    path = tmp_path / "test.db"

    result = initialize_database(path)

    assert result == path
    assert path.exists()


def test_schema_version_is_current(tmp_path):
    path = tmp_path / "test.db"
    initialize_database(path)

    connection = connect_database(path)

    try:
        version = connection.execute(
            "PRAGMA user_version"
        ).fetchone()[0]

        assert version == SCHEMA_VERSION
    finally:
        connection.close()


def test_required_tables_exist(tmp_path):
    path = tmp_path / "test.db"
    initialize_database(path)

    connection = connect_database(path)

    try:
        tables = {
            row["name"]
            for row in connection.execute(
                """
                SELECT name
                FROM sqlite_master
                WHERE type = 'table'
                """
            ).fetchall()
        }

        assert {
            "companies",
            "agents",
            "tasks",
            "agent_memory",
            "executions",
            "events",
        }.issubset(tables)
    finally:
        connection.close()


def test_foreign_keys_are_enforced(tmp_path):
    path = tmp_path / "test.db"
    initialize_database(path)

    connection = connect_database(path)

    try:
        with pytest.raises(sqlite3.IntegrityError):
            connection.execute(
                """
                INSERT INTO agents (
                    company_id,
                    agent_key,
                    name,
                    role
                )
                VALUES (999, 'test', 'Test Agent', 'Tester')
                """
            )
    finally:
        connection.close()


def test_initialization_is_safe_to_repeat(tmp_path):
    path = tmp_path / "test.db"

    initialize_database(path)
    initialize_database(path)

    connection = connect_database(path)

    try:
        version = connection.execute(
            "PRAGMA user_version"
        ).fetchone()[0]

        assert version == SCHEMA_VERSION
    finally:
        connection.close()
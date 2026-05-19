import sqlite3
from pathlib import Path
from typing import Any, Dict


def provide_schema(context: Dict[str, Any]) -> Dict[str, Any]:
    db_path = Path(context.get('db_path', 'database.db'))
    if not db_path.exists():
        return {
            'stage': 'schema_provision',
            'status': 'failed',
            'error': f'Database file not found at {db_path}',
        }

    try:
        with sqlite3.connect(db_path) as connection:
            cursor = connection.cursor()
            cursor.execute('PRAGMA table_info(books)')
            columns = cursor.fetchall()

        if not columns:
            schema_text = 'books(id INTEGER PRIMARY KEY, title TEXT, author TEXT, year INTEGER, genre TEXT)'
        else:
            column_defs = [f"{col[1]} {col[2]}" for col in columns]
            schema_text = f"books({', '.join(column_defs)})"

        return {
            'stage': 'schema_provision',
            'status': 'completed',
            'description': 'Loaded the sample books schema from SQLite.',
            'schema': schema_text,
        }
    except Exception as exc:
        return {
            'stage': 'schema_provision',
            'status': 'failed',
            'error': f'Unable to read schema: {exc}',
        }

import sqlite3
from pathlib import Path
from typing import Any, Dict


def execute_sql(context: Dict[str, Any]) -> Dict[str, Any]:
    db_path = Path(context.get('db_path', 'database.db'))
    sql = context.get('validate_sql', {}).get('sql') or context.get('sql_query', '')

    if not db_path.exists():
        return {
            'stage': 'sql_execution',
            'status': 'failed',
            'type': 'error',
            'message': f'Database file not found at {db_path}',
        }

    try:
        with sqlite3.connect(db_path) as connection:
            cursor = connection.cursor()
            cursor.execute(sql)

            if sql.strip().upper().startswith('SELECT') or sql.strip().upper().startswith('WITH'):
                columns = [description[0] for description in cursor.description or []]
                rows = cursor.fetchall()
                return {
                    'stage': 'sql_execution',
                    'status': 'completed',
                    'type': 'select',
                    'columns': columns,
                    'rows': rows,
                }

            connection.commit()
            return {
                'stage': 'sql_execution',
                'status': 'completed',
                'type': 'other',
                'message': f'Query executed successfully. Rows affected: {cursor.rowcount}',
            }
    except Exception as exc:
        return {
            'stage': 'sql_execution',
            'status': 'failed',
            'type': 'error',
            'message': str(exc),
        }

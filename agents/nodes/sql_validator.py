import re
from typing import Any, Dict

ALLOWED_SQL_COMMANDS = {'SELECT', 'INSERT', 'UPDATE', 'DELETE', 'WITH'}
ALLOWED_TABLES = {'books'}
FORBIDDEN_KEYWORDS_PATTERN = re.compile(r'\b(drop|alter|truncate|attach|detach|pragma|vacuum|create|replace|grant|revoke)\b', re.IGNORECASE)


def validate_sql(context: Dict[str, Any]) -> Dict[str, Any]:
    raw_sql = context.get('generate_sql', {}).get('sql') or context.get('sql_query', '')
    normalized = _normalize_query(raw_sql)
    if not normalized:
        return {
            'stage': 'sql_validation',
            'status': 'failed',
            'error': 'SQL query cannot be empty.',
        }

    if ';' in normalized[:-1]:
        return {
            'stage': 'sql_validation',
            'status': 'failed',
            'error': 'Only a single SQL statement is allowed.',
        }

    first_word = normalized.split()[0].upper()
    if first_word not in ALLOWED_SQL_COMMANDS:
        return {
            'stage': 'sql_validation',
            'status': 'failed',
            'error': 'Only SELECT, INSERT, UPDATE, DELETE, and WITH queries are permitted.',
        }

    if FORBIDDEN_KEYWORDS_PATTERN.search(normalized):
        return {
            'stage': 'sql_validation',
            'status': 'failed',
            'error': 'This SQL statement contains forbidden operations.',
        }

    tables = _extract_table_names(normalized)
    if tables and any(table not in ALLOWED_TABLES for table in tables):
        return {
            'stage': 'sql_validation',
            'status': 'failed',
            'error': 'Queries are restricted to the sample books table.',
        }

    return {
        'stage': 'sql_validation',
        'status': 'completed',
        'sql': normalized,
    }


def _normalize_query(query: str) -> str:
    return query.strip().replace('\n', ' ').strip()


def _extract_table_names(query: str):
    patterns = [
        r'from\s+([`\"]?\w+[`\"]?)',
        r'join\s+([`\"]?\w+[`\"]?)',
        r'insert\s+into\s+([`\"]?\w+[`\"]?)',
        r'update\s+([`\"]?\w+[`\"]?)',
        r'delete\s+from\s+([`\"]?\w+[`\"]?)',
    ]
    tables = []
    for pattern in patterns:
        for match in re.finditer(pattern, query, re.IGNORECASE):
            tables.append(match.group(1).strip('`"'))
    return tables

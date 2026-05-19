import os
from typing import Any, Dict

from openai import OpenAI


def get_openai_client() -> Any:
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        return None
    return OpenAI(api_key=api_key)


def generate_sql(context: Dict[str, Any]) -> Dict[str, Any]:
    client = get_openai_client()
    if not client:
        return {
            'stage': 'sql_generation',
            'status': 'failed',
            'error': 'OpenAI API key is not configured. Set OPENAI_API_KEY in your environment or .env file.',
        }

    intent = context.get('intent', {})
    schema = context.get('schema', {})
    nl_query = intent.get('text', '')
    schema_text = schema.get('schema', '')

    if not nl_query:
        return {
            'stage': 'sql_generation',
            'status': 'failed',
            'error': 'No natural language text available for SQL generation.',
        }

    prompt = (
        'You are a LangGraph-powered AI that converts natural language into valid SQLite SQL. '
        'The database contains a table named books with the following schema: ' + schema_text + '. '
        'Return only one SQL statement with no explanation.'
        f' Natural language request: {nl_query}'
    )

    try:
        response = client.chat.completions.create(
            model='gpt-3.5-turbo',
            messages=[{'role': 'user', 'content': prompt}],
            temperature=0.0,
            max_tokens=250,
        )
        sql = response.choices[0].message.content.strip()
        return {
            'stage': 'sql_generation',
            'status': 'completed',
            'sql': sql,
        }
    except Exception as exc:
        return {
            'stage': 'sql_generation',
            'status': 'failed',
            'error': f'OpenAI error: {exc}',
        }

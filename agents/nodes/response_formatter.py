from typing import Any, Dict


def format_response(context: Dict[str, Any]) -> Dict[str, Any]:
    intent = context.get('intent', {})
    schema = context.get('schema', {})
    generation = context.get('generate_sql', {})
    validation = context.get('validate_sql', {})
    execution = context.get('execute_sql', {})

    if execution.get('status') != 'completed':
        return {
            'stage': 'format_response',
            'status': 'failed',
            'error': execution.get('message', 'Execution failed.'),
        }

    return {
        'stage': 'format_response',
        'status': 'completed',
        'generated_sql': generation.get('sql'),
        'execution': execution,
        'steps': [intent, schema, generation, validation, execution],
    }

from typing import Any, Dict


def analyze_intent(context: Dict[str, Any]) -> Dict[str, Any]:
    nl_query = (context.get('nl_query') or '').strip()
    if not nl_query:
        return {
            'stage': 'intent_understanding',
            'status': 'failed',
            'error': 'Natural language input cannot be empty.',
        }

    return {
        'stage': 'intent_understanding',
        'status': 'completed',
        'description': 'Received and parsed natural language request.',
        'text': nl_query,
    }

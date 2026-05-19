from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

from agents.nodes.intent_analyzer import analyze_intent
from agents.nodes.response_formatter import format_response
from agents.nodes.schema_provider import provide_schema
from agents.nodes.sql_executor import execute_sql as execute_sql_node
from agents.nodes.sql_generator import generate_sql
from agents.nodes.sql_validator import validate_sql

END = object()
StateGraphNode = Callable[[Dict[str, Any]], Dict[str, Any]]


class GraphCompilationError(Exception):
    pass


class StateGraph:
    def __init__(self, context_type: type = dict):
        self.context_type = context_type
        self.nodes: Dict[str, StateGraphNode] = {}
        self.edges: Dict[str, List[str]] = {}
        self.entry_point: Optional[str] = None

    def add_node(self, name: str, node_fn: StateGraphNode) -> "StateGraph":
        if name in self.nodes:
            raise GraphCompilationError(f"Node '{name}' is already defined.")
        self.nodes[name] = node_fn
        self.edges.setdefault(name, [])
        return self

    def set_entry_point(self, name: str) -> "StateGraph":
        if name not in self.nodes:
            raise GraphCompilationError(f"Entry point node '{name}' is not defined.")
        self.entry_point = name
        return self

    def add_edge(self, source: str, target: str) -> "StateGraph":
        if source not in self.nodes:
            raise GraphCompilationError(f"Source node '{source}' is not defined.")
        if target is not END and target not in self.nodes:
            raise GraphCompilationError(f"Target node '{target}' is not defined.")
        self.edges.setdefault(source, []).append(target)
        return self

    def compile(self) -> "CompiledStateGraph":
        if self.entry_point is None:
            raise GraphCompilationError("Entry point not set for workflow.")
        return CompiledStateGraph(self.entry_point, self.nodes, self.edges, self.context_type)


class CompiledStateGraph:
    def __init__(self, entry_point: str, nodes: Dict[str, StateGraphNode], edges: Dict[str, List[str]], context_type: type):
        self.entry_point = entry_point
        self.nodes = nodes
        self.edges = edges
        self.context_type = context_type

    def run(self, initial_context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        context: Dict[str, Any] = self.context_type(initial_context or {})
        current = self.entry_point
        steps: List[Dict[str, Any]] = []

        while current is not END:
            node_fn = self.nodes[current]
            node_result = node_fn(context)
            if not isinstance(node_result, dict):
                raise GraphCompilationError("Node functions must return a dict.")
            context[current] = node_result
            steps.append(node_result)
            next_nodes = self.edges.get(current, [])
            if not next_nodes:
                break
            if len(next_nodes) > 1:
                raise GraphCompilationError("Only linear workflows are supported.")
            current = next_nodes[0]

        return {
            'context': context,
            'steps': steps,
        }


workflow = StateGraph(dict)
workflow.add_node("intent", analyze_intent)
workflow.add_node("schema", provide_schema)
workflow.add_node("generate_sql", generate_sql)
workflow.add_node("validate_sql", validate_sql)
workflow.add_node("execute_sql", execute_sql_node)
workflow.add_node("format_response", format_response)

workflow.set_entry_point("intent")
workflow.add_edge("intent", "schema")
workflow.add_edge("schema", "generate_sql")
workflow.add_edge("generate_sql", "validate_sql")
workflow.add_edge("validate_sql", "execute_sql")
workflow.add_edge("execute_sql", "format_response")
workflow.add_edge("format_response", END)

graph = workflow.compile()


class LangGraphAgent:
    def __init__(self, db_path: str = 'database.db'):
        self.db_path = Path(db_path)

    def process_nl_query(self, nl_query: str) -> Dict[str, Any]:
        result = graph.run({'db_path': str(self.db_path), 'nl_query': nl_query})
        formatted = result['context'].get('format_response', {})
        formatted['steps'] = result['steps']
        return formatted

    def execute_sql(self, sql_query: str) -> Dict[str, Any]:
        context = {'db_path': str(self.db_path), 'sql_query': sql_query}
        validation = validate_sql(context)
        if validation.get('status') != 'completed':
            return {'type': 'error', 'message': validation.get('error')}
        execution = execute_sql_node({'db_path': str(self.db_path), 'sql_query': validation['sql']})
        return execution

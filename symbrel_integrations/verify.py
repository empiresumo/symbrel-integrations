"""Private provider smoke verification; only status and counts leave the process."""
import argparse
import json
from typing import TypedDict
from . import Runtime, context_node, freshness_node, crew_context_tool, crew_guarded_tool


def verify(provider, runtime, task_id):
    if provider == 'langgraph':
        from langgraph.graph import StateGraph, START, END

        class State(TypedDict, total=False):
            symbrel_revision: int
            symbrel_context: list[dict]

        graph = StateGraph(State)
        graph.add_node('context', context_node(runtime))
        graph.add_node('freshness', freshness_node(runtime, task_id))
        graph.add_edge(START, 'context')
        graph.add_edge('context', 'freshness')
        graph.add_edge('freshness', END)
        result = graph.compile().invoke({})
        return result['symbrel_revision'], len(result['symbrel_context'])
    if provider == 'crewai':
        result = json.loads(crew_context_tool(runtime).run())

        def preview() -> str:
            """Return a fixed verification marker; no external effect."""
            return 'freshness verified'

        if crew_guarded_tool(runtime, task_id, preview).run() != 'freshness verified':
            raise RuntimeError('Unexpected safe preview result')
        return result['revision'], len(result['objects'])
    result = runtime.context()
    runtime.require_current_task(task_id)
    return result['revision'], len(result['objects'])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('provider', choices=['runtime', 'langgraph', 'crewai'])
    parser.add_argument('--task-id', required=True, help='An existing current task in the scoped test project')
    args = parser.parse_args(argv)
    try:
        runtime = Runtime.from_env()
        revision, count = verify(args.provider, runtime, args.task_id)
        print(json.dumps({'provider': args.provider, 'success': True, 'revision': revision, 'object_count': count, 'freshness_gate': 'passed'}))
        return 0
    except Exception:
        print(json.dumps({'provider': args.provider, 'success': False, 'error': 'Scoped verification failed. Check dependencies, authorization and task freshness.'}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())

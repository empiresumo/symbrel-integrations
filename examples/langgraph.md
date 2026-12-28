# LangGraph
Create a LangGraph connection in Symbrel and configure DHUB_PROJECT, DHUB_RUNTIME_ORIGIN and DHUB_AGENT_TOKEN in the private environment. The gate needs a **Read and open DRs** connection and a tracked task that this same connection [registered](register-task.md). A read-only connection can run the context node, but the gate fails closed.
```python
from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from symbrel_integrations import Runtime, context_node, freshness_node

class State(TypedDict, total=False):
    symbrel_revision: int
    symbrel_context: list[dict]

runtime = Runtime.from_env()
builder = StateGraph(State)
builder.add_node("context", context_node(runtime))
builder.add_node("freshness", freshness_node(runtime, "T-1")) # replace with real task
builder.add_edge(START, "context")
builder.add_edge("context", "freshness")
builder.add_edge("freshness", END)
graph = builder.compile()
state = graph.invoke({})
```
No action runs here. Place a guarded callable at each consequential execution boundary. On drift or unavailability, stop, retrieve context, realign the tracked task and rerun from the latest context. Use a human-owned decision request for actual policy changes; a graph resume response is not a Symbrel settlement. Do not persist decision snapshots to a third-party checkpointer unless explicitly authorized; default here is in-memory only.

Run `python -m symbrel_integrations` from the installed package to verify a live scoped read without displaying decision values.

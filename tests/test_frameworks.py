"""Optional actual-provider smoke tests; skip only when dependencies are absent."""
import importlib.util
import unittest
from typing import TypedDict
from symbrel_integrations import context_node, freshness_node, crew_context_tool, crew_guarded_tool
from test_runtime import client, snapshot, task
from symbrel_integrations.verify import verify

class IntegrationTests(unittest.TestCase):
    @unittest.skipUnless(importlib.util.find_spec("langgraph"), "install the langgraph extra")
    def test_langgraph(self):
        from langgraph.graph import StateGraph, START, END
        class State(TypedDict, total=False):
            symbrel_revision: int
            symbrel_context: list[dict]
        runtime=client(snapshot(),snapshot(),task())
        graph=StateGraph(State)
        graph.add_node("context",context_node(runtime))
        graph.add_node("freshness",freshness_node(runtime,"T-1"))
        graph.add_edge(START,"context")
        graph.add_edge("context","freshness")
        graph.add_edge("freshness",END)
        self.assertEqual(graph.compile().invoke({})["symbrel_revision"],3)
        self.assertEqual(verify("langgraph", client(snapshot(),snapshot(),task()), "T-1"),(3,1))
    @unittest.skipUnless(importlib.util.find_spec("crewai"), "install the crewai extra")
    def test_crewai(self):
        def preview(invoice_id: str) -> str:
            """Preview an invoice; no side effects."""
            return invoice_id
        runtime=client(snapshot(),snapshot(),task())
        self.assertIn('"revision": 3',crew_context_tool(runtime).run())
        self.assertEqual(crew_guarded_tool(runtime,"T-1",preview).run(invoice_id="synthetic"),"synthetic")
        self.assertEqual(verify("crewai", client(snapshot(),snapshot(),task()), "T-1"),(3,1))

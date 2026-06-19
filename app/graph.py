from langgraph.graph import StateGraph, START, END

from app.state import ClaimState
from app.agents.segregator import segregator_node
from app.agents.id_agent import id_agent_node
from app.agents.discharge_agent import discharge_agent_node
from app.agents.itemized_bill_agent import itemized_bill_agent_node
from app.agents.aggregator import aggregator_node


def build_graph():
    graph = StateGraph(ClaimState)

    graph.add_node("segregator", segregator_node)
    graph.add_node("id_agent", id_agent_node)
    graph.add_node("discharge_agent", discharge_agent_node)
    graph.add_node("itemized_bill_agent", itemized_bill_agent_node)
    graph.add_node("aggregator", aggregator_node)

    graph.add_edge(START, "segregator")

    # Fan-out: segregator -> all three extraction agents (run in parallel)
    graph.add_edge("segregator", "id_agent")
    graph.add_edge("segregator", "discharge_agent")
    graph.add_edge("segregator", "itemized_bill_agent")

    # Fan-in: all three agents -> aggregator
    graph.add_edge("id_agent", "aggregator")
    graph.add_edge("discharge_agent", "aggregator")
    graph.add_edge("itemized_bill_agent", "aggregator")

    graph.add_edge("aggregator", END)

    return graph.compile()


claim_graph = build_graph()

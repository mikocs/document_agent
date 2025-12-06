from langgraph.graph import StateGraph, END
from agent.state import AgentState
from agent.nodes import supervisor_node, evaluator_node, reporter_node, members

# Define the graph
def create_graph():
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("Supervisor", supervisor_node)
    workflow.add_node("Evaluator", evaluator_node)
    workflow.add_node("Reporter", reporter_node)

    # Add edges
    # The supervisor determines the next step
    workflow.add_conditional_edges(
        "Supervisor",
        lambda x: x["next"],
        {
            "Evaluator": "Evaluator",
            "Reporter": "Reporter",
            "FINISH": END
        }
    )

    # Enforce linear flow: Evaluator -> Reporter -> Supervisor
    workflow.add_edge("Evaluator", "Reporter")
    workflow.add_edge("Reporter", "Supervisor")

    # Entry point
    workflow.set_entry_point("Supervisor")

    return workflow.compile()

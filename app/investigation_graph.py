
from langgraph.graph import StateGraph, START, END

from app.investigation_state import InvestigationState
from app.agent_tools import create_evidence_retrieval_tool
from app.investigation_llm import generate_investigation_report


def select_finding(state: InvestigationState) -> dict:
    """Select the finding assigned for investigation."""

    return {
        "investigation_status": "in_progress"
    }


def retrieve_evidence_node(
    state: InvestigationState,
) -> dict:
    """Retrieve evidence associated with the selected finding."""

    finding = state["finding"]

    evidence_tool = create_evidence_retrieval_tool(
        finding=finding,
        evidence_references=state["evidence_references"],
    )

    retrieved_evidence = []

    for evidence_id in finding.get("evidence_ids", []):

        evidence = evidence_tool.invoke({
            "evidence_id": evidence_id
        })

        retrieved_evidence.append(evidence)

    return {
        "retrieved_evidence": retrieved_evidence,
        "tool_calls": len(retrieved_evidence),
    }


def investigate_with_gemini(
    state: InvestigationState,
) -> dict:
    """Generate an evidence-based investigation report using Gemini."""

    report = generate_investigation_report(
        finding=state["finding"],
        retrieved_evidence=state["retrieved_evidence"],
    )

    report_data = report.model_dump()

    return {
        "investigation_report": report_data,
        "established_facts": report_data["established_facts"],
        "unknowns": report_data["unknowns"],
        "investigation_status": "completed",
    }


def build_investigation_graph():

    graph = StateGraph(InvestigationState)

    graph.add_node("select_finding", select_finding)
    graph.add_node("retrieve_evidence", retrieve_evidence_node)
    graph.add_node("investigate_with_gemini", investigate_with_gemini)

    graph.add_edge(START, "select_finding")
    graph.add_edge("select_finding", "retrieve_evidence")
    graph.add_edge("retrieve_evidence", "investigate_with_gemini")
    graph.add_edge("investigate_with_gemini", END)

    return graph.compile()


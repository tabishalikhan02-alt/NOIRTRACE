
from langgraph.graph import StateGraph, START, END

from app.investigation_state import InvestigationState
from app.agent_tools import create_evidence_retrieval_tool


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


def prepare_investigation(
    state: InvestigationState,
) -> dict:
    """Prepare evidence-based facts and uncertainties."""

    facts = []
    unknowns = []

    for evidence in state["retrieved_evidence"]:

        facts.append(
            f"{evidence['field_name']}: "
            f"{evidence['extracted_value']}"
        )

        if evidence["field_name"] == "credit_transaction":
            unknowns.append(
                "The relationship between this credit transaction "
                "and the applicant's declared salary is unknown."
            )

    return {
        "established_facts": facts,
        "unknowns": unknowns,
        "investigation_status": "completed",
    }


def build_investigation_graph():

    graph = StateGraph(InvestigationState)

    graph.add_node("select_finding", select_finding)
    graph.add_node("retrieve_evidence", retrieve_evidence_node)
    graph.add_node("prepare_investigation", prepare_investigation)

    graph.add_edge(START, "select_finding")
    graph.add_edge("select_finding", "retrieve_evidence")
    graph.add_edge("retrieve_evidence", "prepare_investigation")
    graph.add_edge("prepare_investigation", END)

    return graph.compile()

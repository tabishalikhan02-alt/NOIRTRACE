

from langgraph.graph import StateGraph, START, END

from app.investigation_state import InvestigationState
from app.agent_tools import create_evidence_retrieval_tool
from app.investigation_llm import generate_investigation_report
from app.investigation_validation import validate_investigation_report


def select_finding(state: InvestigationState) -> dict:
    """Select the finding assigned for investigation."""

    return {
        "investigation_status": "in_progress",
        "failure_stage": "none",
    }



def retrieve_evidence_node(
    state: InvestigationState,
) -> dict:
    """Retrieve evidence associated with the selected finding."""

    finding = state["finding"]

    retrieved_evidence = []
    tool_calls = 0

    try:
        evidence_tool = create_evidence_retrieval_tool(
            finding=finding,
            evidence_references=state["evidence_references"],
        )

        for evidence_id in finding.get("evidence_ids", []):

            # Count the attempt before invoking the tool.
            tool_calls += 1

            evidence = evidence_tool.invoke({
                "evidence_id": evidence_id
            })

            retrieved_evidence.append(evidence)

        return {
            "retrieved_evidence": retrieved_evidence,
            "tool_calls": tool_calls,
            "failure_stage": "none",
        }

    except Exception as error:
        return {
            "retrieved_evidence": retrieved_evidence,
            "tool_calls": tool_calls,
            "investigation_status": "failed",
            "failure_stage": "evidence_retrieval",
            "errors": state["errors"] + [str(error)],
        }


def investigate_with_gemini(
    state: InvestigationState,
) -> dict:
    """Generate and validate the investigation report."""

    try:
        report = generate_investigation_report(
            finding=state["finding"],
            retrieved_evidence=state["retrieved_evidence"],
        )

    except Exception as error:
        return {
            "investigation_status": "failed",
            "failure_stage": "gemini_investigation",
            "errors": state["errors"] + [str(error)],
        }

    try:
        validate_investigation_report(
            report=report,
            finding=state["finding"],
            retrieved_evidence=state["retrieved_evidence"],
        )

    except Exception as error:
        return {
            "investigation_status": "failed",
            "failure_stage": "report_validation",
            "errors": state["errors"] + [str(error)]
        }

    report_data = report.model_dump()

    return {
        "investigation_report": report_data,
        "established_facts": report_data["established_facts"],
        "unknowns": report_data["unknowns"],
        "investigation_status": "completed",
        "failure_stage": "none",
    }


def route_after_evidence_retrieval(
    state: InvestigationState,
) -> str:
    """Stop the graph if evidence retrieval failed."""

    if state["investigation_status"] == "failed":
        return "end"

    return "investigate"


def build_investigation_graph():

    graph = StateGraph(InvestigationState)

    graph.add_node("select_finding", select_finding)
    graph.add_node("retrieve_evidence", retrieve_evidence_node)
    graph.add_node("investigate_with_gemini", investigate_with_gemini)

    graph.add_edge(START, "select_finding")
    graph.add_edge("select_finding", "retrieve_evidence")

    graph.add_conditional_edges(
        "retrieve_evidence",
        route_after_evidence_retrieval,
        {
            "end": END,
            "investigate": "investigate_with_gemini",
        },
    )

    graph.add_edge("investigate_with_gemini", END)

    return graph.compile()


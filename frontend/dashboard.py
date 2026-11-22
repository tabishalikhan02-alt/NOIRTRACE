
import sys
from pathlib import Path

import streamlit as st
import requests

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from services.api_client import (
    get_application_findings,
    submit_finding_review,
    get_application_evidence,
    get_application_investigations,
    get_application_reviews,
)


# Page configuration
st.set_page_config(
    page_title="NOIRTRACE | Intelligence Beyond Extraction",
    page_icon="🔎",
    layout="wide",
)


# Custom styling
st.markdown(
    """
    <style>
    .stApp {
        background-color: #0E1117;
        color: #E5E7EB;
    }

    h1, h2, h3 {
        color: #E5E7EB;
    }

    div[data-testid="stMetric"] {
        background-color: #191D26;
        border: 1px solid #303642;
        padding: 18px;
        border-radius: 10px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# Header
st.title("NOIRTRACE")
st.caption("INTELLIGENCE BEYOND EXTRACTION")
st.markdown("EXTRACT. INVESTIGATE. VERIFY.")

st.divider()


# Application overview
st.subheader("Application Overview")

application_id = "APP-001"

try:
    # Fetch application data from FastAPI
    data = get_application_findings(application_id)
    findings = data["findings"]

    evidence_data = get_application_evidence(application_id)

    investigation_data = get_application_investigations(application_id)

    review_data = get_application_reviews(application_id)
    reviews = review_data["reviews"]

    # Group review history by finding ID
    reviews_by_finding = {}

    for review in reviews:
        finding_id = review["finding_id"]

        if finding_id not in reviews_by_finding:
            reviews_by_finding[finding_id] = []

        reviews_by_finding[finding_id].append(review)

    
    # Identify the latest review decision for each finding
    latest_reviews_by_finding = {}

    for finding_id, finding_reviews in reviews_by_finding.items():

        latest_review = max(
            finding_reviews,
            key=lambda review: review["reviewed_at"],
        )

        latest_reviews_by_finding[finding_id] = latest_review


    # Calculate application-level audit metrics
    total_review_decisions = len(reviews)

    accepted_findings = sum(
        1 for review in latest_reviews_by_finding.values()
        if review["action"] == "accept_finding"
    )

    overridden_findings = sum(
        1 for review in latest_reviews_by_finding.values()
        if review["action"] == "override_finding"
    )

    information_requested = sum(
        1 for review in latest_reviews_by_finding.values()
        if review["action"] == "request_information"
    )

    pending_findings = sum(
        1 for finding in findings
        if finding["review_status"] == "pending"
    )


    # Create lookup dictionaries
    evidence_by_id = {
        evidence["evidence_id"]: evidence
        for evidence in evidence_data
    }

    investigations_by_finding = {
        investigation["finding_id"]: investigation
        for investigation in investigation_data["investigations"]
    }

    reviewer_id = st.text_input(
        "Reviewer ID",
        value="REVIEWER-001",
    )

    # Metrics
    total_findings = len(findings)

    pending_reviews = sum(
        1 for finding in findings
        if finding["review_status"] == "pending"
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Applications", "01")

    with col2:
        st.metric("Total Findings", total_findings)

    with col3:
        st.metric("Pending Reviews", pending_reviews)

    st.divider()


    # Application Audit Overview
    st.subheader("Application Audit Overview")

    st.caption(
        "A consolidated view of historical review activity "
        "and the latest human decisions."
    )

    audit_col1, audit_col2, audit_col3 = st.columns(3)

    with audit_col1:
        st.metric(
            "Total Review Decisions",
            total_review_decisions,
        )

    with audit_col2:
        st.metric(
            "Accepted Findings",
            accepted_findings,
        )

    with audit_col3:
        st.metric(
            "Overridden Findings",
            overridden_findings,
        )

    audit_col4, audit_col5 = st.columns(2)

    with audit_col4:
        st.metric(
            "Information Requested",
            information_requested,
        )

    with audit_col5:
        st.metric(
            "Pending Reviews",
            pending_findings,
        )

    st.divider()


    # Application-wide audit timeline
    st.subheader("Audit Activity Timeline")

    st.caption(
        "A chronological record of human review decisions "
        "across this loan application."
    )

    if not reviews:

        st.info("No audit activity has been recorded yet.")

    else:

        sorted_audit_events = sorted(
            reviews,
            key=lambda review: review["reviewed_at"],
            reverse=True,
        )

        with st.expander(
            f"View all {len(sorted_audit_events)} audit events",
            expanded=True,
        ):

            for review in sorted_audit_events:

                action_label = (
                    review["action"]
                    .replace("_", " ")
                    .title()
                )

                finding_label = (
                    review["finding_id"]
                    .replace("APP-001-", "")
                    .replace("-", " ")
                    .title()
                )

                reviewer = review.get("reviewer_id", "").strip()

                if not reviewer or reviewer == "string":
                    reviewer = "Unavailable"

                reasoning = review.get("reasoning", "").strip()

                if not reasoning or reasoning == "string":
                    reasoning = "No valid reasoning recorded."

                st.markdown(
                    f"**{action_label}** · {finding_label}"
                )

                st.caption(
                    f"Reviewer: {reviewer} | "
                    f"Date: {review['reviewed_at']}"
                )

                st.write(reasoning)

                st.divider()



    # Loan application
    st.subheader("Loan Application")

    st.markdown("### APP-001")
    st.write("**Applicant:** Ananya Sharma")
    st.write("**Document Status:** Processed")

    st.divider()

    # Verification findings
    st.subheader("Verification Findings")

    for finding in findings:

        finding_id = finding["finding_id"]

        with st.container(border=True):

            # Finding details
            st.markdown(
                f"### {finding['finding_type'].replace('_', ' ').title()}"
            )

            st.write(finding["description"])

            evidence_ids = finding.get("evidence_ids", [])

            # Supporting evidence
            with st.expander("Inspect Supporting Evidence"):

                if not evidence_ids:
                    st.info(
                        "No supporting evidence is linked to this finding."
                    )

                for evidence_id in evidence_ids:

                    evidence = evidence_by_id.get(evidence_id)

                    if evidence is None:
                        st.warning(
                            f"Evidence {evidence_id} could not be retrieved."
                        )
                        continue

                    st.markdown(f"### {evidence_id}")

                    st.write(
                        f"**Document:** "
                        f"{evidence.get('document_id', 'Unknown')}"
                    )

                    st.write(
                        f"**Field:** "
                        f"{evidence.get('field_name', 'Unknown')}"
                    )

                    st.write(
                        f"**Extracted Value:** "
                        f"{evidence.get('extracted_value', 'N/A')}"
                    )

                    st.write(
                        f"**Page:** "
                        f"{evidence.get('page_number', 'Not specified')}"
                    )

                    st.markdown("**Original Source Text:**")

                    st.code(
                        evidence.get(
                            "source_text",
                            "Source text unavailable"
                        ),
                        language=None,
                    )

                    st.divider()

            # Finding severity and review status
            col1, col2 = st.columns(2)

            with col1:
                st.write(
                    f"**Severity:** {finding['severity'].upper()}"
                )

            with col2:
                st.write(
                    f"**Review Status:** "
                    f"{finding['review_status'].upper()}"
                )

            st.divider()

            # Agent investigation report
            st.markdown("#### Agent Investigation")

            investigation = investigations_by_finding.get(finding_id)

            if investigation is None:

                st.info(
                    "No investigation report is available for this finding."
                )

            elif investigation["investigation_status"] == "completed":

                report = investigation.get("investigation_report")

                if report:

                    st.markdown("**Investigation Summary**")
                    st.write(report["summary"])

                    st.markdown("**Assessment**")

                    st.write(
                        report["assessment"]
                        .replace("_", " ")
                        .title()
                    )

                    st.markdown("**Established Facts**")

                    if report["established_facts"]:
                        for fact in report["established_facts"]:
                            st.write(f"- {fact}")
                    else:
                        st.write("No facts established.")

                    st.markdown("**Unknowns**")

                    if report["unknowns"]:
                        for unknown in report["unknowns"]:
                            st.write(f"- {unknown}")
                    else:
                        st.write("No unknowns reported.")

                    st.markdown("**Evidence Used**")

                    evidence_used = report["evidence_ids_used"]

                    if evidence_used:
                        st.write(", ".join(evidence_used))
                    else:
                        st.write("No evidence references cited.")

                    st.markdown("**Reviewer Guidance**")

                    st.info(report["reviewer_guidance"])

                    st.caption(
                        f"Evidence retrieval calls: "
                        f"{investigation['tool_calls']}"
                    )

                else:
                    st.warning(
                        "Investigation completed, but no report was generated."
                    )

            elif investigation["investigation_status"] == "failed":

                st.error("The agent investigation failed.")

                for error in investigation.get("errors", []):
                    st.write(f"- {error}")

                st.caption(
                    f"Failure stage: {investigation.get('failure_stage', 'unknown')}"
                )

            else:

                st.info(
                    "Investigation status: "
                    f"{investigation['investigation_status'].replace('_', ' ').title()}"
                )

            st.divider()

            # Reviewer decision
            st.markdown("#### Reviewer Decision")


            # Review history / Audit trail
            st.markdown("#### Review History")

            finding_reviews = reviews_by_finding.get(finding_id, [])

            if not finding_reviews:

                st.info("No review decisions have been recorded yet.")

            else:

                # Display the newest decision first
                sorted_reviews = sorted(
                    finding_reviews,
                    key=lambda review: review["reviewed_at"],
                    reverse=True,
                )

                for index, review in enumerate(sorted_reviews, start=1):

                    action_label = (
                        review["action"]
                        .replace("_", " ")
                        .title()
                    )

                    with st.expander(
                        f"{action_label} — {review['reviewed_at']}"
                    ):

                        st.write(
                            f"**Reviewer:** {review['reviewer_id']}"
                        )

                        st.write(
                            f"**Action:** {action_label}"
                        )

                        st.write(
                            f"**Reasoning:** {review['reasoning']}"
                        )

                        st.write(
                            f"**Reviewed At:** {review['reviewed_at']}"
                        )

                        st.caption(
                            f"Historical decision #{index}"
                        )

            st.divider()


            action = st.selectbox(
                "Choose an action",
                options=[
                    "accept_finding",
                    "override_finding",
                    "request_information",
                ],
                format_func=lambda value: value.replace("_", " ").title(),
                key=f"action_{finding_id}",
            )

            reasoning = st.text_area(
                "Reason for this decision",
                key=f"reasoning_{finding_id}",
                placeholder="Explain why you are making this decision...",
            )

            if st.button(
                "Submit Review",
                key=f"submit_{finding_id}",
            ):

                if not reviewer_id.strip():

                    st.warning("Please enter a Reviewer ID.")

                elif not reasoning.strip():

                    st.warning(
                        "Please provide a reason for your decision."
                    )

                else:

                    try:

                        result = submit_finding_review(
                            application_id=application_id,
                            finding_id=finding_id,
                            reviewer_id=reviewer_id,
                            action=action,
                            reasoning=reasoning,
                        )

                        st.success(
                            "Review decision recorded successfully."
                        )

                        st.json(result)

                        st.rerun()

                    except requests.exceptions.RequestException as error:

                        st.error(
                            f"Could not submit review: {error}"
                        )


except requests.exceptions.RequestException as error:

    st.error(f"Could not connect to NOIRTRACE API: {error}")

except (KeyError, TypeError) as error:

    st.error(f"Unexpected API response: {error}")


st.divider()

st.caption(
    "NOIRTRACE | Evidence-driven financial document investigation"
)



# NOIRTRACE

### Intelligence Beyond Extraction.

**EXTRACT. INVESTIGATE. VERIFY.**

NOIRTRACE is an evidence-driven agentic investigation system for financial document intelligence. It investigates inconsistencies across financial documents, retrieves supporting evidence, explains uncertainty, and assists human reviewers in verification workflows.

Rather than relying on an LLM to make financial decisions, NOIRTRACE combines deterministic verification, scoped agentic investigation, evidence validation, and human oversight.

## The Problem

Financial document verification often involves reviewing multiple documents, reconciling declared information with transaction records, and investigating inconsistencies.

Simple extraction systems can retrieve information, but they do not necessarily establish whether information across documents is consistent or whether an apparent discrepancy is adequately supported by evidence.

NOIRTRACE addresses this gap by connecting document extraction with deterministic verification and evidence-backed investigation.

## Key Capabilities

- **Document ingestion:** Loads and validates documents associated with a financial application.
- **Structured extraction:** Extracts relevant applicant, employment, salary, and banking information.
- **Deterministic verification:** Compares extracted information and identifies inconsistencies using Python-based rules.
- **Evidence traceability:** Associates findings with supporting document evidence.
- **Agentic investigation:** Uses LangGraph and Gemini to investigate selected findings through scoped evidence-retrieval tools.
- **Uncertainty handling:** Distinguishes established facts from unknown information and avoids unsupported assumptions.
- **Human-in-the-loop review:** Allows reviewers to accept findings, override findings, or request additional information.
- **Audit history:** Preserves review decisions and investigation results in SQLite.
- **Evaluation framework:** Includes deterministic test cases and a separate manual evaluation process for LLM investigation quality.

## System Architecture

```mermaid
flowchart TD
    A[Financial Documents] --> B[Document Loader]
    B --> C[Document Extractor]
    C --> D[Structured Data]
    D --> E[Deterministic Verification Engine]
    E --> F[Verification Findings]
    F --> G[LangGraph Investigation Workflow]
    G --> H[Scoped Evidence Retrieval Tools]
    H --> I[Gemini Investigation]
    I --> J[Investigation Report]
    J --> K[Report Validation]
    K --> L[FastAPI Backend]
    L --> M[Streamlit Review Dashboard]
    M --> N[Human Reviewer]
    N --> O[Review Decisions and Audit History]
    O --> P[(SQLite Database)]
```

## Investigation Workflow

1. **Document loading:** Documents are loaded and validated against the application.
2. **Information extraction:** Relevant information is extracted into structured fields.
3. **Verification:** Deterministic rules compare information across documents and generate findings.
4. **Evidence retrieval:** The investigation workflow retrieves only evidence authorized for the selected finding.
5. **Agentic investigation:** Gemini examines the retrieved evidence and produces a structured investigation report.
6. **Report validation:** Evidence references, citation scope, and human-review requirements are checked.
7. **Human review:** A reviewer can accept a finding, override it, or request additional information.
8. **Audit persistence:** Findings, investigation results, and review decisions are stored for future reference.

## Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python |
| Agent orchestration | LangGraph |
| LLM integration | Gemini API |
| LLM framework | LangChain |
| Backend | FastAPI |
| Data validation | Pydantic |
| Database | SQLite |
| Frontend | Streamlit |
| Testing | Pytest |
| Configuration | python-dotenv |
| Version control | Git |

## Project Structure

```text
noirtrace/
│
├── app/
│   ├── document_loader.py
│   ├── document_extractor.py
│   ├── verification_engine.py
│   ├── evidence_tools.py
│   ├── agent_tools.py
│   ├── investigation_graph.py
│   ├── investigation_state.py
│   ├── investigation_llm.py
│   ├── investigation_models.py
│   ├── investigation_validation.py
│   ├── application_service.py
│   ├── database.py
│   ├── models.py
│   ├── api_models.py
│   ├── main.py
│   └── *_repository.py
│
├── services/
│   └── api_client.py
│
├── frontend/
│   └── dashboard.py
│
├── data/
│   ├── synthetic/
│   └── evaluation/
│
├── evaluation/
│   ├── dataset.py
│   ├── runner.py
│   ├── metrics.py
│   ├── test_data.py
│   └── langgraph/
│
├── tests/
│
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.13 or a compatible Python version.
- Git.
- A Gemini API key for live LLM investigations.

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd noirtrace
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```cmd
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root.

```env
GOOGLE_API_KEY=your_gemini_api_key
GOOGLE_GENAI_API_VERSION=your_configured_api_version
```

Replace the placeholders with your actual configuration values.

**Important:** Never commit your `.env` file or expose your API key.

### 5. Start the backend

```bash
uvicorn app.main:app --reload
```

The API will be available at:

`http://127.0.0.1:8000`

Interactive API documentation:

`http://127.0.0.1:8000/docs`

### 6. Start the frontend

Open another terminal, activate the virtual environment, and run:

```bash
streamlit run frontend/dashboard.py
```

### 7. Run the automated tests

```bash
python -m pytest -v
```

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/applications/{application_id}/process` | Process an application |
| GET | `/applications/{application_id}/findings` | Retrieve verification findings |
| GET | `/applications/{application_id}/evidence` | Retrieve supporting evidence |
| GET | `/applications/{application_id}/investigations` | Retrieve investigation results |
| POST | `/applications/{application_id}/findings/{finding_id}/review` | Submit a human review decision |
| GET | `/applications/{application_id}/reviews` | Retrieve review history |

The API also provides a health endpoint.

## Evaluation

NOIRTRACE includes a dedicated evaluation framework covering deterministic verification and agentic investigation components.

### Deterministic verification

The initial evaluation dataset contains 25 synthetic cases.

| Metric | Result |
|---|---:|
| Evaluation cases passed | 25/25 |
| Finding precision | 1.00 |
| Finding recall | 1.00 |
| Finding F1-score | 1.00 |
| Evidence precision | 1.00 |
| Evidence recall | 1.00 |
| Evidence F1-score | 1.00 |
| False positive rate | 0 |

The evaluation also tests abstention behavior, including whether the system correctly identifies information that cannot be verified.

### Agentic investigation evaluation

The LangGraph workflow is tested separately for:

- Evidence retrieval and access scope.
- Invalid or missing evidence handling.
- Tool-call behavior.
- Investigation report validation.
- Citation integrity.
- Failure handling.
- Human-review requirements.

LLM investigation quality is additionally assessed through manually evaluated synthetic scenarios using a six-dimension rubric.

**Evaluation disclaimer:** These results are from controlled synthetic cases. They demonstrate behavior against the defined test scenarios and should not be interpreted as evidence of real-world financial verification accuracy.

## Safety and Design Principles

NOIRTRACE is designed as a decision-support system, not an autonomous lending decision-maker.

- AI-generated findings must be supported by retrieved evidence.
- Unknown information must remain explicitly unknown.
- Unattributed transactions must not automatically be classified as salary or fraud.
- A discrepancy is not proof of fraud.
- Deterministic code handles rule-based comparisons and calculations.
- Human reviewers retain authority over review decisions.
- The system does not autonomously approve or reject loan applications.

## Current Limitations

- The current implementation uses synthetic financial documents.
- Document ingestion currently focuses on the supported text-document workflow.
- The initial persistence layer is SQLite.
- Investigation quality depends partly on the underlying LLM.
- Semantic entailment between every generated statement and its evidence is not fully guaranteed by citation validation alone.
- The evaluation dataset is limited and does not establish production readiness.

## Future Improvements

- Extend document support with PDF extraction and OCR.
- Expand the synthetic evaluation dataset with more edge cases.
- Improve semantic evidence-grounding validation.
- Introduce more comprehensive API integration tests.
- Evaluate PostgreSQL for a future multi-user deployment.
- Improve deployment and containerization.

## Project Philosophy

**EXTRACT. INVESTIGATE. VERIFY.**

NOIRTRACE aims to move beyond document extraction toward transparent, evidence-backed investigation, with uncertainty handling and human accountability at its core.

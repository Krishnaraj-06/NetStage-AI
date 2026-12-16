# NetSage AI

**Evidence-Based Network Troubleshooting Assistant with Deterministic Rule Verification and Mandatory Human Review**

> Developed as part of a Cisco Networking + AI internship project. NetSage AI pairs structured LLM diagnostics with an independent deterministic Python rule checker and an auditable human-in-the-loop (HITL) review workflow.

---

## 1. Project Overview

Junior network engineers often know how to run individual Cisco IOS `show` commands (`show ip interface brief`, `show ip route`, `show vlan brief`), yet struggle to correlate symptoms across OSI layers into a root cause. Applying unverified configuration changes can worsen outages.

**NetSage AI** serves strictly as a **decision-support system**: it analyzes network symptoms, topology context, and command output to produce structured JSON diagnostics—cross-checked by deterministic Python network validators—and requires an engineer to **Accept**, **Edit**, or **Reject** every recommendation before any change is applied.

---

## 2. Problem Statement

A host receiving an IP address that cannot reach a target server may suffer from faults across multiple layers:
- Wrong VLAN assignment or missing VLAN database entry (Layer 2)
- Missing or out-of-subnet default gateway (Layer 3)
- Subnet mask mismatch or duplicate IP / ARP conflict (Layer 2/3)
- Missing forward or return static/dynamic routes (Layer 3)
- ACL blocking traffic, NAT misconfiguration, DHCP/DNS failure, or wireless mismatch

Automating fixes blindly via an LLM risks hallucinated commands or partial-evidence errors. NetSage AI solves this by enforcing **evidence-only prompting**, **confidence calibration**, **independent deterministic verification**, and **human review logging**.

---

## 3. Key Features

- **30-Case Structured Troubleshooting Dataset** (`dataset/cases.csv`) covering 8 fault domains: Routing (5), Gateway (4), DHCP (4), VLAN (4), ACL (4), DNS (3), NAT (3), and Wireless (3).
- **Deterministic Python Rule Checker** (`python_checker/checker.py`): Pure standard-library checks (`ipaddress`) independent of any LLM for duplicate IPs, subnet mask mismatches, out-of-subnet/network/broadcast gateways, interface status (`administratively down`, `up/down`, `down/down`), missing VLANs, and longest-prefix-match routing gaps.
- **Evidence-Constrained AI CLI** (`ai/diagnose.py`): Supports OpenAI (`gpt-4o`) and local Ollama (`llama3`), interactive or file-based evidence ingestion, `--dry-run` prompt inspection, confidence classification (`Confirmed` / `Likely` / `Insufficient`), and structured JSON persistence in `ai/outputs/`.
- **Responsible AI Audit Log & Dashboard** (`responsible_ai/review_log.csv`, `dashboard/app.py`): Tracks 15 human-reviewed diagnoses (5 Accepted, 5 Edited, 5 Rejected) and visualizes category distributions, AI accuracy vs. confidence, failure patterns, and case-by-case evidence in Streamlit.

---

## 4. Architecture

### System Architecture

```mermaid
flowchart TD
    A[Network Evidence Input<br/>Symptom + Topology + IOS show output] --> B[AI Diagnosis CLI<br/>ai/diagnose.py]
    A --> C[Deterministic Rule Checker<br/>python_checker/checker.py]

    B --> D{LLM Provider<br/>OpenAI / Local Ollama}
    D --> E[JSON Validation & Confidence Tier<br/>ai/outputs/*.json]

    C --> F[CheckResult Findings<br/>IP / Mask / Gateway / IF / VLAN / Routes]

    E --> G[Human Engineer Review<br/>Accept / Edit / Reject]
    F --> G

    G -->|Accepted / Edited| H[Apply Verified Fix<br/>Cisco Packet Tracer / IOS]
    G -->|Log Outcome| I[Audit Trail<br/>responsible_ai/review_log.csv]
    I --> J[Streamlit Analytics Dashboard<br/>dashboard/app.py]
```

### Diagnosis & Review Data Flow

```mermaid
sequenceDiagram
    participant Eng as Network Engineer
    participant CLI as ai/diagnose.py
    participant LLM as OpenAI / Ollama
    participant Rule as python_checker/checker.py
    participant Log as responsible_ai/review_log.csv

    Eng->>CLI: Submit case ID + evidence (--case NET001)
    CLI->>LLM: System prompt (diagnose_prompt.md) + structured evidence
    LLM-->>CLI: Structured JSON {root_cause, confidence, evidence, osi_layer, next_command, fix_steps}
    CLI-->>Eng: Display diagnosis + save ai/outputs/NET001_output.json
    Eng->>Rule: Run deterministic checks on host/interface/route config
    Rule-->>Eng: PASS / WARNING / ERROR findings
    Eng->>Log: Record human decision (Accepted / Edited / Rejected) & correction reason
```

---

## 5. Technology Stack

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **Core Language** | Python 3.12+ (`ipaddress`, `argparse`, `json`, `pathlib`) | CLI, deterministic validators, prompt orchestration |
| **AI Providers** | OpenAI API (`openai`), Local Ollama (`ollama`) | Evidence-bound structured JSON fault diagnosis |
| **Data & Analytics** | `pandas`, `matplotlib` | Case dataset parsing, review metrics, charts |
| **Dashboard UI** | Streamlit | Multi-page overview, AI performance, Responsible AI & case viewer |
| **Testing & CI** | `pytest`, standalone `test_cases.py`, GitHub Actions | Automated unit & CLI dry-run verification |
| **Network Lab Context** | Cisco Packet Tracer (topology documented in `documentation/phase1_topology_guide.md`) | Reference multi-segment VLAN/router-on-a-stick lab scenarios |

---

## 6. Repository Structure

```text
NetStage-AI/
├── .github/workflows/ci.yml      # GitHub Actions CI (pytest, test_cases.py, CLI dry-run)
├── ai/
│   ├── __init__.py
│   ├── diagnose.py               # CLI for OpenAI/Ollama evidence submission & JSON parsing
│   ├── diagnose_prompt.md        # Master system prompt with evidence-only guardrails
│   ├── examples/                 # Worked prompt/response examples (gateway, ACL, insufficient)
│   └── outputs/                  # Saved JSON diagnoses (NET001_output.json, NET002_output.json)
├── dashboard/
│   └── app.py                    # 5-page Streamlit dashboard
├── dataset/
│   ├── README_dataset.md         # Dataset schema and category breakdown
│   └── cases.csv                 # 30 structured troubleshooting cases across 8 categories
├── demo/
│   └── demo_script.md            # Walkthrough script for project demonstrations
├── documentation/
│   ├── case_evidence/            # Detailed CLI evidence logs (NET001, NET002)
│   ├── phase1_topology_guide.md  # Reference Cisco Packet Tracer topology & IP plan
│   ├── summary_document.md       # Technical summary
│   └── summary_document_final.md # Comprehensive final project report
├── python_checker/
│   ├── __init__.py
│   ├── checker.py                # 6 deterministic network configuration validators
│   ├── sample_output.txt         # Example checker terminal output
│   └── test_cases.py             # Standalone 33-assertion test script
├── responsible_ai/
│   └── review_log.csv            # 15 human review & AI correction records
├── tests/
│   ├── test_checker.py           # Pytest suite for deterministic network checks
│   └── test_diagnose.py          # Pytest suite for prompt loading, case lookup, JSON parsing
├── .env.example                  # Sample environment configuration
├── .gitignore
├── LICENSE                       # MIT License
├── pyproject.toml                # Pytest configuration
└── requirements.txt              # Project dependencies
```

---

## 7. Installation & Configuration

### Prerequisites
- Python 3.10+ (tested on Python 3.12)
- Optional: OpenAI API key **or** local [Ollama](https://ollama.com) instance (not required for the deterministic rule checker, dashboard, or `--dry-run` mode)

### Setup

```bash
git clone https://github.com/Krishnaraj-06/NetStage-AI.git
cd NetStage-AI

python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate

pip install -r requirements.txt
```

### Configuration

Copy `.env.example` and export your OpenAI key only when running live OpenAI diagnosis:

```bash
# Linux/macOS
export OPENAI_API_KEY="your-openai-api-key"

# Windows PowerShell
$env:OPENAI_API_KEY="your-openai-api-key"
```

If using local Ollama instead of OpenAI, install the optional client (`pip install ollama`) and ensure your model (e.g., `llama3`) is pulled locally.

---

## 8. Execution Instructions

### 1. Run Deterministic Network Rule Checker (No LLM required)

```bash
python python_checker/checker.py
```

### 2. Inspect Prompt Formatting via CLI Dry-Run

```bash
python ai/diagnose.py --case NET001 --dry-run
```

### 3. Run AI Diagnosis (Interactive or From File)

```bash
# OpenAI (requires OPENAI_API_KEY)
python ai/diagnose.py --case NET003

# Local Ollama
python ai/diagnose.py --case NET003 --provider ollama --model llama3
```

### 4. Launch the Streamlit Dashboard

```bash
streamlit run dashboard/app.py
```

---

## 9. Testing

Run both the `pytest` suite and the standalone rule-checker script:

```bash
pytest
python python_checker/test_cases.py
```

---

## 10. Demo & Worked Examples

- Walkthrough script: [demo/demo_script.md](demo/demo_script.md)
- Worked prompt/response examples: [ai/examples/example_01_gateway_mismatch.md](ai/examples/example_01_gateway_mismatch.md), [ai/examples/example_02_acl_blocking.md](ai/examples/example_02_acl_blocking.md), [ai/examples/example_03_insufficient_evidence.md](ai/examples/example_03_insufficient_evidence.md)
- Sample checker output: [python_checker/sample_output.txt](python_checker/sample_output.txt)

---

## 11. Engineering Decisions

- **LLM + Deterministic Separation**: `python_checker/checker.py` uses only Python's standard `ipaddress` library so IP/subnet/gateway/route verification works offline and deterministically without LLM latency or hallucination risk.
- **Evidence-Bound Output & Confidence Tiers**: `ai/diagnose_prompt.md` constrains diagnoses to `Confirmed` (`>= 0.80`), `Likely` (`0.55–0.79`), or `Insufficient` (`< 0.55`), and `parse_ai_response()` clamps bounds rather than trusting raw model output.
- **Auditable HITL Log**: Every reviewed case in `responsible_ai/review_log.csv` captures both AI output and correction rationale (`Accepted`, `Edited`, `Rejected`).

---

## 12. Limitations & Future Improvements

### Current Limitations
- **Manual Show-Command Ingestion**: Command outputs from Packet Tracer or devices are pasted/loaded via CSV or text files rather than polled live over SSH/NETCONF.
- **Separated Rule Engine**: `python_checker/checker.py` validates structured host/interface/VLAN/route dicts rather than parsing raw Cisco IOS CLI strings directly into inputs.
- **Packet Tracer Binaries Not Bundled**: Topology configs and case evidence are documented in `documentation/phase1_topology_guide.md` and `dataset/cases.csv`; `.pkt` binary files are not stored in Git.

### Future Improvements
- Add Cisco IOS `show` output parsers (TextFSM / regex) to feed `python_checker/checker.py` automatically from raw CLI text.
- Persist human review decisions directly from the Streamlit Case Viewer back to `responsible_ai/review_log.csv` or SQLite.
- Add live Netmiko/NAPALM read-only collection adapter for lab routers and switches.

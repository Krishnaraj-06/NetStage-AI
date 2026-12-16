# NetSage AI
## AI-Assisted Network Troubleshooting Helper with Human Review

> **Academic / Internship Project** — Cisco Networking + AI  
> Solo student project demonstrating evidence-based network diagnosis with mandatory human oversight.

---

## Table of Contents

1. [Project Title](#project-title)
2. [Problem Statement](#problem-statement)
3. [Objectives](#objectives)
4. [Architecture](#architecture)
5. [Technologies Used](#technologies-used)
6. [Packet Tracer Component](#packet-tracer-component)
7. [Dataset](#dataset)
8. [AI Diagnosis](#ai-diagnosis)
9. [Python Rule Checker](#python-rule-checker)
10. [Human Review](#human-review)
11. [Responsible AI](#responsible-ai)
12. [Dashboard](#dashboard)
13. [How to Run](#how-to-run)
14. [Example Workflow](#example-workflow)
15. [Expected Output](#expected-output)
16. [Project Structure](#project-structure)

---

## Project Title

**NetSage AI — AI-Assisted Network Troubleshooting Helper with Human Review**

---

## Problem Statement

Junior network engineers typically know how to run individual show commands, but often struggle to connect a network symptom to its root cause. A PC that receives an IP address but cannot reach a server might be suffering from any of the following faults:

- Wrong VLAN assignment
- Missing or incorrect default gateway
- DHCP pool exhaustion or misconfiguration
- DNS resolution failure
- Missing or incorrect route
- ACL blocking traffic
- NAT misconfiguration
- Wireless isolation or configuration issue

Manually isolating the real fault requires structured reasoning across multiple OSI layers. New engineers often apply fixes blindly and make the problem worse.

NetSage AI assists the troubleshooter by analysing the available evidence, selecting the most likely root cause, and suggesting the next diagnostic step — while **always requiring a human decision before any fix is accepted**.

---

## Objectives

1. Store structured network troubleshooting cases (minimum 30).
2. Accept a symptom + networking evidence as input.
3. Analyse the evidence using a structured AI prompt system.
4. Return a structured JSON diagnosis including root cause, confidence, evidence, OSI layer, next command, and fix steps.
5. Run deterministic Python checks for common configuration mistakes independently of the AI.
6. Allow a human reviewer to Accept, Edit, or Reject every AI diagnosis.
7. Record AI vs human agreement for Responsible AI analysis.
8. Maintain a correction log documenting AI limitations.
9. Provide a dashboard summarising troubleshooting cases and AI performance.
10. Demonstrate the complete workflow using Cisco Packet Tracer scenarios.

---

## Architecture

```
Cisco Packet Tracer
       │
       │  (collect show-command output manually)
       ▼
Evidence Input
  - Symptom description
  - Topology summary
  - show command outputs
       │
       ├──────────────────────────┐
       ▼                          ▼
NetSage AI Prompt           Python Rule Checker
(LLM-based diagnosis)       (deterministic checks)
       │                          │
       └──────────┬───────────────┘
                  ▼
          Structured Diagnosis
          {root_cause, confidence,
           evidence, osi_layer,
           next_command, fix_steps}
                  │
                  ▼
         ┌────────────────┐
         │  Human Review  │
         │ Accept / Edit  │
         │   / Reject     │
         └────────┬───────┘
                  │
          ┌───────┴──────────┐
          ▼                  ▼
    Apply Fix         Record Correction
    in PT             in review_log.csv
          │
          ▼
    Verify Connectivity
          │
          ▼
      Dashboard
```

---

## Technologies Used

| Component | Technology |
|---|---|
| Network simulation | Cisco Packet Tracer 8.x |
| Programming language | Python 3.10+ |
| AI diagnosis | LLM via structured prompt (OpenAI API or compatible) |
| Dataset | CSV (dataset/cases.csv) |
| Dashboard | Python + Streamlit |
| Documentation | Markdown + DOCX/PDF |

---

## Packet Tracer Component

The Packet Tracer component provides real network evidence for each troubleshooting case.

### Baseline Topology

One reusable multi-segment network is used as the base topology:

```
[PC1]──[SW1]──[R1]──[R2]──[SW2]──[Server1]
        │                   │
       [PC2]              [PC3]
        │
      [AP1]──[Laptop1]
```

- **R1** — performs inter-VLAN routing (Router-on-a-Stick) and connects to R2
- **R2** — connects R1 to the server network, runs NAT
- **SW1** — access and trunk ports, VLANs 10, 20, 30
- **SW2** — server-side switch
- **AP1** — wireless access point

### Fault Scenarios

Faults are introduced into copies of the baseline topology.  
Each scenario corresponds to one or more cases in the dataset.

| Category | Example Fault |
|---|---|
| VLAN | Wrong access VLAN on PC port |
| Gateway | Incorrect default gateway on PC |
| DHCP | Missing DHCP pool for VLAN |
| DNS | Wrong DNS server IP |
| Routing | Missing static route on R2 |
| ACL | ACL blocking ICMP or HTTP |
| NAT | NAT pool exhausted / wrong ACL |
| Wireless | SSID mismatch or wrong security key |

Packet Tracer files are stored in `packet_tracer/cases/`.

---

## Dataset

`dataset/cases.csv` contains **30+ structured troubleshooting cases**.

### Columns

| Column | Description |
|---|---|
| case_id | Unique identifier e.g. NET001 |
| category | VLAN / Gateway / DHCP / DNS / Routing / ACL / NAT / Wireless |
| severity | Low / Medium / High / Critical |
| symptom | Human-readable symptom description |
| topology | Brief topology context |
| device_context | Relevant device and interface |
| show_output | Relevant show-command output (condensed) |
| expected_fault | The actual root cause |
| osi_layer | Relevant OSI layer(s) |
| concept | Networking concept involved |
| expected_next_command | Recommended next diagnostic command |
| expected_fix | Correct remediation steps |

### Distribution

| Category | Cases |
|---|---|
| VLAN | 4 |
| Gateway | 4 |
| DHCP | 4 |
| DNS | 3 |
| Routing | 5 |
| ACL | 4 |
| NAT | 3 |
| Wireless | 3 |
| **Total** | **30** |

---

## AI Diagnosis

The AI diagnosis system uses a structured prompt (`ai/diagnose_prompt.md`) that instructs the LLM to:

- Base conclusions only on supplied evidence.
- Never invent command output.
- Clearly distinguish between **Confirmed**, **Likely**, and **Insufficient** diagnoses.
- Return structured JSON in every response.

### Output Format

```json
{
  "root_cause": "string",
  "confidence": 0.0,
  "evidence": ["string"],
  "osi_layer": "string",
  "next_command": "string",
  "fix_steps": ["string"]
}
```

### Confidence Scale

| Range | Meaning |
|---|---|
| 0.80 – 1.00 | Confirmed — evidence directly supports the diagnosis |
| 0.55 – 0.79 | Likely — strong evidence but additional verification recommended |
| 0.00 – 0.54 | Insufficient — not enough evidence to safely diagnose |

AI outputs are stored in `ai/outputs/`.

---

## Python Rule Checker

`python_checker/checker.py` performs **deterministic** checks independent of the AI.

### Checks Implemented

| Function | What it detects |
|---|---|
| `check_duplicate_ips()` | Two hosts sharing the same IP |
| `check_subnet_mask()` | Subnet mask inconsistency |
| `check_gateway()` | Gateway outside the host's subnet |
| `check_interface_status()` | Interface administratively down |
| `check_vlan()` | Missing VLAN in the VLAN database |
| `check_routes()` | Missing route to destination network |

### Example Output

```
[CHECKER] Running NetSage AI Python Rule Checker...

ERROR: Gateway mismatch
  Host IP:           192.168.10.10
  Subnet:            192.168.10.0/24
  Configured Gateway: 192.168.20.1
  Expected:          Gateway must be within 192.168.10.0/24

PASS:  No duplicate IPs detected.
PASS:  Subnet masks are consistent.
ERROR: Interface GigabitEthernet0/1 is administratively down.

[CHECKER] 2 error(s) found. Review before applying any fix.
```

The checker never calls an LLM. All logic is plain Python.

---

## Human Review

Every AI diagnosis goes through a mandatory human review step before it is recorded as accepted.

### Review States

| State | Meaning |
|---|---|
| Accepted | Human agrees with the AI diagnosis |
| Edited | Human corrects or refines the AI diagnosis |
| Rejected | Human rejects the AI diagnosis entirely |

### Review Record (responsible_ai/review_log.csv)

Each review stores:
- Case ID
- AI diagnosis
- Human decision (Accepted / Edited / Rejected)
- Correct diagnosis (filled in for Edited/Rejected)
- Reviewer comments
- Reason for correction

---

## Responsible AI

The Responsible AI component documents cases where the AI diagnosis was incorrect or insufficient and required human correction.

At least **5 corrected cases** are documented in `responsible_ai/review_log.csv`.

### Example Corrections

| Case | AI Said | Actual Fault | Reason AI Was Wrong |
|---|---|---|---|
| NET007 | ACL blocking traffic | Missing route | No route table evidence provided |
| NET012 | VLAN misconfiguration | Gateway mismatch | AI assumed VLAN without VLAN show output |
| NET018 | DNS failure | No IP connectivity | Ping output was not examined first |
| NET023 | Wrong subnet mask | DHCP pool mismatch | DHCP pool scope not checked |
| NET027 | Layer 3 routing | Interface shutdown | Interface status not included in evidence |

The purpose of this component is to demonstrate that human oversight prevents unsafe automated decisions from being applied to production networks.

---

## Dashboard

`dashboard/` contains a Streamlit-based dashboard showing:

### Dataset Statistics
- Total cases
- Cases by category (bar chart)
- Cases by severity (pie chart)
- Cases by OSI layer (bar chart)

### AI Performance
- Accepted / Edited / Rejected counts
- AI-human agreement rate (%)

### Responsible AI
- Number of corrected cases
- Types of AI errors
- Common failure patterns

### Running the Dashboard

```bash
pip install streamlit pandas matplotlib
streamlit run dashboard/app.py
```

---

## How to Run

### Prerequisites

- Python 3.10+
- Cisco Packet Tracer 8.x (for network scenarios)
- pip packages: `streamlit pandas matplotlib openai` (or `requests` for local LLM)

### Install dependencies

```bash
pip install streamlit pandas matplotlib openai
```

### Run the Python Rule Checker

```bash
python python_checker/checker.py
```

### Run the test suite for the checker

```bash
python python_checker/test_cases.py
```

### Run the Dashboard

```bash
streamlit run dashboard/app.py
```

### Run an AI Diagnosis (command-line)

```bash
python ai/diagnose.py --case NET001
```

---

## Example Workflow

```
1.  Open Packet Tracer → load packet_tracer/cases/NET001_gateway_fault.pkt
2.  Observe broken connectivity (PC1 cannot ping Server1)
3.  Run: show ip route, show interfaces, show ip arp on R1
4.  Copy output into NetSage AI
5.  AI returns structured JSON diagnosis
6.  Python checker confirms: gateway mismatch detected
7.  Human reviewer reads both outputs
8.  Human clicks Accept / Edit / Reject
9.  If Accepted → apply the fix in Packet Tracer
10. Verify: ping 10.0.0.10 from PC1 succeeds
11. Record result in review_log.csv
12. Refresh dashboard to see updated statistics
```

---

## Expected Output

### AI Diagnosis (NET001 — Gateway Fault)

```json
{
  "root_cause": "Incorrect default gateway configured on PC1",
  "confidence": 0.92,
  "evidence": [
    "PC1 IP: 192.168.10.10/24",
    "PC1 gateway configured: 192.168.20.1",
    "Gateway 192.168.20.1 does not belong to subnet 192.168.10.0/24",
    "Ping to 192.168.10.1 fails, confirming host cannot reach its local gateway"
  ],
  "osi_layer": "Layer 3 — Network",
  "next_command": "ipconfig /all (on host) or show ip arp (on router)",
  "fix_steps": [
    "On PC1: set default gateway to 192.168.10.1",
    "Verify with: ping 192.168.10.1",
    "Then verify end-to-end: ping 10.0.0.10 (Server1)"
  ]
}
```

### Python Checker Output (NET001)

```
[CHECKER] Running NetSage AI Python Rule Checker...
ERROR: Gateway mismatch
  Host:    PC1 (192.168.10.10/24)
  Gateway: 192.168.20.1
  Expected gateway within: 192.168.10.0/24
PASS: No duplicate IPs detected.
PASS: All interfaces are up.
[CHECKER] 1 error(s) found.
```

---

## Project Structure

```
NetSage-AI/
│
├── README.md
│
├── packet_tracer/
│   ├── baseline/          ← working reference topology (.pkt)
│   └── cases/             ← one .pkt per fault scenario
│
├── dataset/
│   └── cases.csv          ← 30+ structured troubleshooting cases
│
├── ai/
│   ├── diagnose_prompt.md ← master AI system prompt
│   ├── diagnose.py        ← Python script to call AI
│   ├── examples/          ← 2-3 worked prompt/response examples
│   └── outputs/           ← saved AI JSON responses per case
│
├── python_checker/
│   ├── checker.py         ← deterministic rule-based checks
│   ├── test_cases.py      ← unit tests for checker functions
│   └── sample_output.txt  ← example checker run output
│
├── dashboard/
│   └── app.py             ← Streamlit dashboard
│
├── responsible_ai/
│   └── review_log.csv     ← AI diagnosis + human review records
│
├── demo/
│   └── demo_script.md     ← step-by-step viva demo guide
│
└── documentation/
    ├── phase1_topology_guide.md  ← PT topology, IP plan, config commands
    └── summary_document.md       ← full academic summary document
```

---

## Safety Principle

NetSage AI is a **decision-support system**, not an autonomous network modification tool.

```
AI Recommendation
       ↓
Human Review Required
       ↓
Accepted / Edited / Rejected
```

The AI never applies fixes. A human must approve every diagnosis before any configuration change is made.

---

*NetSage AI — Built for Cisco internship/project submission.*

# NetSage AI — Project Summary Document
## AI-Assisted Network Troubleshooting Helper with Human Review

**Project Type:** Academic / Internship Project  
**Domain:** Computer Networking + Artificial Intelligence  
**Technology:** Cisco Packet Tracer, Python 3, LLM-based diagnosis  

---

## 1. Introduction

Network troubleshooting is one of the most practical and demanding skills in the field of computer networking. When a host loses connectivity, the fault could exist at any of the seven OSI layers — from a disconnected cable at Layer 1 to a misconfigured DNS record at Layer 7. Identifying the correct layer and the specific cause requires structured reasoning across multiple pieces of evidence.

Junior network engineers often learn individual show commands in isolation. They know how to run `show ip route` or `show vlan brief`, but struggle to interpret the output in context and connect it to a specific root cause. This gap between knowledge and reasoning leads to slow diagnosis, repeated trial-and-error, and sometimes the application of incorrect fixes that worsen the problem.

NetSage AI addresses this gap. It is an AI-assisted troubleshooting helper that analyses network evidence and produces a structured, explainable diagnosis. Critically, every AI output is subject to mandatory human review before any action is taken — making it a responsible decision-support tool rather than an autonomous system.

---

## 2. Problem Statement

The core problem this project addresses is:

> Junior network engineers can collect show-command output but often cannot correctly interpret it to identify the root cause of a network fault.

This problem has several dimensions:

**Cognitive load.** A single connectivity failure can have six or more plausible root causes. Holding all possibilities in mind while reading multiple show outputs requires structured reasoning that develops with experience.

**Layer confusion.** Network faults at Layer 2 (VLAN) are often misdiagnosed as Layer 3 (routing) problems and vice versa. Engineers without a systematic OSI-layer framework waste time investigating the wrong layer.

**Missing evidence.** Engineers often attempt to fix a problem before they have collected enough evidence. This leads to changes being applied without understanding whether they will actually resolve the fault.

**No feedback loop.** In a lab environment without an experienced mentor, incorrect diagnoses often go unchallenged. Engineers do not learn from their mistakes systematically.

**AI without oversight.** A naive AI system that autonomously applies fixes to network devices is dangerous. Network configuration changes can have cascading effects, and an incorrect automated fix can take a network segment offline.

NetSage AI solves the reasoning and evidence problems while keeping a human in the decision loop at all times.

---

## 3. Objectives

The project has the following specific objectives:

1. Build a dataset of 30+ structured network troubleshooting cases covering 8 fault categories.
2. Design a structured AI prompt that forces evidence-bound, layered diagnosis.
3. Implement a deterministic Python rule checker that detects common configuration mistakes independently of the AI.
4. Create a human review workflow with Accept / Edit / Reject states.
5. Document at least 5 cases where AI diagnosis required human correction (Responsible AI).
6. Build a dashboard that visualises case statistics and AI performance metrics.
7. Demonstrate the complete workflow using real Cisco Packet Tracer scenarios.
8. Produce documentation suitable for academic and internship submission.

---

## 4. Proposed Solution

NetSage AI is a decision-support system composed of four integrated components:

**Component 1 — Case Dataset**  
A structured CSV containing 30 real-world troubleshooting cases with symptoms, evidence, expected faults, OSI layers, and remediation steps. This dataset is the ground truth against which AI performance is measured.

**Component 2 — AI Diagnosis Engine**  
A structured prompt system that instructs an LLM to analyse network evidence and return a JSON diagnosis. The prompt enforces evidence-bound reasoning, confidence calibration, and explicit acknowledgement of insufficient evidence. The AI never applies fixes — it recommends them.

**Component 3 — Python Rule Checker**  
A deterministic Python module with six check functions that independently detect common configuration faults: duplicate IPs, wrong subnet masks, gateway mismatches, interface shutdowns, missing VLANs, and missing routes. This checker provides a second opinion that does not depend on the AI.

**Component 4 — Human Review System**  
Every AI diagnosis passes through a human review step. The reviewer reads both the AI output and the Python checker output, then accepts, edits, or rejects the diagnosis. All decisions are recorded in a review log that feeds the Responsible AI analysis and dashboard.

---

## 5. System Architecture

```
┌─────────────────────────────────────────────────────┐
│              Cisco Packet Tracer                     │
│  Working topology + intentional fault scenarios      │
└─────────────────────┬───────────────────────────────┘
                      │ Manual evidence collection
                      │ (show commands, ipconfig)
                      ▼
┌─────────────────────────────────────────────────────┐
│                 Evidence Input                       │
│  Symptom + Topology + Show-command output            │
└──────────────┬──────────────────┬───────────────────┘
               │                  │
               ▼                  ▼
┌──────────────────┐   ┌──────────────────────────────┐
│  NetSage AI      │   │  Python Rule Checker          │
│  (LLM prompt)    │   │  (deterministic, no LLM)      │
│                  │   │                               │
│  root_cause      │   │  check_duplicate_ips()        │
│  confidence      │   │  check_subnet_mask()          │
│  evidence        │   │  check_gateway()              │
│  osi_layer       │   │  check_interface_status()     │
│  next_command    │   │  check_vlan()                 │
│  fix_steps       │   │  check_routes()               │
└──────┬───────────┘   └──────────────┬───────────────┘
       │                              │
       └──────────────┬───────────────┘
                      ▼
┌─────────────────────────────────────────────────────┐
│              Human Review                            │
│                                                     │
│   Accept          Edit           Reject              │
│   (AI correct)    (AI partially  (AI wrong)          │
│                    correct)                          │
└──────────────────────┬──────────────────────────────┘
                       │
           ┌───────────┴───────────┐
           ▼                       ▼
┌──────────────────┐   ┌──────────────────────────────┐
│  Apply Fix       │   │  Record in review_log.csv     │
│  in Packet       │   │  (Responsible AI log)         │
│  Tracer          │   └──────────────────────────────┘
└──────────────────┘
           │
           ▼
┌─────────────────────────────────────────────────────┐
│  Verify Connectivity                                 │
│  (ping, show ip route, show vlan brief)              │
└─────────────────────┬───────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────┐
│              Dashboard (Streamlit)                   │
│  Cases by category, severity, OSI layer              │
│  AI accept/edit/reject rates                         │
│  Responsible AI correction analysis                  │
└─────────────────────────────────────────────────────┘
```

---

## 6. Packet Tracer Network

### Baseline Topology

The Cisco Packet Tracer component uses one reusable baseline topology. All fault scenarios are derived from this single network by introducing specific configuration errors.

**Devices:** 2 routers (R1, R2), 2 switches (SW1, SW2), 3 PCs, 1 server, 1 access point, 1 laptop.

**R1** performs Router-on-a-Stick inter-VLAN routing across VLANs 10, 20, and 30 and also acts as the DHCP server for the wireless VLAN.

**R2** connects the LAN to the server network and provides return routing.

**SW1** is the primary access switch with VLANs 10, 20, and 30 configured.

### VLANs

| VLAN | Subnet | Purpose |
|---|---|---|
| 10 | 192.168.10.0/24 | Wired PCs group A |
| 20 | 192.168.20.0/24 | Wired PCs group B |
| 30 | 172.16.30.0/24 | Wireless clients |

### Fault Scenarios

Each case in the dataset corresponds to a deliberate fault introduced into the baseline topology. Examples:

- **NET001** — PC1 gateway changed from 192.168.10.1 to 192.168.20.1
- **NET005** — PC ports left in VLAN 1 instead of being assigned to VLAN 20
- **NET006** — SW1 uplink to R1 left in auto mode, trunk not forming
- **NET009** — ip helper-address removed from R1 VLAN 10 subinterface
- **NET016** — Static route to 192.168.50.0/24 removed from R1
- **NET021** — ACL added to block HTTP (TCP 80) from VLAN 10
- **NET025** — NAT ACL emptied so no traffic is permitted for translation
- **NET028** — AP PSK changed to create a mismatch with the client

---

## 7. Dataset

The dataset (`dataset/cases.csv`) contains 30 structured troubleshooting cases.

### Distribution

| Category | Count | OSI Layers |
|---|---|---|
| VLAN | 4 | Layer 2 |
| Gateway | 4 | Layer 3 |
| DHCP | 4 | Layer 7 / Layer 3 |
| DNS | 3 | Layer 7 / Layer 4 |
| Routing | 5 | Layer 3 / Layer 1 |
| ACL | 4 | Layer 3 / Layer 4 |
| NAT | 3 | Layer 3 |
| Wireless | 3 | Layer 2 |

### Severity Distribution

| Severity | Count |
|---|---|
| High | 14 |
| Medium | 11 |
| Low | 5 |

### Design Principles

Every case uses a distinct specific fault. The dataset does not contain trivial variations of the same scenario. The `expected_fault` column provides ground truth for measuring AI accuracy. The `show_output` column contains realistic condensed Cisco CLI output matching what Packet Tracer would produce.

---

## 8. AI Prompt Design

The AI diagnosis system uses a structured master prompt (`ai/diagnose_prompt.md`) with the following key design decisions:

### Evidence-bound reasoning

The prompt explicitly instructs the AI:
- Only reference information present in the input.
- Never invent or assume command output.
- State clearly when evidence is missing.

### Confidence calibration

Three explicit confidence levels:

| Level | Range | Meaning |
|---|---|---|
| Confirmed | 0.80–1.00 | Evidence directly proves the fault |
| Likely | 0.55–0.79 | Strong evidence, verification recommended |
| Insufficient | 0.00–0.54 | Not enough evidence to safely diagnose |

### Structured JSON output

Every response uses exactly this format:

```json
{
  "root_cause": "string",
  "confidence": 0.00,
  "evidence": ["list of facts from the input"],
  "osi_layer": "string",
  "next_command": "string",
  "fix_steps": ["ordered steps"]
}
```

### Three worked examples

The prompt file includes three complete worked examples:
- Example 1: Gateway mismatch — Confirmed diagnosis (0.95)
- Example 2: ACL blocking — Likely diagnosis (0.88)
- Example 3: No evidence — Insufficient diagnosis (0.20)

These examples teach the AI the expected output style and confidence calibration.

---

## 9. Python Rule Checker

The Python rule checker (`python_checker/checker.py`) provides independent deterministic analysis.

### Design principle

The checker uses only Python's standard `ipaddress` library. It does not call any LLM, external API, or network device. All logic is explicit Python with comments explaining the networking concept behind each check.

### Six check functions

| Function | Networking Concept |
|---|---|
| `check_duplicate_ips()` | ARP conflict — unique IPs required |
| `check_subnet_mask()` | Hosts on same segment must use same mask |
| `check_gateway()` | Gateway must be reachable at Layer 2 (same subnet) |
| `check_interface_status()` | Shutdown interfaces block all traffic |
| `check_vlan()` | VLANs must exist in database before being assigned |
| `check_routes()` | Packets are dropped without a matching route |

### Test coverage

`python_checker/test_cases.py` contains 33 unit tests covering both passing and failing scenarios for every function. All 33 tests pass.

### Relationship to AI

The checker and AI are intentionally independent. In some cases they agree (both identify the same fault). In other cases one catches something the other misses. Running both provides a more complete analysis than either alone.

---

## 10. Human Review

The human review system ensures that no AI recommendation is acted upon without explicit human approval.

### Review states

**Accepted** — The human agrees with the AI diagnosis. The fix can be applied.

**Edited** — The human partially agrees but refines or corrects the diagnosis. The edited version is recorded as the final diagnosis.

**Rejected** — The human disagrees with the AI diagnosis entirely. The correct diagnosis is recorded separately. The AI diagnosis is not applied.

### What is stored

For every reviewed case:
- AI diagnosis and confidence
- Human decision (Accepted / Edited / Rejected)
- Correct diagnosis (for Edited and Rejected cases)
- Reviewer comments explaining the decision
- Reason for correction (for Edited and Rejected cases)
- Whether the AI was correct (TRUE / FALSE)

---

## 11. Responsible AI

The Responsible AI component demonstrates that AI systems make mistakes and that human oversight has real value.

### Review log summary (15 reviewed cases)

| Metric | Value |
|---|---|
| Total cases reviewed | 15 |
| AI correct (Accepted) | 5 (33%) |
| Edited | 5 (33%) |
| Rejected | 5 (33%) |
| Overall AI accuracy | 33% |

> Note: The 33% accuracy rate reflects the cases selected for the review log, which deliberately includes challenging cases where the AI is known to struggle. In production, well-evidenced cases produce much higher accuracy. The purpose of the review log is to demonstrate AI limitations, not AI average performance.

### Key AI failure patterns

**1. Symptom-layer confusion (NET013, NET030)**  
The AI interprets the symptom at the wrong OSI layer. A DNS failure is diagnosed as a connectivity problem. An association failure is diagnosed when both clients are already associated.

**2. Missing evidence assumed (NET007, NET009)**  
The AI reaches a conclusion without the evidence that would confirm it. NET007: ACL diagnosed without any ACL output in the evidence. NET009: routing diagnosed when helper-address was the actual fault.

**3. Evidence misread (NET016, NET025, NET010)**  
Evidence is present but the AI weighs the wrong item. NET016: topology notes about subinterfaces outweigh explicit routing table output. NET025: zero translations misread as pool exhaustion instead of empty ACL.

**4. Correct area, wrong mechanism (NET022)**  
The AI identifies the right subsystem (VTY access control) but attributes the block to the ACL rather than the `transport input ssh` statement. The distinction matters for the fix.

**5. Assumption of enterprise features (NET028)**  
The AI assumes 802.1X/RADIUS authentication when the AP config explicitly shows PSK mode.

### Why this matters

These cases demonstrate that:
- AI systems should not be trusted blindly, even when confidence appears reasonable.
- Human review catches errors that would otherwise result in incorrect or incomplete fixes.
- The combination of AI + human review outperforms either alone.

---

## 12. Dashboard

The dashboard (`dashboard/app.py`) uses Streamlit to display project statistics interactively.

### Panels

**Dataset Statistics**
- Total cases (30)
- Bar chart: cases by category
- Pie chart: cases by severity
- Bar chart: cases by OSI layer

**AI Performance**
- Accepted / Edited / Rejected counts
- AI-human agreement rate (%)
- Bar chart: decision distribution

**Responsible AI**
- Number of corrected cases
- Types of AI errors (pie chart)
- Common failure patterns (text summary)

### Running the dashboard

```bash
pip install streamlit pandas matplotlib
streamlit run dashboard/app.py
```

---

## 13. Results

### Dataset

- 30 cases across 8 categories.
- All cases contain realistic Cisco CLI evidence.
- All cases have ground-truth expected_fault, osi_layer, and expected_fix.

### Python Checker

- 6 deterministic check functions.
- 33 unit tests, all passing.
- No dependency on AI or external services.
- Catches gateway mismatches, missing routes, shutdown interfaces, missing VLANs, and duplicate IPs correctly.

### Human Review Log

- 15 cases reviewed.
- 5 Accepted, 5 Edited, 5 Rejected.
- 5 documented cases where AI correction was needed (Responsible AI requirement met).

### AI Prompt

- Structured prompt with evidence-bound constraints.
- Three confidence levels with explicit definitions.
- Three worked examples covering confirmed, likely, and insufficient scenarios.
- JSON output format enforced.

---

## 14. Limitations

**AI model dependency.** The AI diagnosis quality depends on the underlying language model. Results may vary between models. The prompt mitigates this but cannot eliminate it.

**Manual evidence collection.** In this prototype, show-command output must be manually copied from Packet Tracer into the AI input. A production system would automate this via SSH or NETCONF.

**Packet Tracer scope.** Packet Tracer simulates Cisco devices but does not replicate every IOS behaviour. Some advanced features (e.g. full OSPF, BGP, MPLS) are simplified or unavailable.

**Dataset scale.** 30 cases cover the most common fault types but cannot cover every possible network misconfiguration. The dataset is representative, not exhaustive.

**AI confidence calibration.** The confidence scores are generated by the LLM based on the prompt instructions. They have not been statistically calibrated against a test set. They should be treated as indicative, not precise.

**Single-topology scope.** All cases derive from one baseline topology. A production dataset would include diverse topologies to cover campus, data centre, and WAN scenarios.

---

## 15. Future Scope

**Real Cisco device integration.** Replace manual copy-paste evidence collection with automated SSH connections to real routers and switches using Python's Netmiko or Paramiko libraries.

**Larger dataset.** Expand from 30 to 200+ cases covering OSPF, BGP, HSRP, MPLS, IPv6, QoS, and spanning tree.

**Automated evidence collection.** Build a Python agent that connects to a device, runs the relevant show commands for a given symptom, and pre-populates the AI input automatically.

**Confidence calibration.** Build a test set and measure AI accuracy per category. Use results to tune the prompt thresholds.

**Integration with network monitoring.** Connect NetSage AI to a monitoring platform (e.g. Zabbix, Nagios) so that alerts automatically trigger evidence collection and diagnosis workflows.

**Multi-vendor support.** Extend prompt templates and checker logic to cover Juniper JunOS, Arista EOS, and HP/Aruba devices.

**Web-based UI.** Replace the CLI and Streamlit dashboard with a full web application for team use, with case assignment, reviewer authentication, and audit logging.

---

## 16. Conclusion

NetSage AI demonstrates that AI-assisted network troubleshooting is practical, explainable, and safe when built with the right constraints.

The project achieves all stated objectives:
- 30-case dataset with 8 fault categories ✓
- Structured AI prompt with evidence-bound reasoning ✓
- Deterministic Python checker with 6 check functions ✓
- Human review workflow with Accept / Edit / Reject ✓
- 5+ documented AI correction cases (Responsible AI) ✓
- Streamlit dashboard with case and review statistics ✓
- Complete Packet Tracer demonstration case (NET001) ✓

The most important design decision in the project is the mandatory human review step. The review log demonstrates clearly that AI systems make mistakes in network diagnosis — misreading evidence, assuming facts not in evidence, and confusing OSI layers. Human reviewers catch these errors before incorrect fixes are applied.

This is the core value proposition of NetSage AI: not that the AI is always right, but that the combination of AI reasoning + human review + deterministic checking produces better outcomes than any single component alone.

---

*NetSage AI — Built for Cisco internship/project submission.*  
*Project structure, dataset, and code are located in the `NetSage-AI/` directory.*

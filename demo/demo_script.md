# NetSage AI — Demo Script
## Step-by-Step Viva / Presentation Guide

**Target time:** 7–10 minutes  
**Audience:** Academic panel / Cisco internship evaluators  
**What you need open before starting:**
- Cisco Packet Tracer (load `packet_tracer/cases/NET001_gateway_mismatch.pkt`)
- A terminal in the `NetSage-AI/` folder
- The Streamlit dashboard running (`streamlit run dashboard/app.py`)
- `documentation/case_evidence/NET001_evidence.md` open in VS Code
- `ai/outputs/NET001_output.json` open in VS Code

---

## Part 1 — Introduction (1 min)

**Say:**
> "This project is called NetSage AI. It's an AI-assisted troubleshooting helper for
> Cisco networking labs. The core idea is that junior engineers often know individual
> show commands but struggle to connect the output to a root cause. NetSage AI bridges
> that gap — it analyses the evidence and suggests a diagnosis, but every diagnosis must
> go through a human review step before any fix is applied. Human oversight is a
> core design requirement, not an afterthought."

**Point to the dashboard Overview page and say:**
> "The system has 30 structured cases across 8 fault categories. I'll demonstrate
> two of those cases live today."

---

## Part 2 — Dashboard Overview (1 min)

**On the dashboard — Overview page:**

Point to each metric in turn:

- "30 cases, 8 categories — VLAN, Gateway, DHCP, DNS, Routing, ACL, NAT, Wireless."
- "15 cases have been through human review so far."
- "AI accuracy across those 15 is 33% — I'll explain why that number is intentionally honest
  in the Responsible AI section."

Navigate to **Dataset page**:
- Show the category bar chart.
- Click the severity pie chart: "High severity cases are faults that completely break connectivity.
  Medium are partial failures. Low are subtle misconfigurations."
- Use the filter: select "Gateway" — show the 4 gateway cases.

**Say:**
> "Every case in this CSV has a symptom, topology context, show-command output,
> expected fault, OSI layer, and expected fix. This is the ground truth we use to
> measure the AI."

---

## Part 3 — Live Case NET001 (3 min)

### Step 3a — Show the broken topology in Packet Tracer

Switch to Packet Tracer. The `NET001_gateway_mismatch.pkt` file should already be loaded.

**Say:**
> "This is the NET001 scenario — Gateway Mismatch. PC1 is on VLAN 10.
> The correct gateway is 192.168.10.1 on R1. I've deliberately set the gateway
> to 192.168.20.1 — an address in a completely different subnet."

Click PC1 → Desktop → IP Configuration. Show the wrong gateway `192.168.20.1`.

### Step 3b — Demonstrate the fault

Click PC1 → Desktop → Command Prompt:

```
ping 192.168.10.1
```
> "100% packet loss. PC1 cannot reach its own gateway."

```
ping 192.168.10.11
```
> "This succeeds — PC1 can reach other hosts on the same VLAN. Layer 2 is fine.
> The fault is specifically at Layer 3 — the default gateway."

**Say:**
> "This ping-to-same-subnet test is the key diagnostic step. It isolates the fault
> to the gateway configuration rather than the VLAN, cable, or router."

### Step 3c — Show the AI diagnosis

Switch to VS Code, open `ai/outputs/NET001_output.json`.

**Say:**
> "I submitted the ipconfig output and the two ping results to NetSage AI using
> the structured prompt in `ai/diagnose_prompt.md`. The AI returned this JSON."

Point to each field:

- `root_cause` — "Incorrect default gateway on PC1. Correct."
- `confidence: 0.95` — "Confirmed. The system uses three levels: Confirmed above 0.80,
  Likely between 0.55 and 0.80, and Insufficient below 0.55. 0.95 means the evidence
  directly proves the fault. It's not 1.00 because we haven't applied the fix yet."
- `evidence` — "Each item is a concrete fact from the actual command output.
  The AI is not allowed to invent facts — it can only cite what was supplied."
- `osi_layer` — "Layer 3, Network. The gateway misconfiguration is a Layer 3 issue."
- `next_command` — "Ping 192.168.10.1 after correcting the gateway. The AI always
  recommends a verification step."
- `fix_steps` — "Three ordered steps ending with end-to-end verification."

### Step 3d — Run the Python checker

Switch to terminal:

```bash
python python_checker/checker.py
```

**Say:**
> "The Python checker runs independently of the AI. It performs six deterministic checks:
> duplicate IPs, subnet mask consistency, gateway mismatch, interface status,
> missing VLANs, and missing routes. No LLM is involved — it's pure Python logic."

Point to the output:
> "It independently found the same fault: gateway mismatch on PC1. The checker and AI agree.
> This cross-validation gives us more confidence before the human makes a decision."

### Step 3e — Human review decision

**Say:**
> "Now the human reviewer reads both outputs. The AI said wrong gateway, confidence 0.95.
> The checker confirmed the same fault. The human decision is Accept."

Switch to dashboard → **Case Viewer** page. Select NET001.
Click the **Human Review** tab. Show the Accepted decision and reviewer comments.

**Say:**
> "The human decision is recorded in the review log along with the final diagnosis.
> Only after Accept is recorded do we apply the fix."

### Step 3f — Apply fix and verify

Switch back to Packet Tracer, PC1 → Desktop → IP Configuration:
Change gateway to `192.168.10.1`.

```
ping 192.168.10.1
```
> "Success — PC1 can now reach its gateway."

```
ping 10.0.0.10
```
> "Success — end-to-end connectivity to Server1 is restored. NET001 resolved."

---

## Part 4 — NET002 Quick Comparison (1 min)

**Say:**
> "NET002 has the same surface symptom — PC1 cannot reach Server1.
> But watch how the evidence chain leads to a completely different diagnosis."

Switch to Case Viewer on dashboard. Select NET002.

**Show the Show Output tab:**
> "R1 show ip route 10.0.0.0 returns: '% Network not in table'.
> That's the direct confirmation. No route exists."

**Show the AI Diagnosis tab:**
> "The AI returned: missing static route to 10.0.0.0/24 on R1, confidence 0.95.
> The evidence list includes: ping to gateway succeeds — ruling out a host config fault.
> ICMP unreachable sourced from R1 — meaning R1 received the packet but couldn't forward it.
> Traceroute stops at hop 1. Route table lookup fails."

**Say:**
> "In NET001 the host couldn't reach its gateway. In NET002 the host reaches its gateway
> fine — the fault is one hop further on R1's routing table. Same symptom on the surface,
> different diagnosis, different fix. This is why structured evidence collection matters."

---

## Part 5 — Responsible AI (1 min)

Switch to dashboard → **Responsible AI** page.

**Say:**
> "This is the most important section from an AI safety perspective.
> Out of 15 reviewed cases, the AI was only correct 5 times — 33%.
> That's not a bug in the system — it's deliberate. I selected cases where the AI
> is known to struggle, to demonstrate that human review is necessary."

Point to the error type chart:
> "The AI makes five types of mistakes. Wrong OSI layer — where it identifies the right
> symptom but assigns the wrong layer. Missing evidence assumed — where it reaches a
> conclusion without the evidence to support it. Evidence misread — the evidence is there
> but the AI prioritises the wrong item."

Click on one expander, e.g. "Missing Evidence Assumed":
> "In NET007, the AI diagnosed an ACL problem without any ACL output in the evidence.
> The trunk allowed-VLAN list was directly in the show output and the AI didn't use it."

**Say:**
> "The human reviewer caught this. Without the review step, a wrong fix would have been
> applied to the network. This is exactly why the system requires Accept/Edit/Reject
> before any fix is executed."

---

## Part 6 — Architecture Summary (30 sec)

Switch to dashboard → **Overview** page. Point to the architecture diagram.

**Say:**
> "The complete workflow is: collect evidence from Packet Tracer, submit it to the AI,
> run the Python checker in parallel, bring both outputs to the human reviewer,
> get a decision, apply the fix, verify, record the result.
> The AI never touches the network. The checker never calls the AI.
> Both are advisory. The human is always the decision-maker."

---

## Likely Viva Questions and Answers

**Q: Why is the AI accuracy only 33%?**
> The review log was specifically built with challenging cases where the AI is known to fail.
> In practice, well-evidenced straightforward cases (like NET001 and NET002) produce much
> higher accuracy. The point of the review log is to demonstrate AI limitations, not average performance.
> The 33% rate makes the Responsible AI argument stronger, not weaker.

**Q: Why use a CSV instead of a database?**
> The project spec requires a beginner-friendly, portable system. CSV is readable in any
> text editor, importable by any data tool, and requires no setup. For 30 cases it is
> entirely appropriate. A database would be the right choice at 10,000+ cases.

**Q: What happens if the AI returns something that's not valid JSON?**
> `ai/diagnose.py` has a `parse_ai_response()` function that strips markdown fences,
> attempts JSON parsing, and if it fails, saves the raw response with a `parse_error` key
> for manual review. The system never silently discards a response.

**Q: Could this work on a real Cisco device?**
> Yes. The `ai/diagnose.py` script accepts evidence from a text file. You could SSH into
> a real device using Python's Netmiko library, capture the show output, write it to a file,
> and pass it with `--evidence-file`. The AI and checker logic would be identical.
> That integration is listed in the Future Scope section of the summary document.

**Q: Why does the Python checker not just call the AI?**
> Determinism and independence. The checker produces the same output for the same input
> every time, with no API dependency, no cost, and no model version variability.
> It catches structural configuration errors — wrong subnet arithmetic, missing VLANs,
> shutdown interfaces — that don't require language understanding. Running both independently
> means they can cross-validate each other. If they agree, confidence is higher.
> If they disagree, the human knows something needs closer inspection.

**Q: What does the confidence score mean exactly?**
> It's the AI's self-assessment of how strongly the supplied evidence supports the diagnosis.
> Three bands: Confirmed (0.80+) means evidence directly proves the fault.
> Likely (0.55–0.79) means strong evidence but one confirming detail is missing.
> Insufficient (below 0.55) means not enough evidence to safely diagnose.
> Below 0.55 the system explicitly tells the user what to collect next before any fix is considered.

**Q: What is the next step to improve this project?**
> Three things: automated evidence collection via SSH using Netmiko, expanding the dataset
> to 200+ cases covering OSPF and BGP, and calibrating the confidence thresholds against a
> held-out test set so the 0.80 threshold has statistical meaning rather than being
> a design parameter.

---

## Quick Reference — Commands to Run During Demo

```bash
# Run the Python checker (NET001 demo)
python python_checker/checker.py

# Run all checker tests
python python_checker/test_cases.py

# Dry-run the AI submission for NET003 (shows formatted prompt, no API call)
python ai/diagnose.py --case NET003 --dry-run

# Start the dashboard
streamlit run dashboard/app.py

# Submit evidence for a new case (interactive)
python ai/diagnose.py --case NET005
```

---

## Files to Have Open During Demo

| File | Purpose |
|---|---|
| `packet_tracer/cases/NET001_gateway_mismatch.pkt` | Live broken topology |
| `ai/outputs/NET001_output.json` | AI diagnosis to walk through |
| `documentation/case_evidence/NET001_evidence.md` | Full evidence chain reference |
| `documentation/case_evidence/NET002_evidence.md` | NET002 comparison reference |
| `python_checker/checker.py` | Run live in terminal |
| Dashboard — `streamlit run dashboard/app.py` | All 5 pages |

---

## Timing Guide

| Section | Time |
|---|---|
| Introduction | 1 min |
| Dashboard overview | 1 min |
| NET001 live case (fault → AI → checker → review → fix) | 3 min |
| NET002 comparison | 1 min |
| Responsible AI | 1 min |
| Architecture summary | 30 sec |
| Buffer / questions | 1–2 min |
| **Total** | **~8 min** |

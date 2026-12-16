# Example 03 — Insufficient Evidence

## Case Reference
Demonstration only (no case ID)

## Category
Unknown — evidence not supplied

## OSI Layer
Unknown

---

## Purpose of This Example

This example demonstrates what the AI does when evidence is missing.

A well-designed AI system should **refuse to guess** when it does not have enough information.
This example shows the AI doing the right thing: acknowledging the gap and telling the user
exactly what to collect before proceeding.

This is a critical part of the Responsible AI demonstration.

---

## Input Submitted to AI

```
SYMPTOM:
PC1 cannot reach Server1. PC1 has an IP address.

TOPOLOGY:
PC1: VLAN 10 host. Server1: separate network. R1 is the gateway.

DEVICE CONTEXT:
R1

SHOW OUTPUT:
(no output provided)

ADDITIONAL NOTES:
None.
```

---

## AI Output

```json
{
  "root_cause": "Insufficient evidence — no show command output has been provided",
  "confidence": 0.20,
  "evidence": [
    "PC1 has an IP address — confirms DHCP or static assignment is working at Layer 3",
    "PC1 cannot reach Server1 — confirms a connectivity fault exists",
    "No show command output has been supplied — root cause cannot be determined"
  ],
  "osi_layer": "Unknown — insufficient evidence to determine layer",
  "next_command": "show ip route (on R1) to verify routing between VLAN 10 and Server1 network",
  "fix_steps": [
    "Collect show ip route on R1 before applying any fix",
    "Collect show interfaces on R1 to check interface status",
    "Collect ipconfig on PC1 to verify IP address, mask, and gateway",
    "Re-submit evidence to NetSage AI for diagnosis"
  ]
}
```

---

## Human Review

**Decision:** Accepted

**Reviewer comment:** Correct behaviour. The AI refused to guess and identified what evidence is needed.
No fix should be attempted without routing information.

---

## Explanation for Viva

This example demonstrates three important principles:

**1. Evidence-bound reasoning**
The AI only lists what it actually knows: PC1 has an IP, connectivity fails. It does not list
"VLAN misconfiguration" or "ACL blocking" as possibilities without evidence to support them.

**2. Honest confidence**
Confidence is 0.20 — the system correctly signals that a decision cannot be made yet.
Any system that returns high confidence with no evidence would be dangerous to deploy.

**3. Actionable output even when insufficient**
The fix_steps do not say "cannot help." Instead they say "collect this specific output and resubmit."
The user leaves with a clear next action, not a dead end.

This is the intended contrast to Example 01. Where Example 01 demonstrates AI working well with
good evidence, Example 03 demonstrates the system working safely with poor evidence.

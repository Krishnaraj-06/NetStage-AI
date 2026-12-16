# Example 02 — ACL Blocking Traffic (Likely Diagnosis)

## Case Reference
NET017

## Category
ACL

## OSI Layer
Layer 3 / Layer 4 — Network / Transport

---

## Input Submitted to AI

```
SYMPTOM:
PC1 in VLAN 30 can ping its gateway (172.16.30.1) successfully.
PC1 cannot ping Server1 at 10.0.0.10.
PC1 can ping R1's other interface 172.16.10.1.

TOPOLOGY:
PC1: 172.16.30.10/24, gateway 172.16.30.1
Server1: 10.0.0.10/24
R1 performs inter-VLAN routing and connects to the Server1 network.

DEVICE CONTEXT:
R1 — investigating outbound interfaces

SHOW OUTPUT:
R1# show ip access-lists
Extended IP access list BLOCK_VLAN30
  10 deny ip 172.16.30.0 0.0.0.255 any (47 matches)
  20 permit ip any any

R1# show ip interface FastEthernet0/0.30
  Outbound access list is not set
  Inbound access list is BLOCK_VLAN30

ADDITIONAL NOTES:
None.
```

---

## AI Output

```json
{
  "root_cause": "ACL BLOCK_VLAN30 is denying all IP traffic originating from VLAN 30 (172.16.30.0/24)",
  "confidence": 0.88,
  "evidence": [
    "ACL BLOCK_VLAN30 contains: deny ip 172.16.30.0 0.0.0.255 any",
    "This rule matches all traffic sourced from VLAN 30",
    "ACL is applied inbound on Fa0/0.30 — the VLAN 30 subinterface",
    "Hit counter shows 47 matches — confirms traffic is being denied",
    "PC1 can reach its gateway (172.16.30.1) — confirms Layer 2 and local Layer 3 are functional",
    "PC1 cannot reach Server1 — consistent with ACL drop after the gateway"
  ],
  "osi_layer": "Layer 3 / Layer 4 — Network / Transport",
  "next_command": "show ip interface FastEthernet0/0.30 (confirm ACL application direction)",
  "fix_steps": [
    "Review the intent of ACL BLOCK_VLAN30 — determine if this deny rule is intentional",
    "If the deny is incorrect: R1(config)# ip access-list extended BLOCK_VLAN30",
    "Remove the deny rule: no 10 deny ip 172.16.30.0 0.0.0.255 any",
    "Add a specific permit if needed: permit ip 172.16.30.0 0.0.0.255 10.0.0.0 0.0.0.255",
    "Verify: ping 10.0.0.10 from PC1"
  ]
}
```

---

## Human Review

**Decision:** Accepted

**Reviewer comment:** ACL hit counter confirms active traffic denial. The ACL was added for testing and
should not be applied in this scenario. Fix steps are correct.

---

## Explanation for Viva

The AI identified this as **Likely** (0.88) rather than Confirmed (0.95+) because:
- The ACL and its application are clearly visible in the output.
- The hit counter (47 matches) confirms it is actively dropping traffic.
- However, we cannot rule out a second issue (e.g. a routing problem or a second ACL on a different
  interface) without running the fix and verifying connectivity.

The distinction between Likely and Confirmed matters here. The AI is correct in its diagnosis but honest
about the small remaining uncertainty. A good engineer checks before assuming a single fix solves all problems.

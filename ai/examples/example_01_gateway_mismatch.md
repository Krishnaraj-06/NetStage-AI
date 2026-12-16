# Example 01 — Gateway Mismatch (Confirmed Diagnosis)

## Case Reference
NET001

## Category
Gateway

## OSI Layer
Layer 3 — Network

---

## Input Submitted to AI

```
SYMPTOM:
PC1 cannot reach any remote host. It receives an IP address automatically via DHCP.
Pinging 192.168.10.1 (the router interface) fails.

TOPOLOGY:
PC1 is connected to SW1 on port Fa0/1 in VLAN 10.
R1 has interface Fa0/0.10 with IP 192.168.10.1/24.
The default gateway on PC1 is set to 192.168.20.1.

DEVICE CONTEXT:
PC1 — VLAN 10 host

SHOW OUTPUT:
PC1> ipconfig
IP Address:      192.168.10.10
Subnet Mask:     255.255.255.0
Default Gateway: 192.168.20.1

ADDITIONAL NOTES:
PC2 on the same VLAN with gateway 192.168.10.1 works correctly.
```

---

## AI Output

```json
{
  "root_cause": "Incorrect default gateway configured on PC1",
  "confidence": 0.95,
  "evidence": [
    "PC1 IP address is 192.168.10.10/24 — belongs to subnet 192.168.10.0/24",
    "PC1 default gateway is configured as 192.168.20.1",
    "192.168.20.1 does not belong to subnet 192.168.10.0/24",
    "Ping to 192.168.10.1 (the correct gateway) fails",
    "PC2 on same VLAN with correct gateway 192.168.10.1 works — confirms VLAN and router are functional"
  ],
  "osi_layer": "Layer 3 — Network",
  "next_command": "ping 192.168.10.1 from PC1 after correcting the gateway",
  "fix_steps": [
    "On PC1: change default gateway from 192.168.20.1 to 192.168.10.1",
    "Verify local gateway reachability: ping 192.168.10.1",
    "Verify end-to-end connectivity: ping the destination server IP"
  ]
}
```

---

## Human Review

**Decision:** Accepted

**Reviewer comment:** Gateway misconfiguration is clearly visible in the ipconfig output.
PC2 comparison confirms the fault is isolated to PC1. No further investigation needed before applying the fix.

---

## Explanation for Viva

The AI identified this as **Confirmed** (0.95) because:
1. The wrong gateway IP (192.168.20.1) was directly visible in the command output.
2. The correct gateway (192.168.10.1) was known from the topology description.
3. PC2 working on the same VLAN ruled out a switch, VLAN, or router problem.

The confidence is 0.95 rather than 1.00 because the fix has not yet been verified — we do not award
1.00 until the ping succeeds after correction.

The human reviewer Accepted the diagnosis, so it was recorded as an AI-human agreement.

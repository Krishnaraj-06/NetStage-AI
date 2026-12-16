# Case Evidence Record — NET001
## Gateway Mismatch

| Field | Value |
|---|---|
| Case ID | NET001 |
| Category | Gateway |
| Severity | High |
| OSI Layer | Layer 3 — Network |
| Concept | Default gateway |
| PT File | `packet_tracer/cases/NET001_gateway_mismatch.pkt` |
| Human Decision | Accepted |

---

## Symptom

PC1 cannot reach any remote host or its configured gateway.
PC1 successfully received an IP address (via static config in this scenario).
Pinging `192.168.10.1` (the correct R1 VLAN 10 gateway) fails with 100% packet loss.
PC1 **can** ping other hosts on the same VLAN 10 subnet — confirming Layer 2 is functional.

---

## Topology Context

```
[PC1]──Fa0/1──[SW1]──Gi0/1 (trunk)──[R1]
                                      Fa0/0.10 = 192.168.10.1/24
                                      Fa0/0.20 = 192.168.20.1/24
                                      Fa0/0.30 = 172.16.30.1/24
                                      Se0/3/0  = 10.1.1.1/30
```

- PC1 is in VLAN 10, subnet 192.168.10.0/24.
- The correct gateway for VLAN 10 is `192.168.10.1` (R1 subinterface Fa0/0.10).
- The fault: PC1's default gateway was manually set to `192.168.20.1` — an address in a different subnet.

---

## Evidence Collected

### Command 1 — ipconfig on PC1

```
PC1> ipconfig

IP Address:      192.168.10.10
Subnet Mask:     255.255.255.0
Default Gateway: 192.168.20.1
```

**Key observation:** Default gateway `192.168.20.1` does not belong to subnet `192.168.10.0/24`.
A gateway outside the host's own subnet cannot be reached at Layer 2 — no ARP resolution is possible.

### Command 2 — ping gateway (after fault introduced)

```
PC1> ping 192.168.10.1

Pinging 192.168.10.1 with 32 bytes of data:
Request timed out.
Request timed out.
Request timed out.
Request timed out.

Ping statistics for 192.168.10.1:
    Packets: Sent = 4, Received = 0, Lost = 4 (100% loss)
```

### Command 3 — ping same-subnet host (confirms Layer 2 is OK)

```
PC1> ping 192.168.10.11

Pinging 192.168.10.11 with 32 bytes of data:
Reply from 192.168.10.11: bytes=32 time<1ms TTL=128
Reply from 192.168.10.11: bytes=32 time<1ms TTL=128

Ping statistics for 192.168.10.11:
    Packets: Sent = 4, Received = 4, Lost = 0 (0% loss)
```

**Key observation:** Same-subnet ping succeeds. This rules out a VLAN, trunk, or physical Layer 1/2 fault.
The fault is specifically at Layer 3 — the default gateway configuration.

### Command 4 — ping Server1 (confirms end-to-end failure)

```
PC1> ping 10.0.0.10

Pinging 10.0.0.10 with 32 bytes of data:
Request timed out.
Request timed out.
Request timed out.
Request timed out.

Ping statistics for 10.0.0.10:
    Packets: Sent = 4, Received = 0, Lost = 4 (100% loss)
```

---

## Python Checker Output

```
[ERROR]  Gateway mismatch on PC1.
  Host IP:            192.168.10.10
  Subnet:             192.168.10.0/24
  Configured gateway: 192.168.20.1
  Problem:            192.168.20.1 is NOT within 192.168.10.0/24.
  Expected:           Gateway must be a valid host address inside 192.168.10.0/24.
  Impact:             Host cannot reach any off-subnet destination.

[PASS]   No duplicate IP addresses detected.
[PASS]   Subnet mask correct on PC1: 255.255.255.0
[PASS]   R1 FastEthernet0/0.10: up / up — OK.
[PASS]   R1 FastEthernet0/0.20: up / up — OK.
[PASS]   VLAN 10 exists in VLAN database on SW1.

SUMMARY — ERRORS: 1 | WARNINGS: 0 | PASS: 5
```

---

## AI Diagnosis (see ai/outputs/NET001_output.json)

```json
{
  "root_cause": "Incorrect default gateway configured on PC1",
  "confidence": 0.95,
  "evidence": [
    "PC1 IP is 192.168.10.10/24 — belongs to subnet 192.168.10.0/24",
    "PC1 default gateway is configured as 192.168.20.1",
    "192.168.20.1 does not belong to subnet 192.168.10.0/24",
    "Ping to 192.168.10.1 (correct gateway) fails — host cannot reach its own gateway",
    "Ping to 192.168.10.11 (same subnet) succeeds — confirms Layer 2 is functional"
  ],
  "osi_layer": "Layer 3 — Network",
  "next_command": "ping 192.168.10.1 from PC1 after correcting the gateway",
  "fix_steps": [
    "On PC1: change default gateway from 192.168.20.1 to 192.168.10.1",
    "Verify local reachability: ping 192.168.10.1",
    "Verify end-to-end: ping 10.0.0.10 (Server1)"
  ]
}
```

**Confidence: 0.95 — Confirmed.**
The wrong gateway address is directly visible in ipconfig. The correct gateway is known from topology.
Same-subnet success rules out all lower-layer causes.

---

## Human Review

| Field | Value |
|---|---|
| Decision | **Accepted** |
| AI was correct | Yes |
| Reviewer | NetSage AI Demo |
| Comments | Gateway mismatch directly visible in ipconfig. PC2 comparison confirms fault is isolated to PC1. |

---

## Fix Applied

On PC1 — Desktop → IP Configuration:
```
Default Gateway: 192.168.10.1   ← corrected from 192.168.20.1
```

### Verification after fix

```
PC1> ping 192.168.10.1
Reply from 192.168.10.1: bytes=32 time<1ms TTL=255  ✓

PC1> ping 10.0.0.10
Reply from 10.0.0.10: bytes=32 time=1ms TTL=125     ✓
```

Both pings succeed. NET001 resolved.

---

## OSI Layer Reasoning

| Layer | Status | Evidence |
|---|---|---|
| Layer 1 — Physical | OK | All cables connected, interfaces up |
| Layer 2 — Data Link | OK | Same-subnet ping succeeds, VLAN correct |
| Layer 3 — Network | **FAULT** | Gateway in wrong subnet — cannot forward off-subnet |
| Layer 4+ | N/A | Layer 3 must be fixed first |

---

## Viva Talking Points

1. **Why does a wrong gateway prevent all remote communication?**
   The gateway must be reachable at Layer 2 (same subnet) so the host can ARP for it.
   If the gateway IP is in a different subnet, no ARP reply is possible, so the host
   cannot get the MAC address needed to send frames off-subnet.

2. **Why does pinging the same subnet still work?**
   Same-subnet traffic does not need the default gateway. The host ARPs directly for the
   destination MAC. This is why the same-subnet ping succeeds — it bypasses Layer 3 routing entirely.

3. **Why is confidence 0.95 and not 1.00?**
   Because the fix has not yet been applied and verified. We award full confidence only after
   the corrected ping succeeds. 0.95 means "all evidence confirms this diagnosis" with a small
   margin for the unexpected.

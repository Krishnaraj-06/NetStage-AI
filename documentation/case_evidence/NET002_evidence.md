# Case Evidence Record — NET002
## Missing Static Route

| Field | Value |
|---|---|
| Case ID | NET002 |
| Category | Gateway / Routing |
| Severity | Medium |
| OSI Layer | Layer 3 — Network |
| Concept | Static routing |
| PT File | `packet_tracer/cases/NET002_missing_route.pkt` |
| Human Decision | Accepted |

> **Naming note:** The dataset originally labelled the VLAN 20 host as "PC2". In the actual
> Packet Tracer topology built for this project the VLAN 20 host is **PC1**. The IP addressing,
> subnet, gateway, fault logic, and fix are identical — only the hostname differs. All evidence
> below reflects the real Packet Tracer session.

---

## Symptom

PC1 (VLAN 20, `192.168.20.x/24`) **can** ping its gateway `192.168.20.1` successfully.
PC1 **cannot** reach Server1 at `10.0.0.10` — ping returns 100% packet loss.

The ping response message is:

```
Reply from 192.168.20.1: Destination host unreachable.
```

This specific message is the key diagnostic clue: the reply comes **from the gateway (R1)**,
not from the destination. This means the packet left PC1, reached R1, but R1 could not forward
it further — R1 has no route to the `10.0.0.0/24` network.

`tracert 10.0.0.10` shows `192.168.20.1` repeatedly with request timeouts. Server1 is never reached.

---

## Topology Context

```
[PC1]──Fa0/1──[SW1]──Gi0/1 (trunk)──[R1]──Serial0/3/0──[R2]──Fa0/0──[SW2]──[Server1]
  192.168.20.x/24                  10.1.1.1/30      10.1.1.2/30        10.0.0.10/24
  gw: 192.168.20.1                 Fa0/0.20=192.168.20.1               gw: 10.0.0.1
```

- PC1 is on VLAN 20, subnet `192.168.20.0/24`, gateway `192.168.20.1`.
- R1 performs inter-VLAN routing. Subinterface `Fa0/0.20` is the VLAN 20 gateway.
- R1 connects to R2 via serial link `10.1.1.0/30` (R1 = `10.1.1.1`, R2 = `10.1.1.2`).
- Server1 is on the `10.0.0.0/24` network behind R2.
- **The fault:** the static route `ip route 10.0.0.0 255.255.255.0 10.1.1.2` was removed from R1.

---

## Fault Introduced

On R1 in Packet Tracer:

```
R1(config)# no ip route 10.0.0.0 255.255.255.0 10.1.1.2
```

This removes R1's only path to the server network. R1 still knows about its directly connected
networks but has no forwarding information for `10.0.0.0/24`.

---

## Evidence Collected

### Command 1 — ping gateway (confirms Layer 2 and local Layer 3 are fine)

```
PC1> ping 192.168.20.1

Pinging 192.168.20.1 with 32 bytes of data:
Reply from 192.168.20.1: bytes=32 time<1ms TTL=255
Reply from 192.168.20.1: bytes=32 time<1ms TTL=255
Reply from 192.168.20.1: bytes=32 time<1ms TTL=255
Reply from 192.168.20.1: bytes=32 time<1ms TTL=255

Ping statistics for 192.168.20.1:
    Packets: Sent = 4, Received = 4, Lost = 0 (0% loss)
```

**Interpretation:** PC1 can reach R1. This rules out:
- Physical cable failure (Layer 1)
- VLAN misconfiguration (Layer 2)
- Wrong gateway on PC1 (Layer 3 local)

The fault must be on R1 or beyond — not on the host.

---

### Command 2 — ping Server1 (confirms the fault)

```
PC1> ping 10.0.0.10

Pinging 10.0.0.10 with 32 bytes of data:
Reply from 192.168.20.1: Destination host unreachable.
Reply from 192.168.20.1: Destination host unreachable.
Reply from 192.168.20.1: Destination host unreachable.
Reply from 192.168.20.1: Destination host unreachable.

Ping statistics for 10.0.0.10:
    Packets: Sent = 4, Received = 0, Lost = 4 (100% loss)
```

**Interpretation:** The ICMP unreachable is sourced from `192.168.20.1` — that is R1.
R1 received the packet but has no route to forward it. This strongly points to a missing
route on R1, not a problem at R2 or on Server1 itself.

---

### Command 3 — tracert (confirms R1 is the stopping point)

```
PC1> tracert 10.0.0.10

Tracing route to 10.0.0.10 over a maximum of 30 hops:

  1   <1ms   <1ms   <1ms   192.168.20.1
  2   *      *      *      Request timed out.
  3   *      *      *      Request timed out.
  4   *      *      *      Request timed out.
```

**Interpretation:** Hop 1 is R1 (`192.168.20.1`). No hop 2 is ever seen. The traceroute
never reaches R2 or Server1. This confirms the packet is dying at R1, not further along the path.

---

### Command 4 — show ip interface brief on R1 (rules out interface fault)

```
R1# show ip interface brief

Interface            IP-Address      OK? Method Status   Protocol
FastEthernet0/0      unassigned      YES        up       up
FastEthernet0/0.10   192.168.10.1    YES manual up       up
FastEthernet0/0.20   192.168.20.1    YES manual up       up
FastEthernet0/0.30   172.16.30.1     YES manual up       up
Serial0/3/0          10.1.1.1        YES manual up       up
```

**Interpretation:** Every interface is up/up. There is no physical or administrative shutdown.
The serial link to R2 is up — so the problem is not the physical WAN link.

---

### Command 5 — show ip route 10.0.0.0 on R1 (direct confirmation)

```
R1# show ip route 10.0.0.0

% Network not in table
```

**Interpretation:** This is the direct confirmation of the fault. R1 has no route to `10.0.0.0`.
The `% Network not in table` response is unambiguous — no static route, no RIP/OSPF route,
no default route covers this destination.

Compare with `show ip route` on a working R1 which would show:
```
S    10.0.0.0/24 [1/0] via 10.1.1.2
```

---

## Python Checker Output

```
[PASS]   No duplicate IP addresses detected.
[PASS]   Subnet mask correct on PC1: 255.255.255.0
[PASS]   Gateway valid on PC1: 192.168.20.1 is within 192.168.20.0/24.
[PASS]   R1 FastEthernet0/0.20: up / up — OK.
[PASS]   R1 Serial0/3/0: up / up — OK.
[PASS]   VLAN 20 exists in VLAN database on SW1.
[ERROR]  No route to destination network on R1.
  Destination: 10.0.0.0/24
  Problem:     R1 has no matching route — packets will be dropped.
  Fix:         Add a static route: ip route 10.0.0.0 255.255.255.0 10.1.1.2
               Or ensure the routing protocol advertises this network.

SUMMARY — ERRORS: 1 | WARNINGS: 0 | PASS: 6
```

The checker independently confirms the missing route. All other checks pass — isolating the fault
to routing only.

---

## AI Diagnosis (see ai/outputs/NET002_output.json)

```json
{
  "root_cause": "Missing static route to 10.0.0.0/24 on R1 — R1 has no forwarding path to the server network",
  "confidence": 0.95,
  "evidence": [
    "PC1 ping to gateway 192.168.20.1 succeeds — local Layer 2 and Layer 3 are functional",
    "PC1 ping to Server1 (10.0.0.10) returns Destination host unreachable from 192.168.20.1",
    "ICMP unreachable sourced from R1 (192.168.20.1) — R1 received the packet but cannot forward it",
    "tracert stops at hop 1 (192.168.20.1) — packet never reaches R2 or Server1",
    "R1 show ip route 10.0.0.0 returns: % Network not in table",
    "All R1 interfaces including Serial0/3/0 are up/up — no physical fault"
  ],
  "osi_layer": "Layer 3 — Network",
  "next_command": "show ip route on R1 to view full routing table",
  "fix_steps": [
    "R1(config)# ip route 10.0.0.0 255.255.255.0 10.1.1.2",
    "Verify route installed: R1# show ip route 10.0.0.0",
    "Verify end-to-end: ping 10.0.0.10 from PC1"
  ]
}
```

**Confidence: 0.95 — Confirmed.**
`show ip route 10.0.0.0` returning `% Network not in table` is direct evidence.
The "Destination host unreachable" from R1 and traceroute stopping at hop 1 are
consistent secondary evidence. All interfaces are up, ruling out physical causes.

---

## Human Review

| Field | Value |
|---|---|
| Decision | **Accepted** |
| AI was correct | Yes |
| Reviewer | NetSage AI Demo |
| Comments | R1 show ip route 10.0.0.0 returned % Network not in table — direct confirmation. PC1 Destination host unreachable from 192.168.20.1 and traceroute stopping at R1 are consistent. All interfaces up/up rules out physical fault. |

---

## Fix Applied

On R1:

```
R1> enable
R1# configure terminal
R1(config)# ip route 10.0.0.0 255.255.255.0 10.1.1.2
R1(config)# end
R1# write memory
```

### Verification after fix

```
R1# show ip route 10.0.0.0
Routing entry for 10.0.0.0/24
  Known via "static", distance 1, metric 0
  Routing Descriptor Blocks:
    * 10.1.1.2
      Route metric is 0, traffic share count is 1
```

```
PC1> ping 10.0.0.10
Reply from 10.0.0.10: bytes=32 time=1ms TTL=125   ✓
Reply from 10.0.0.10: bytes=32 time=1ms TTL=125   ✓
Reply from 10.0.0.10: bytes=32 time=1ms TTL=125   ✓
Reply from 10.0.0.10: bytes=32 time=1ms TTL=125   ✓
```

Ping succeeds. NET002 resolved.

---

## OSI Layer Reasoning

| Layer | Status | Evidence |
|---|---|---|
| Layer 1 — Physical | OK | All interfaces up, serial link up |
| Layer 2 — Data Link | OK | PC1 reaches gateway, VLAN 20 correct |
| Layer 3 — Network | **FAULT** | R1 has no route to 10.0.0.0/24 |
| Layer 4+ | N/A | Layer 3 must be fixed first |

---

## Comparison with NET001

This case and NET001 both produce "cannot reach Server1" from the host's perspective.
The **distinguishing evidence** is:

| Evidence | NET001 (wrong gateway) | NET002 (missing route) |
|---|---|---|
| Can ping gateway? | **No** — gateway unreachable | **Yes** — gateway reachable |
| ICMP unreachable source | Host itself (no ARP reply) | **R1** (gateway sends it) |
| Traceroute hop 1 | Gateway never responds | **Gateway responds**, then nothing |
| ipconfig gateway | Wrong subnet | Correct subnet |
| R1 show ip route | Route exists | **% Network not in table** |

This comparison demonstrates why collecting multiple pieces of evidence is critical before
diagnosing — the symptom looks similar on the surface but the root cause and fix are different.

---

## Viva Talking Points

1. **What does "Destination host unreachable from 192.168.20.1" tell you?**
   It tells you the gateway (R1) received the packet but could not forward it. The ICMP
   unreachable message is generated by R1 when it looks up the routing table and finds no
   matching entry for the destination. This is a Layer 3 routing failure, not a host config problem.

2. **How does this differ from NET001?**
   In NET001 the host could not even reach its gateway — the fault was on the host itself.
   In NET002 the host reaches the gateway fine; the fault is one hop further, on R1's routing table.
   The ping-to-gateway test is the key differentiator.

3. **Why is `show ip route 10.0.0.0` better than `show ip route` here?**
   `show ip route` shows the full table — useful for an overview. `show ip route 10.0.0.0`
   asks specifically "do you have a route to this network?" and the `% Network not in table`
   response is unambiguous. It is faster to run during a live troubleshooting session.

4. **What would happen if you only added the route on R1 but not a return route on R2?**
   Packets from PC1 would reach Server1 (R1 now knows the path). But Server1's reply would
   go to R2, and R2 might not know how to reach `192.168.20.0/24`. The connection would appear
   to fail even though the forward path is fixed. This is the asymmetric routing scenario
   documented as NET017. Always verify both directions.

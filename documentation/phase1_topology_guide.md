# NetSage AI — Phase 1 Topology Guide
## Cisco Packet Tracer — Baseline Network + First Fault Scenario

---

## Purpose

This document gives you exact step-by-step instructions to:

1. Build the baseline NetSage AI network in Cisco Packet Tracer.
2. Verify that the baseline works (all pings succeed).
3. Introduce the first fault (NET001 — Gateway Mismatch).
4. Collect show-command evidence.
5. Submit that evidence to NetSage AI.

Follow these instructions in order. Do not skip verification steps.

---

## 1. Network Overview

The baseline topology is one reusable multi-segment network.
All 30 troubleshooting cases are derived from faults introduced into copies of this topology.

```
                     ┌─────────────────────────────────────────────────────┐
                     │                  BASELINE TOPOLOGY                   │
                     └─────────────────────────────────────────────────────┘

[PC1]──Fa0/1──┐                              ┌──Fa0/1──[Server1]
              │                              │         10.0.0.10/24
[PC2]──Fa0/2──┤                              │
              │                          [SW2]
[Laptop1]─────┤                              │
  (Wireless)  │                         Gi0/2│
              │                              │
           [SW1]──Gi0/1──trunk──[R1]──Se0/0──[R2]──Fa0/1──SW2
              │             Fa0/0.10          │
              │             Fa0/0.20      Se0/0
              │             Fa0/0.30
           [AP1]──Fa0/8
           Wireless SSID: CorpNet
```

### Devices Required

| Device | Model in PT | Qty | Purpose |
|---|---|---|---|
| PC1 | PC-PT | 1 | VLAN 10 wired host |
| PC2 | PC-PT | 1 | VLAN 20 wired host |
| PC3 | PC-PT | 1 | VLAN 30 wired host |
| Server1 | Server-PT | 1 | Target server (HTTP + DNS) |
| SW1 | 2960-24TT | 1 | Access switch (VLANs 10/20/30) |
| SW2 | 2960-24TT | 1 | Server-side switch |
| R1 | 2811 | 1 | Router-on-a-stick + DHCP server |
| R2 | 2811 | 1 | WAN-side router + NAT |
| AP1 | AccessPoint-PT | 1 | Wireless access point |
| Laptop1 | Laptop-PT | 1 | Wireless client |

---

## 2. IP Addressing Plan

### VLANs

| VLAN ID | Name | Purpose | Subnet | Gateway |
|---|---|---|---|---|
| 10 | VLAN10 | Wired PCs group A | 192.168.10.0/24 | 192.168.10.1 |
| 20 | VLAN20 | Wired PCs group B | 192.168.20.0/24 | 192.168.20.1 |
| 30 | VLAN30 | Wireless / Laptops | 172.16.30.0/24 | 172.16.30.1 |

### Host Addressing

| Device | IP Address | Mask | Default Gateway | VLAN |
|---|---|---|---|---|
| PC1 | 192.168.10.10 | 255.255.255.0 | 192.168.10.1 | 10 |
| PC2 | 192.168.20.20 | 255.255.255.0 | 192.168.20.1 | 20 |
| PC3 | 172.16.30.30 | 255.255.255.0 | 172.16.30.1 | 30 |
| Laptop1 | DHCP (172.16.30.x) | 255.255.255.0 | 172.16.30.1 | 30 |
| Server1 | 10.0.0.10 | 255.255.255.0 | 10.0.0.1 | — |

### Router Interfaces

| Device | Interface | IP Address | Purpose |
|---|---|---|---|
| R1 | Fa0/0.10 | 192.168.10.1/24 | VLAN 10 gateway |
| R1 | Fa0/0.20 | 192.168.20.1/24 | VLAN 20 gateway |
| R1 | Fa0/0.30 | 172.16.30.1/24 | VLAN 30 gateway |
| R1 | Se0/0 | 10.1.1.1/30 | WAN link to R2 |
| R2 | Se0/0 | 10.1.1.2/30 | WAN link from R1 |
| R2 | Fa0/1 | 10.0.0.1/24 | Server network gateway |

### Physical Connections

| From | Port | To | Port | Cable Type |
|---|---|---|---|---|
| PC1 | NIC | SW1 | Fa0/1 | Straight-through |
| PC2 | NIC | SW1 | Fa0/2 | Straight-through |
| PC3 | NIC | SW1 | Fa0/3 | Straight-through |
| AP1 | Port0 | SW1 | Fa0/8 | Straight-through |
| Laptop1 | Wireless | AP1 | — | Wireless |
| SW1 | Gi0/1 | R1 | Fa0/0 | Straight-through |
| R1 | Se0/0 | R2 | Se0/0 | Serial (DCE on R1) |
| R2 | Fa0/1 | SW2 | Gi0/1 | Straight-through |
| SW2 | Fa0/1 | Server1 | NIC | Straight-through |

---

## 3. Step-by-Step Packet Tracer Build

### Step 1 — Place Devices

1. Open Cisco Packet Tracer.
2. Create a new blank project.
3. Add devices from the bottom toolbar:
   - 2× Router 2811 (label them R1 and R2)
   - 2× Switch 2960-24TT (label them SW1 and SW2)
   - 3× PC (label PC1, PC2, PC3)
   - 1× Server (label Server1)
   - 1× AccessPoint-PT (label AP1)
   - 1× Laptop (label Laptop1)
4. Arrange them to match the diagram above.

> **Note:** The 2811 router does not have a Serial port by default in some PT versions.
> Click the router → Physical tab → drag a WIC-2T module into an empty slot. Do this for both R1 and R2.

### Step 2 — Connect All Cables

Use straight-through copper cables for all Ethernet connections.
Use a Serial DTE/DCE cable for R1 Se0/0 ↔ R2 Se0/0.

Connect exactly as listed in the Physical Connections table above.

After connecting, all link lights should turn orange briefly then go green (except Serial — Serial stays orange until configured).

---

## 4. Switch SW1 Configuration

### 4a — Create VLANs

```
SW1> enable
SW1# configure terminal

SW1(config)# vlan 10
SW1(config-vlan)# name VLAN10
SW1(config-vlan)# exit

SW1(config)# vlan 20
SW1(config-vlan)# name VLAN20
SW1(config-vlan)# exit

SW1(config)# vlan 30
SW1(config-vlan)# name VLAN30
SW1(config-vlan)# exit
```

### 4b — Assign Access Ports

```
! PC1 → VLAN 10
SW1(config)# interface FastEthernet0/1
SW1(config-if)# switchport mode access
SW1(config-if)# switchport access vlan 10
SW1(config-if)# no shutdown
SW1(config-if)# exit

! PC2 → VLAN 20
SW1(config)# interface FastEthernet0/2
SW1(config-if)# switchport mode access
SW1(config-if)# switchport access vlan 20
SW1(config-if)# no shutdown
SW1(config-if)# exit

! PC3 → VLAN 30
SW1(config)# interface FastEthernet0/3
SW1(config-if)# switchport mode access
SW1(config-if)# switchport access vlan 30
SW1(config-if)# no shutdown
SW1(config-if)# exit

! AP1 → VLAN 30
SW1(config)# interface FastEthernet0/8
SW1(config-if)# switchport mode access
SW1(config-if)# switchport access vlan 30
SW1(config-if)# no shutdown
SW1(config-if)# exit
```

### 4c — Configure Trunk Port to R1

```
SW1(config)# interface GigabitEthernet0/1
SW1(config-if)# switchport mode trunk
SW1(config-if)# switchport trunk allowed vlan 10,20,30
SW1(config-if)# no shutdown
SW1(config-if)# exit

SW1(config)# end
SW1# write memory
```

### 4d — Verify SW1

```
SW1# show vlan brief
```

Expected output:
```
VLAN Name      Status    Ports
1    default   active    (remaining ports)
10   VLAN10    active    Fa0/1
20   VLAN20    active    Fa0/2
30   VLAN30    active    Fa0/3, Fa0/8
```

```
SW1# show interfaces trunk
```

Expected output:
```
Port      Mode   Encap  Status        Native vlan
Gi0/1     on     802.1q trunking      1

VLANs allowed on trunk: 10,20,30
```

---

## 5. Switch SW2 Configuration

SW2 only needs the server port configured. No VLANs required — Server1 is in a routed network.

```
SW2> enable
SW2# configure terminal

SW2(config)# interface GigabitEthernet0/1
SW2(config-if)# no shutdown
SW2(config-if)# exit

SW2(config)# interface FastEthernet0/1
SW2(config-if)# no shutdown
SW2(config-if)# exit

SW2(config)# end
SW2# write memory
```

---

## 6. Router R1 Configuration

### 6a — Enable Physical Interface

```
R1> enable
R1# configure terminal

R1(config)# interface FastEthernet0/0
R1(config-if)# no shutdown
R1(config-if)# exit
```

### 6b — Configure Subinterfaces (Router-on-a-Stick)

```
! VLAN 10 subinterface
R1(config)# interface FastEthernet0/0.10
R1(config-subif)# encapsulation dot1Q 10
R1(config-subif)# ip address 192.168.10.1 255.255.255.0
R1(config-subif)# no shutdown
R1(config-subif)# exit

! VLAN 20 subinterface
R1(config)# interface FastEthernet0/0.20
R1(config-subif)# encapsulation dot1Q 20
R1(config-subif)# ip address 192.168.20.1 255.255.255.0
R1(config-subif)# no shutdown
R1(config-subif)# exit

! VLAN 30 subinterface
R1(config)# interface FastEthernet0/0.30
R1(config-subif)# encapsulation dot1Q 30
R1(config-subif)# ip address 172.16.30.1 255.255.255.0
R1(config-subif)# no shutdown
R1(config-subif)# exit
```

### 6c — Configure Serial Interface (WAN link to R2)

```
R1(config)# interface Serial0/0
R1(config-if)# ip address 10.1.1.1 255.255.255.252
R1(config-if)# clock rate 64000
R1(config-if)# no shutdown
R1(config-if)# exit
```

> **Why clock rate?** In Packet Tracer, the DCE end of a serial link must provide a clock signal.
> R1 is the DCE end here. The value 64000 is a standard lab clock rate.

### 6d — Configure Static Route to Server Network

```
R1(config)# ip route 10.0.0.0 255.255.255.0 10.1.1.2
```

### 6e — Configure DHCP for VLAN 30 (Wireless)

```
R1(config)# ip dhcp excluded-address 172.16.30.1 172.16.30.10

R1(config)# ip dhcp pool VLAN30_POOL
R1(dhcp-config)# network 172.16.30.0 255.255.255.0
R1(dhcp-config)# default-router 172.16.30.1
R1(dhcp-config)# dns-server 10.0.0.10
R1(dhcp-config)# exit

R1(config)# end
R1# write memory
```

### 6f — Verify R1

```
R1# show ip interface brief
```

Expected — all subinterfaces and Se0/0 should show `up / up`:
```
Interface          IP-Address      OK? Method Status   Protocol
FastEthernet0/0    unassigned      YES        up       up
Fa0/0.10           192.168.10.1    YES manual up       up
Fa0/0.20           192.168.20.1    YES manual up       up
Fa0/0.30           172.16.30.1     YES manual up       up
Serial0/0          10.1.1.1        YES manual up       up
```

```
R1# show ip route
```

Expected routes:
```
C    192.168.10.0/24 is directly connected, Fa0/0.10
C    192.168.20.0/24 is directly connected, Fa0/0.20
C    172.16.30.0/24  is directly connected, Fa0/0.30
C    10.1.1.0/30     is directly connected, Se0/0
S    10.0.0.0/24     [1/0] via 10.1.1.2
```

---

## 7. Router R2 Configuration

```
R2> enable
R2# configure terminal

R2(config)# interface Serial0/0
R2(config-if)# ip address 10.1.1.2 255.255.255.252
R2(config-if)# no shutdown
R2(config-if)# exit

R2(config)# interface FastEthernet0/1
R2(config-if)# ip address 10.0.0.1 255.255.255.0
R2(config-if)# no shutdown
R2(config-if)# exit

! Return routes to all LAN subnets
R2(config)# ip route 192.168.10.0 255.255.255.0 10.1.1.1
R2(config)# ip route 192.168.20.0 255.255.255.0 10.1.1.1
R2(config)# ip route 172.16.30.0 255.255.255.0 10.1.1.1

R2(config)# end
R2# write memory
```

### Verify R2

```
R2# show ip interface brief
R2# show ip route
```

Expected routes on R2:
```
C    10.1.1.0/30    is directly connected, Se0/0
C    10.0.0.0/24    is directly connected, Fa0/1
S    192.168.10.0   [1/0] via 10.1.1.1
S    192.168.20.0   [1/0] via 10.1.1.1
S    172.16.30.0    [1/0] via 10.1.1.1
```

---

## 8. Host IP Configuration

### PC1

Click PC1 → Desktop → IP Configuration:
```
IP Address:      192.168.10.10
Subnet Mask:     255.255.255.0
Default Gateway: 192.168.10.1
DNS Server:      10.0.0.10
```

### PC2

```
IP Address:      192.168.20.20
Subnet Mask:     255.255.255.0
Default Gateway: 192.168.20.1
DNS Server:      10.0.0.10
```

### PC3

```
IP Address:      172.16.30.30
Subnet Mask:     255.255.255.0
Default Gateway: 172.16.30.1
DNS Server:      10.0.0.10
```

### Server1

```
IP Address:      10.0.0.10
Subnet Mask:     255.255.255.0
Default Gateway: 10.0.0.1
```

Enable HTTP service on Server1:
Click Server1 → Services → HTTP → Turn On.

### AP1 (Access Point)

Click AP1 → Config → Port 1:
```
SSID:     CorpNet
Security: WPA2-PSK
PSK:      CorpWifi2024
```

### Laptop1

Click Laptop1 → Desktop → PC Wireless:
```
SSID:     CorpNet
Security: WPA2-PSK
PSK:      CorpWifi2024
```
Set to DHCP. It should receive an address from R1's VLAN30 pool.

---

## 9. Baseline Verification

Run all of the following pings. Every one should succeed before proceeding to fault scenarios.

### From PC1

```
PC1> ping 192.168.10.1    ← gateway (R1)
PC1> ping 192.168.20.20   ← PC2 (inter-VLAN)
PC1> ping 172.16.30.30    ← PC3 (inter-VLAN)
PC1> ping 10.0.0.10       ← Server1 (across WAN link)
```

### From PC2

```
PC2> ping 192.168.20.1    ← gateway (R1)
PC2> ping 10.0.0.10       ← Server1
```

### From PC3

```
PC3> ping 172.16.30.1     ← gateway (R1)
PC3> ping 10.0.0.10       ← Server1
```

### From Server1

```
Server1> ping 10.0.0.1    ← R2 interface
Server1> ping 10.1.1.1    ← R1 serial
Server1> ping 192.168.10.10  ← PC1
```

### From R1

```
R1# ping 10.0.0.10        ← Server1
R1# ping 10.1.1.2         ← R2
```

If any ping fails, recheck the configuration step for that segment before continuing.

**Save the working topology as:**
`packet_tracer/baseline/netsage_baseline.pkt`

---

## 10. Case NET001 — Gateway Mismatch Fault

### What we are introducing

We will change PC1's default gateway to an address in the wrong subnet.
This simulates a junior engineer typing the wrong gateway when configuring a new host.

### Step 1 — Introduce the fault

On PC1 → Desktop → IP Configuration:
Change:
```
Default Gateway: 192.168.10.1   ← correct (working baseline)
```
To:
```
Default Gateway: 192.168.20.1   ← WRONG (different subnet)
```
Leave IP address and mask unchanged.

### Step 2 — Observe the symptom

```
PC1> ping 192.168.10.1
```
Result: Request timed out (4 failures)

```
PC1> ping 10.0.0.10
```
Result: Request timed out

```
PC1> ping 192.168.10.11    ← another PC on VLAN 10 (same subnet)
```
Result: **Success** — this confirms Layer 2 is working, the fault is Layer 3.

> This is the key diagnostic observation:
> PC1 can communicate within its subnet (Layer 2 works) but cannot reach anything beyond (Layer 3 broken).
> This pattern strongly points to a gateway configuration problem.

### Step 3 — Collect show-command evidence

On PC1 click Desktop → Command Prompt:
```
PC1> ipconfig
```

Record the output:
```
IP Address:      192.168.10.10
Subnet Mask:     255.255.255.0
Default Gateway: 192.168.20.1
```

On R1:
```
R1# show ip arp
R1# show ip interface brief
```

### Step 4 — Submit to NetSage AI

Use the input format from `ai/diagnose_prompt.md`:

```
SYMPTOM:
PC1 cannot reach any remote host or its configured gateway.
PC1 can ping other hosts on the same VLAN 10 subnet successfully.

TOPOLOGY:
PC1 is connected to SW1 on Fa0/1 in VLAN 10.
R1 has subinterface Fa0/0.10 with IP 192.168.10.1/24.
R1 provides inter-VLAN routing and routing to Server1 (10.0.0.10).

DEVICE CONTEXT:
PC1 — VLAN 10 host

SHOW OUTPUT:
PC1> ipconfig
IP Address:      192.168.10.10
Subnet Mask:     255.255.255.0
Default Gateway: 192.168.20.1

ADDITIONAL NOTES:
PC2 on VLAN 20 with correct gateway 192.168.20.1 is working normally.
PC1 can ping PC2? No — different subnet, expected failure.
PC1 can ping 192.168.10.11 (same subnet host)? Yes — confirms Layer 2 is fine.
```

### Step 5 — Run Python checker

```bash
python python_checker/checker.py
```

The checker will flag:
```
[ERROR]  Gateway mismatch on PC1.
  Host IP:            192.168.10.10
  Subnet:             192.168.10.0/24
  Configured gateway: 192.168.20.1
  Problem:            192.168.20.1 is NOT within 192.168.10.0/24.
```

### Step 6 — Human review

Review both outputs (AI JSON + Python checker).
Both point to the same fault: wrong gateway on PC1.
Human decision: **Accept**

### Step 7 — Apply the fix

On PC1 → Desktop → IP Configuration:
```
Default Gateway: 192.168.10.1
```

### Step 8 — Verify the fix

```
PC1> ping 192.168.10.1    ← Success
PC1> ping 10.0.0.10       ← Success
```

Both pings succeed. NET001 is resolved.

### Step 9 — Save the fault file

Save this broken topology as:
`packet_tracer/cases/NET001_gateway_mismatch.pkt`

---

## 11. Summary — What You Have After Phase 1

| Item | Status |
|---|---|
| Baseline topology built in Packet Tracer | ✓ |
| All baseline pings verified | ✓ |
| NET001 fault introduced and documented | ✓ |
| Evidence collected (ipconfig) | ✓ |
| AI input format prepared | ✓ |
| Python checker run and output recorded | ✓ |
| Fix applied and verified | ✓ |
| Both .pkt files saved | ✓ |

---

## 12. Next Steps (Phase 2 onward)

After completing Phase 1:

1. Save NET001 fault scenario as a separate .pkt file.
2. Revert to baseline topology.
3. Introduce the next fault (NET005 — VLAN access port misconfiguration).
4. Repeat the evidence collection → AI diagnosis → checker → human review cycle.
5. Build up all 30 cases following the same workflow.

Refer to `dataset/cases.csv` for the exact fault, evidence, and expected fix for each case.

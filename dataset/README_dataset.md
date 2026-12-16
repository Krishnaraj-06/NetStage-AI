# Dataset — cases.csv

## Overview

`cases.csv` contains 30 structured network troubleshooting cases covering 8 categories.

## Distribution

| Category | Cases | IDs |
|---|---|---|
| Gateway | 4 | NET001–NET004 |
| VLAN | 4 | NET005–NET008 |
| DHCP | 4 | NET009–NET012 |
| DNS | 3 | NET013–NET015 |
| Routing | 5 | NET016–NET020 |
| ACL | 4 | NET021–NET024 |
| NAT | 3 | NET025–NET027 |
| Wireless | 3 | NET028–NET030 |
| **Total** | **30** | |

## Column Descriptions

| Column | Description |
|---|---|
| `case_id` | Unique identifier e.g. NET001 |
| `category` | Fault category |
| `severity` | Low / Medium / High / Critical |
| `symptom` | Human-readable symptom — what the user observes |
| `topology` | Brief topology context relevant to this case |
| `device_context` | Device and interface being investigated |
| `show_output` | Relevant condensed show-command output |
| `expected_fault` | The actual root cause (ground truth) |
| `osi_layer` | OSI layer the fault lives at |
| `concept` | Specific networking concept involved |
| `expected_next_command` | Best next diagnostic command |
| `expected_fix` | Correct remediation (Cisco CLI or action) |

## Design Principles

- Every case uses a different specific fault — no padding or trivial duplicates.
- The `show_output` column contains realistic condensed Cisco output, not invented values.
- The `expected_fault` column is the ground truth used to measure AI accuracy.
- The `expected_fix` column provides the correct Cisco CLI remediation for verification.

## Case Summaries

| ID | Category | Severity | Fault Summary |
|---|---|---|---|
| NET001 | Gateway | High | Wrong default gateway IP on PC1 (wrong subnet) |
| NET002 | Gateway | Medium | Missing static route to server network on R1 |
| NET003 | Gateway | Medium | Default route pointing to wrong ISP next-hop |
| NET004 | Gateway | Low | Gateway set to network address (.0) instead of router interface |
| NET005 | VLAN | High | PC ports stuck in VLAN 1 instead of VLAN 20 |
| NET006 | VLAN | High | Trunk not forming on SW1 uplink (auto mode) |
| NET007 | VLAN | Medium | VLAN 30 excluded from trunk allowed VLAN list |
| NET008 | VLAN | Medium | Inter-switch link not configured as trunk |
| NET009 | DHCP | High | ip helper-address missing — DHCP requests not forwarded |
| NET010 | DHCP | High | DHCP pool exhausted — too few addresses |
| NET011 | DHCP | Medium | Host receiving address from wrong DHCP pool |
| NET012 | DHCP | Low | DNS server not set in DHCP pool |
| NET013 | DNS | High | Missing A record for server hostname |
| NET014 | DNS | Medium | ACL blocking UDP port 53 (DNS) |
| NET015 | DNS | Low | Stale DNS A record returning wrong IP |
| NET016 | Routing | High | Missing static route to remote network on R1 |
| NET017 | Routing | High | Asymmetric routing — missing return route on R2 |
| NET018 | Routing | Medium | Default route removed — no internet access |
| NET019 | Routing | Medium | Parent physical interface shut — all subinterfaces down |
| NET020 | Routing | Low | RIP network statement missing for remote subnet |
| NET021 | ACL | High | ACL blocking HTTP (TCP 80) from VLAN 10 |
| NET022 | ACL | High | VTY transport restricted to SSH — Telnet fails |
| NET023 | ACL | Medium | ACL blocking ICMP from server network |
| NET024 | ACL | Low | New host IP not in explicit permit ACL |
| NET025 | NAT | High | NAT ACL empty — no traffic matches NAT |
| NET026 | NAT | High | NAT pool using wrong public IP range |
| NET027 | NAT | Medium | NAT inside/outside interfaces swapped |
| NET028 | Wireless | High | WPA2 PSK mismatch between AP and client |
| NET029 | Wireless | Medium | AP switch port in wrong VLAN |
| NET030 | Wireless | Low | Wireless client isolation blocking laptop-to-laptop traffic |

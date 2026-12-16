"""
NetSage AI — Python Rule Checker
=================================
Deterministic, evidence-based checks for common Cisco network configuration mistakes.

This checker is INDEPENDENT of the AI diagnosis system.
It does NOT call any LLM or external service.
All logic is plain Python using standard library only.

Usage:
    python checker.py

Or call individual check functions from test_cases.py or the dashboard.

Author: NetSage AI Project
"""

import ipaddress
import re
from typing import Optional


# ---------------------------------------------------------------------------
# Result helpers
# ---------------------------------------------------------------------------

class CheckResult:
    """
    Holds the outcome of a single deterministic check.

    Attributes:
        passed  : True if no fault was found, False if a fault was detected.
        level   : "ERROR", "WARNING", or "PASS"
        message : Human-readable explanation of the finding.
    """

    def __init__(self, passed: bool, level: str, message: str):
        self.passed = passed
        self.level = level          # "ERROR" | "WARNING" | "PASS"
        self.message = message

    def __str__(self):
        prefix = {
            "ERROR":   "[ERROR]  ",
            "WARNING": "[WARN]   ",
            "PASS":    "[PASS]   ",
        }.get(self.level, "[INFO]   ")
        return prefix + self.message


def _pass(msg: str) -> CheckResult:
    return CheckResult(passed=True, level="PASS", message=msg)


def _error(msg: str) -> CheckResult:
    return CheckResult(passed=False, level="ERROR", message=msg)


def _warn(msg: str) -> CheckResult:
    return CheckResult(passed=False, level="WARNING", message=msg)


# ---------------------------------------------------------------------------
# CHECK 1 — Duplicate IP Addresses
# ---------------------------------------------------------------------------

def check_duplicate_ips(host_list: list[dict]) -> list[CheckResult]:
    """
    Detect two or more hosts sharing the same IP address.

    Networking concept:
        Every host on an IP network must have a unique IP address.
        Duplicate IPs cause ARP conflicts — both hosts respond to the same ARP
        request, packets get delivered to the wrong host, and connectivity becomes
        intermittent for both.

    Args:
        host_list: List of dicts with keys 'name' and 'ip'.
                   Example: [{'name': 'PC1', 'ip': '192.168.10.10'}, ...]

    Returns:
        List of CheckResult objects — one per finding.
    """
    results = []
    seen = {}  # ip_address -> first host name

    for host in host_list:
        name = host.get("name", "Unknown")
        ip_str = host.get("ip", "")

        # Skip empty or placeholder entries
        if not ip_str:
            continue

        # Validate the IP string before using it
        try:
            ip = str(ipaddress.ip_address(ip_str))
        except ValueError:
            results.append(_error(
                f"Invalid IP address format for {name}: '{ip_str}'"
            ))
            continue

        if ip in seen:
            results.append(_error(
                f"Duplicate IP address detected.\n"
                f"  Host 1:  {seen[ip]}\n"
                f"  Host 2:  {name}\n"
                f"  Shared IP: {ip}\n"
                f"  Impact:  ARP conflict — packets will be delivered unreliably to both hosts."
            ))
        else:
            seen[ip] = name

    if not any(not r.passed for r in results):
        results.append(_pass("No duplicate IP addresses detected."))

    return results


# ---------------------------------------------------------------------------
# CHECK 2 — Subnet Mask Consistency
# ---------------------------------------------------------------------------

def check_subnet_mask(host_list: list[dict]) -> list[CheckResult]:
    """
    Detect hosts with subnet masks that are inconsistent with their network.

    Networking concept:
        All hosts on the same Layer 2 segment must use the same subnet mask.
        A wrong mask causes the host to miscalculate which addresses are local
        vs. remote, leading it to ARP for addresses it should route — or route
        addresses it should ARP for.

    Args:
        host_list: List of dicts with keys 'name', 'ip', 'mask', 'expected_mask'.
                   'expected_mask' is the correct mask for that segment.

    Returns:
        List of CheckResult objects.
    """
    results = []

    for host in host_list:
        name = host.get("name", "Unknown")
        ip_str = host.get("ip", "")
        mask_str = host.get("mask", "")
        expected_str = host.get("expected_mask", "")

        if not all([ip_str, mask_str, expected_str]):
            continue

        try:
            # Normalise both masks to prefix length for comparison
            configured = ipaddress.ip_network(f"{ip_str}/{mask_str}", strict=False)
            expected = ipaddress.ip_network(f"{ip_str}/{expected_str}", strict=False)
        except ValueError as e:
            results.append(_error(f"Cannot parse mask for {name}: {e}"))
            continue

        if configured.prefixlen != expected.prefixlen:
            results.append(_error(
                f"Subnet mask mismatch on {name}.\n"
                f"  IP Address:      {ip_str}\n"
                f"  Configured mask: {mask_str} (/{configured.prefixlen})\n"
                f"  Expected mask:   {expected_str} (/{expected.prefixlen})\n"
                f"  Impact:  Host will misidentify local vs. remote addresses."
            ))
        else:
            results.append(_pass(
                f"Subnet mask correct on {name}: {mask_str}"
            ))

    return results


# ---------------------------------------------------------------------------
# CHECK 3 — Gateway Mismatch
# ---------------------------------------------------------------------------

def check_gateway(host_list: list[dict]) -> list[CheckResult]:
    """
    Detect a default gateway that does not belong to the host's subnet.

    Networking concept:
        The default gateway must be an IP address on the same subnet as the host.
        A gateway in a different subnet cannot be reached at Layer 2 (no ARP
        resolution is possible), so the host cannot forward packets off-subnet.

    Args:
        host_list: List of dicts with keys 'name', 'ip', 'mask', 'gateway'.

    Returns:
        List of CheckResult objects.
    """
    results = []

    for host in host_list:
        name = host.get("name", "Unknown")
        ip_str = host.get("ip", "")
        mask_str = host.get("mask", "")
        gw_str = host.get("gateway", "")

        if not all([ip_str, mask_str, gw_str]):
            continue

        try:
            network = ipaddress.ip_network(f"{ip_str}/{mask_str}", strict=False)
            gateway = ipaddress.ip_address(gw_str)
        except ValueError as e:
            results.append(_error(f"Cannot parse IP/mask/gateway for {name}: {e}"))
            continue

        # A gateway is invalid if it is outside the subnet, OR if it equals
        # the network address (.0) or the broadcast address (.255), as those
        # are not assignable to a router interface.
        is_outside_subnet = gateway not in network
        is_network_address = (gateway == network.network_address)
        is_broadcast_address = (gateway == network.broadcast_address)

        if is_outside_subnet or is_network_address or is_broadcast_address:
            if is_network_address:
                problem = f"{gw_str} is the network address — not a valid host/router address."
            elif is_broadcast_address:
                problem = f"{gw_str} is the broadcast address — not a valid host/router address."
            else:
                problem = f"{gw_str} is NOT within {network}."

            results.append(_error(
                f"Gateway mismatch on {name}.\n"
                f"  Host IP:            {ip_str}\n"
                f"  Subnet:             {network}\n"
                f"  Configured gateway: {gw_str}\n"
                f"  Problem:            {problem}\n"
                f"  Expected:           Gateway must be a valid host address inside {network}.\n"
                f"  Impact:             Host cannot reach any off-subnet destination."
            ))
        else:
            results.append(_pass(
                f"Gateway valid on {name}: {gw_str} is within {network}."
            ))

    return results


# ---------------------------------------------------------------------------
# CHECK 4 — Interface Status
# ---------------------------------------------------------------------------

def check_interface_status(interface_list: list[dict]) -> list[CheckResult]:
    """
    Detect interfaces that are administratively down or have a line protocol failure.

    Networking concept:
        An interface that is 'administratively down' has been explicitly shut down
        with the 'shutdown' command. No traffic can pass through it.
        An interface that is 'up / down' (line protocol down) usually indicates a
        physical or encapsulation issue.

    Args:
        interface_list: List of dicts with keys:
            'device'   : Router or switch name
            'interface': Interface name e.g. 'GigabitEthernet0/0'
            'status'   : 'up', 'administratively down', 'down'
            'protocol' : 'up', 'down'

    Returns:
        List of CheckResult objects.
    """
    results = []

    for iface in interface_list:
        device = iface.get("device", "Unknown")
        name = iface.get("interface", "Unknown")
        status = iface.get("status", "").lower()
        protocol = iface.get("protocol", "").lower()

        if "administratively down" in status:
            results.append(_error(
                f"Interface is administratively down.\n"
                f"  Device:    {device}\n"
                f"  Interface: {name}\n"
                f"  Status:    {status} / {protocol}\n"
                f"  Fix:       {device}(config-if)# no shutdown"
            ))
        elif status == "down" and protocol == "down":
            results.append(_warn(
                f"Interface is down (possible physical/encapsulation issue).\n"
                f"  Device:    {device}\n"
                f"  Interface: {name}\n"
                f"  Status:    {status} / {protocol}\n"
                f"  Next step: Check cable, SFP, or encapsulation configuration."
            ))
        elif status == "up" and protocol == "down":
            results.append(_warn(
                f"Interface is up but line protocol is down (Layer 2 issue).\n"
                f"  Device:    {device}\n"
                f"  Interface: {name}\n"
                f"  Status:    {status} / {protocol}\n"
                f"  Next step: Check encapsulation, keepalives, or remote end config."
            ))
        elif status == "up" and protocol == "up":
            results.append(_pass(
                f"{device} {name}: up / up — OK."
            ))
        else:
            results.append(_warn(
                f"Unrecognized interface state for {device} {name}: "
                f"'{status or 'empty'}' / '{protocol or 'empty'}'."
            ))

    return results


# ---------------------------------------------------------------------------
# CHECK 5 — Missing VLAN
# ---------------------------------------------------------------------------

def check_vlan(
    required_vlans: list[int],
    vlan_database: list[int],
    device: str = "Switch"
) -> list[CheckResult]:
    """
    Detect VLANs that are referenced in port configuration but missing from VLAN database.

    Networking concept:
        A switchport can be assigned to a VLAN ID, but if that VLAN does not exist
        in the VLAN database ('show vlan brief'), traffic on that port will be dropped.
        VLANs must be explicitly created before being assigned to ports.

    Args:
        required_vlans : List of VLAN IDs that should exist (from port configs).
        vlan_database  : List of VLAN IDs present in 'show vlan brief' output.
        device         : Name of the switch being checked.

    Returns:
        List of CheckResult objects.
    """
    results = []
    vlan_set = set(vlan_database)

    for vlan_id in required_vlans:
        if vlan_id not in vlan_set:
            results.append(_error(
                f"VLAN missing from VLAN database on {device}.\n"
                f"  VLAN ID:  {vlan_id}\n"
                f"  Problem:  VLAN {vlan_id} is assigned to a port but does not exist.\n"
                f"  Fix:      {device}(config)# vlan {vlan_id}\n"
                f"            {device}(config-vlan)# name VLAN{vlan_id}"
            ))
        else:
            results.append(_pass(
                f"VLAN {vlan_id} exists in VLAN database on {device}."
            ))

    return results


# ---------------------------------------------------------------------------
# CHECK 6 — Missing Routes
# ---------------------------------------------------------------------------

def check_routes(
    destination_networks: list[str],
    routing_table: list[str],
    device: str = "Router"
) -> list[CheckResult]:
    """
    Detect destination networks that have no matching route in the routing table.

    Networking concept:
        A router can only forward a packet if it has a route to the destination
        network (or a default route). If no match exists, the packet is dropped
        and an 'ICMP Destination Unreachable' is returned to the source.

    Args:
        destination_networks : List of networks the device must be able to reach,
                               as CIDR strings e.g. ['10.0.0.0/24', '172.16.0.0/16'].
        routing_table        : List of network prefixes present in 'show ip route',
                               as CIDR strings. Include '0.0.0.0/0' for default route.
        device               : Name of the router being checked.

    Returns:
        List of CheckResult objects.
    """
    results = []

    # Parse routing table into network objects for prefix-match checking
    parsed_routes = []
    for route_str in routing_table:
        try:
            parsed_routes.append(ipaddress.ip_network(route_str.strip(), strict=False))
        except ValueError:
            pass  # Skip unparseable entries silently

    for dest_str in destination_networks:
        try:
            dest_net = ipaddress.ip_network(dest_str.strip(), strict=False)
        except ValueError:
            results.append(_error(
                f"Invalid destination network format: '{dest_str}'"
            ))
            continue

        # Check for exact match or a supernet (longest prefix match simulation)
        matched = any(
            dest_net.subnet_of(route) or dest_net == route
            for route in parsed_routes
        )

        if not matched:
            results.append(_error(
                f"No route to destination network on {device}.\n"
                f"  Destination: {dest_str}\n"
                f"  Problem:     {device} has no matching route — packets will be dropped.\n"
                f"  Fix:         Add a static route: ip route {dest_net.network_address} "
                f"{dest_net.netmask} <next-hop-ip>\n"
                f"               Or ensure the routing protocol advertises this network."
            ))
        else:
            results.append(_pass(
                f"Route to {dest_str} found in {device} routing table."
            ))

    return results


# ---------------------------------------------------------------------------
# Runner — run all checks against a structured input dict
# ---------------------------------------------------------------------------

def run_all_checks(config: dict) -> dict:
    """
    Run all six checks against a structured configuration input.

    This is the main entry point used by the dashboard and CLI.

    Args:
        config: Dictionary with optional keys:
            'hosts'         : for check_duplicate_ips, check_subnet_mask, check_gateway
            'interfaces'    : for check_interface_status
            'required_vlans': for check_vlan
            'vlan_database' : for check_vlan
            'vlan_device'   : for check_vlan
            'dest_networks' : for check_routes
            'routing_table' : for check_routes
            'route_device'  : for check_routes

    Returns:
        Dictionary with check names as keys and lists of CheckResult as values.
        Also includes 'summary' with total pass/warn/error counts.
    """
    results = {}

    hosts = config.get("hosts", [])

    # Run each check
    results["duplicate_ips"]    = check_duplicate_ips(hosts)
    results["subnet_mask"]      = check_subnet_mask(hosts)
    results["gateway"]          = check_gateway(hosts)
    results["interface_status"] = check_interface_status(config.get("interfaces", []))
    results["vlan"]             = check_vlan(
        config.get("required_vlans", []),
        config.get("vlan_database", []),
        config.get("vlan_device", "Switch")
    )
    results["routes"]           = check_routes(
        config.get("dest_networks", []),
        config.get("routing_table", []),
        config.get("route_device", "Router")
    )

    # Build summary
    total_pass = total_warn = total_error = 0
    for check_results in results.values():
        for r in check_results:
            if r.level == "PASS":
                total_pass += 1
            elif r.level == "WARNING":
                total_warn += 1
            elif r.level == "ERROR":
                total_error += 1

    results["summary"] = {
        "pass": total_pass,
        "warnings": total_warn,
        "errors": total_error,
        "total": total_pass + total_warn + total_error,
    }

    return results


def print_results(results: dict) -> None:
    """
    Pretty-print all check results to the terminal.
    """
    DIVIDER = "-" * 60

    print("\n" + "=" * 60)
    print("  NetSage AI — Python Rule Checker")
    print("=" * 60)

    check_labels = {
        "duplicate_ips":    "CHECK 1: Duplicate IP Addresses",
        "subnet_mask":      "CHECK 2: Subnet Mask Consistency",
        "gateway":          "CHECK 3: Gateway Mismatch",
        "interface_status": "CHECK 4: Interface Status",
        "vlan":             "CHECK 5: Missing VLANs",
        "routes":           "CHECK 6: Missing Routes",
    }

    for key, label in check_labels.items():
        if key not in results:
            continue
        print(f"\n{DIVIDER}")
        print(f"  {label}")
        print(DIVIDER)
        for r in results[key]:
            print(str(r))

    summary = results.get("summary", {})
    print("\n" + "=" * 60)
    print("  SUMMARY")
    print("=" * 60)
    print(f"  PASS     : {summary.get('pass', 0)}")
    print(f"  WARNINGS : {summary.get('warnings', 0)}")
    print(f"  ERRORS   : {summary.get('errors', 0)}")
    print(f"  TOTAL    : {summary.get('total', 0)}")

    if summary.get("errors", 0) == 0 and summary.get("warnings", 0) == 0:
        print("\n  All checks passed. No configuration faults detected.")
    elif summary.get("errors", 0) > 0:
        print(f"\n  {summary['errors']} error(s) found. Review before applying any fix.")
    else:
        print(f"\n  {summary['warnings']} warning(s) found. Investigate before proceeding.")

    print("=" * 60 + "\n")


# ---------------------------------------------------------------------------
# Demo run — NET001 scenario (Gateway mismatch)
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    """
    Demo run using the NET001 Gateway Mismatch scenario.

    This is the first case in the dataset.

    Symptom: PC1 cannot reach any remote host.
             Configured gateway 192.168.20.1 does not belong to PC1's subnet.
    """

    print("Running demo case: NET001 — Gateway Mismatch")

    demo_config = {
        # Hosts on the network with their IP, mask, and configured gateway
        "hosts": [
            {
                "name": "PC1",
                "ip": "192.168.10.10",
                "mask": "255.255.255.0",
                "expected_mask": "255.255.255.0",
                "gateway": "192.168.20.1",   # WRONG — should be 192.168.10.1
            },
            {
                "name": "PC2",
                "ip": "192.168.10.11",
                "mask": "255.255.255.0",
                "expected_mask": "255.255.255.0",
                "gateway": "192.168.10.1",   # Correct
            },
        ],

        # Router interfaces
        "interfaces": [
            {
                "device": "R1",
                "interface": "FastEthernet0/0.10",
                "status": "up",
                "protocol": "up",
            },
            {
                "device": "R1",
                "interface": "FastEthernet0/0.20",
                "status": "up",
                "protocol": "up",
            },
        ],

        # VLANs that should exist
        "required_vlans": [10, 20, 30],
        "vlan_database": [1, 10, 20, 30],
        "vlan_device": "SW1",

        # Networks R1 must have routes to
        "dest_networks": ["10.0.0.0/24", "192.168.10.0/24"],
        "routing_table": [
            "192.168.10.0/24",
            "192.168.20.0/24",
            "10.0.0.0/24",
        ],
        "route_device": "R1",
    }

    results = run_all_checks(demo_config)
    print_results(results)

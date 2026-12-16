"""
NetSage AI — Python Rule Checker Unit Tests
============================================
Tests every check function with both passing and failing inputs.

Run with:
    python test_cases.py

Each test prints PASS or FAIL. No external framework needed.
"""

import sys
import os

# Allow import from the same directory
sys.path.insert(0, os.path.dirname(__file__))

from checker import (
    check_duplicate_ips,
    check_subnet_mask,
    check_gateway,
    check_interface_status,
    check_vlan,
    check_routes,
)

# ---------------------------------------------------------------------------
# Simple test runner
# ---------------------------------------------------------------------------

_pass_count = 0
_fail_count = 0


def assert_true(condition: bool, test_name: str, detail: str = ""):
    global _pass_count, _fail_count
    if condition:
        print(f"  PASS  {test_name}")
        _pass_count += 1
    else:
        print(f"  FAIL  {test_name}")
        if detail:
            print(f"        Detail: {detail}")
        _fail_count += 1


def section(title: str):
    print(f"\n{'='*55}")
    print(f"  {title}")
    print(f"{'='*55}")


# ---------------------------------------------------------------------------
# Tests: check_duplicate_ips
# ---------------------------------------------------------------------------

section("CHECK 1 — Duplicate IP Addresses")

# Test 1a: No duplicates — should pass
results = check_duplicate_ips([
    {"name": "PC1", "ip": "192.168.10.10"},
    {"name": "PC2", "ip": "192.168.10.11"},
    {"name": "PC3", "ip": "192.168.10.12"},
])
assert_true(
    all(r.passed for r in results),
    "No duplicates → all PASS",
)

# Test 1b: Duplicate IP — should produce ERROR
results = check_duplicate_ips([
    {"name": "PC1", "ip": "192.168.10.10"},
    {"name": "PC2", "ip": "192.168.10.10"},  # duplicate
])
errors = [r for r in results if r.level == "ERROR"]
assert_true(
    len(errors) >= 1,
    "Duplicate IP → ERROR produced",
)
assert_true(
    "PC1" in errors[0].message or "PC2" in errors[0].message,
    "Error message names the conflicting hosts",
)

# Test 1c: Invalid IP format — should produce ERROR
results = check_duplicate_ips([
    {"name": "PC_Bad", "ip": "999.999.999.999"},
])
errors = [r for r in results if r.level == "ERROR"]
assert_true(len(errors) >= 1, "Invalid IP format → ERROR produced")

# Test 1d: Three hosts, one duplicate — only the duplicate flagged
results = check_duplicate_ips([
    {"name": "PC1", "ip": "10.0.0.1"},
    {"name": "PC2", "ip": "10.0.0.2"},
    {"name": "PC3", "ip": "10.0.0.1"},  # duplicate of PC1
])
errors = [r for r in results if r.level == "ERROR"]
assert_true(len(errors) == 1, "One duplicate pair → exactly one ERROR")

# ---------------------------------------------------------------------------
# Tests: check_subnet_mask
# ---------------------------------------------------------------------------

section("CHECK 2 — Subnet Mask Consistency")

# Test 2a: Correct mask — should pass
results = check_subnet_mask([
    {"name": "PC1", "ip": "192.168.10.10", "mask": "255.255.255.0", "expected_mask": "255.255.255.0"},
])
assert_true(all(r.passed for r in results), "Correct mask → PASS")

# Test 2b: Wrong mask — should produce ERROR
results = check_subnet_mask([
    {
        "name": "PC1",
        "ip": "192.168.10.10",
        "mask": "255.255.0.0",           # /16 — wrong
        "expected_mask": "255.255.255.0", # /24 — expected
    },
])
errors = [r for r in results if r.level == "ERROR"]
assert_true(len(errors) == 1, "Wrong mask → ERROR produced")
assert_true("/16" in errors[0].message, "Error message shows configured prefix length")
assert_true("/24" in errors[0].message, "Error message shows expected prefix length")

# Test 2c: Mixed — one correct, one wrong
results = check_subnet_mask([
    {"name": "PC1", "ip": "10.0.0.1", "mask": "255.255.255.0", "expected_mask": "255.255.255.0"},
    {"name": "PC2", "ip": "10.0.0.2", "mask": "255.0.0.0",     "expected_mask": "255.255.255.0"},
])
errors = [r for r in results if r.level == "ERROR"]
passes = [r for r in results if r.level == "PASS"]
assert_true(len(errors) == 1 and len(passes) == 1, "One correct + one wrong mask → one PASS + one ERROR")

# ---------------------------------------------------------------------------
# Tests: check_gateway
# ---------------------------------------------------------------------------

section("CHECK 3 — Gateway Mismatch")

# Test 3a: Correct gateway — should pass
results = check_gateway([
    {"name": "PC1", "ip": "192.168.10.10", "mask": "255.255.255.0", "gateway": "192.168.10.1"},
])
assert_true(all(r.passed for r in results), "Correct gateway → PASS")

# Test 3b: Gateway outside subnet — should produce ERROR (NET001 scenario)
results = check_gateway([
    {"name": "PC1", "ip": "192.168.10.10", "mask": "255.255.255.0", "gateway": "192.168.20.1"},
])
errors = [r for r in results if r.level == "ERROR"]
assert_true(len(errors) == 1, "Gateway outside subnet → ERROR produced")
assert_true("192.168.20.1" in errors[0].message, "Error message contains the bad gateway IP")
assert_true("192.168.10.0/24" in errors[0].message, "Error message names the correct subnet")

# Test 3c: Gateway is network address (.0) — NET004 scenario
results = check_gateway([
    {"name": "Laptop1", "ip": "172.16.30.55", "mask": "255.255.255.0", "gateway": "172.16.30.0"},
])
errors = [r for r in results if r.level == "ERROR"]
assert_true(len(errors) == 1, "Gateway set to network address → ERROR produced")

# Test 3d: Multiple hosts — only the bad one flagged
results = check_gateway([
    {"name": "PC1", "ip": "192.168.10.10", "mask": "255.255.255.0", "gateway": "192.168.20.1"},  # bad
    {"name": "PC2", "ip": "192.168.10.11", "mask": "255.255.255.0", "gateway": "192.168.10.1"},  # good
])
errors = [r for r in results if r.level == "ERROR"]
passes = [r for r in results if r.level == "PASS"]
assert_true(len(errors) == 1 and len(passes) == 1, "One bad gateway + one good → one ERROR + one PASS")

# ---------------------------------------------------------------------------
# Tests: check_interface_status
# ---------------------------------------------------------------------------

section("CHECK 4 — Interface Status")

# Test 4a: All interfaces up
results = check_interface_status([
    {"device": "R1", "interface": "Fa0/0", "status": "up", "protocol": "up"},
    {"device": "R1", "interface": "Fa0/1", "status": "up", "protocol": "up"},
])
assert_true(all(r.passed for r in results), "All interfaces up → all PASS")

# Test 4b: Administratively down — should produce ERROR (NET019 scenario)
results = check_interface_status([
    {"device": "R1", "interface": "Fa0/0", "status": "administratively down", "protocol": "down"},
])
errors = [r for r in results if r.level == "ERROR"]
assert_true(len(errors) == 1, "Admin down → ERROR produced")
assert_true("no shutdown" in errors[0].message, "Error message suggests 'no shutdown' fix")

# Test 4c: Up/down (line protocol issue) — should produce WARNING
results = check_interface_status([
    {"device": "R1", "interface": "Se0/0", "status": "up", "protocol": "down"},
])
warnings = [r for r in results if r.level == "WARNING"]
assert_true(len(warnings) == 1, "Up/down → WARNING produced")

# Test 4d: Down/down (hardware/cable issue) — should produce WARNING
results = check_interface_status([
    {"device": "SW1", "interface": "Gi0/1", "status": "down", "protocol": "down"},
])
warnings = [r for r in results if r.level == "WARNING"]
assert_true(len(warnings) == 1, "Down/down → WARNING produced")

# ---------------------------------------------------------------------------
# Tests: check_vlan
# ---------------------------------------------------------------------------

section("CHECK 5 — Missing VLANs")

# Test 5a: All VLANs present
results = check_vlan([10, 20, 30], [1, 10, 20, 30], "SW1")
assert_true(all(r.passed for r in results), "All VLANs present → all PASS")

# Test 5b: VLAN 30 missing — NET007 / NET005 scenario
results = check_vlan([10, 20, 30], [1, 10, 20], "SW1")
errors = [r for r in results if r.level == "ERROR"]
assert_true(len(errors) == 1, "One missing VLAN → one ERROR")
assert_true("30" in errors[0].message, "Error message names missing VLAN ID")
assert_true("vlan 30" in errors[0].message.lower(), "Error message includes 'vlan 30' fix command")

# Test 5c: Multiple missing VLANs
results = check_vlan([10, 20, 30, 40], [1, 10], "SW2")
errors = [r for r in results if r.level == "ERROR"]
assert_true(len(errors) == 3, "Three missing VLANs → three ERRORs")

# Test 5d: Empty VLAN database (all VLANs missing)
results = check_vlan([10], [], "SW3")
errors = [r for r in results if r.level == "ERROR"]
assert_true(len(errors) == 1, "Empty VLAN DB → ERROR for required VLAN")

# ---------------------------------------------------------------------------
# Tests: check_routes
# ---------------------------------------------------------------------------

section("CHECK 6 — Missing Routes")

# Test 6a: All routes present
results = check_routes(
    ["192.168.10.0/24", "10.0.0.0/24"],
    ["192.168.10.0/24", "192.168.20.0/24", "10.0.0.0/24"],
    "R1"
)
assert_true(all(r.passed for r in results), "All routes present → all PASS")

# Test 6b: Default route covers everything
results = check_routes(
    ["192.168.10.0/24", "10.0.0.0/8"],
    ["0.0.0.0/0"],  # default route
    "R1"
)
assert_true(all(r.passed for r in results), "Default route present → all destinations covered")

# Test 6c: Missing route to server network — NET016 scenario
results = check_routes(
    ["192.168.50.0/24"],
    ["192.168.10.0/24", "10.1.1.0/30"],  # no route to 192.168.50.0
    "R1"
)
errors = [r for r in results if r.level == "ERROR"]
assert_true(len(errors) == 1, "Missing route → ERROR produced")
assert_true("192.168.50.0" in errors[0].message, "Error message names the missing destination")

# Test 6d: Missing return route — NET017 scenario (asymmetric)
results = check_routes(
    ["192.168.10.0/24"],  # R2 needs a return route to VLAN 10
    ["192.168.50.0/24", "10.1.1.0/30"],  # R2 routing table — no return route
    "R2"
)
errors = [r for r in results if r.level == "ERROR"]
assert_true(len(errors) == 1, "Missing return route on R2 → ERROR produced")

# Test 6e: Empty routing table
results = check_routes(
    ["10.0.0.0/24"],
    [],  # no routes at all
    "R1"
)
errors = [r for r in results if r.level == "ERROR"]
assert_true(len(errors) == 1, "Empty routing table → ERROR produced")

# ---------------------------------------------------------------------------
# Final summary
# ---------------------------------------------------------------------------

print(f"\n{'='*55}")
print(f"  TEST SUMMARY")
print(f"{'='*55}")
print(f"  PASSED : {_pass_count}")
print(f"  FAILED : {_fail_count}")
print(f"  TOTAL  : {_pass_count + _fail_count}")

if _fail_count == 0:
    print("\n  All tests passed. Checker functions are working correctly.")
else:
    print(f"\n  {_fail_count} test(s) failed. Review the checker logic above.")

print("=" * 55)
sys.exit(0 if _fail_count == 0 else 1)

"""Pytest suite for the deterministic Python network rule checker."""

from python_checker.checker import (
    check_duplicate_ips,
    check_gateway,
    check_interface_status,
    check_routes,
    check_subnet_mask,
    check_vlan,
    run_all_checks,
)


def test_duplicate_ips_detects_conflict_and_invalid():
    clean = check_duplicate_ips([
        {"name": "PC1", "ip": "192.168.10.10"},
        {"name": "PC2", "ip": "192.168.10.11"},
    ])
    assert all(r.passed for r in clean)

    dup = check_duplicate_ips([
        {"name": "PC1", "ip": "10.0.0.1"},
        {"name": "PC2", "ip": "10.0.0.1"},
    ])
    assert any(r.level == "ERROR" and "PC1" in r.message for r in dup)

    bad = check_duplicate_ips([{"name": "PC_Bad", "ip": "999.999.1.1"}])
    assert any(r.level == "ERROR" for r in bad)


def test_subnet_mask_validation():
    res = check_subnet_mask([
        {"name": "PC1", "ip": "192.168.10.10", "mask": "255.255.0.0", "expected_mask": "255.255.255.0"},
        {"name": "PC2", "ip": "192.168.10.11", "mask": "255.255.255.0", "expected_mask": "255.255.255.0"},
    ])
    errors = [r for r in res if r.level == "ERROR"]
    passes = [r for r in res if r.level == "PASS"]
    assert len(errors) == 1
    assert len(passes) == 1
    assert "/16" in errors[0].message and "/24" in errors[0].message


def test_gateway_checks_subnet_network_and_broadcast():
    res = check_gateway([
        {"name": "PC1", "ip": "192.168.10.10", "mask": "255.255.255.0", "gateway": "192.168.20.1"},
        {"name": "PC2", "ip": "192.168.10.11", "mask": "255.255.255.0", "gateway": "192.168.10.0"},
        {"name": "PC3", "ip": "192.168.10.12", "mask": "255.255.255.0", "gateway": "192.168.10.255"},
        {"name": "PC4", "ip": "192.168.10.13", "mask": "255.255.255.0", "gateway": "192.168.10.1"},
    ])
    assert len([r for r in res if r.level == "ERROR"]) == 3
    assert len([r for r in res if r.level == "PASS"]) == 1


def test_interface_status_handles_unknown_state():
    res = check_interface_status([
        {"device": "R1", "interface": "Fa0/0", "status": "up", "protocol": "up"},
        {"device": "R1", "interface": "Fa0/1", "status": "administratively down", "protocol": "down"},
        {"device": "R1", "interface": "Se0/0", "status": "up", "protocol": "down"},
        {"device": "SW1", "interface": "Gi0/1", "status": "", "protocol": ""},
    ])
    assert [r.level for r in res] == ["PASS", "ERROR", "WARNING", "WARNING"]


def test_vlan_and_routes_and_runner():
    vlan_res = check_vlan([10, 20, 30], [1, 10, 20], "SW1")
    assert len([r for r in vlan_res if r.level == "ERROR"]) == 1

    route_res = check_routes(["192.168.50.0/24"], ["192.168.10.0/24"], "R1")
    assert len([r for r in route_res if r.level == "ERROR"]) == 1

    default_res = check_routes(["192.168.50.0/24"], ["0.0.0.0/0"], "R1")
    assert all(r.passed for r in default_res)

    summary = run_all_checks({
        "hosts": [{"name": "PC1", "ip": "192.168.10.10", "mask": "255.255.255.0", "gateway": "192.168.20.1"}],
        "interfaces": [{"device": "R1", "interface": "Gi0/0", "status": "up", "protocol": "up"}],
        "required_vlans": [10],
        "vlan_database": [1, 10],
        "dest_networks": ["10.0.0.0/24"],
        "routing_table": ["10.0.0.0/24"],
    })["summary"]
    assert summary["errors"] == 1
    assert summary["total"] >= 4

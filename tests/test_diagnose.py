"""Pytest suite for ai/diagnose.py helper logic (no external API calls)."""

import pytest

from ai.diagnose import (
    build_user_message,
    confidence_level,
    load_case,
    load_system_prompt,
    parse_ai_response,
)


def test_load_system_prompt_extracts_non_empty_prompt():
    prompt = load_system_prompt()
    assert len(prompt) > 50
    assert "json" in prompt.lower()


def test_load_case_returns_expected_fields():
    case = load_case("NET001")
    assert case["case_id"] == "NET001"
    assert "category" in case
    assert "show_output" in case


def test_load_case_unknown_exits():
    with pytest.raises(SystemExit):
        load_case("NONEXISTENT_999")


def test_build_user_message_formats_all_sections():
    msg = build_user_message("No ping", "PC1-R1", "R1", "up/up", notes="Check ARP")
    assert "SYMPTOM:\nNo ping" in msg
    assert "TOPOLOGY:\nPC1-R1" in msg
    assert "DEVICE CONTEXT:\nR1" in msg
    assert "SHOW OUTPUT:\nup/up" in msg
    assert "ADDITIONAL NOTES:\nCheck ARP" in msg


def test_parse_ai_response_strips_markdown_fence_and_clamps_confidence():
    raw = """```json
    {
      "root_cause": "Wrong gateway",
      "confidence": 1.4,
      "evidence": ["Gateway outside subnet"],
      "osi_layer": "Layer 3",
      "next_command": "ipconfig /all",
      "fix_steps": ["Set gateway to 192.168.10.1"]
    }
    ```"""
    parsed = parse_ai_response(raw)
    assert parsed["root_cause"] == "Wrong gateway"
    assert parsed["confidence"] == 1.0


def test_parse_ai_response_handles_invalid_json_and_non_dict():
    bad_json = parse_ai_response("not valid json")
    assert "parse_error" in bad_json

    non_dict = parse_ai_response("[1, 2, 3]")
    assert "parse_error" in non_dict


def test_confidence_level_mapping():
    assert confidence_level(0.92) == "Confirmed"
    assert confidence_level(0.65) == "Likely"
    assert confidence_level(0.30) == "Insufficient"
    assert confidence_level("bad") == "Unknown"

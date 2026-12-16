"""
NetSage AI — Diagnosis CLI
===========================
Command-line tool for submitting network evidence to the AI diagnosis system
and saving the structured JSON output to ai/outputs/.

This script does three things:
  1. Loads the case definition from dataset/cases.csv (for context).
  2. Formats the evidence into the exact input structure required by
     ai/diagnose_prompt.md.
  3. Calls the AI (OpenAI API or a local Ollama model) and saves the
     structured JSON response to ai/outputs/<case_id>_output.json.

Usage examples:
    # Interactive mode — type/paste evidence at the prompts
    python ai/diagnose.py --case NET003

    # Non-interactive mode — evidence supplied in a text file
    python ai/diagnose.py --case NET003 --evidence-file evidence/NET003.txt

    # Dry-run — print the formatted prompt without calling the AI
    python ai/diagnose.py --case NET003 --dry-run

    # Use a local Ollama model instead of OpenAI
    python ai/diagnose.py --case NET003 --provider ollama --model llama3

Prerequisites:
    pip install openai          # for OpenAI provider (default)
    # OR
    pip install ollama          # for local Ollama provider
    # AND
    pip install pandas

Environment variable for OpenAI:
    set OPENAI_API_KEY=sk-...   (Windows)
    export OPENAI_API_KEY=sk-... (Linux/macOS)
"""

import argparse
import json
import os
import pathlib
import sys
import textwrap
from datetime import datetime

import pandas as pd

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

BASE        = pathlib.Path(__file__).parent.parent   # NetSage-AI/
CASES_CSV   = BASE / "dataset" / "cases.csv"
PROMPT_FILE = BASE / "ai" / "diagnose_prompt.md"
OUTPUTS_DIR = BASE / "ai" / "outputs"
OUTPUTS_DIR.mkdir(exist_ok=True)

# ---------------------------------------------------------------------------
# Load the master system prompt from diagnose_prompt.md
# The system prompt lives between the ```...``` fences in the SYSTEM PROMPT
# section.  We extract that block so we send only the prompt text, not the
# surrounding documentation.
# ---------------------------------------------------------------------------

def load_system_prompt() -> str:
    """Extract the system prompt block from ai/diagnose_prompt.md."""
    if not PROMPT_FILE.exists():
        sys.exit(f"ERROR: {PROMPT_FILE} not found. Cannot proceed without the system prompt.")

    with open(PROMPT_FILE, encoding="utf-8") as f:
        content = f.read()

    # The prompt is wrapped in a ``` code fence under "## SYSTEM PROMPT"
    marker = "## SYSTEM PROMPT"
    if marker not in content:
        # Fall back to using the entire file as the system prompt
        return content.strip()

    section = content.split(marker, 1)[1]
    # Find the first ```...``` block
    start = section.find("```")
    if start == -1:
        return section.strip()
    end = section.find("```", start + 3)
    if end == -1:
        return section[start + 3:].strip()
    return section[start + 3 : end].strip()


# ---------------------------------------------------------------------------
# Load case from CSV
# ---------------------------------------------------------------------------

def load_case(case_id: str) -> dict:
    """Return the dataset row for case_id as a plain dict."""
    if not CASES_CSV.exists():
        sys.exit(f"ERROR: {CASES_CSV} not found.")

    df = pd.read_csv(CASES_CSV)
    row = df[df["case_id"] == case_id]

    if row.empty:
        available = ", ".join(sorted(df["case_id"].tolist()))
        sys.exit(
            f"ERROR: Case '{case_id}' not found in dataset.\n"
            f"Available cases: {available}"
        )

    return row.iloc[0].to_dict()


# ---------------------------------------------------------------------------
# Build the user message in the format required by diagnose_prompt.md
# ---------------------------------------------------------------------------

def build_user_message(
    symptom: str,
    topology: str,
    device_context: str,
    show_output: str,
    notes: str = "",
) -> str:
    """
    Format the evidence into the structured input block defined in
    ai/diagnose_prompt.md section "INPUT FORMAT".
    """
    parts = [
        f"SYMPTOM:\n{symptom.strip()}",
        f"TOPOLOGY:\n{topology.strip()}",
        f"DEVICE CONTEXT:\n{device_context.strip()}",
        f"SHOW OUTPUT:\n{show_output.strip()}",
    ]
    if notes.strip():
        parts.append(f"ADDITIONAL NOTES:\n{notes.strip()}")
    return "\n\n".join(parts)


# ---------------------------------------------------------------------------
# Interactive evidence collection
# ---------------------------------------------------------------------------

def collect_evidence_interactively(case: dict) -> dict:
    """
    Prompt the user to enter or override evidence fields.
    Pre-fills values from the dataset row so the user only needs to
    paste the real show-command output.
    """
    print("\n" + "=" * 60)
    print(f"  NetSage AI — Evidence Input for {case['case_id']}")
    print("=" * 60)
    print(f"  Category : {case['category']}")
    print(f"  Severity : {case['severity']}")
    print(f"  Concept  : {case['concept']}")
    print("=" * 60)
    print()
    print("Press ENTER to accept the pre-filled value from the dataset.")
    print("Type your own value and press ENTER to override it.")
    print("For multi-line fields (show output) type END on a new line to finish.")
    print()

    def prompt_single(label: str, default: str) -> str:
        print(f"--- {label} ---")
        if default:
            print(f"[Default]: {default[:120]}{'...' if len(default) > 120 else ''}")
        val = input("> ").strip()
        return val if val else default

    def prompt_multiline(label: str, default: str) -> str:
        print(f"--- {label} ---")
        print("(Paste output, then type END on a new line, or press ENTER to use dataset default)")
        if default:
            preview = default[:200] + ("..." if len(default) > 200 else "")
            print(f"[Default preview]:\n{preview}")
        first = input("> ").strip()
        if first == "":
            return default
        if first.upper() == "END":
            return default
        lines = [first]
        while True:
            line = input()
            if line.strip().upper() == "END":
                break
            lines.append(line)
        return "\n".join(lines)

    symptom        = prompt_single("SYMPTOM", case["symptom"])
    topology       = prompt_single("TOPOLOGY", case["topology"])
    device_context = prompt_single("DEVICE CONTEXT", case["device_context"])
    show_output    = prompt_multiline("SHOW OUTPUT", case["show_output"])
    notes          = prompt_single("ADDITIONAL NOTES (optional)", "")

    return {
        "symptom":        symptom,
        "topology":       topology,
        "device_context": device_context,
        "show_output":    show_output,
        "notes":          notes,
    }


def collect_evidence_from_file(path: str, case: dict) -> dict:
    """
    Load evidence from a plain-text file.

    The file should follow the same block format as the diagnose_prompt.md
    INPUT FORMAT section:

        SYMPTOM:
        ...

        TOPOLOGY:
        ...

        DEVICE CONTEXT:
        ...

        SHOW OUTPUT:
        ...

        ADDITIONAL NOTES:
        ...

    Any missing sections fall back to the dataset default.
    """
    p = pathlib.Path(path)
    if not p.exists():
        sys.exit(f"ERROR: Evidence file not found: {path}")

    with open(p, encoding="utf-8") as f:
        content = f.read()

    def extract_section(text: str, key: str, next_keys: list) -> str:
        """Extract a named section from the structured text block."""
        upper = text.upper()
        start_marker = key.upper() + ":"
        start = upper.find(start_marker)
        if start == -1:
            return ""
        start += len(start_marker)
        # Find the earliest next section marker
        end = len(text)
        for nk in next_keys:
            pos = upper.find(nk.upper() + ":", start)
            if pos != -1 and pos < end:
                end = pos
        return text[start:end].strip()

    keys_order = ["SYMPTOM", "TOPOLOGY", "DEVICE CONTEXT", "SHOW OUTPUT", "ADDITIONAL NOTES"]
    result = {}
    for i, key in enumerate(keys_order):
        remaining = keys_order[i + 1:]
        value = extract_section(content, key, remaining)
        result[key.lower().replace(" ", "_")] = value or case.get(
            key.lower().replace(" ", "_"), ""
        )

    return {
        "symptom":        result.get("symptom",        case["symptom"]),
        "topology":       result.get("topology",       case["topology"]),
        "device_context": result.get("device_context", case["device_context"]),
        "show_output":    result.get("show_output",    case["show_output"]),
        "notes":          result.get("additional_notes", ""),
    }


# ---------------------------------------------------------------------------
# AI provider — OpenAI
# ---------------------------------------------------------------------------

def call_openai(system_prompt: str, user_message: str, model: str = "gpt-4o") -> str:
    """
    Call the OpenAI chat completion API.

    Requires:  pip install openai
    Env var:   OPENAI_API_KEY
    """
    try:
        from openai import OpenAI
    except ImportError:
        sys.exit(
            "ERROR: openai package not installed.\n"
            "Run: pip install openai"
        )

    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        sys.exit(
            "ERROR: OPENAI_API_KEY environment variable not set.\n"
            "Set it with:  set OPENAI_API_KEY=sk-..."
        )

    client = OpenAI(api_key=api_key, timeout=30.0)

    print(f"\n[AI] Calling OpenAI ({model})...")

    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user",   "content": user_message},
            ],
            temperature=0.2,      # Low temperature → more deterministic diagnosis
            max_tokens=1024,
            response_format={"type": "json_object"},  # Enforce JSON output
        )
    except Exception as exc:
        sys.exit(f"ERROR: OpenAI API request failed: {exc}")

    return response.choices[0].message.content or ""


# ---------------------------------------------------------------------------
# AI provider — Ollama (local)
# ---------------------------------------------------------------------------

def call_ollama(system_prompt: str, user_message: str, model: str = "llama3") -> str:
    """
    Call a local Ollama model.

    Requires:  pip install ollama
               Ollama running locally: https://ollama.com
               Model pulled: ollama pull llama3
    """
    try:
        import ollama
    except ImportError:
        sys.exit(
            "ERROR: ollama package not installed.\n"
            "Run: pip install ollama"
        )

    print(f"\n[AI] Calling local Ollama ({model})...")

    try:
        response = ollama.chat(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user",   "content": user_message},
            ],
            options={"temperature": 0.2},
        )
    except Exception as exc:
        sys.exit(f"ERROR: Ollama request failed: {exc}")

    return response.get("message", {}).get("content", "")


# ---------------------------------------------------------------------------
# Parse and validate the AI response
# ---------------------------------------------------------------------------

REQUIRED_KEYS = {"root_cause", "confidence", "evidence", "osi_layer", "next_command", "fix_steps"}


def parse_ai_response(raw: str) -> dict:
    """
    Parse the raw AI response string into a validated dict.

    The prompt instructs the AI to return pure JSON with no surrounding text.
    If the model wraps it in a markdown fence anyway, we strip the fence first.
    """
    text = raw.strip()

    # Strip optional ```json ... ``` fence
    if text.startswith("```"):
        lines = text.splitlines()
        # Drop first line (```json or ```) and last line (```)
        inner_lines = []
        for line in lines[1:]:
            if line.strip() == "```":
                break
            inner_lines.append(line)
        text = "\n".join(inner_lines).strip()

    try:
        data = json.loads(text)
    except json.JSONDecodeError as e:
        print(f"\n[WARN] AI response is not valid JSON: {e}")
        print("[WARN] Saving raw response as-is for manual review.")
        return {"raw_response": raw, "parse_error": str(e)}

    if not isinstance(data, dict):
        return {"raw_response": raw, "parse_error": "Expected a JSON object"}

    # Validate confidence bounds if provided
    if "confidence" in data:
        try:
            conf_val = float(data["confidence"])
            data["confidence"] = max(0.0, min(1.0, conf_val))
        except (TypeError, ValueError):
            print("[WARN] AI response 'confidence' is not numeric.")

    # Warn about missing required keys — don't crash, just note them
    missing = REQUIRED_KEYS - set(data.keys())
    if missing:
        print(f"[WARN] AI response missing expected keys: {', '.join(sorted(missing))}")

    return data


# ---------------------------------------------------------------------------
# Assign a human-readable confidence level
# ---------------------------------------------------------------------------

def confidence_level(score) -> str:
    try:
        v = float(score)
    except (TypeError, ValueError):
        return "Unknown"
    if v >= 0.80:
        return "Confirmed"
    if v >= 0.55:
        return "Likely"
    return "Insufficient"


# ---------------------------------------------------------------------------
# Save output JSON
# ---------------------------------------------------------------------------

def save_output(case_id: str, diagnosis: dict, evidence: dict, provider: str, model: str) -> pathlib.Path:
    """Save the diagnosis with metadata to ai/outputs/<case_id>_output.json."""
    output = {
        "_meta": {
            "case_id":        case_id,
            "submitted_at":   datetime.now().isoformat(timespec="seconds"),
            "provider":       provider,
            "model":          model,
            "human_decision": "Pending",
            "ai_was_correct": None,
        },
        **diagnosis,
    }

    # Add confidence_level string if confidence is present
    if "confidence" in diagnosis and "confidence_level" not in diagnosis:
        output["confidence_level"] = confidence_level(diagnosis["confidence"])

    out_path = OUTPUTS_DIR / f"{case_id}_output.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    return out_path


# ---------------------------------------------------------------------------
# Pretty-print the diagnosis to terminal
# ---------------------------------------------------------------------------

def print_diagnosis(case_id: str, diagnosis: dict) -> None:
    div = "─" * 60

    print("\n" + "=" * 60)
    print(f"  NetSage AI Diagnosis — {case_id}")
    print("=" * 60)

    if "parse_error" in diagnosis:
        print("[ERROR] Could not parse AI response as JSON.")
        print("Raw response:")
        print(diagnosis.get("raw_response", ""))
        return

    conf  = diagnosis.get("confidence", "?")
    level = confidence_level(conf)
    level_icons = {"Confirmed": "✅", "Likely": "🔶", "Insufficient": "❌"}
    icon  = level_icons.get(level, "❓")

    print(f"\n  Root Cause : {diagnosis.get('root_cause', '—')}")
    print(f"  OSI Layer  : {diagnosis.get('osi_layer', '—')}")
    print(f"  Confidence : {conf}  {icon} {level}")

    print(f"\n{div}")
    print("  Evidence")
    print(div)
    for item in diagnosis.get("evidence", []):
        print(f"  • {item}")

    print(f"\n{div}")
    print("  Next Command")
    print(div)
    print(f"  {diagnosis.get('next_command', '—')}")

    print(f"\n{div}")
    print("  Fix Steps")
    print(div)
    for i, step in enumerate(diagnosis.get("fix_steps", []), 1):
        print(f"  {i}. {step}")

    print("\n" + "=" * 60)
    print("  REMINDER: Human review required before applying any fix.")
    print("  Update _meta.human_decision in the saved JSON after review.")
    print("=" * 60 + "\n")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(
        description="NetSage AI — Submit network evidence for AI diagnosis",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent("""
            Examples:
              python ai/diagnose.py --case NET003
              python ai/diagnose.py --case NET003 --dry-run
              python ai/diagnose.py --case NET003 --evidence-file evidence/NET003.txt
              python ai/diagnose.py --case NET003 --provider ollama --model llama3
        """),
    )

    parser.add_argument(
        "--case", required=True,
        help="Case ID from dataset/cases.csv (e.g. NET003)",
    )
    parser.add_argument(
        "--evidence-file", default=None,
        help="Path to a plain-text file with SYMPTOM/TOPOLOGY/SHOW OUTPUT sections. "
             "If omitted, evidence is collected interactively.",
    )
    parser.add_argument(
        "--provider", choices=["openai", "ollama"], default="openai",
        help="AI provider to use (default: openai)",
    )
    parser.add_argument(
        "--model", default=None,
        help="Model name override. Default: gpt-4o (openai) or llama3 (ollama).",
    )
    parser.add_argument(
        "--dry-run", action="store_true",
        help="Print the formatted prompt without calling the AI.",
    )
    parser.add_argument(
        "--no-save", action="store_true",
        help="Do not save the output JSON (useful for quick tests).",
    )

    args = parser.parse_args()

    case_id  = args.case.upper()
    provider = args.provider
    model    = args.model or ("gpt-4o" if provider == "openai" else "llama3")

    # --- Load data --------------------------------------------------------
    case          = load_case(case_id)
    system_prompt = load_system_prompt()

    print(f"\n[NetSage AI] Case: {case_id} | Category: {case['category']} | Severity: {case['severity']}")

    # --- Collect evidence -------------------------------------------------
    # For dry-run with no evidence file: use dataset defaults so we can
    # display the formatted prompt without any interactive prompts.
    if args.dry_run and not args.evidence_file:
        evidence = {
            "symptom":        case["symptom"],
            "topology":       case["topology"],
            "device_context": case["device_context"],
            "show_output":    case["show_output"],
            "notes":          "",
        }
        print("[NetSage AI] Dry-run: using dataset defaults as evidence.")
    elif args.evidence_file:
        evidence = collect_evidence_from_file(args.evidence_file, case)
        print(f"[NetSage AI] Evidence loaded from: {args.evidence_file}")
    else:
        evidence = collect_evidence_interactively(case)

    # --- Build user message -----------------------------------------------
    user_message = build_user_message(
        symptom        = evidence["symptom"],
        topology       = evidence["topology"],
        device_context = evidence["device_context"],
        show_output    = evidence["show_output"],
        notes          = evidence.get("notes", ""),
    )

    # --- Dry run ----------------------------------------------------------
    if args.dry_run:
        print("\n" + "=" * 60)
        print("  DRY RUN — Formatted prompt (not sent to AI)")
        print("=" * 60)
        print("\n[SYSTEM PROMPT]")
        print(system_prompt[:500] + "  ...  (truncated for display)")
        print("\n[USER MESSAGE]")
        print(user_message)
        print("\n" + "=" * 60)
        print("[DRY RUN] No AI call made. Remove --dry-run to submit.")
        return

    # --- Call AI ----------------------------------------------------------
    if provider == "openai":
        raw_response = call_openai(system_prompt, user_message, model)
    else:
        raw_response = call_ollama(system_prompt, user_message, model)

    # --- Parse ------------------------------------------------------------
    diagnosis = parse_ai_response(raw_response)

    # --- Display ----------------------------------------------------------
    print_diagnosis(case_id, diagnosis)

    # --- Save -------------------------------------------------------------
    if not args.no_save:
        out_path = save_output(case_id, diagnosis, evidence, provider, model)
        print(f"[NetSage AI] Diagnosis saved to: {out_path}")
        print(f"[NetSage AI] Update _meta.human_decision in that file after human review.")
    else:
        print("[NetSage AI] --no-save set. Output not written to disk.")


if __name__ == "__main__":
    main()

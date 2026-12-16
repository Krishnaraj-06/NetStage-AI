"""
NetSage AI — Dashboard
======================
Streamlit dashboard displaying dataset statistics, AI performance metrics,
and Responsible AI analysis.

Run with:
    streamlit run dashboard/app.py

Requires:
    pip install streamlit pandas matplotlib
"""

import json
import os
import pathlib

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import pandas as pd
import streamlit as st

# ---------------------------------------------------------------------------
# Paths — resolve relative to this file so the app works from any working dir
# ---------------------------------------------------------------------------

BASE = pathlib.Path(__file__).parent.parent  # NetSage-AI/
CASES_CSV = BASE / "dataset" / "cases.csv"
REVIEW_CSV = BASE / "responsible_ai" / "review_log.csv"
OUTPUTS_DIR = BASE / "ai" / "outputs"

# ---------------------------------------------------------------------------
# Colour palette — consistent across all charts
# ---------------------------------------------------------------------------

CAT_COLOURS = {
    "VLAN":     "#4C9BE8",
    "Gateway":  "#F4A261",
    "DHCP":     "#2A9D8F",
    "DNS":      "#E76F51",
    "Routing":  "#8338EC",
    "ACL":      "#FB5607",
    "NAT":      "#3A86FF",
    "Wireless": "#06D6A0",
}
SEV_COLOURS  = {"High": "#E63946", "Medium": "#F4A261", "Low": "#2A9D8F", "Critical": "#6D2EF7"}
DECISION_COLOURS = {"Accepted": "#2A9D8F", "Edited": "#F4A261", "Rejected": "#E63946"}

# ---------------------------------------------------------------------------
# Data loading — cached so re-runs don't re-read files
# ---------------------------------------------------------------------------

@st.cache_data
def load_cases() -> pd.DataFrame:
    df = pd.read_csv(CASES_CSV)
    return df


@st.cache_data
def load_reviews() -> pd.DataFrame:
    df = pd.read_csv(REVIEW_CSV)
    # Normalise the boolean column — CSV stores "TRUE"/"FALSE" as strings
    df["ai_was_correct"] = df["ai_was_correct"].astype(str).str.upper() == "TRUE"
    df["ai_confidence"] = pd.to_numeric(df["ai_confidence"], errors="coerce")
    return df


@st.cache_data
def load_ai_outputs() -> dict:
    """Load all saved AI JSON output files from ai/outputs/."""
    outputs = {}
    if OUTPUTS_DIR.exists():
        for path in sorted(OUTPUTS_DIR.glob("*.json")):
            with open(path, "r", encoding="utf-8") as f:
                try:
                    outputs[path.stem] = json.load(f)
                except json.JSONDecodeError:
                    pass
    return outputs


# ---------------------------------------------------------------------------
# Small reusable chart helpers
# ---------------------------------------------------------------------------

def bar_chart(labels, values, colours, title, xlabel, ylabel="Number of cases",
              figsize=(7, 3.5)):
    fig, ax = plt.subplots(figsize=figsize)
    bars = ax.barh(labels, values, color=colours, edgecolor="white", linewidth=0.6)
    ax.bar_label(bars, padding=4, fontsize=10, fontweight="bold")
    ax.set_xlabel(xlabel, fontsize=10)
    ax.set_ylabel(ylabel, fontsize=10)
    ax.set_title(title, fontsize=12, fontweight="bold", pad=10)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_xlim(0, max(values) * 1.2)
    fig.tight_layout()
    return fig


def pie_chart(labels, values, colours, title, figsize=(5, 4)):
    fig, ax = plt.subplots(figsize=figsize)
    wedges, texts, autotexts = ax.pie(
        values,
        labels=labels,
        colors=colours,
        autopct="%1.0f%%",
        startangle=140,
        pctdistance=0.78,
        wedgeprops={"linewidth": 1.2, "edgecolor": "white"},
    )
    for t in autotexts:
        t.set_fontsize(10)
        t.set_fontweight("bold")
    ax.set_title(title, fontsize=12, fontweight="bold", pad=10)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# Page layout
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="NetSage AI Dashboard",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------

st.sidebar.title("NetSage AI")
st.sidebar.caption("AI-Assisted Network Troubleshooting Helper")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Navigate",
    ["📊 Overview", "🗂️ Dataset", "🤖 AI Performance", "🛡️ Responsible AI", "📁 Case Viewer"],
)

st.sidebar.markdown("---")
st.sidebar.markdown(
    "**Project:** NetSage AI  \n"
    "**Stack:** Cisco Packet Tracer · Python 3 · Streamlit  \n"
    "**Dataset:** 30 cases · 8 categories"
)

# Load data once
cases   = load_cases()
reviews = load_reviews()
outputs = load_ai_outputs()

# ---------------------------------------------------------------------------
# PAGE: Overview
# ---------------------------------------------------------------------------

if page == "📊 Overview":
    st.title("📊 NetSage AI — Project Overview")
    st.caption("AI-Assisted Network Troubleshooting Helper with Human Review")
    st.markdown("---")

    # Top KPI row
    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Total Cases", len(cases))
    col2.metric("Categories", cases["category"].nunique())
    col3.metric("Cases Reviewed", len(reviews))
    agree_rate = int(reviews["ai_was_correct"].mean() * 100) if len(reviews) > 0 else 0
    col4.metric("AI Accuracy", f"{agree_rate}%", help="Cases where AI diagnosis matched the ground truth")
    col5.metric("AI Outputs Saved", len(outputs))

    st.markdown("---")

    col_left, col_right = st.columns(2)

    with col_left:
        st.subheader("Cases by Category")
        cat = cases["category"].value_counts().sort_index()
        colours = [CAT_COLOURS.get(c, "#888") for c in cat.index]
        fig = bar_chart(cat.index.tolist(), cat.values.tolist(), colours,
                        "Troubleshooting Cases by Category", "Count")
        st.pyplot(fig)
        plt.close(fig)

    with col_right:
        st.subheader("Cases by Severity")
        sev = cases["severity"].value_counts()
        # Fixed order
        order = [s for s in ["High", "Medium", "Low", "Critical"] if s in sev.index]
        sev = sev.reindex(order)
        colours = [SEV_COLOURS.get(s, "#888") for s in sev.index]
        fig = pie_chart(sev.index.tolist(), sev.values.tolist(), colours,
                        "Cases by Severity")
        st.pyplot(fig)
        plt.close(fig)

    st.markdown("---")
    st.subheader("System Architecture")
    st.code(
        "Cisco Packet Tracer\n"
        "       │  evidence collection (show commands)\n"
        "       ▼\n"
        "Evidence Input (symptom + topology + show output)\n"
        "       │\n"
        "       ├──────────────────────┐\n"
        "       ▼                      ▼\n"
        "NetSage AI Prompt      Python Rule Checker\n"
        "(LLM diagnosis)        (deterministic checks)\n"
        "       │                      │\n"
        "       └──────────┬───────────┘\n"
        "                  ▼\n"
        "         Structured Diagnosis JSON\n"
        "                  │\n"
        "                  ▼\n"
        "           Human Review\n"
        "      Accept / Edit / Reject\n"
        "                  │\n"
        "       ┌──────────┴──────────┐\n"
        "       ▼                     ▼\n"
        "  Apply Fix              Record in\n"
        "  in PT                  review_log.csv\n"
        "       │\n"
        "       ▼\n"
        "  Verify Connectivity → Dashboard",
        language="text",
    )


# ---------------------------------------------------------------------------
# PAGE: Dataset
# ---------------------------------------------------------------------------

elif page == "🗂️ Dataset":
    st.title("🗂️ Dataset — 30 Troubleshooting Cases")
    st.markdown("---")

    # Summary metrics
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Cases", len(cases))
    c2.metric("High Severity", int((cases["severity"] == "High").sum()))
    c3.metric("Medium Severity", int((cases["severity"] == "Medium").sum()))
    c4.metric("Low Severity", int((cases["severity"] == "Low").sum()))

    st.markdown("---")
    col_a, col_b = st.columns(2)

    with col_a:
        st.subheader("Distribution by Category")
        cat = cases["category"].value_counts().sort_index()
        colours = [CAT_COLOURS.get(c, "#888") for c in cat.index]
        fig = bar_chart(cat.index.tolist(), cat.values.tolist(), colours,
                        "Cases per Category", "Count")
        st.pyplot(fig)
        plt.close(fig)

        # Category table
        cat_df = cat.reset_index()
        cat_df.columns = ["Category", "Cases"]
        cat_df["Coverage"] = cat_df["Cases"].apply(lambda x: "✅" if x >= 3 else "⚠️")
        st.dataframe(cat_df, use_container_width=True, hide_index=True)

    with col_b:
        st.subheader("Distribution by OSI Layer")
        # Clean layer names for display (strip em dash variants)
        layer_clean = cases["osi_layer"].str.replace(" – ", " — ", regex=False)
        osi = layer_clean.value_counts().sort_index()
        osi_colours = [
            "#E63946", "#F4A261", "#2A9D8F", "#4C9BE8",
            "#8338EC", "#FB5607", "#3A86FF", "#06D6A0",
        ][:len(osi)]
        fig = bar_chart(osi.index.tolist(), osi.values.tolist(), osi_colours,
                        "Cases per OSI Layer", "Count")
        st.pyplot(fig)
        plt.close(fig)

    st.markdown("---")
    st.subheader("Full Case Table")

    # Filter controls
    filter_col1, filter_col2, filter_col3 = st.columns(3)
    with filter_col1:
        cat_filter = st.multiselect(
            "Filter by Category",
            options=sorted(cases["category"].unique()),
            default=[],
        )
    with filter_col2:
        sev_filter = st.multiselect(
            "Filter by Severity",
            options=["High", "Medium", "Low"],
            default=[],
        )
    with filter_col3:
        search = st.text_input("Search symptom / fault", "")

    filtered = cases.copy()
    if cat_filter:
        filtered = filtered[filtered["category"].isin(cat_filter)]
    if sev_filter:
        filtered = filtered[filtered["severity"].isin(sev_filter)]
    if search:
        mask = (
            filtered["symptom"].str.contains(search, case=False, na=False) |
            filtered["expected_fault"].str.contains(search, case=False, na=False)
        )
        filtered = filtered[mask]

    display_cols = ["case_id", "category", "severity", "osi_layer", "concept", "expected_fault"]
    st.dataframe(
        filtered[display_cols].reset_index(drop=True),
        use_container_width=True,
        hide_index=True,
    )
    st.caption(f"Showing {len(filtered)} of {len(cases)} cases")


# ---------------------------------------------------------------------------
# PAGE: AI Performance
# ---------------------------------------------------------------------------

elif page == "🤖 AI Performance":
    st.title("🤖 AI Performance — Diagnosis Review Statistics")
    st.markdown("---")

    total_reviewed = len(reviews)
    accepted = int((reviews["human_decision"] == "Accepted").sum())
    edited   = int((reviews["human_decision"] == "Edited").sum())
    rejected = int((reviews["human_decision"] == "Rejected").sum())
    correct  = int(reviews["ai_was_correct"].sum())
    agree_pct = round(correct / total_reviewed * 100, 1) if total_reviewed > 0 else 0.0
    avg_conf  = round(float(reviews["ai_confidence"].mean()), 2) if total_reviewed > 0 and not reviews["ai_confidence"].dropna().empty else 0.0

    # KPI row
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Cases Reviewed", total_reviewed)
    c2.metric("Accepted ✅", accepted)
    c3.metric("Edited ✏️",   edited)
    c4.metric("Rejected ❌", rejected)
    c5.metric("AI Accuracy", f"{agree_pct}%")

    st.markdown("---")
    col_l, col_r = st.columns(2)

    with col_l:
        st.subheader("Human Review Decisions")
        fig = pie_chart(
            ["Accepted", "Edited", "Rejected"],
            [accepted, edited, rejected],
            [DECISION_COLOURS["Accepted"], DECISION_COLOURS["Edited"], DECISION_COLOURS["Rejected"]],
            "Human Review Decisions",
        )
        st.pyplot(fig)
        plt.close(fig)

    with col_r:
        st.subheader("AI Accuracy by Category")
        # Only categories that appear in the review log
        cat_acc = (
            reviews.groupby("category")["ai_was_correct"]
            .agg(["sum", "count"])
            .rename(columns={"sum": "correct", "count": "total"})
        )
        cat_acc["accuracy_pct"] = (cat_acc["correct"] / cat_acc["total"] * 100).round(1)
        cat_acc = cat_acc.sort_values("accuracy_pct", ascending=True)

        colours = [
            "#2A9D8F" if v >= 60 else "#F4A261" if v >= 40 else "#E63946"
            for v in cat_acc["accuracy_pct"]
        ]
        fig = bar_chart(
            cat_acc.index.tolist(),
            cat_acc["accuracy_pct"].tolist(),
            colours,
            "AI Accuracy % by Category",
            "Accuracy (%)",
            ylabel="Category",
        )
        st.pyplot(fig)
        plt.close(fig)

    st.markdown("---")
    st.subheader("Confidence vs Correctness")

    conf_correct   = reviews[reviews["ai_was_correct"]]["ai_confidence"]
    conf_incorrect = reviews[~reviews["ai_was_correct"]]["ai_confidence"]

    fig, ax = plt.subplots(figsize=(8, 3))
    ax.scatter(conf_correct,   [1] * len(conf_correct),   color="#2A9D8F",
               s=120, label=f"Correct ({len(conf_correct)})", zorder=3, alpha=0.85)
    ax.scatter(conf_incorrect, [0] * len(conf_incorrect), color="#E63946",
               s=120, label=f"Incorrect ({len(conf_incorrect)})", zorder=3, alpha=0.85)
    ax.axvline(0.80, color="#888", linestyle="--", linewidth=1, alpha=0.7, label="Confirmed threshold (0.80)")
    ax.axvline(0.55, color="#bbb", linestyle=":",  linewidth=1, alpha=0.7, label="Likely threshold (0.55)")
    ax.set_yticks([0, 1])
    ax.set_yticklabels(["Incorrect", "Correct"], fontsize=11)
    ax.set_xlabel("AI Confidence Score", fontsize=11)
    ax.set_title("AI Confidence vs Actual Correctness", fontsize=12, fontweight="bold")
    ax.set_xlim(0, 1.05)
    ax.legend(fontsize=9, loc="lower right")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

    st.caption(
        "Each dot is one reviewed case. Green = AI diagnosis was correct. "
        "Red = AI diagnosis required correction. "
        "Dashed lines show the Confirmed (0.80) and Likely (0.55) confidence thresholds."
    )

    st.markdown("---")
    st.subheader("Reviewed Cases Detail")
    display_cols = [
        "case_id", "category", "ai_confidence", "ai_osi_layer",
        "human_decision", "ai_was_correct", "correction_type",
    ]
    rev_display = reviews[display_cols].copy()
    rev_display["ai_was_correct"] = rev_display["ai_was_correct"].map({True: "✅ Yes", False: "❌ No"})
    rev_display.columns = [
        "Case ID", "Category", "Confidence", "AI Layer",
        "Decision", "Correct", "Correction Type",
    ]
    st.dataframe(rev_display.reset_index(drop=True), use_container_width=True, hide_index=True)

    # Average confidence — correct vs incorrect
    st.markdown("---")
    c1, c2, c3 = st.columns(3)
    c1.metric("Avg Confidence (all)",       f"{avg_conf:.2f}")
    c2.metric("Avg Confidence (correct)",   f"{conf_correct.mean():.2f}"   if len(conf_correct) > 0   else "—")
    c3.metric("Avg Confidence (incorrect)", f"{conf_incorrect.mean():.2f}" if len(conf_incorrect) > 0 else "—")


# ---------------------------------------------------------------------------
# PAGE: Responsible AI
# ---------------------------------------------------------------------------

elif page == "🛡️ Responsible AI":
    st.title("🛡️ Responsible AI — Correction Log Analysis")
    st.markdown(
        "> Every AI diagnosis goes through human review. This page documents cases where "
        "the AI was wrong and human oversight prevented an incorrect fix from being applied."
    )
    st.markdown("---")

    incorrect = reviews[~reviews["ai_was_correct"]].copy()
    total_incorrect = len(incorrect)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Reviewed",    len(reviews))
    c2.metric("AI Correct",        int(reviews["ai_was_correct"].sum()))
    c3.metric("Required Correction", total_incorrect)
    c4.metric("Correction Rate",   f"{round(total_incorrect/len(reviews)*100,1)}%")

    st.markdown("---")
    col_l, col_r = st.columns(2)

    with col_l:
        st.subheader("Types of AI Error")
        err_counts = incorrect["correction_type"].value_counts()

        # Wrap long labels for readability
        short_labels = [
            lbl.replace(" – ", "\n").replace(" — ", "\n")[:40]
            for lbl in err_counts.index
        ]
        err_colours = [
            "#E63946", "#FB5607", "#F4A261", "#8338EC",
            "#3A86FF", "#06D6A0", "#4C9BE8", "#2A9D8F",
        ][:len(err_counts)]
        fig = pie_chart(
            short_labels, err_counts.values.tolist(), err_colours,
            "AI Error Types",
            figsize=(6, 5),
        )
        st.pyplot(fig)
        plt.close(fig)

    with col_r:
        st.subheader("Errors by Category")
        cat_errors = incorrect["category"].value_counts().sort_index()
        colours = [CAT_COLOURS.get(c, "#888") for c in cat_errors.index]
        fig = bar_chart(
            cat_errors.index.tolist(), cat_errors.values.tolist(), colours,
            "AI Corrections Required per Category", "Count",
        )
        st.pyplot(fig)
        plt.close(fig)

    st.markdown("---")
    st.subheader("Documented AI Failure Cases")
    st.caption(
        "The table below documents every case where the AI diagnosis was incorrect "
        "or required human editing. These cases demonstrate why human review is mandatory."
    )

    failure_cols = [
        "case_id", "category", "ai_confidence", "ai_root_cause",
        "human_decision", "correct_diagnosis", "reason_for_correction",
    ]
    fail_display = incorrect[failure_cols].copy()
    fail_display.columns = [
        "Case", "Category", "Conf.", "AI Said",
        "Decision", "Actual Fault", "Why AI Was Wrong",
    ]
    st.dataframe(fail_display.reset_index(drop=True), use_container_width=True, hide_index=True)

    st.markdown("---")
    st.subheader("Common AI Failure Patterns")

    patterns = {
        "🔎 Symptom-Layer Confusion": (
            "The AI interpreted the symptom at the wrong OSI layer. "
            "Example: a DNS resolution failure was diagnosed as a connectivity problem (Layer 3) "
            "when ping-by-IP succeeded — ruling out Layer 3 entirely. "
            "The AI should check lower layers are functional before attributing a fault to a higher layer."
        ),
        "📭 Missing Evidence Assumed": (
            "The AI reached a conclusion without evidence to support it. "
            "Example: ACL blocking was diagnosed for NET007 without any ACL output in the evidence. "
            "The correct fault (VLAN trunk pruning) was directly visible in the show output provided."
        ),
        "📋 Evidence Misread": (
            "The evidence was present but the AI weighted the wrong item. "
            "Example: zero NAT translations was misread as pool exhaustion rather than an empty "
            "NAT ACL — which is the actual reason no translations exist."
        ),
        "🎯 Correct Area, Wrong Mechanism": (
            "The AI identified the right subsystem but the wrong specific cause. "
            "Example: VTY access restriction was attributed to the ACL rather than the "
            "transport input statement — both restrict access but require different fixes."
        ),
        "🏢 Assumed Enterprise Features": (
            "The AI assumed a more complex authentication mechanism than the evidence supported. "
            "Example: WPA2-PSK mismatch was diagnosed as 802.1X/RADIUS failure despite the AP "
            "config explicitly showing PSK mode."
        ),
    }

    for title, explanation in patterns.items():
        with st.expander(title):
            st.write(explanation)

    st.markdown("---")
    st.info(
        "**Responsible AI Principle:** No AI confidence level — not even 0.95 — removes the "
        "requirement for human review. The correction log demonstrates that high-confidence "
        "diagnoses can still be wrong. Human oversight is always required before any fix is applied.",
        icon="🛡️",
    )


# ---------------------------------------------------------------------------
# PAGE: Case Viewer
# ---------------------------------------------------------------------------

elif page == "📁 Case Viewer":
    st.title("📁 Case Viewer")
    st.markdown("Select a case to view its full details, AI diagnosis, and review outcome.")
    st.markdown("---")

    col_a, col_b = st.columns([1, 2])

    with col_a:
        selected_id = st.selectbox(
            "Select Case ID",
            options=sorted(cases["case_id"].tolist()),
        )

    case_row = cases[cases["case_id"] == selected_id].iloc[0]
    review_row = reviews[reviews["case_id"] == selected_id]

    with col_b:
        sev_colour = {"High": "🔴", "Medium": "🟡", "Low": "🟢"}.get(case_row["severity"], "⚪")
        st.markdown(
            f"**{selected_id}** — {case_row['category']} — "
            f"{sev_colour} {case_row['severity']} — {case_row['osi_layer']}"
        )

    st.markdown("---")
    tab1, tab2, tab3, tab4 = st.tabs(["📋 Case Details", "💻 Show Output", "🤖 AI Diagnosis", "👤 Human Review"])

    with tab1:
        st.subheader("Symptom")
        st.write(case_row["symptom"])

        st.subheader("Topology")
        st.write(case_row["topology"])

        st.subheader("Device Context")
        st.write(case_row["device_context"])

        c1, c2 = st.columns(2)
        with c1:
            st.subheader("Expected Fault")
            st.write(case_row["expected_fault"])
            st.subheader("OSI Layer")
            st.write(case_row["osi_layer"])
            st.subheader("Concept")
            st.write(case_row["concept"])
        with c2:
            st.subheader("Expected Next Command")
            st.code(case_row["expected_next_command"], language="text")
            st.subheader("Expected Fix")
            st.code(case_row["expected_fix"], language="text")

    with tab2:
        st.subheader("Show Command Output")
        st.code(case_row["show_output"], language="text")

    with tab3:
        # Load from saved JSON if available, otherwise show placeholder
        output_file = OUTPUTS_DIR / f"{selected_id}_output.json"
        if output_file.exists():
            with open(output_file, "r", encoding="utf-8") as f:
                ai_out = json.load(f)

            meta = ai_out.get("_meta", {})
            decision = meta.get("human_decision", "—")
            correct   = meta.get("ai_was_correct", None)

            dec_icon = {"Accepted": "✅", "Edited": "✏️", "Rejected": "❌"}.get(decision, "—")
            cor_icon = "✅ Yes" if correct else ("❌ No" if correct is not None else "—")

            c1, c2, c3 = st.columns(3)
            c1.metric("Confidence",  ai_out.get("confidence", "—"))
            c2.metric("Human Decision", f"{dec_icon} {decision}")
            c3.metric("AI Correct", cor_icon)

            st.subheader("Root Cause")
            st.info(ai_out.get("root_cause", "—"))

            st.subheader("OSI Layer")
            st.write(ai_out.get("osi_layer", "—"))

            st.subheader("Evidence Used")
            for item in ai_out.get("evidence", []):
                st.markdown(f"- {item}")

            st.subheader("Next Command")
            st.code(ai_out.get("next_command", "—"), language="text")

            st.subheader("Fix Steps")
            for i, step in enumerate(ai_out.get("fix_steps", []), 1):
                st.markdown(f"**{i}.** {step}")

            st.markdown("---")
            st.subheader("Raw JSON")
            st.json({k: v for k, v in ai_out.items() if k != "_meta"})

        else:
            st.info(
                f"No saved AI output found for {selected_id}. "
                f"Run `python ai/diagnose.py --case {selected_id}` to generate it.",
                icon="ℹ️",
            )
            st.subheader("Expected Output (from dataset)")
            st.markdown(f"**Root cause:** {case_row['expected_fault']}")
            st.markdown(f"**OSI layer:** {case_row['osi_layer']}")
            st.markdown(f"**Next command:** `{case_row['expected_next_command']}`")
            st.markdown(f"**Fix:** {case_row['expected_fix']}")

    with tab4:
        if not review_row.empty:
            r = review_row.iloc[0]
            decision = r["human_decision"]
            dec_colour = {"Accepted": "green", "Edited": "orange", "Rejected": "red"}.get(decision, "grey")
            dec_icon   = {"Accepted": "✅", "Edited": "✏️", "Rejected": "❌"}.get(decision, "—")

            st.markdown(f"### {dec_icon} Decision: :{dec_colour}[{decision}]")

            c1, c2 = st.columns(2)
            with c1:
                st.subheader("AI Diagnosis")
                st.write(r["ai_root_cause"])
                st.markdown(f"**Confidence:** {r['ai_confidence']}")
                st.markdown(f"**AI Layer:** {r['ai_osi_layer']}")
            with c2:
                st.subheader("Correct Diagnosis")
                st.write(r["correct_diagnosis"])
                st.markdown(f"**Correct Layer:** {r['correct_osi_layer']}")
                ai_tag = "✅ Yes" if r["ai_was_correct"] else "❌ No"
                st.markdown(f"**AI Was Correct:** {ai_tag}")

            st.subheader("Reviewer Comments")
            st.write(r["reviewer_comments"])

            if str(r["reason_for_correction"]).strip().upper() not in ("N/A – NO CORRECTION NEEDED", ""):
                st.subheader("Reason for Correction")
                st.warning(r["reason_for_correction"], icon="⚠️")

            st.subheader("Final Diagnosis")
            st.success(r["final_diagnosis"], icon="✅")

        else:
            st.info(
                f"No review record found for {selected_id}. "
                "Add an entry to responsible_ai/review_log.csv after completing the human review step.",
                icon="ℹ️",
            )
            st.markdown("**Pending review — steps:**")
            st.markdown("1. Submit evidence to NetSage AI using `ai/diagnose.py`")
            st.markdown("2. Run `python python_checker/checker.py`")
            st.markdown("3. Read both outputs and decide: Accept / Edit / Reject")
            st.markdown("4. Add row to `responsible_ai/review_log.csv`")
            st.markdown("5. Refresh this dashboard")

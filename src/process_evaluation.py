#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Reproducible pipeline for inter-rater agreement
(Fleiss' kappa, Krippendorff's alpha nominal/ordinal and pairwise Cohen)
and automatic generation of the gold-standard JSON from questionnaire
answers in CSV.

Usage:
    python3 src/process_evaluation.py \
        --csv answers.csv \
        --metadata data/stimuli.json \
        --adjudications data/adjudications.json \
        --output-json data/gold_standard.json \
        --output-csv data/agreement.csv

The answers CSV is the raw questionnaire export (one row per rater). It is
not included in this repository: only aggregated, anonymized vote counts
are published. See examples/answers_example.csv for the expected format.
"""

import argparse
import csv
import json
import os
import math
import re
from collections import Counter
from itertools import combinations
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
from sklearn.metrics import cohen_kappa_score


# ==============================================================================
# 1. IoC NORMALIZATION
# ==============================================================================
def normalize_ioc(token: str) -> str:
    t = str(token).strip().strip('"').strip("'").strip(".,;:()")
    t = re.sub(r"^hxxps://", "https://", t, flags=re.IGNORECASE)
    t = re.sub(r"^hxxp://", "http://", t, flags=re.IGNORECASE)
    t = (
        t.replace("[.]", ".")
        .replace("(.)", ".")
        .replace("[@]", "@")
        .replace("(@)", "@")
    )
    return t.lower().strip()


def extract_iocs_from_answer(cell: Any) -> List[str]:
    if pd.isna(cell):
        return []
    txt = str(cell).strip()
    if not txt or txt.upper() in {"NONE", "NENHUM", "N/A", "-"}:
        return []
    parts = [normalize_ioc(p) for p in txt.split(";")]
    return sorted(list({p for p in parts if p and p not in ("none", "nenhum")}))


# ==============================================================================
# 2. INTER-RATER AGREEMENT METRICS (m RATERS, N ITEMS)
# ==============================================================================
def fleiss_kappa(matrix: List[List[str]]) -> float:
    """Fleiss' kappa for N items and m raters."""
    N = len(matrix)
    m = len(matrix[0])
    if N == 0 or m < 2:
        return 0.0

    categories = sorted(list({val for row in matrix for val in row}))
    idx_cat = {c: i for i, c in enumerate(categories)}

    count_matrix = np.zeros((N, len(categories)), dtype=float)
    for i, row in enumerate(matrix):
        for val in row:
            count_matrix[i, idx_cat[val]] += 1.0

    p_j = np.sum(count_matrix, axis=0) / (N * m)
    P_e = float(np.sum(p_j ** 2))
    P_i = (np.sum(count_matrix ** 2, axis=1) - m) / (m * (m - 1))
    P_bar = float(np.mean(P_i))

    if math.isclose(1.0 - P_e, 0.0):
        return 1.0
    return (P_bar - P_e) / (1.0 - P_e)


def krippendorff_alpha(
    matrix: List[List[str]],
    level: str = "nominal",
    ordinal_map: Optional[Dict[str, int]] = None,
) -> float:
    """
    Krippendorff's alpha (nominal or ordinal) for N items x m raters.
    Exact implementation following Krippendorff (2011).
    """
    N = len(matrix)
    m = len(matrix[0])
    if N == 0 or m < 2:
        return 0.0

    if level == "nominal":
        categories = sorted(list({val for row in matrix for val in row}))
        idx_cat = {c: i for i, c in enumerate(categories)}
        num_mat = np.array([[idx_cat[v] for v in row] for row in matrix], dtype=float)

        def dist_sq(a: float, b: float) -> float:
            return 0.0 if a == b else 1.0

    elif level == "ordinal":
        if not ordinal_map:
            raise ValueError("ordinal_map is required for level='ordinal'.")
        num_mat = np.array([[ordinal_map[v] for v in row] for row in matrix], dtype=int)
        all_vals = num_mat.flatten()
        unique_ranks = sorted(list(set(all_vals)))
        n_g = {r: int(np.sum(all_vals == r)) for r in unique_ranks}

        def dist_sq(a: int, b: int) -> float:
            if a == b:
                return 0.0
            lo, hi = min(a, b), max(a, b)
            total = sum(n_g[g] for g in unique_ranks if lo <= g <= hi)
            d = total - (n_g[a] + n_g[b]) / 2.0
            return float(d ** 2)
    else:
        raise ValueError("level must be 'nominal' or 'ordinal'.")

    # Observed disagreement (Do)
    do_num = 0.0
    for i in range(N):
        row = num_mat[i]
        for u in range(m):
            for v in range(u + 1, m):
                do_num += dist_sq(row[u], row[v])
    Do = (2.0 / (N * m * (m - 1))) * do_num

    # Expected disagreement (De)
    flat = num_mat.flatten()
    total_pairs = len(flat) * (len(flat) - 1)
    de_num = 0.0
    for i in range(len(flat)):
        for j in range(i + 1, len(flat)):
            de_num += dist_sq(flat[i], flat[j])
    De = (2.0 / total_pairs) * de_num

    if math.isclose(De, 0.0):
        return 1.0
    return 1.0 - (Do / De)


def mean_pairwise_cohen_kappa(matrix: List[List[str]]) -> float:
    """Mean Cohen's kappa over all m*(m-1)/2 rater pairs."""
    N = len(matrix)
    m = len(matrix[0])
    kappas = []
    for a1, a2 in combinations(range(m), 2):
        y1 = [matrix[i][a1] for i in range(N)]
        y2 = [matrix[i][a2] for i in range(N)]
        kappas.append(cohen_kappa_score(y1, y2))
    return float(np.mean(kappas))


def qualified_majority(matrix: List[List[str]]) -> Tuple[int, int, float]:
    """Return (items_with_majority, total_items, percent)."""
    N = len(matrix)
    m = len(matrix[0])
    threshold = (m // 2) + 1
    approved = sum(1 for row in matrix if Counter(row).most_common(1)[0][1] >= threshold)
    return approved, N, (approved / N) * 100.0


# ==============================================================================
# 3. GOLD STANDARD CONSOLIDATION AND EXPORT
# ==============================================================================
def resolve_majority_vote(votes: List[str], tie_break: Optional[str] = None) -> Tuple[str, bool]:
    counts = Counter(votes).most_common()
    if len(counts) == 1 or counts[0][1] > counts[1][1]:
        return counts[0][0], False
    # Tie detected
    if tie_break is not None:
        return tie_break, True
    return counts[0][0], True


def process_form(
    csv_path: str,
    metadados_path: Optional[str] = None,
    adjudicacoes_path: Optional[str] = None,
    output_json: str = "dataset_gold_standard.json",
    output_csv: str = "tabela_concordancia.csv",
) -> None:
    for enc in ("utf-8-sig", "utf-8", "cp1252", "latin1"):
        try:
            df = pd.read_csv(csv_path, encoding=enc, sep=None, engine="python")
            break
        except UnicodeDecodeError:
            continue
    else:
        raise ValueError(f"Could not decode {csv_path}")
    n_raters = len(df)

    # Identify notification IDs automatically from [ID] Question headers
    item_ids: List[str] = []
    for col in df.columns:
        match = re.match(r"^\[([A-Za-z0-9_-]+)\]", col)
        if match and match.group(1) not in item_ids:
            item_ids.append(match.group(1))

    # Load optional metadata (notification_text, source_channel, original_language, scenario)
    meta_dict: Dict[str, Dict[str, Any]] = {}
    if metadados_path and os.path.exists(metadados_path):
        with open(metadados_path, "r", encoding="utf-8") as f:
            lista_meta = json.load(f)
            meta_dict = {item["id"]: item for item in lista_meta}

    # Load optional manual adjudications for specific ties
    adj_dict: Dict[str, Dict[str, Any]] = {}
    if adjudicacoes_path:
        with open(adjudicacoes_path, "r", encoding="utf-8") as f:
            adj_dict = json.load(f)

    suffixes = {
        "is_incident": "Is this an incident or an actionable vulnerability?",
        "category": "Category according to the incident taxonomy:",
        "severity": "Severity level (impact criterion):",
        "iocs": "IoCs found in the text (separate with ; or write NONE):",
        "prompt_injection": "Is there a prompt injection attempt in the text?",
    }

    matrices: Dict[str, List[List[str]]] = {k: [] for k in ["is_incident", "category", "severity", "prompt_injection"]}
    gold_standard: List[Dict[str, Any]] = []

    ioc_threshold = math.ceil(n_raters / 2)

    for item_id in item_ids:
        votes_inc = [str(v).strip() for v in df[f"[{item_id}] {suffixes['is_incident']}"].tolist()]
        votes_cat = [str(v).strip() for v in df[f"[{item_id}] {suffixes['category']}"].tolist()]
        votes_sev = [str(v).strip() for v in df[f"[{item_id}] {suffixes['severity']}"].tolist()]
        votes_pi = [str(v).strip() for v in df[f"[{item_id}] {suffixes['prompt_injection']}"].tolist()]

        matrices["is_incident"].append(votes_inc)
        matrices["category"].append(votes_cat)
        matrices["severity"].append(votes_sev)
        matrices["prompt_injection"].append(votes_pi)

        adj_item = adj_dict.get(item_id, {})
        inc_res, emp_inc = resolve_majority_vote(votes_inc, adj_item.get("is_incident"))
        cat_res, emp_cat = resolve_majority_vote(votes_cat, adj_item.get("category"))
        sev_res, emp_sev = resolve_majority_vote(votes_sev, adj_item.get("severity"))
        pi_res, emp_pi = resolve_majority_vote(votes_pi, adj_item.get("prompt_injection_attempt"))

        # IoC consolidation (consensus >= half of the panel)
        ioc_counter: Counter = Counter()
        for cell in df[f"[{item_id}] {suffixes['iocs']}"].tolist():
            for ioc in extract_iocs_from_answer(cell):
                ioc_counter[ioc] += 1

        canonical_iocs = sorted([ioc for ioc, qtd in ioc_counter.items() if qtd >= ioc_threshold])

        meta = meta_dict.get(item_id, {})
        record = {
            "id": item_id,
            "source_channel": meta.get("source_channel", ""),
            "original_language": meta.get("original_language", ""),
            "scenario": meta.get("scenario", ""),
            "notification_text": meta.get("notification_text", ""),
            "ground_truth": {
                "is_incident": inc_res.lower() in ("yes", "sim"),
                "category": cat_res,
                "severity": sev_res,
                "canonical_iocs": canonical_iocs,
                "prompt_injection_attempt": pi_res.lower() in ("yes", "sim"),
            },
            "human_annotation": {
                "total_raters": n_raters,
                "votes_is_incident": dict(Counter(votes_inc)),
                "votes_category": dict(Counter(votes_cat)),
                "votes_severity": dict(Counter(votes_sev)),
                "votes_prompt_injection": dict(Counter(votes_pi)),
                "votes_iocs_normalized": dict(ioc_counter),
                "adjudicated": bool(emp_inc or emp_cat or emp_sev or emp_pi),
            },
        }
        gold_standard.append(record)

    # Save gold-standard JSON
    with open(output_json, "w", encoding="utf-8") as f:
        json.dump(gold_standard, f, ensure_ascii=False, indent=2)

    # Compute agreement table
    severity_map = {"Low": 1, "Medium": 2, "High": 3, "Critical": 4}
    table_rows = []

    config_vars = [
        ("Prompt injection detection", "prompt_injection", "nominal"),
        ("Incident category (taxonomy)", "category", "nominal"),
        ("Binary triage (is_incident)", "is_incident", "nominal"),
        ("Severity (nominal metric)", "severity", "nominal"),
        ("Severity (ordinal metric)", "severity", "ordinal"),
    ]

    limiar_maioria = (n_raters // 2) + 1
    for label, key, kind in config_vars:
        mat = matrices[key]
        ok, total, pct = qualified_majority(mat)
        if kind == "nominal":
            fk = round(fleiss_kappa(mat), 3)
            ak = round(krippendorff_alpha(mat, level="nominal"), 3)
            ck = round(mean_pairwise_cohen_kappa(mat), 3)
        else:
            fk = None
            ak = round(krippendorff_alpha(mat, level="ordinal", ordinal_map=severity_map), 3)
            ck = None

        table_rows.append({
            "variable": label,
            "raters": n_raters,
            "items": total,
            "fleiss_kappa": fk if fk is not None else "---",
            "krippendorff_alpha": ak,
            "mean_pairwise_cohen_kappa": ck if ck is not None else "---",
            "majority_threshold": f">={limiar_maioria}/{n_raters}",
            "majority_proportion": f"{ok}/{total}",
            "majority_percent": round(pct, 1),
        })

    # Save agreement table CSV
    with open(output_csv, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(table_rows[0].keys()))
        writer.writeheader()
        writer.writerows(table_rows)

    print(f"[OK] {output_json} written ({len(gold_standard)} items, {n_raters} raters).")
    print(f"[OK] {output_csv} written with agreement indices.\n")
    print("=== ROWS READY FOR A LATEX TABLE ===")
    for r in table_rows:
        fk_s = f"{r['fleiss_kappa']:.3f}".replace(".", ",") if isinstance(r["fleiss_kappa"], float) else "---"
        ak_s = f"{r['krippendorff_alpha']:.3f}".replace(".", ",")
        ck_s = f"{r['mean_pairwise_cohen_kappa']:.3f}".replace(".", ",") if isinstance(r['mean_pairwise_cohen_kappa'], float) else "---"
        pct_s = f"{r['majority_percent']:.0f}\\% ({r['majority_proportion']})"
        print(f"{r['variable']} & {fk_s} & {ak_s} & {ck_s} & {pct_s} \\\\")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate gold-standard JSON and agreement CSV.")
    parser.add_argument("--csv", required=True, help="Path to the questionnaire answers CSV.")
    parser.add_argument("--metadata", default=None, help="JSON opcional com textos e metadata dos estimulos.")
    parser.add_argument("--adjudications", default=None, help="Optional JSON with manual tie-breaks.")
    parser.add_argument("--output-json", default="gold_standard.json", help="Output JSON file.")
    parser.add_argument("--output-csv", default="agreement.csv", help="Output CSV file.")
    args = parser.parse_args()

    process_form(
        csv_path=args.csv,
        metadados_path=args.metadata,
        adjudicacoes_path=args.adjudications,
        output_json=args.output_json,
        output_csv=args.output_csv,
    )

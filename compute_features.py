"""
compute_features.py
-------------------
Auto-fills columns L–Q (Length_AA, MW_Da, GRAVY, Charge_pH7, pI, Aromaticity)
in BBB_Peptide_DB_v2.xlsx from the Sequence column (G).

Usage:
    pip install biopython pandas openpyxl
    python compute_features.py BBB_Peptide_DB_v2.xlsx
"""

import sys
import re
from pathlib import Path

try:
    import pandas as pd
    from openpyxl import load_workbook
    from Bio.SeqUtils.ProtParam import ProteinAnalysis
except ImportError:
    sys.exit("Missing dependency. Run:  pip install biopython pandas openpyxl")

VALID_AA = set("ACDEFGHIKLMNPQRSTVWY")
AUTO_COLS = {
    "L": "Length_AA",
    "M": "MW_Da",
    "N": "GRAVY",
    "O": "Charge_pH7",
    "P": "pI",
    "Q": "Aromaticity",
}

def clean_sequence(seq: str) -> str | None:
    """Return uppercase single-letter AA sequence, or None if invalid."""
    if not isinstance(seq, str):
        return None
    seq = seq.strip().upper()
    # Remove common non-standard annotations in brackets
    seq = re.sub(r"\(.*?\)", "", seq)
    seq = re.sub(r"\[.*?\]", "", seq)
    seq = re.sub(r"[^A-Z]", "", seq)
    if not seq or seq in ("UNKNOWN", "N/A", ""):
        return None
    invalid = set(seq) - VALID_AA
    if invalid:
        print(f"  Non-standard residues {invalid} in '{seq}' — skipping")
        return None
    return seq

def compute(seq: str) -> dict:
    pa = ProteinAnalysis(seq)
    return {
        "Length_AA":   len(seq),
        "MW_Da":       round(pa.molecular_weight(), 2),
        "GRAVY":       round(pa.gravy(), 3),
        "Charge_pH7":  round(pa.charge_at_pH(7.0), 2),
        "pI":          round(pa.isoelectric_point(), 2),
        "Aromaticity": round(pa.aromaticity(), 4),
    }

def process(filepath: str) -> None:
    path = Path(filepath)
    if not path.exists():
        sys.exit(f"File not found: {filepath}")

    wb = load_workbook(path)
    ws = wb["Data"]

    # Row 2 has column names; data starts at row 3
    # Find column indices by scanning row 2
    col_map = {}
    for cell in ws[2]:
        if cell.value:
            col_map[cell.value] = cell.column

    seq_col = col_map.get("Sequence")
    if seq_col is None:
        sys.exit("Could not find 'Sequence' column in row 2 of Data sheet.")

    target_cols = {
        "Length_AA":   col_map.get("Length_AA"),
        "MW_Da":       col_map.get("MW_Da"),
        "GRAVY":       col_map.get("GRAVY"),
        "Charge_pH7":  col_map.get("Charge_pH7"),
        "pI":          col_map.get("pI"),
        "Aromaticity": col_map.get("Aromaticity"),
    }

    updated = 0
    skipped = 0

    for row in ws.iter_rows(min_row=3, max_row=ws.max_row):
        seq_cell = row[seq_col - 1]
        raw_seq  = seq_cell.value

        if not raw_seq or str(raw_seq).strip() in ("", "[script]"):
            continue

        seq = clean_sequence(str(raw_seq))
        if seq is None:
            skipped += 1
            continue

        try:
            features = compute(seq)
        except Exception as e:
            print(f" Row {seq_cell.row}: could not compute ({e})")
            skipped += 1
            continue

        for feat, col_idx in target_cols.items():
            if col_idx is not None:
                ws.cell(row=seq_cell.row, column=col_idx).value = features[feat]

        updated += 1

    wb.save(path)
    print(f"\n Done — {updated} rows updated, {skipped} skipped.")
    print(f"   Saved: {path.resolve()}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    process(sys.argv[1])

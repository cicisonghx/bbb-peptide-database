# BBB Peptide Database

A curated database of peptides that facilitate cargo delivery across the blood–brain barrier (BBB), with companion scripts for automated physicochemical feature computation.

> **Status:** Database under active curation — Excel file not yet publicly available.

---

## Overview

This project systematically compiles literature-reported BBB-targeting peptides and their experimental delivery outcomes. Each entry records peptide identity, cargo type, experimental model, and quantitative BBB delivery metrics (expressed as fold-change over non-targeted controls, Log₁₀Fold).

The goal is to support downstream machine learning analysis of structure–activity relationships for BBB-targeting peptides.

---

## Repository contents

| File | Description |
|------|-------------|
| `compute_features.py` | Computes peptide physicochemical properties from sequence and writes them back into the database Excel file |
| `BBB_Peptide_DB.xlsx` | *(Not yet public)* Curated database — Literature_Data sheet |

---

## Database structure

The Excel database (`BBB_Peptide_DB.xlsx`) contains a `Literature_Data` sheet with the following column groups:

| Columns | Group | Key fields |
|---------|-------|-----------|
| A–E | Paper | Paper_ID, DOI, Year, First_Author, Journal |
| F–K | Peptide identity | Peptide_ID, Sequence, Mechanism, Receptor_Target, Modifications |
| L–Q | Auto-computed | Length_AA, MW_Da, GRAVY, Charge_pH7, pI, Aromaticity |
| R–W | Cargo | Cargo_Name, Cargo_Type, Cargo_MW_kDa, Conjugation_Type |
| X–Z | Complex | Complex_Size_nm, Complex_PDI, Complex_Charge_mV |
| AA–AK | Experiment & Results | BBB_Model, Exp_Model, Metric_Value, Fold_vs_Control, Log₁₀Fold |

---

## compute_features.py

Reads all rows in `Literature_Data` where column G (Sequence) is filled, computes six physicochemical properties using **BioPython ProtParam**, and writes results back into columns L–Q.

**Properties computed**

| Column | Property | Method |
|--------|----------|--------|
| L | Length_AA | `len(sequence)` |
| M | MW_Da | Molecular weight (Da) |
| N | GRAVY | Kyte–Doolittle hydropathicity |
| O | Charge_pH7 | Net charge at pH 7.0 |
| P | pI | Isoelectric point |
| Q | Aromaticity | Fraction of Phe + Trp + Tyr |

**Installation**

```bash
pip install biopython pandas openpyxl
```

**Usage**

```bash
python compute_features.py BBB_Peptide_DB.xlsx
```

The script saves a `.backup.xlsx` before overwriting, so the original is always preserved.

---

## Requirements

- Python 3.8+
- biopython ≥ 1.79
- pandas
- openpyxl

---

## Citation

Database manuscript in preparation. Please check back for citation details.

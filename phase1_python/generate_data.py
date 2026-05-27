"""
Pharma Batch Quality & Deviation Analysis
Phase 1: Synthetic data generation

Generates three CSV files:
  data/batches.csv        — one row per manufactured batch
  data/quality_tests.csv  — multiple test results per batch
  data/deviations.csv     — deviation / CAPA records linked to batches
"""

import random
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

# ── reproducibility ──────────────────────────────────────────────────────────
SEED = 42
random.seed(SEED)
np.random.seed(SEED)

OUTPUT_DIR = Path(__file__).parent.parent / "data"
OUTPUT_DIR.mkdir(exist_ok=True)

# ── reference data ───────────────────────────────────────────────────────────
PRODUCTS = [
    {"code": "TAB-001", "name": "Metformin 500mg Tablets",        "form": "Tablet",    "batch_size_kg": 200},
    {"code": "TAB-002", "name": "Atorvastatin 20mg Tablets",      "form": "Tablet",    "batch_size_kg": 150},
    {"code": "CAP-001", "name": "Amoxicillin 250mg Capsules",     "form": "Capsule",   "batch_size_kg": 120},
    {"code": "CAP-002", "name": "Omeprazole 20mg Capsules",       "form": "Capsule",   "batch_size_kg": 100},
    {"code": "SYR-001", "name": "Paracetamol 250mg/5mL Syrup",   "form": "Syrup",     "batch_size_kg": 500},
    {"code": "INJ-001", "name": "Insulin 100IU/mL Injection",     "form": "Injection", "batch_size_kg": 80},
]

SITES = ["Site-A Mumbai", "Site-B Pune", "Site-C Hyderabad"]

OPERATORS = [f"OP{str(i).zfill(3)}" for i in range(1, 21)]
ANALYSTS  = [f"AN{str(i).zfill(3)}" for i in range(1, 16)]
EQUIPMENT = [f"EQ{str(i).zfill(3)}" for i in range(1, 11)]

# Quality tests per dosage form with (spec_min, spec_max, unit, typical_mean, typical_std)
TESTS_BY_FORM = {
    "Tablet": [
        ("Assay (%)",             98.0, 102.0, "%",    100.0, 0.8),
        ("Dissolution (%)",       80.0, 110.0, "%",     95.0, 4.0),
        ("Hardness (kP)",          4.0,  10.0, "kP",    6.5,  0.8),
        ("Disintegration (min)",   0.0,  15.0, "min",   8.0,  2.0),
        ("Friability (%)",         0.0,   1.0, "%",     0.4,  0.15),
        ("Moisture (%)",           0.0,   3.0, "%",     1.5,  0.4),
        ("Weight Variation (%)",  -5.0,   5.0, "%",     0.0,  1.2),
    ],
    "Capsule": [
        ("Assay (%)",             98.0, 102.0, "%",   100.0, 0.9),
        ("Dissolution (%)",       80.0, 110.0, "%",    93.0, 4.5),
        ("Disintegration (min)",   0.0,  30.0, "min",  15.0, 4.0),
        ("Moisture (%)",           0.0,   6.0, "%",     3.0, 0.7),
        ("Weight Variation (%)",  -7.5,   7.5, "%",     0.0, 1.5),
    ],
    "Syrup": [
        ("Assay (%)",             95.0, 105.0, "%",   100.0, 1.2),
        ("pH",                     3.5,   5.5, "pH",    4.5, 0.3),
        ("Viscosity (cP)",        50.0, 200.0, "cP",  120.0, 15.0),
        ("Specific Gravity",       1.10,  1.30, "g/mL", 1.20, 0.02),
        ("Microbial Count (cfu/mL)", 0.0, 100.0, "cfu/mL", 20.0, 10.0),
    ],
    "Injection": [
        ("Assay (%)",             95.0, 105.0, "%",   100.0, 1.0),
        ("pH",                     6.6,   8.0, "pH",    7.3, 0.2),
        ("Particulate Matter",     0.0,   10.0, "count",  2.0, 1.5),
        ("Endotoxin (EU/mL)",      0.0,    0.5, "EU/mL",  0.1, 0.05),
        ("Sterility",              0.0,    0.0, "pass/fail", 0.0, 0.0),  # special-cased below
    ],
}

DEVIATION_TYPES = [
    "Process Deviation",
    "Equipment Failure",
    "Environmental Excursion",
    "Human Error",
    "Raw Material Issue",
    "Documentation Error",
]

SEVERITIES = ["Critical", "Major", "Minor"]
SEVERITY_WEIGHTS = [0.10, 0.30, 0.60]

CAPA_STATUSES = ["Open", "In Progress", "Closed"]

ROOT_CAUSES = [
    "Calibration drift in instrument",
    "Operator did not follow SOP",
    "Raw material out-of-spec",
    "HVAC system failure",
    "Equipment wear and tear",
    "Incorrect weighing procedure",
    "Documentation error during batch record review",
    "Temperature excursion in storage area",
    "Cross-contamination from previous batch",
    "Software glitch in automated system",
]

DESCRIPTIONS = {
    "Process Deviation":        "Batch mixing time exceeded by {n} minutes during granulation step.",
    "Equipment Failure":        "Coating pan motor failure observed mid-process on equipment {eq}.",
    "Environmental Excursion":  "Temperature in manufacturing area rose to {t}°C, exceeding 25°C limit.",
    "Human Error":              "Analyst recorded incorrect volume during in-process sampling.",
    "Raw Material Issue":       "Active pharmaceutical ingredient lot {lot} showed moisture above specification.",
    "Documentation Error":      "Batch manufacturing record page {p} found incomplete post-review.",
}

# ── helper ────────────────────────────────────────────────────────────────────

def random_date(start: date, end: date) -> date:
    return start + timedelta(days=random.randint(0, (end - start).days))


def oos_result(spec_min, spec_max, mean, std):
    """Return a value clearly outside [spec_min, spec_max]."""
    if random.random() < 0.5:
        return round(spec_min - abs(np.random.normal(0, std * 1.5)) - 0.1, 2)
    else:
        return round(spec_max + abs(np.random.normal(0, std * 1.5)) + 0.1, 2)


# ── Phase 1a: batches ─────────────────────────────────────────────────────────

def generate_batches(n: int = 300) -> pd.DataFrame:
    start = date(2023, 1, 1)
    end   = date(2024, 12, 31)

    rows = []
    for i in range(1, n + 1):
        prod = random.choice(PRODUCTS)
        mfg_date = random_date(start, end)
        shelf_life_days = random.choice([365, 548, 730])  # 1, 1.5, or 2 years
        exp_date = mfg_date + timedelta(days=shelf_life_days)

        theoretical = prod["batch_size_kg"]
        yield_pct   = np.random.normal(97.5, 1.8)
        yield_pct   = round(np.clip(yield_pct, 88.0, 101.0), 2)
        actual_kg   = round(theoretical * yield_pct / 100, 2)

        # ~94 % pass rate at batch level; low yield → higher rejection chance
        if yield_pct < 93.0 and random.random() < 0.6:
            status = "Rejected"
        elif yield_pct < 95.0 and random.random() < 0.15:
            status = "Rejected"
        elif random.random() < 0.03:
            status = "Under Review"
        else:
            status = "Approved"

        rows.append({
            "batch_id":           f"BCH{str(i).zfill(4)}",
            "product_code":       prod["code"],
            "product_name":       prod["name"],
            "dosage_form":        prod["form"],
            "manufacturing_site": random.choice(SITES),
            "operator_id":        random.choice(OPERATORS),
            "manufacturing_date": mfg_date,
            "expiry_date":        exp_date,
            "batch_size_kg":      theoretical,
            "yield_actual_kg":    actual_kg,
            "yield_pct":          yield_pct,
            "batch_status":       status,
        })

    df = pd.DataFrame(rows).sort_values("manufacturing_date").reset_index(drop=True)
    return df


# ── Phase 1b: quality tests ───────────────────────────────────────────────────

def generate_quality_tests(batches: pd.DataFrame) -> pd.DataFrame:
    rows = []
    test_id = 1

    for _, batch in batches.iterrows():
        form  = batch["dosage_form"]
        tests = TESTS_BY_FORM[form]
        b_id  = batch["batch_id"]
        # Rejected batches have a higher chance of at least one failing test
        force_fail = (batch["batch_status"] == "Rejected")

        fail_injected = False
        for test_name, spec_min, spec_max, unit, mean, std in tests:

            # Sterility test for injections: always pass unless batch rejected
            if test_name == "Sterility":
                result_val = 0.0
                if force_fail and not fail_injected and random.random() < 0.3:
                    result_val = 1.0
                    fail_injected = True
                result_status = "Fail" if result_val > 0 else "Pass"
                rows.append({
                    "test_id":        f"TST{str(test_id).zfill(5)}",
                    "batch_id":       b_id,
                    "test_name":      test_name,
                    "test_date":      batch["manufacturing_date"] + timedelta(days=random.randint(1, 5)),
                    "spec_min":       spec_min,
                    "spec_max":       spec_max,
                    "unit":           unit,
                    "result_value":   result_val,
                    "result_status":  result_status,
                    "analyst_id":     random.choice(ANALYSTS),
                    "equipment_id":   random.choice(EQUIPMENT),
                })
                test_id += 1
                continue

            # Normal distribution result; small chance of OOS
            oos_prob = 0.35 if (force_fail and not fail_injected) else 0.03
            if random.random() < oos_prob:
                result_val = oos_result(spec_min, spec_max, mean, std)
                result_status = "OOS"
                fail_injected = True
            else:
                result_val = round(np.clip(np.random.normal(mean, std), spec_min - std, spec_max + std), 2)
                result_val = round(np.clip(result_val, spec_min, spec_max), 2)
                result_status = "Pass"

            rows.append({
                "test_id":        f"TST{str(test_id).zfill(5)}",
                "batch_id":       b_id,
                "test_name":      test_name,
                "test_date":      batch["manufacturing_date"] + timedelta(days=random.randint(1, 5)),
                "spec_min":       spec_min,
                "spec_max":       spec_max,
                "unit":           unit,
                "result_value":   result_val,
                "result_status":  result_status,
                "analyst_id":     random.choice(ANALYSTS),
                "equipment_id":   random.choice(EQUIPMENT),
            })
            test_id += 1

    return pd.DataFrame(rows)


# ── Phase 1c: deviations ──────────────────────────────────────────────────────

def generate_deviations(batches: pd.DataFrame) -> pd.DataFrame:
    rows = []
    dev_id = 1

    for _, batch in batches.iterrows():
        b_id = batch["batch_id"]

        # ~40 % of batches have at least one deviation
        if random.random() > 0.40:
            continue

        # Rejected / under-review batches get more deviations
        if batch["batch_status"] == "Rejected":
            n_devs = random.choices([1, 2, 3], weights=[0.4, 0.4, 0.2])[0]
        elif batch["batch_status"] == "Under Review":
            n_devs = random.choices([1, 2],    weights=[0.6, 0.4])[0]
        else:
            n_devs = 1

        for _ in range(n_devs):
            dev_type  = random.choice(DEVIATION_TYPES)
            severity  = random.choices(SEVERITIES, weights=SEVERITY_WEIGHTS)[0]
            dev_date  = batch["manufacturing_date"] + timedelta(days=random.randint(0, 7))

            # CAPA closure depends on severity
            if severity == "Critical":
                capa_status = random.choices(CAPA_STATUSES, weights=[0.10, 0.25, 0.65])[0]
            elif severity == "Major":
                capa_status = random.choices(CAPA_STATUSES, weights=[0.15, 0.35, 0.50])[0]
            else:
                capa_status = random.choices(CAPA_STATUSES, weights=[0.20, 0.30, 0.50])[0]

            closure_date = None
            if capa_status == "Closed":
                closure_days = {"Critical": (14, 45), "Major": (7, 30), "Minor": (3, 20)}[severity]
                closure_date = dev_date + timedelta(days=random.randint(*closure_days))

            # Build description
            tmpl = DESCRIPTIONS.get(dev_type, "Deviation observed during batch processing.")
            description = tmpl.format(
                n=random.randint(5, 30),
                eq=random.choice(EQUIPMENT),
                t=round(random.uniform(26, 32), 1),
                lot=f"RM{random.randint(1000,9999)}",
                p=random.randint(1, 20),
            )

            rows.append({
                "deviation_id":   f"DEV{str(dev_id).zfill(4)}",
                "batch_id":       b_id,
                "product_code":   batch["product_code"],
                "deviation_date": dev_date,
                "deviation_type": dev_type,
                "severity":       severity,
                "description":    description,
                "root_cause":     random.choice(ROOT_CAUSES),
                "assigned_to":    random.choice(OPERATORS),
                "capa_status":    capa_status,
                "closure_date":   closure_date,
            })
            dev_id += 1

    return pd.DataFrame(rows)


# ── main ──────────────────────────────────────────────────────────────────────

def main():
    print("Generating batch records ...")
    batches = generate_batches(300)

    print("Generating quality test results ...")
    tests = generate_quality_tests(batches)

    print("Generating deviation records ...")
    deviations = generate_deviations(batches)

    # Save
    batches_path    = OUTPUT_DIR / "batches.csv"
    tests_path      = OUTPUT_DIR / "quality_tests.csv"
    deviations_path = OUTPUT_DIR / "deviations.csv"

    batches.to_csv(batches_path, index=False)
    tests.to_csv(tests_path, index=False)
    deviations.to_csv(deviations_path, index=False)

    # Summary
    print("\n--- Dataset summary ---")
    print(f"batches.csv        : {len(batches):>5} rows  ->  {batches_path}")
    print(f"quality_tests.csv  : {len(tests):>5} rows  ->  {tests_path}")
    print(f"deviations.csv     : {len(deviations):>5} rows  ->  {deviations_path}")

    print("\nBatch status breakdown:")
    print(batches["batch_status"].value_counts().to_string())

    print("\nTest result breakdown:")
    print(tests["result_status"].value_counts().to_string())

    print("\nDeviation severity breakdown:")
    print(deviations["severity"].value_counts().to_string())

    print("\nCAPA status breakdown:")
    print(deviations["capa_status"].value_counts().to_string())
    print("------------------------------------------------------------")


if __name__ == "__main__":
    main()

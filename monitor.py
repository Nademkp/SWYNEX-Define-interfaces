import csv
import os
import re
import sys
from datetime import datetime

# ---- Interface constants (from INTERFACE_SPEC.md sections 2-5) ----
INPUT_FIELDS = ["sample_id", "timestamp", "sensor", "value", "threshold", "status"]
OUTPUT_FIELDS = INPUT_FIELDS + ["unit", "result", "reason"]

SENSORS = {
    "voltage": ("V", 0, 100),
    "current": ("A", 0, 100),
    "temperature": ("degC", -10, 100),
}

STATUSES = {"open", "pending", "closed"}

ID_PATTERN = re.compile(r"^SAMPLE-\d{4}$")


def to_number(text):
    """Return the number as a float, or None if blank or not a number."""
    try:
        return float(text.strip())
    except ValueError:
        return None


def check_numbers(row):
    """Return a reason text if the row breaks rules 3-6, else None."""
    sensor = row["sensor"].strip()
    if sensor not in SENSORS:
        return f"unknown sensor '{sensor}'"
    unit, low, high = SENSORS[sensor]
    for field in ("value", "threshold"):
        number = to_number(row[field])
        if number is None:
            return f"{field} is blank or not a number"
        if not low <= number <= high:
            return f"{field} {number:g} is outside the allowed range {low} to {high}"
    return None


def validate(row, seen_ids):
    """Return a reason text if the row is INVALID, else None."""
    sid = row["sample_id"].strip()
    if not sid:
        return "sample_id is blank"
    if not ID_PATTERN.match(sid):
        return "sample_id must be SAMPLE- plus 4 digits"
    if sid in seen_ids:
        return "sample_id is a duplicate"
    try:
        datetime.strptime(row["timestamp"].strip(), "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        return "timestamp must look like 2026-01-01T08:00:00Z"
    problem = check_numbers(row)
    if problem:
        return problem
    if row["status"].strip() not in STATUSES:
        return "status must be open, pending or closed"
    return None


def evaluate(row, seen_ids):
    """Return (unit, result, reason) for one row."""
    sensor = row["sensor"].strip()
    unit = SENSORS[sensor][0] if sensor in SENSORS else ""

    reason = validate(row, seen_ids)
    if reason:
        return unit, "INVALID", reason

    seen_ids.add(row["sample_id"].strip())
    value = to_number(row["value"])
    threshold = to_number(row["threshold"])

    if value > threshold:
        return unit, "ALERT", f"value {value:g} {unit} exceeds threshold {threshold:g} {unit}"
    return unit, "OK", f"value {value:g} {unit} is within threshold {threshold:g} {unit}"


def run(in_path, out_path):
    """Read the input CSV, evaluate every row, write the output CSV.
    Returns 0 on success, 2 when the program must stop (spec section 6)."""
    try:
        with open(in_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            if reader.fieldnames != INPUT_FIELDS:
                print(f"header must be: {','.join(INPUT_FIELDS)}")
                return 2
            rows = list(reader)
    except FileNotFoundError:
        print(f"input file not found: {in_path}")
        return 2

    if not rows:
        print("no samples found in input")
        return 2

    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    seen_ids = set()
    counts = {"OK": 0, "ALERT": 0, "INVALID": 0}

    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=OUTPUT_FIELDS)
        writer.writeheader()
        for raw in rows:
            # copy the 6 original columns unchanged (a missing cell becomes "")
            row = {k: (raw.get(k) or "") for k in INPUT_FIELDS}
            unit, result, reason = evaluate(row, seen_ids)
            counts[result] += 1
            print(f"[{result:7}] {row['sample_id']} ({row['sensor']}): {reason}")
            writer.writerow({**row, "unit": unit, "result": result, "reason": reason})

    print(f"\nTotal: {len(rows)} | OK: {counts['OK']} | "
          f"ALERT: {counts['ALERT']} | INVALID: {counts['INVALID']}")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python monitor.py <input.csv> <output.csv>")
        sys.exit(2)
    sys.exit(run(sys.argv[1], sys.argv[2]))
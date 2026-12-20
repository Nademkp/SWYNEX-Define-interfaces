# SWYNEX Task 01 - Define interfaces (Sensor monitor, simulated)

All data in this repository is **synthetic practice data** supplied for the task. It contains no credentials, personal data or real systems.

## What this project does
The monitor reads samples from a virtual sensor feed, checks each sample against its threshold, and writes one result (OK, ALERT or INVALID) for each sample.

## Files in this repository
| Path | What it is |
|---|---|
| `INTERFACE_SPEC.md` | The deliverable: virtual sensor interface and units |
| `monitor.py` | Program that applies the interface to a CSV file |
| `data/` | Original supplied files, unchanged |
| `tests/` | Synthetic test inputs I created (empty file, constraint violation) |
| `output/` | Result files from the test runs |
| `logs/` | Terminal output of each test (evidence) |
| `validation/validation-template.csv` | Test table: expected, observed, pass/fail, evidence |
| `screenshots/` | Screenshots of the test runs |

## Tools
- Python 3.14.11 
- VS Code
- Git and GitHub

No extra packages are needed. The program uses only Python's standard library.

## How to reproduce
1. Download or clone this repository.
2. Open a terminal in the project folder.
3. Run the normal case:
   ```
   python monitor.py data/practice-data.csv output/T01_results.csv
   ```
4. Run the other tests:
   ```
   python monitor.py tests/synthetic_empty.csv output/T02_results.csv
   python monitor.py tests/synthetic_violation.csv output/T03_results.csv
   ```
5. Compare your results with `validation/validation-template.csv`.

## Original-to-output workflow
`data/practice-data.csv` (never edited) -> `monitor.py` checks every row against `INTERFACE_SPEC.md` -> `output/T01_results.csv` (the 6 original columns plus `unit`, `result` and `reason`).

Result on the practice data: 24 samples, 11 OK, 13 ALERT, 0 INVALID.

## Validation summary
| ID | Case | Result |
|---|---|---|
| T01 | Normal input | PASS: 24 samples, 11 OK, 13 ALERT, 0 INVALID, exit code 0 |
| T02 | Empty input (header only) | PASS: message "no samples found in input", exit code 2, no output file created |
| T03 | Constraint violation | PASS: 1 OK, 0 ALERT, 2 INVALID (500 V out of range, unknown sensor), exit code 0 |

Details and evidence are in `validation/validation-template.csv` and `logs/`.

## Assumptions
- Units: voltage in V, current in A, temperature in degC (assumed, because the data dictionary gives no units)
- Allowed ranges: voltage 0 to 100, current 0 to 100, temperature -10 to 100 (limits inclusive)
- `threshold` is an upper limit, and a value equal to the threshold is OK.
- `status` does not change the result because the data dictionary does not explain what open, pending or closed mean.

## Changes made to the input
None. The original files in `data/` (`practice-data.csv`, `data-dictionary.csv`, `mock-input.json`) were never edited. The program only reads them and writes its results to separate files in `output/`.

## Limitations
1. The monitor uses simulated practice data only. It has not been tested with real hardware or real sensor timing.
2. It only checks upper limits (value > threshold). Readings that are dangerously low, but still inside the allowed range, are reported as OK.
3. The units and allowed ranges are my own assumptions, because the data dictionary does not give them. They must be re-checked before the spec is used with real sensors.
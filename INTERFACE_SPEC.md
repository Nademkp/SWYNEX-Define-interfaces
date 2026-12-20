# Interface Specification - Virtual Sensor Monitor
Task 01 - Define interfaces. All data is synthetic practice data.

## 1. Purpose
The monitor reads samples from a virtual sensor feed, checks each samples against its threshold, and writes one result (OK, ALERT or INVALID) for each sample..

## 2. Input interface
CSV file with a header row and exactly these 6 columns, in this order:

| Field | Type | Rule |
|---|---|---|
| sample_id | text | `SAMPLE-` plus 4 digits, unique, kept as text |
| timestamp | text | ISO 8601 UTC, `YYYY-MM-DDTHH:MM:SSZ` |
| sensor | text | `voltage`, `current` or `temperature` |
| value | number | inside the allowed range for its sensor (section 3) |
| threshold | number | inside the allowed range for its sensor (section 3) |
| status | text | `open`, `pending` or `closed` |

## 3. Units and ranges

| Sensor | Unit | Allowed range |
|---|---|---|
| voltage | V | 0 to 100 |
| current | A | 0 to 100 |
| temperature | degC | -10 to 100 |

Range limits are inclusive, so exactly 100 V is valid.

### Assumptions

**Threshold**
- Gap: The data dictionary does not say whether threshold is an upper or lower limit.
- Evidence: SAMPLE-0003 has value 71 and threshold 56, so the value is greater than the threshold. SAMPLE-0005 has value 17 and threshold 48, so the value is less than the threshold.
- Decision: I treat threshold as an upper limit. A sample is an ALERT when value is greater than threshold. A value equal to the threshold is OK.

**Units**
- Gap: The data dictionary does not give the unit of voltage, current or temperature values.
- Evidence: Voltage values run from 19 to 87, which is a believable size in volts (millivolts would be in the thousands, kilovolts far too large). Current values run from 9 to 72, which fits amperes; milliamperes would be thousands and kiloamperes unrealistically large for a sensor. Temperature values run from 6 to 92, which fits degrees Celsius from a cool day up to a hot motor. The numbers could also be read as Fahrenheit, but Celsius is the standard engineering unit.
- Decision: I assume voltage is in V, current is in A and temperature is in degC. Allowed ranges are voltage 0 to 100, current 0 to 100 and temperature -10 to 100 (limits inclusive).

## 4. Processing rule
A row is checked for INVALID first. Only valid rows get OK or ALERT.
- ALERT when value is greater than threshold (threshold is an upper limit).
- OK when value is less than or equal to threshold.
- INVALID when any of these is true:
  1. sample_id is blank, does not match SAMPLE- plus 4 digits, or repeats an earlier row
  2. timestamp is not in the form YYYY-MM-DDTHH:MM:SSZ
  3. sensor is not voltage, current or temperature
  4. value is blank or not a number
  5. threshold is blank or not a number
  6. value or threshold is outside the allowed range for its sensor
  7. status is not open, pending or closed
- The status field does not change the result because the data dictionary does not explain what open, pending or closed mean, so there is no rule to base a decision on.

## 5. Output interface
CSV file with a header row. The 6 original columns are copied unchanged, plus 3 new columns:

| New column | What it holds |
|---|---|
| unit | V, A or degC (blank if the sensor is unknown) |
| result | OK, ALERT or INVALID |
| reason | plain-text explanation for every row |

## 6. Error handling

| Situation | Keep going or stop? | Message |
|---|---|---|
| One row is bad | Keep going | Row marked INVALID, reason given in the `reason` column |
| Header only, no rows | Stop | no samples found in input |
| Input file does not exist | Stop | input file not found: (file name) |
| Header is wrong | Stop | header must be: (the 6 expected names) |

When the program stops, it writes no output file and ends with a non-zero exit code.

## 7. Limitations
1. The monitor uses simulated practice data only. It has not been tested with real hardware or real sensor timing.
2. It only checks upper limits (value > threshold). Readings that are dangerously low, but still inside the allowed range, are reported as OK.
3. The units and allowed ranges are my own assumptions, because the data dictionary does not give them. They must be re-checked before the spec is used with real sensors.
# Requirements Verification Questions - Module 3a

## Q1: What should the tool return when an employee has no claims?

**Options:**
- A. An empty JSON list `[]`
- B. An error message saying "No claims found"
- C. A JSON object with a message field
- D. Other (please describe)

**Recommended:** A

**Reasoning:** An empty list is the simplest and most standard way to represent "no results". The test `test_an_unknown_employee_gets_no_claims` expects `claims_for("E999") == []`, confirming this choice.

**[Answer]:** : A

---

## Q2: Should the tool validate that the asker_id matches an employee in employees.csv?

**Options:**
- A. Yes, raise an error if the employee ID is not in employees.csv
- B. No, just filter claims and return an empty list if no match
- C. Yes, but only log a warning, don't raise an error
- D. Other (please describe)

**Recommended:** B

**Reasoning:** The test `test_an_unknown_employee_gets_no_claims` expects an empty list for E999 (who doesn't exist), not an error. This is simpler and more robust.

**[Answer]:** : B

---

## Q3: How should the tool sort claims when multiple claims exist for one employee?

**Options:**
- A. By submitted_on date, newest first
- B. By expense_date, newest first
- C. By claim_id in reverse alphabetical order
- D. Other (please describe)

**Recommended:** A

**Reasoning:** The task says "newest first" and claims are typically sorted by when they were submitted. The test `test_claims_come_newest_first` checks that E012's claims come in order EXP-0031 (submitted 2026-12-02), then EXP-0027 (submitted 2026-11-21), confirming submission date order.

**[Answer]:** : A

---

## Q4: Which fields from the CSV should the tool return in the JSON output?

**Options:**
- A. All fields from the CSV exactly as they are
- B. All fields except decided_by (which may be internal)
- C. Only the fields mentioned in the test: claim_id, employee_id, expense_date, vendor, category, amount, status, submitted_on
- D. Other (please describe)

**Recommended:** C

**Reasoning:** The test `test_each_claim_has_the_described_fields` explicitly checks for these 8 fields. Including exactly these fields matches the test and covers all relevant claim information for an employee.

**[Answer]:** : C

---

## Q5: Should numeric amounts be returned as numbers or strings in the JSON?

**Options:**
- A. As numbers (integers or floats): `"amount": 650`
- B. As strings: `"amount": "650"`
- C. As strings with currency symbol: `"amount": "₹650"`
- D. Other (please describe)

**Recommended:** A

**Reasoning:** JSON best practice is to use numeric types for amounts. The description says "amounts in rupees", which tells the model the unit, but the value itself should be a number for the model to perform calculations if needed.

**[Answer]:** : A

---

## Q6: If the CSV file is missing or unreadable, what should the tool do?

**Options:**
- A. Raise an error with a clear message
- B. Return an empty list
- C. Log the error and return an empty list
- D. Other (please describe)

**Recommended:** A

**Reasoning:** A missing data file is a system configuration error, not a "no results" case. Raising an error helps developers catch setup issues quickly. This is different from "employee has no claims", which should return an empty list.

**[Answer]:** : A

---

## Assumptions

1. **CSV format is stable**: The expense_claims.csv structure won't change during this module. If fields are added later, the tool continues returning the same 8 fields.

2. **Date format in CSV**: The dates in the CSV (expense_date, submitted_on) are already in YYYY-MM-DD format, so no parsing or conversion is needed.

3. **No pagination needed**: All of an employee's claims fit in one response. If this becomes a problem in production, pagination would be added in a later module.

4. **Standard error for all logs**: Following the existing pattern from `search_handbook`, any logging uses Python's logging library which outputs to stderr by default.

5. **Empty string handling**: The CSV may have empty strings in fields like decided_by (for pending claims). These should be preserved as empty strings or null in the JSON output.

6. **Case sensitivity**: Employee IDs are case-sensitive (E012 vs e012 are different), following the data format.

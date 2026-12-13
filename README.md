# qa-iban

Check Qatar IBANs on your own computer. Catch typos in one IBAN or check a CSV export and get a report with record numbers and error reasons, without copying account numbers or other input cells into the report. No network requests, runtime dependencies or telemetry.

**What a pass means:** the value has the Qatar IBAN structure and the MOD 97-10 checksum matches. It does not verify the bank code against a directory, confirm that the account exists, identify its owner, approve a transfer or validate a payroll file. Confirm payment details through a trusted channel before sending money.

## Try it

Requires Python 3.10 or newer. From the extracted source folder, install in an activated virtual environment with `python -m pip install .`. You can also skip installing on macOS or Linux by running `PYTHONPATH=src python3 -m qa_iban` in place of `qa-iban` below. Package installation may download build tools; once installed, the utility itself works offline.

```sh
qa-iban check
qa-iban format
qa-iban csv examples/sample.csv
qa-iban csv export.csv --column IBAN > iban-report.csv
```

`check` and `format` each accept one line on standard input. Try `QA70 ZZZZ 0123 4567 89AB CDEF GHIJ K`, a fabricated example using a placeholder bank code. `check` only prints the result; `format` deliberately prints the number in groups of four. Avoid entering real account numbers in shared terminals, command lines or saved logs.

`csv` accepts comma-separated UTF-8 with an optional BOM. The default header is `iban` (exact, case-sensitive, and used once). Keep input and report files separate, and never redirect output to the input path. Reports contain logical record numbers (header = 1), a status and a reason. A row with the wrong number of fields fails. A header-only file produces a header-only report. The sample includes one passing and one failing synthetic IBAN.

Exit codes: `0` = all checked values passed, `1` = one or more failed, `2` = usage, read or CSV parse error. If a CSV command returns `2`, discard any partial report.

## Python API

```python
from qa_iban import InvalidIBAN, validate

try:
    iban = validate("QA70 ZZZZ 0123 4567 89AB CDEF GHIJ K")
except InvalidIBAN as problem:
    print(problem)
else:
    assert iban.bank_code == "ZZZZ"  # Code printed in the value, not a lookup
```

ASCII lowercase is accepted. Spaces, tabs, newlines, non-breaking spaces and narrow non-breaking spaces are removed before checking. Other separators and non-ASCII lookalike letters or digits are rejected. `is_valid(value)` offers the same test when only a Boolean is needed.

## Tests and standards

With the package installed, run `python -m unittest discover -s tests -v`. On macOS or Linux without installing, run `PYTHONPATH=src python3 -m unittest discover -s tests -v`. Tests use fabricated inputs unless explicitly marked as a published standards example. Please do not put real IBANs in issues, test fixtures or pull requests.

- [Qatar Central Bank, IBAN Standards Annex 193](https://www.qcb.gov.qa/Documents/BankInstructions/EN/13-193.pdf), sections 2 and 5.2.
- [SWIFT IBAN Registry](https://www.swift.com/sites/default/files/files/iban-registry-100.txt), entry QA.

Independent utility, not affiliated with Qatar Central Bank, SWIFT or any bank. MIT license.

## بالعربي

أداة للمراجعة الأولية لأرقام الآيبان القطرية على جهازك من غير رفع ملفات أو بيانات. الأمر `qa-iban check` يفحص آيبان واحد من غير ما يطبعه، و`qa-iban csv examples/sample.csv` يجرب الفحص على ملف أمثلة وهمية. تقرير الفحص يعرض رقم السجل والنتيجة والسبب فقط. نجاح الفحص يعني إن شكل الآيبان ورقمَي التحقق صحيحين، مش إن الحساب موجود أو إن صاحبه هو المستفيد المقصود.

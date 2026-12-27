# Endocrinology question bank for Recall

A question bank for spaced repetition in the study app Recall, written from 386 Endotext review chapters on endocrinology. Every question and every sheet point is tied to a chapter and a page, which is given in the question's `source`.

This material is for private study and is not meant to be published. The source PDFs are not part of this repository.

## What is here

| Path | Content |
| --- | --- |
| `bank/qbank-endo.json` | The bank (format `qbank`, version 3, `bank_id` `endo-articles`, `bank_rev` 2): 12 categories, 1,066 sub-topics, 1,066 topic sheets, 6,001 questions |
| `bank/qbank-endo-images-1.json` to `-3.json` | The 227 pictures used by the sheets (format `qbank-images`, parts 1 to 3 of 3) |
| `report/report.md` | The report: outline, counts, how the answers were checked, gaps and limits |
| `report/report-tables.md` | Counts per article, all sub-topics, dropped questions, duplicate PDFs |
| `report/changes-revision-2.md` | The 153 questions changed in revision 2 |
| `report/check-output.txt` | Output of the rule checks run when the bank was built |
| `tools/check_bank.py` | A script that checks the bank files against the import rules |

## Using the bank

Import `bank/qbank-endo.json` and all three picture files into Recall. The four files belong together: the picture files carry the same `bank_id`, and every picture named in the bank is in one of them.

## Contents

| Category | Articles | Sheets | Questions |
| --- | --- | --- | --- |
| Thyroid | 55 | 110 | 608 |
| Adrenal and endocrine hypertension | 32 | 56 | 310 |
| Pituitary, hypothalamus and water balance | 43 | 86 | 420 |
| Diabetes mellitus and hypoglycemia | 65 | 214 | 1,075 |
| Lipids and lipoproteins | 50 | 130 | 939 |
| Obesity and energy balance | 30 | 94 | 646 |
| Calcium, bone and mineral metabolism | 28 | 101 | 836 |
| Female reproductive endocrinology | 15 | 57 | 399 |
| Male reproductive endocrinology | 19 | 73 | 361 |
| Growth, puberty and sex development | 15 | 59 | 190 |
| Neuroendocrine tumors and hereditary tumor syndromes | 16 | 38 | 94 |
| Systemic, environmental and tropical endocrinology | 18 | 48 | 123 |
| Total | 386 | 1,066 | 6,001 |

Of the questions, 4,907 have one best answer out of five and 1,094 are kprim (four statements, each true or false).

## Checking the files

```
python3 tools/check_bank.py
```

The script needs only Python 3. It checks the format fields, that every id is present and unique, that every link between questions, sheets and sub-topics resolves, that each single-answer question has exactly one right option, that every picture is present, used and of the type its name says, that each file is under 15 MB, and the text conventions. It prints `RESULT: all checks passed` when nothing is wrong.

## Limits

The bank has not been loaded into Recall itself. The chapters are reviews, so statements about trials and guidelines are as the chapters quote them. 59 of the 386 chapters date from 2019 or earlier; the year is in each question's source. See `report/report.md` for the full list.

# Endocrinology question bank for Recall

The study app Recall and a question bank for spaced repetition in it, written from 386 Endotext review chapters on endocrinology. Every question and every sheet point is tied to a chapter and a page, which is given in the question's `source`.

This material is for private study and is not meant to be published. The source PDFs are not part of this repository.

## What is here

| Path | Content |
| --- | --- |
| `docs/` | The Recall app: one page (`index.html`) with its offline helper (`sw.js`), install description and icons |
| `bank/qbank-endo.json` | The bank (format `qbank`, version 3, `bank_id` `endo-articles`, `bank_rev` 2): 12 categories, 1,066 sub-topics, 1,066 topic sheets, 6,001 questions |
| `bank/qbank-endo-images-1.json` to `-3.json` | The 227 pictures used by the sheets (format `qbank-images`, parts 1 to 3 of 3) |
| `report/report.md` | The report: outline, counts, how the answers were checked, gaps and limits |
| `report/report-tables.md` | Counts per article, all sub-topics, dropped questions, duplicate PDFs |
| `report/changes-revision-2.md` | The 153 questions changed in revision 2 |
| `report/check-output.txt` | Output of the rule checks run when the bank was built |
| `tools/check_bank.py` | A script that checks the bank files against the import rules |

## Using the bank

1. Open the app. To run it from a copy of this repository: `python3 -m http.server --directory docs 8000`, then open `http://localhost:8000`.
2. Go to **Data**, press the button that loads files, and select `bank/qbank-endo.json` and the three picture files together.
3. The app reports 6,001 questions and 1,066 topic sheets added and 227 pictures stored.

The four files belong together: the picture files carry the same `bank_id`, and every picture named in the bank is in one of them. The bank is loaded once per device. With cloud sync on, loading it on one device is enough: the app sends the bank and its pictures to the other devices through your own Supabase project.

## The app

`docs/` is the Recall app as it was built for another bank, with three changes so that the two can live side by side on the same site address (for example `<name>.github.io/studymeb` and `<name>.github.io/endoapp`):

- The database on the device is named `recall-qbank-endo` instead of `recall-qbank`. A browser keeps storage per site address, not per folder, so with one name both copies would share one bank and one set of answers.
- The offline cache is named `recall-endo-shell-...`, because each copy clears every `recall-shell-...` cache but its own.
- The page and the installed app are titled "Recall - Endocrinology".

## Hosting

The app is kept in `docs/` so that a site can be published from that folder alone. Do not publish the repository root: `bank/` would then be served to anyone. A GitHub Pages site is public on the internet even when its repository is private, and Pages on a private repository needs a paid GitHub plan. Published from `docs/`, only the program is public; the bank stays in the repository and reaches devices by file or through cloud sync.

## Cloud sync

Sync is set up in the app under **Data**, with the address and publishable key of your own Supabase project and an email and password. Nothing is stored in this repository. The project needs the setup script `supabase-setup.sql` run once; that file belongs to the app but is not in this repository.

The app keeps one bank and one set of answers per account. Signing in here with the account used for another bank merges the two banks and their progress on every device. To keep them apart, sign in with a different email in the same project, or use a second project.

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

The bank was loaded into the app in `docs/` in a browser, with a single-answer question, a kprim question and sheets with figures opened; cloud sync was not tried. The chapters are reviews, so statements about trials and guidelines are as the chapters quote them. 59 of the 386 chapters date from 2019 or earlier; the year is in each question's source. See `report/report.md` for the full list.

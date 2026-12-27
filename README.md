# Endocrinology question bank for Recall

The study app Recall and a question bank for spaced repetition in it, written from 386 Endotext review chapters on endocrinology. Every question and every sheet point is tied to a chapter and a page, which is given in the question's `source`.

The source PDFs are not part of this repository.

## What is here

| Path | Content |
| --- | --- |
| `docs/` | The Recall app: one page (`index.html`) with its offline helper (`sw.js`), install description and icons, and `cloud.js`, which names the site's cloud account |
| `bank/qbank-endo.json` | The bank (format `qbank`, version 3, `bank_id` `endo-articles`, `bank_rev` 2): 12 categories, 1,066 sub-topics, 1,066 topic sheets, 6,001 questions |
| `bank/qbank-endo-images-1.json` to `-3.json` | The 227 pictures used by the sheets (format `qbank-images`, parts 1 to 3 of 3) |
| `report/report.md` | The report: outline, counts, how the answers were checked, gaps and limits |
| `report/report-tables.md` | Counts per article, all sub-topics, dropped questions, duplicate PDFs |
| `report/changes-revision-2.md` | The 153 questions changed in revision 2 |
| `report/check-output.txt` | Output of the rule checks run when the bank was built |
| `supabase-setup.sql` | The script that prepares a Supabase project for cloud sync; run once in the project's SQL editor |
| `tools/check_bank.py` | A script that checks the bank files against the import rules |

## Using the bank

1. Open the app. To run it from a copy of this repository: `python3 -m http.server --directory docs 8000`, then open `http://localhost:8000`.
2. Go to **Data**, press the button that loads files, and select `bank/qbank-endo.json` and the three picture files together.
3. The app reports 6,001 questions and 1,066 topic sheets added and 227 pictures stored.

The four files belong together: the picture files carry the same `bank_id`, and every picture named in the bank is in one of them. With cloud sync on, loading the files on one device is enough: the app sends the bank and its pictures to the other devices through the Supabase project.

## The app

`docs/` is the Recall app as it was built for another bank, changed so that the two never touch each other, even on the same site address (for example `<name>.github.io/studymeb` and `<name>.github.io/endoapp`):

- **Storage on the device.** The database is named `recall-qbank-endo` instead of `recall-qbank`. A browser keeps storage per site address, not per folder, so with one name both copies would share one bank and one set of answers. The app uses no other browser storage.
- **Offline cache.** It is named `recall-endo-shell-...`, because each copy clears every `recall-shell-...` cache but its own.
- **Files.** This copy loads a bank file, picture file, changes file or progress file only when the file says it belongs to the bank `endo-articles`. Anything else is refused and nothing is changed.
- **Cloud account.** Before a sync fetches or sends anything, it asks the account which bank it holds. An account that already holds another bank is refused, and the device is signed out of it.
- **Name.** The page and the installed app are titled "Recall - Endocrinology".

No password or secret key is in the program or in this repository. The site's cloud account is named in `docs/cloud.js` (project address, publishable key and account email, none of them secret); the password of that account is the access code, typed once on each device.

What a shared site address still means: the browser counts both apps as one site. On a device where both are used in the same browser, "clear site data" for that address empties both (the cloud copies are not affected), and the two share one storage allowance. Only a separate address (an own domain for this site, or another account's `github.io` address) removes that. On separate devices the two never meet.

## Hosting

The site is published with GitHub Pages from the `docs/` folder of `main` (repository settings, **Pages**, "Deploy from a branch", `main`, `/docs`), so it serves the program only. The repository itself is public, so the files in `bank/` and `report/` can be read there by anyone.

## Cloud sync with one access code

Sync runs through one Supabase project with one account in it. It must not be the project or the account used for another bank: the app keeps one bank and one set of answers per account. Whoever sets the site up does steps 1 to 7 once; after that, a device needs the access code and nothing else.

1. In Supabase, create a project. The free plan is enough: the bank and its pictures take about 38 MB of files.
2. Open the project's SQL editor, paste the whole of `supabase-setup.sql` and run it. It creates one table (`recall_rows`), one function (`recall_stats`) and one private file folder (`recall`), each readable and writable only by the signed-in user for their own data. It can be run again without harm.
3. Open the site, go to **Data** and press "make a new access code". Note the code. It is made on the device and is not stored or sent.
4. In the project, under Authentication, Users, add a user: an email address that you own, the code without its dashes as the password, and "auto confirm" switched on. The address must be one you control, because whoever receives its mail can reset the password; it will be visible in `docs/cloud.js`.
5. In the project's authentication settings, switch off "Allow new users to sign up". The account already exists, and nobody else can then create one.
6. Put the project's address (`https://....supabase.co`), its publishable key and the account's email into `docs/cloud.js`. Never put a secret key or the code there. Once this is on `main`, the site shows one box, "Access code", in place of the sign-in form.
7. On one computer, open the site, enter the code, then go to **Data** and load `bank/qbank-endo.json` with the three picture files. Wait until the sync state says "Synced"; **Check connection** should say OK on every line.
8. On every other device: open the site and enter the code. The bank, the pictures and the progress arrive by themselves.

What protects the data: the three values in `cloud.js` let nobody in without the code; a code is 20 random characters (about 99 bits), which cannot be guessed; the project gives a signed-in user their own rows and files only and gives nothing to anyone not signed in; and with sign-ups off there is exactly one account. Whoever has the code has the bank and the progress, so it is passed on privately. To change it, set a new password for the account in Supabase.

`supabase-setup.sql` was written from what the app asks of the cloud. It was tested with a local Postgres database standing in for Supabase: a first device sent the whole bank, 227 pictures and answers through its table, function and access rules, a second device received all of it with the code alone, and a second account could neither read nor write the first one's rows and files. It has not been run in a real Supabase project; **Check connection** in the app shows at once whether each part is in place.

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

The bank was loaded into the app in `docs/` in a browser, with a single-answer question, a kprim question and sheets with figures opened; cloud sync was tried against a local stand-in for Supabase, not a real project. The chapters are reviews, so statements about trials and guidelines are as the chapters quote them. 59 of the 386 chapters date from 2019 or earlier; the year is in each question's source. See `report/report.md` for the full list.

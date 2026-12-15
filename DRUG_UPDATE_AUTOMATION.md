# Weekly Egyptian medicine review

Your repository has a scheduled GitHub Actions workflow at `.github/workflows/weekly-drug-audit.yml`.

## What happens
- Checks every Friday at approximately 08:00 Cairo time (including daylight saving changes); it can also run manually from **Actions → Weekly Egyptian medicine audit → Run workflow**.
- Downloads the publicly shared **CC0** upstream CSV from `karem505/egyptian-drug-database`, after checking for a CC0 declaration in the upstream README.
- Compares products with `data/egyptian-drugs.csv` by English product name, ingredient, manufacturer and route.
- Generates reports of possible **new medicines**, **changed prices**, and **ambiguous matches** in `reports/latest/`.
- Opens a **pull request containing review reports only**. It does not overwrite your master CSV or JSON.
- Does not remove products absent from upstream.

## First-run steps
1. Go to **Settings → Actions → General**. Enable GitHub Actions if necessary. Under workflow permissions, confirm GitHub Actions can create pull requests (and grant write access where needed).
2. Open the **Actions** tab → **Weekly Egyptian medicine audit** → **Run workflow**.
3. Read the resulting workflow log and review the candidate pull request under **Pull requests**.

## Important checks
The workflow only checks the **original upstream dataset**, not all new medicines on the internet. It can identify upstream additions or price changes *when the upstream database itself changes*. Another source can be added only after checking the exact license, data schema and permission for reuse.

All candidate prices require independent verification. An upstream dataset entry is not proof of current EDA registration, availability or real-time retail pricing. Keep injectable, oral, strength and pack-size variations as distinct medicines.

The CSV and JSON remain two independent files: approved changes to the CSV are **not** mirrored automatically to JSON.

If the upstream CC0 declaration disappears, CSV schema changes, or record count becomes unexpectedly small, the workflow stops instead of making unreviewed changes.

GitHub documentation: https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule

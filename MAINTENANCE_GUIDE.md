# Egyptian Drug Database — Prof. Ali Kotb maintenance guide

This repository is maintained under the `profalikotb` GitHub account. It started as a fork of [karem505/egyptian-drug-database](https://github.com/karem505/egyptian-drug-database) (original dataset; CC0).

## Files
- `data/egyptian-drugs.csv`: main source consumed by Google Apps Script.
- `data/egyptian-drugs.json`: upstream JSON snapshot. **This is not automatically synchronized** with CSV edits.
- `updates/pending-drugs.csv`: proposed additions awaiting verification, in the same seven-column format as the main CSV.
- `updates/verification-log.csv`: evidence, dates, and review status for proposed medicine changes.

## Safe update workflow
1. Verify the trade name, formulation/strength, pack size, manufacturer, route, ingredient(s), and price using appropriate authoritative sources.
2. Add the candidate to `updates/pending-drugs.csv` and record its evidence in `updates/verification-log.csv`. Do **not** enter guesses.
3. Check for duplicates, comparing product **and strength, formulation, package, and manufacturer**; never merge on brand alone.
4. After review, add an approved item to `data/egyptian-drugs.csv` with exactly the existing column order. The CSV and JSON files need separate updates if both are to stay consistent.
5. Update the Google Apps Script CSV_URL to:
   `https://raw.githubusercontent.com/profalikotb/egyptian-drug-database/main/data/egyptian-drugs.csv`
6. Run the importer, confirm counts, and verify the drug-search application's cache/index reloads.

## Important restrictions
- Fork **Sync fork** only brings upstream changes; it does not independently discover new medicines. Review conflicts with local amendments before syncing.
- Never automatically overwrite verified records using unverified third-party prices.
- Market listings do not alone establish current regulatory approval, availability, prescribing appropriateness, or the latest price.
- The GitHub repository is public: never upload patient information or private clinical data.

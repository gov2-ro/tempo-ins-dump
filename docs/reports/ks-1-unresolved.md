# KS-1 step 1: the unresolved total checks (measurement)

Date: 2026-11-30. Corpus: generation 82da1042, read-only. Nothing was changed.
Method: `compute_insights(code, 'en')` for each of the 385 `unresolved` rows of `kpi_total_checks`.
The sample of 40 is `random.seed(7)` over the served `no_source_total` KPIs.

## What the code does today

The brief says an `unresolved` check "falls through" and the sum is served as a plain total. That is out of date.

- `dataset_meta.source_total_gate` already returns `no_source_total` for a weak summed dimension
  when the check reason starts with `no_total_option`.
- Since DP-12 A (owner decision, 2026-11-28) `withholds_source_total` withholds only `source_total_mismatch`.
  The KPI is served with the caveat "INS publishes no total" (RO and EN texts exist in `insights.py`, `utils.js`,
  `tools/messages.py`). The static engine does the same (`policy.js`).
- So the brief's rule does not add a code. It changes `no_source_total` from "served with a caveat" to "withheld".
  That reverses the DP-12 owner decision. The brief says the owner may overrule, but it does not mention DP-12.

## Counts

| Result of the 385 `unresolved` rows | Rows |
|---|---|
| Served now with caveat `no_source_total` | 339 |
| Served now with caveat `source_total_unchecked` (other reasons) | 4 |
| No headline now: `arbitrary_pin` | 31 |
| No headline now: `conflicting_grain` | 2 |
| No headline now: `label_hierarchy` | 1 |
| No headline now: none (no summed KPI) | 8 |

Of the 339 served with `no_source_total`:

- 331 sum the dimension that has no INS total, and that dimension is weak (`profile_flat` or `metadata`).
  The brief's rule would withhold these 331 KPIs.
- 8 sum that dimension with verification `verified` (AGR104A x3, AGR201C x3, BUF110I, BUF110J). The rule leaves them as they are.

The 331 by dataset family (first three letters of the code): IND 42, INT 26, AGR 24, PTT 21, TRN 19, PMI 17,
COV 15, LOC 15, SAN 12, GOS 11, ASS 8, ECC 6, PNS 6, SCL 6, TAA 6, COM 5, EXP 4, TEC 4, then 3 or fewer each
for about 70 other families (single-code T* and Z* matrices).

Named in the brief:

- LOC108C_numar and LOC108C_metri_patrati_suprafata_utila show no headline today (`arbitrary_pin`). The rule changes nothing there.
  The same shape remains in LOC108A (12 codes) and LOC108B (3 codes), which are served and would be withheld.
- AMG1010 (2 codes), SAN107A, SAN108A_litri and PMI114C_mii_tone_gg are served with the caveat. The rule would withhold them.
- REF_AREA is the "no total" dimension in 11 KPIs (COV101U, EXP101D/EXP102C in two currencies, TAA0101 and TAA0111 at three levels).
  For TAA* the sum over counties, regions or macroregions is the national figure, so those are probably right sums.

## Hand classification of 40 served KPIs

Verdict per KPI, from the option labels and the value. I saw at most 8 options per dimension.

| Verdict | Count | Share |
|---|---|---|
| Wrong sum | 26 | 65% |
| Right sum | 5 | 12.5% |
| Unclear | 9 | 22.5% |

The stop limit (more than one third "right sum") is not reached. Right and unclear together are 35%.

Wrong sum (26): LOC108A_macroregiuni (a part with its parent), PTT102A_regiuni (overlapping mail types), TJN0853
(branches plus ATMs), COM101A (a "din care" parent row), PMI114B_tone_mg (different pollutants), TQC1512 and TQL1523
(SPA and SCI areas overlap), AGR308A (wood volume with its parts), IND106A (boilers with the subset over 10 t),
AGR201C_judete (Bovine with its parts), BUF113G_kilograme (a "total" product row), PTT104A_regiuni_mii_impulsuri and
PTT104A_regiuni_numar (a subset beside its total), IND106C_tone (110 unlike products), CLV104A_litri (beer, milk, wine),
AMG1010 anual and trimestrial (active, employed, unemployed, inactive), TOK1312 (EU average plus Romania), TPQ1431
(controls plus contraventions), AGR307A_macroregiuni_mii_lei and AGR307A_judete_mii_lei (a turnover total beside its parts),
IND106C_kilowatti (overlapping power classes), TND1214 (export plus import), COV107F (readers of papers and of books overlap),
INT110B (employees, persons employed, enterprises), ECC113A (a total and its "din care" part).

Right sum (5): AGR307A_judete_tone (four unlike forest products, but disjoint and in tonnes), TEK0461_judete (two disjoint school
forms), ASS103B_varste (school levels), TRR1621_numar and TRR1621_mii_exemplare (titles by language and kind).

Unclear (9): EXP101D_mii_dolari_usd (27 partner countries, maybe not all), ZBM0422 (8 education levels shown, more may exist),
ASS118C_judete (two benefits, persons may repeat), SAN101A_judete (44 unit types), TMK1165_regiuni (two disease groups only),
COV102K (15 facility types), IND106C_lei_ron (16 products, some may nest), PTT104A_judete_mii_convorbiri (2 of several call types),
TJT0912_regiuni_mii_pasageri (2 modes only).

## What this means for the decision

- About two thirds of the served `no_source_total` sums are wrong, so the brief is right on the facts.
- About one in eight is right, and about one in four is unclear. The rule would hide those as well.
  The allow-list would need a hand check of the 331 option lists. The sample says that is a large job.
- The code, the tests (`test_dp12_unchecked_totals.py`, `test_fix02c_source_gate.py`, `test_hz5_refresh.py`,
  `test_at01_query.py`, `test_static_parity.py`), the Ask baseline (task X13) and the owner decision of 2026-11-28 all
  assume "serve with caveat". The coordinator must confirm that the owner now wants "withhold".
- A narrower option: withhold only when the summed dimension's option labels carry a hierarchy cue or a mixed-measure cue,
  and keep the caveat for the rest. This is a design change and needs the coordinator's yes.

## SAN110A, SAN110B, SAN110C (investigation only)

- Each dataset has the dimension `TOTAL_DIN_CARE_CAZURI_NOI_INREGISTRATE` with two options: "Total" and
  "din total: cazuri noi inregistrate".
- The fetched CSV and the parquet hold only the second option. The "Total" rows (all persons admitted) and the "Total" row of sex,
  age group and drug type are absent from the CSV (`data/4-datasets/ro/SAN110A.csv` starts with the "cazuri noi" rows).
  I could not check whether INS itself omits them or the fetch dropped them. That needs a TEMPO call, so I did not do it.
- The check is `match` (734 = 734 for 2025). It compares our sum of the new-case rows over sex (or age, or drug type)
  with INS's "cazuri noi / Total" cell. That match is true for the new-case subset only.
- The risk: the dataset title says "persons admitted to treatment", and the headline shows 734, the new cases. A reader will
  take it as all persons admitted. The check cannot see this because both sides are the same subset.
- No change made. A follow-up could pin the headline label to "new cases" or re-fetch to see whether "Total" rows exist.

## Outcome after the change (2026-11-30, same corpus)

Owner decision 2026-11-30: `no_source_total` is withheld. The same run of `compute_insights` over the 385 rows gives:

- 324 headline KPIs withheld with `no_source_total` (before: served with the caveat).
- 15 KPIs on the allow-list, served as plain sums (see `additive` in `app/data/curated_totals.json`).
- 8 of the 324 have a `verified` dimension without INS total but another summed dimension that is weak
  (AGR104A x3, AGR201C x3, BUF110I, BUF110J). The gate counts any weak summed dimension, so they are withheld too.
- `source_total_unchecked` (4 KPIs): unchanged, still served with the caveat.
- The 42 rows with no headline before are unchanged (31 `arbitrary_pin`, 2 `conflicting_grain`, 1 `label_hierarchy`, 8 none).

Review fix: a plain sum needs every weakly verified summed dimension on the list, not only the no-total one.
The list has 24 entries for the same 15 codes (the second dimension is REF_AREA for AGR307A and TEK0461, AGE for
ASS103B_varste, LIMBA_DE_PREDARE for TRR1621). The withheld count stays at 324.

Allow-list evidence: each of the 15 was checked from the option list and the stored values.
AGR307A and TEK0461 give the same sum at county, region and macroregion level. TAA0101 and TAA0111 give the same national
sum at the three levels (42, 8 and 4 areas). ASS103B_varste and TRR1621 have separate options only.
Not added: COV101U_numar (its "REF_AREA" holds overlapping utility types), EXP101D and EXP102C (partner countries,
not all of them), ASS103B_grupe (not checked).

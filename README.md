# First weeks as Head of QA/RA: what do the old records say?

You join a small medical device company. Nobody has looked at three years of quality records as a whole. This dashboard shows where to start, first inside the company and then under the MDR.

**All data are synthetic.** The company, product (a sterile single-use tubing set), suppliers and records are invented. The patterns were planted on purpose. This is a portfolio exercise, not validated software and not regulatory advice.

## What it measures

| Block | Measure | Why |
|---|---|---|
| KPIs | Non-conformities per 100 batches, median days to close, cost per batch, complaints per 1,000 units | Rates, not raw counts, against the same months of last year |
| Moving bubbles | One bubble per department and quarter: frequency, speed of closing and cost | Shows who is drifting, not only who has the most |
| Ranking | Processes by extra cost against last year, adjusted for batches made | Tells you where to go first. Processes, not people |

In these data, non-conformities per 100 batches fall 6% while cost per batch rises 138%. A count alone would have looked like good news.

## Under the MDR (Regulation (EU) 2017/745)

The connector problem that costs most inside the company is also the one customers complain about.

| Question | What the records show | Next step |
|---|---|---|
| Article 88: is there a trend to report? | Possibly. Leaks are 1.58 per 1,000 units with the second connector supplier and 0.45 with the first | Contain stock, then assess if the increase could affect the benefit-risk balance |
| Article 87: are serious incidents reported in time? | 2 of 12 passed the 15-day limit. Both waited 9 days or more to be logged | Count from awareness, not from logging |

## Two checks before you trust the numbers

| Question | What the records show | Next step |
|---|---|---|
| Are complaints getting worse? | Not since 2023. Complaints rose 44%, sales rose 58% | Report complaints per 1,000 units sold |
| Do corrective actions work? | 96% closed on time, but 9 of 19 solved with retraining came back within 6 months | Measure effectiveness, not only closing dates |

## Method notes

- CAPA recurrence counts only cases with six full months of follow-up after closure.
- The two suppliers are compared over the same months with an exact test for Poisson rates.
- A pattern is a reason to investigate, not a proven cause.

## Files

- `qms_history_data.xlsx`: records, plus one ready-made sheet per chart
- `generate_qms_history.py`: rebuilds the workbook (needs `pandas`, `numpy`, `scipy`, `openpyxl`)

## Building it in Tableau

Add each sheet as a **separate data source**. Suggested size: one screen, 1200 x 900.

1. **KPIs** (`kpis`): one text tile per row, with `jan_sep_2026` large and `change_pct` small.
2. **Moving bubbles** (`chart0_bubbles`): `nc_per_100_batches` on Columns, `median_days_to_close` on Rows, `department` on Color and Label, `total_cost_eur` on Size, mark type Circle. Set all three measures as they are, with no further aggregation (one row per department and quarter). Drag `quarter` to **Pages**, as a discrete quarter with year. Turn on Show History for trails. Fix both axes so they do not move.
3. **Ranking** (`ranking`): bars of `extra_cost_eur` by `process`, sorted, one colour for positive and grey for the rest.
4. **MDR, second dashboard**: `chart2_types` (lines, only *Connector leak* in colour), `chart2_supplier` (bars) and `chart4_clock` (stacked bars of `days_to_log` and `days_log_to_report` by `incident_id`, reference line at 15).
5. Optional: `chart1_growth` and `chart3_capa`.

Click a department in the bubbles to filter the ranking (Dashboard > Actions > Filter, on `department`).

Keep "Synthetic data" visible on the dashboard.

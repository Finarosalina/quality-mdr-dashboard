# Quality and MDR vigilance dashboard: a small example with synthetic data

You join a small medical device company and want to see its quality records as a whole. This dashboard shows where to start: first inside the company, then under the MDR.

**All data are synthetic.** The company, the product (a sterile single-use device in a pouch), the suppliers and the records are invented, and the patterns were planted on purpose. This is a practice exercise, not validated software and not regulatory advice.

## The example

The company starts buying part of its sterile pouches from a second supplier. Some of them do not seal well. A weak seal can let the product lose its sterility.

From January to September 2026 there were 62 non-conformities per 100 batches, almost the same as in 2025 (61). But the cost per batch rose from €285 to €350 (+23%). The process with the largest extra cost is the supply of pouches: 7 problems in 2025 and 16 in 2026. Looking only at how many problems there are would have hidden this.

## What it measures

| Block | Measure | Why |
|---|---|---|
| KPIs | Non-conformities per 100 batches, median days to close, cost per batch, complaints per 1,000 units | Compares with the same months of last year, adjusted for activity |
| Moving bubbles | How often each department has problems, how long they take to close and what they cost | Shows how each department changes over time |
| Ranking | Processes by extra cost against last year | Shows where to look first. Processes, not people |

## Under the MDR (Regulation (EU) 2017/745)

| Question | What the records show | Next step |
|---|---|---|
| Article 88: is there a trend to report? | Possibly. Complaints about weak seals: 0.81 per 1,000 units with the new supplier, 0.45 with the first | Check stock and incoming inspection, then assess if the increase could affect the benefit-risk balance |
| Article 87: are serious incidents reported in time? | 2 of 12 passed the 15-day limit. Both waited 9 days or more to be logged | Count from the day the company becomes aware |

## Two checks before you trust the numbers

| Question | What the records show | Next step |
|---|---|---|
| Are complaints getting worse? | Not since 2023. Complaints rose 29%, but sales rose 58% | Report complaints per 1,000 units sold |
| Do corrective actions (CAPA) work? | 96% closed on time, but 9 of 18 solved with retraining came back within 6 months | Check that they work, not only when they close |

## Method notes

- CAPAs count only if there were six full months after closure to see if the problem came back.
- The two suppliers are compared over the same months with an exact test (p = 0.02). With so few complaints, this is a signal to check, not proof.

## Files

- `qms_history_data.xlsx`: records, plus one ready-made sheet per chart
- `generate_qms_history.py`: rebuilds the workbook (needs `pandas`, `numpy`, `scipy`, `openpyxl`)

## Building it in Tableau

Add each sheet as a **separate data source**. Suggested size: one screen, 1200 x 900.

1. **KPIs** (`kpis`): one text tile per row, with `jan_sep_2026` large and `change_pct` small.
2. **Moving bubbles** (`chart0_bubbles`): `nc_per_100_batches` on Columns, `median_days_to_close` on Rows, `department` on Color and Label, `total_cost_eur` on Size, mark type Circle. Set all three measures as they are, with no further aggregation (one row per department and quarter). Drag `quarter` to **Pages**, as a discrete quarter with year. Turn on Show History for trails. Fix both axes so they do not move.
3. **Ranking** (`ranking`): bars of `extra_cost_eur` by `process`, sorted, one colour for positive and grey for the rest.
4. **MDR, second dashboard**: `chart2_types` (lines, only *Weak pouch seal* in colour), `chart2_supplier` (bars) and `chart4_clock` (stacked bars of `days_to_log` and `days_log_to_report` by `incident_id`, reference line at 15).
5. Optional: `chart1_growth` and `chart3_capa`.

Click a department in the bubbles to filter the ranking (Dashboard > Actions > Filter, on `department`).

Keep "Synthetic data" visible on the dashboard.

## License

MIT

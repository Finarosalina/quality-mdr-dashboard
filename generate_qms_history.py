"""Three years of invented quality records for an invented maker of a sterile single-use device.
Run: python generate_qms_history.py  ->  qms_history_data.xlsx
"""
import numpy as np, pandas as pd
from scipy.stats import binomtest
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter as L

rng = np.random.default_rng(7)
END = pd.Timestamp("2026-09-30")                       # last day of the records
months = pd.period_range("2023-10", "2026-09", freq="M")
CHANGE = pd.Period("2026-01")                          # second pouch supplier starts

# --- sales by month and pouch supplier ---------------------------------------------------
rows = []
for i, m in enumerate(months):
    u = int(8000 * (1 + .018 * i) + rng.normal(0, 200))
    share_b = .5 if m >= CHANGE else 0
    rows += [[m, "Supplier A", int(u * (1 - share_b))]] + ([[m, "Supplier B", int(u * share_b)]] if share_b else [])
sales = pd.DataFrame(rows, columns=["month", "pouch_supplier", "units_sold"])

# --- complaints: overall rate stays level, but its make-up changes ----------------------------
c = []
for r in sales.itertuples():
    i = months.get_loc(r.month)
    rate = {"Weak pouch seal": .90 if r.pouch_supplier == "Supplier B" else .45,
            "Damaged outer box": 1.15 - .024 * i, "Broken part": .40, "Label error": .20}
    for cat, k in rate.items():
        for _ in range(rng.poisson(k * r.units_sold / 1000)):
            c.append([r.month.to_timestamp() + pd.Timedelta(days=int(rng.integers(0, r.month.days_in_month))), cat, r.pouch_supplier])
comp = pd.DataFrame(c, columns=["aware_date", "category", "pouch_supplier"]).sort_values("aware_date", kind="stable").reset_index(drop=True)
comp.insert(0, "complaint_id", [f"C-{i:04d}" for i in range(1, len(comp) + 1)])

# --- CAPA: nearly all close on time, but many "retraining" ones come back ---------------------
rc = np.random.default_rng(5)                          # own seed, so CAPAs do not depend on the complaints
capa = []
P = {"Retraining": .45, "Procedure change": .22, "Process or design change": .08}
kinds = ["Retraining"] * 24 + ["Procedure change"] * 16 + ["Process or design change"] * 14
rc.shuffle(kinds)
for i, k in enumerate(kinds):
    o = pd.Timestamp("2023-10-05") + pd.Timedelta(days=int(i * 19.5 + rc.integers(0, 12)))
    due = o + pd.Timedelta(days=90); cl = o + pd.Timedelta(days=int(rc.integers(45, 89)))
    if i in (12, 37): cl = due + pd.Timedelta(days=14)
    if cl > END: cl = pd.NaT
    ev = pd.notna(cl) and cl + pd.DateOffset(months=6) <= END   # full 6-month follow-up needed
    capa.append([f"CAPA-{i+1:02d}", o, due, cl, k, ("Yes" if rc.random() < P[k] else "No") if ev else "Not yet assessable"])
capa = pd.DataFrame(capa, columns=["capa_id", "opened_date", "due_date", "closed_date", "main_action", "same_problem_within_6_months"])
capa["closed_on_time"] = np.where(capa.closed_date.isna(), "Open", np.where(capa.closed_date <= capa.due_date, "Yes", "No"))

# --- serious incidents: the clock starts at awareness, not at logging -------------------------
log = [1, 0, 2, 1, 11, 1, 3, 0, 2, 9, 1, 2]; rep = [7, 9, 6, 11, 8, 5, 8, 10, 7, 9, 6, 9]
aw = pd.to_datetime(["2023-11-14", "2024-02-06", "2024-05-21", "2024-07-02", "2024-08-09", "2024-11-19", "2025-02-11",
                     "2025-05-06", "2025-09-16", "2025-12-22", "2026-04-14", "2026-07-07"])
ser = pd.DataFrame(dict(incident_id=[f"S-{i:02d}" for i in range(1, 13)], aware_date=aw, days_to_log=log, days_log_to_report=rep, max_days=15))
ser["logged_date"] = ser.aware_date + pd.to_timedelta(ser.days_to_log, "D")
ser["reported_date"] = ser.logged_date + pd.to_timedelta(ser.days_log_to_report, "D")
ser["days_total"] = ser.days_to_log + ser.days_log_to_report
ser["in_time"] = np.where(ser.days_total <= ser.max_days, "Yes", "No")

# --- chart-ready tables -----------------------------------------------------------------------
sales["quarter"] = [m.asfreq("Q") for m in sales.month]; comp["quarter"] = comp.aware_date.dt.to_period("Q")
units = sales.groupby("quarter").units_sold.sum(); n = comp.groupby("quarter").size()
c1 = pd.DataFrame({"units_sold": units, "complaints": n}); c1["rate_per_1000"] = (1000 * c1.complaints / c1.units_sold).round(3)
c1["complaints_index"] = (100 * c1.complaints / c1.complaints.iloc[0]).round(1); c1["units_index"] = (100 * c1.units_sold / c1.units_sold.iloc[0]).round(1)
c1 = c1.reset_index()
c2 = (comp.groupby(["quarter", "category"]).size().unstack(fill_value=0).div(units, axis=0) * 1000).round(3).reset_index().melt("quarter", var_name="category", value_name="rate_per_1000")
new = sales[sales.month >= CHANGE].groupby("pouch_supplier").units_sold.sum()
lk = comp[(comp.category == "Weak pouch seal") & (comp.aware_date >= CHANGE.to_timestamp())].groupby("pouch_supplier").size()
c2b = pd.DataFrame({"units_sold": new, "weak_seals": lk}); c2b["rate_per_1000"] = (1000 * c2b.weak_seals / c2b.units_sold).round(3)
test = binomtest(int(lk["Supplier B"]), int(lk.sum()), new["Supplier B"] / new.sum())   # exact comparison of two Poisson rates
c2b["p_value_vs_equal_rates"] = test.pvalue; c2b = c2b.reset_index()
a = capa[capa.same_problem_within_6_months != "Not yet assessable"]
c3 = a.groupby("main_action").same_problem_within_6_months.agg(assessable="size", came_back=lambda s: (s == "Yes").sum()).reset_index()
c3["came_back_pct"] = (c3.came_back / c3.assessable).round(3)
# --- non-conformities by department: the moving bubble chart --------------------------------
rn = np.random.default_rng(11)                         # own seed, so the other tables do not change
quarters = pd.period_range("2023Q4", "2026Q3", freq="Q")
line = lambda a, b: np.linspace(a, b, 12)
late = lambda early, last: np.concatenate([np.linspace(*early, 9), last])   # changes with the second supplier
DEPT = {"Production": (line(34, 31), line(38, 28), line(450, 450)), "Quality lab": (line(11, 10), line(29, 24), line(320, 320)),
        "Warehouse": (line(9, 8), line(18, 14), line(250, 260)), "Design": (line(5, 5), line(76, 72), line(900, 900)),
        "Purchasing": (late((6, 6), [8, 9, 10]), late((30, 32), [38, 43, 46]), late((650, 680), [900, 1000, 1050]))}
nc = []
for i, qr in enumerate(quarters):
    made = 60 + 4 * i                                  # batches made in the quarter
    for d, (rate, days, cost) in DEPT.items():
        for _ in range(rn.poisson(rate[i] * made / 100)):
            nc.append([qr.start_time.normalize() + pd.Timedelta(days=int(rn.integers(0, 90))), d, max(2, int(rn.normal(days[i], days[i] * .18))),
                       int(cost[i] * rn.lognormal(0, .35)), qr, made])
have, rz = {(x[1], x[4]) for x in nc}, np.random.default_rng(13)
for i, qr in enumerate(quarters):                      # every department keeps at least one record per quarter, so no bubble disappears
    for d, (rate, days, cost) in DEPT.items():
        if (d, qr) not in have:
            nc.append([qr.start_time.normalize() + pd.Timedelta(days=int(rz.integers(0, 90))), d, int(days[i]), int(cost[i]), qr, 60 + 4 * i])
nc = pd.DataFrame(nc, columns=["opened_date", "department", "days_to_close", "cost_eur", "quarter", "batches_made"]).sort_values("opened_date", kind="stable").reset_index(drop=True)
nc.insert(0, "nc_id", [f"NC-{i:04d}" for i in range(1, len(nc) + 1)])
PROC = {"Production": (["Moulding", "Assembly", "Packing"], [.35, .45, .20]), "Quality lab": (["Incoming inspection", "Release testing"], [.55, .45]),
        "Warehouse": (["Storage", "Shipping"], [.4, .6]), "Design": (["Design changes"], [1]), "Purchasing": (["Pouch supply", "Raw material supply"], [.6, .4])}
rp = np.random.default_rng(12)
nc["process"] = [rp.choice(PROC[d][0], p=[.75, .25] if d == "Purchasing" and q_ >= pd.Period("2026Q1") else PROC[d][1]) for d, q_ in zip(nc.department, nc.quarter)]
c0 = nc.groupby(["quarter", "department"]).agg(nc_count=("nc_id", "size"), batches_made=("batches_made", "first"),
    median_days_to_close=("days_to_close", "median"), total_cost_eur=("cost_eur", "sum")).reset_index()
c0.insert(4, "nc_per_100_batches", (100 * c0.nc_count / c0.batches_made).round(1))
# --- KPIs and ranking: Jan-Sep 2026 against Jan-Sep 2025, so seasons match ------------------
now_q, old_q = (pd.period_range(f"{y}Q1", f"{y}Q3", freq="Q") for y in (2026, 2025))
A, B = nc[nc.quarter.isin(now_q)], nc[nc.quarter.isin(old_q)]
ba, bb = (sum(60 + 4 * list(quarters).index(k) for k in per) for per in (now_q, old_q))
crate = lambda per: 1000 * c1[c1.quarter.isin(per)].complaints.sum() / c1[c1.quarter.isin(per)].units_sold.sum()
kpi = pd.DataFrame([["Non-conformities per 100 batches", 100 * len(A) / ba, 100 * len(B) / bb], ["Median days to close", A.days_to_close.median(), B.days_to_close.median()],
    ["Cost per batch (EUR)", A.cost_eur.sum() / ba, B.cost_eur.sum() / bb], ["Complaints per 1,000 units", crate(now_q), crate(old_q)]], columns=["kpi", "jan_sep_2026", "jan_sep_2025"])
kpi["change_pct"] = (kpi.jan_sep_2026 / kpi.jan_sep_2025 - 1).round(3); kpi[["jan_sep_2026", "jan_sep_2025"]] = kpi[["jan_sep_2026", "jan_sep_2025"]].round(2)
g_ = lambda d: d.groupby(["process", "department"]).agg(nc=("nc_id", "size"), cost=("cost_eur", "sum"))
rank = g_(A).join(g_(B), lsuffix="_2026", rsuffix="_2025", how="outer").fillna(0).reset_index()
rank["expected_cost"] = (rank.cost_2025 / bb * ba).round(0)                 # last year's cost, scaled to this year's batches
rank["extra_cost_eur"] = (rank.cost_2026 - rank.expected_cost).round(0)
rank["nc_change_pct"] = ((rank.nc_2026 / ba) / (rank.nc_2025 / bb) - 1).round(3)
rank = rank.sort_values("extra_cost_eur", ascending=False).reset_index(drop=True); rank.insert(0, "rank", rank.index + 1)
notes = pd.DataFrame([["extra_cost_eur", "Cost Jan-Sep 2026 minus the cost of Jan-Sep 2025 scaled to the batches made in 2026"], ["data", "SYNTHETIC. Invented company, product, suppliers and records"], ["period", "Oct 2023 to Sep 2026"],
    ["max_days", "15 days, MDR 2017/745 Art. 87(3), counted from awareness. All 12 cases are simulated as this type"],
    ["came back", "Same problem recorded again within 6 months of closure. Only CAPAs with 6 full months of follow-up are counted"],
    ["p_value", "Exact test of equal weak-seal rates for both suppliers, Jan to Sep 2026"]], columns=["item", "note"])

if __name__ == "__main__":
    S = dict(kpis=kpi, chart0_bubbles=c0, ranking=rank, chart1_growth=c1, chart2_types=c2, chart2_supplier=c2b, chart3_capa=c3, chart4_clock=ser, complaints=comp, sales=sales, capa=capa, nonconformities=nc, notes=notes)
    with pd.ExcelWriter("qms_history_data.xlsx", engine="openpyxl", datetime_format="yyyy-mm-dd") as w:
        for k, d in S.items():
            d = d.copy()
            for col in ("month", "quarter"):
                if col in d: d[col] = [p.to_timestamp() for p in d[col]]
            d.to_excel(w, sheet_name=k, index=False)
        for ws in w.sheets.values():
            for row in ws.iter_rows():
                for x in row: x.font = Font(name="Arial", size=10, bold=x.row == 1)
            for i, x in enumerate(ws[1], 1):
                x.fill = PatternFill("solid", fgColor="DCE8F8"); ws.column_dimensions[L(i)].width = max(14, len(str(x.value)) + 3)
            ws.freeze_panes = "A2"
        w.sheets["notes"].column_dimensions["B"].width = 100
    print(kpi.to_string()); print(rank.to_string())
    print(c0.pivot(index="quarter", columns="department", values=["nc_per_100_batches", "median_days_to_close", "total_cost_eur"]).to_string())
    print(c1.to_string()); print(c2.pivot(index="quarter", columns="category", values="rate_per_1000")); print(c2b.to_string()); print(c3.to_string())
    print(ser[["incident_id", "days_to_log", "days_total", "in_time"]].to_string()); print(capa.closed_on_time.value_counts(), len(comp))

# %% [markdown]
# # Lab 3.3 · Alerts worth waking for
#
# Day 3 · Session 3 (Alerts worth waking for) · 25 min.
#
# Lab 3.2 tuned the input monitors. This lab sets the page on what the fault-risk classifier **outputs**: the drift
# of its score distribution (`score_psi`, against the rolling reference of Lab 3.2) and the share of feeders it
# scores high risk. You price the two errors of an alert, replay a quarter of daily values against the incidents the
# post-incident notes recorded, choose the threshold with the lowest expected cost, check it against the on-call page
# budget, route low-volume days to a ticket, and show that this alert fires on days when every infrastructure metric
# is normal.
#
# **Reference state.** `data/monitor/classifier_quarter.csv`: 92 days (August to October 2026) of the classifier's
# daily monitor values: feeders scored, high-risk share, score PSI, p95 latency, error rate. On Fridays a
# maintenance freeze leaves a quarter of the feeders to score. `data/monitor/classifier_incidents.json`: the
# quarter's four incidents, three in the outputs and one in the infrastructure.
#
# **Tasks**
# - [ ] 1 · Price the two errors (4')
# - [ ] 2 · Misses and false pages for each threshold (7')
# - [ ] 3 · Choose the threshold by expected cost (5')
# - [ ] 4 · Page budget and routing (4')
# - [ ] 5 · An output alert on days the infrastructure is normal (5')
# - [ ] ✱ Stretch · How wrong can the prices be before the choice changes?

# %%
import os, sys, subprocess
from pathlib import Path

IN_COLAB = "google.colab" in sys.modules
if IN_COLAB:
    REPO_URL = "https://github.com/SDAIAAcademy/ae-305.git"
    if not Path("/content/ae-305").exists():
        subprocess.run(["git", "clone", "-q", REPO_URL, "/content/ae-305"], check=True)
    os.chdir("/content/ae-305/labs")
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-r", "requirements-colab.txt"], check=True)
else:
    while not Path("_tools").exists() and Path.cwd() != Path.cwd().parent:
        os.chdir("..")  # solutions/ notebooks run from labs/
sys.path.insert(0, os.getcwd())

import opskit as K
print("quick mode:", K.QUICK)

# %%
import json

import pandas as pd

OUT = K.lab_dir("D3_3")
quarter = pd.read_csv(K.DATA / "monitor" / "classifier_quarter.csv")
incidents = K.read_json(K.DATA / "monitor" / "classifier_incidents.json")["incidents"]
OUTPUT_INCIDENTS = [i for i in incidents if i["kind"] == "output"]
print(len(quarter), "days")
print(quarter.head(7).to_string(index=False))
for i in incidents:
    print(i["id"], i["start"], "to", i["end"], i["kind"], "|", i["what"])
THRESHOLDS = [0.06, 0.08, 0.10, 0.12, 0.15, 0.20]

# %% [markdown]
# ## 1 · Price the two errors (4')
#
# An alert makes two kinds of error. A **false page** wakes the on-call engineer for nothing: about two hours of
# work and lost sleep, at a loaded rate of SAR 400 an hour. A **missed day** is a day an output shift runs unseen:
# the reliability engineer estimates that each such day about three feeders that should be inspected are not, and
# an uninspected high-risk feeder costs SAR 500 in expected repairs. A **ticket**, read in working hours, takes
# about 15 minutes.
#
# ✏️ **Exercise** · Compute `COST_FALSE_PAGE`, `COST_MISSED_DAY` and `COST_TICKET` in SAR.

# %%
try:
    # BEGIN SOLUTION
    COST_FALSE_PAGE = 2 * 400
    COST_MISSED_DAY = 3 * 500
    COST_TICKET = 0.25 * 400
    # END SOLUTION
except NotImplementedError:  # safety net
    COST_FALSE_PAGE, COST_MISSED_DAY, COST_TICKET = 800, 1500, 100
print(f"false page SAR {COST_FALSE_PAGE:,}, missed day SAR {COST_MISSED_DAY:,}, ticket SAR {COST_TICKET:,.0f}")
K.check((COST_FALSE_PAGE, COST_MISSED_DAY, COST_TICKET) == (800, 1500, 100), "the two errors and the ticket are priced")

# %% [markdown]
# 🔍 A missed day costs almost twice a false page. That ratio, not a habit such as "PSI above 0.2", sets the
# threshold.

# %% [markdown]
# ## 2 · Misses and false pages for each threshold (7')
#
# The alert pages on the first day `score_psi` is above the threshold after a day at or below it (one **page** per
# episode). A page is **false** when its day falls outside every output incident. For each output incident the
# **delay** is the number of days from its start to the first day above the threshold; an incident never seen counts
# its full length.
#
# ✏️ **Exercise** · Write `replay(q, threshold)` returning a dict with `pages` (a list of dates), `false_pages` (a
# list of dates) and `delay_days` (a list, one per output incident, in the order of `OUTPUT_INCIDENTS`).

# %%
def in_output_incident(date: str) -> bool:
    return any(i["start"] <= date <= i["end"] for i in OUTPUT_INCIDENTS)


def replay(q: pd.DataFrame, threshold: float) -> dict:
    # BEGIN SOLUTION
    pages, above_before = [], False
    for date, value in zip(q.date, q.score_psi):
        above = value > threshold
        if above and not above_before:
            pages.append(date)
        above_before = above
    delays = []
    for inc in OUTPUT_INCIDENTS:
        days = q[(q.date >= inc["start"]) & (q.date <= inc["end"])].reset_index(drop=True)
        hit = days.index[days.score_psi > threshold]
        delays.append(int(hit[0]) if len(hit) else len(days))
    return {"pages": pages, "false_pages": [d for d in pages if not in_output_incident(d)], "delay_days": delays}
    # END SOLUTION


def reference_replay(q, threshold):
    pages, before = [], False
    for date, value in zip(q.date, q.score_psi):
        if value > threshold and not before:
            pages.append(date)
        before = value > threshold
    delays = []
    for inc in OUTPUT_INCIDENTS:
        days = q[(q.date >= inc["start"]) & (q.date <= inc["end"])].reset_index(drop=True)
        hit = days.index[days.score_psi > threshold]
        delays.append(int(hit[0]) if len(hit) else len(days))
    return {"pages": pages, "false_pages": [d for d in pages if not in_output_incident(d)], "delay_days": delays}


try:
    replay(quarter, 0.10)
except NotImplementedError:  # safety net
    replay = reference_replay
rows = []
for t in THRESHOLDS:
    r = replay(quarter, t)
    rows.append({"threshold": t, "pages": len(r["pages"]), "false_pages": len(r["false_pages"]),
                 "delay_days": r["delay_days"], "missed_days": sum(r["delay_days"])})
table = pd.DataFrame(rows)
print(table.to_string(index=False))

# %% [markdown]
# ## 3 · Choose the threshold by expected cost (5')
#
# Over the quarter, the cost of a threshold is `false pages × COST_FALSE_PAGE + missed days × COST_MISSED_DAY`.
#
# ✏️ **Exercise** · Add a `cost_sar` column, and set `BEST` to the threshold with the lowest cost.

# %%
try:
    # BEGIN SOLUTION
    table["cost_sar"] = table.false_pages * COST_FALSE_PAGE + table.missed_days * COST_MISSED_DAY
    BEST = float(table.loc[table.cost_sar.idxmin(), "threshold"])
    # END SOLUTION
except NotImplementedError:  # safety net
    table["cost_sar"] = table.false_pages * 800 + table.missed_days * 1500
    BEST = 0.10
print(table[["threshold", "pages", "false_pages", "missed_days", "cost_sar"]].to_string(index=False))
print("lowest expected cost at threshold", BEST)
K.check(BEST == 0.10, "the threshold is chosen by the price of its errors")

# %% [markdown]
# 🔍 The quietest threshold (0.20) never pages for nothing and costs the most: it misses the September skew for all
# 16 days. The most sensitive (0.06) sees every shift and pages ten times for nothing.

# %% [markdown]
# ## 4 · Page budget and routing (4')
#
# The on-call agreement allows this monitor **at most one page a week** on average, and asks that at least half its
# pages be real (its **precision**). Every false page at 0.10 fell on a Friday, when a quarter of the feeders are
# scored and the same PSI means less. Routing those days to a ticket, read in working hours, keeps the alert without
# waking anyone.
#
# ✏️ **Exercise** · For `BEST`, compute pages a week and precision. Then compute `routed_cost`: the cost when alerts
# on days with fewer than 2,000 feeders scored open a ticket (`COST_TICKET` each) instead of a page. None of the
# output incidents started on a Friday, so the delays do not change.

# %%
weeks = len(quarter) / 7
best = replay(quarter, BEST)
quiet = set(quarter.date[quarter.feeders_scored < 2000])
try:
    # BEGIN SOLUTION
    per_week = len(best["pages"]) / weeks
    precision = 1 - len(best["false_pages"]) / len(best["pages"])
    tickets = [d for d in best["pages"] if d in quiet]
    false_night_pages = [d for d in best["false_pages"] if d not in quiet]
    routed_cost = (len(false_night_pages) * COST_FALSE_PAGE + len(tickets) * COST_TICKET
                   + sum(best["delay_days"]) * COST_MISSED_DAY)
    # END SOLUTION
except NotImplementedError:  # safety net
    per_week, precision, tickets, routed_cost = 5 / weeks, 0.6, best["false_pages"], 3200
print(f"threshold {BEST}: {per_week:.2f} pages a week, precision {precision:.2f}")
print(f"routed: {len(tickets)} tickets instead of pages; cost SAR {routed_cost:,.0f} against "
      f"SAR {int(table.loc[table.threshold == BEST, 'cost_sar'].iloc[0]):,}")
K.check(per_week <= 1 and precision >= 0.5, "within the page budget and the precision the on-call agreement asks")

# %% [markdown]
# ## 5 · An output alert on days the infrastructure is normal (5')
#
# The service already pages on its infrastructure: p95 latency above 1,000 ms or an error rate above 1%.
#
# ✏️ **Exercise** · For the first day of each incident, print whether the infrastructure alert and the output alert
# (score PSI above `BEST`, or the high-risk share outside 0.08 to 0.12) would fire. Then write the two rules, with
# their routes, to `artifacts/D3_3/alerts.json`.

# %%
def infra_fires(row) -> bool:
    return row.p95_ms > 1000 or row.error_rate > 0.01


try:
    # BEGIN SOLUTION
    def output_fires(row) -> bool:
        return row.score_psi > BEST or not (0.08 <= row.high_risk_share <= 0.12)

    seen = []
    for inc in incidents:
        days = quarter[(quarter.date >= inc["start"]) & (quarter.date <= inc["end"])]
        first = days.iloc[0]
        seen.append({"incident": inc["id"], "kind": inc["kind"], "infra_alert_day_1": bool(infra_fires(first)),
                     "output_alert_by_day": next((d for d, (_, r) in zip(days.date, days.iterrows()) if output_fires(r)), None)})
    # END SOLUTION
except NotImplementedError:  # safety net
    seen = K.reference("D3_3_alerts")["seen"]
for s in seen:
    print(s)
rules = {"monitor": "fault-risk classifier",
         "rules": [{"name": "infrastructure", "when": "p95_ms > 1000 or error_rate > 0.01", "route": "page"},
                   {"name": "output distribution", "when": f"score_psi > {BEST} or high_risk_share outside 0.08 to 0.12",
                    "route": "page; ticket on days with fewer than 2,000 feeders scored"}],
         "chosen_by": {"cost_false_page_sar": COST_FALSE_PAGE, "cost_missed_day_sar": COST_MISSED_DAY,
                       "quarter_cost_sar": routed_cost, "alerts_per_week": round(per_week, 2), "alert_precision": round(precision, 2)}}
K.write_json(OUT / "alerts.json", rules)
K.save_reference("D3_3_alerts", {"best": BEST, "table": table.to_dict(orient="records"), "seen": seen, "rules": rules})
outputs = [s for s in seen if s["kind"] == "output"]
K.check(all(not s["infra_alert_day_1"] for s in outputs) and all(s["output_alert_by_day"] for s in outputs),
        "every output incident: infrastructure normal on day 1, the output alert fired")

# %% [markdown]
# 🔍 In all three output incidents the service was fast and returned no errors: it answered quickly and wrongly. Only
# the alert on what it outputs saw them.

# %% [markdown]
# ## ✱ Stretch · How wrong can the prices be before the choice changes?
#
# The cost of a missed day is an estimate. Find the range of `COST_MISSED_DAY` (in steps of SAR 100, from 100 to
# 5,000) over which 0.10 stays the cheapest threshold.

# %%
try:
    # BEGIN SOLUTION
    keep = [c for c in range(100, 5001, 100)
            if float(table.loc[(table.false_pages * COST_FALSE_PAGE + table.missed_days * c).idxmin(), "threshold"]) == 0.10]
    print(f"0.10 stays cheapest for a missed day priced from SAR {min(keep):,} to SAR {max(keep):,}")
    # END SOLUTION
except NotImplementedError:
    print("stretch not done")

# %% [markdown]
# ## Checkpoint
#
# 1. The on-call team asks for threshold 0.20 because it "never pages for nothing". What does it cost over the
#    quarter, and why?
#    <details><summary>Answer</summary>About SAR 36,000: it misses the September skew for 16 days and the October
#    ramp for 8. Zero false pages is not the goal; the lowest expected cost is.</details>
# 2. Why route Friday alerts to a ticket instead of raising the threshold for every day?
#    <details><summary>Answer</summary>A higher threshold for every day delays the output incidents, which all
#    started on full days. Routing keeps the sensitivity where the evidence is strong and stops waking people where it is
#    weak.</details>
# 3. On 24 August the service's latency and error rate were normal. What alerted, and what would have been missed
#    without it?
#    <details><summary>Answer</summary>The output alert: the score PSI rose above 0.2 and the high-risk share fell to
#    0.08. Without it, eleven days of fewer high-risk feeders, so fewer inspections, until the next review.</details>
#
# ## Carry forward
#
# `alerts.json` holds the two alert rules, their routes and the prices that chose them. The capstone's observability
# part asks for the same: a threshold you can defend with the cost of its errors.

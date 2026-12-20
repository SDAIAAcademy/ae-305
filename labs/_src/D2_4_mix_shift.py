# %% [markdown]
# # Lab 2.4 · Two drops after two releases
#
# Day 2 · Session 4 (Mix shift or model change) · 25 min.
#
# After each of two crew-assistant releases, the share of answers graded ok fell by a few points. The release owner must
# decide whether to roll back. Before that, you find out whether the release changed the answers, or whether the
# traffic changed: who asked, in which language, about what. You read the aggregate, slice it by segment with
# counts, split the change into a mix part and a within-segment part, and write one decision per release.
#
# **Reference state.** `data/monitor/assistant_release_checks.csv`: one row per graded request, for the week before and
# the week after each release. Check A is `assistant-2026.11.1` (prompt v2). Check B is `assistant-2026.11.7`, which cut
# retrieval from three passages to two to save input tokens. The grade is the calibrated grader's verdict, the same
# instrument as Labs 2.2 and 2.3.
#
# **Tasks**
# - [ ] 1 · Read the aggregate before and after (4')
# - [ ] 2 · Slice by language and question kind, with counts (6')
# - [ ] 3 · Split the change into a mix part and a within-segment part (7')
# - [ ] 4 · The second release: which segment moved (5')
# - [ ] 5 · Write the two decisions in the release log (3')
# - [ ] ✱ Stretch · Is the change in one segment larger than its noise?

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
import math

import pandas as pd

OUT = K.lab_dir("D2_4")
graded = pd.read_csv(K.DATA / "monitor" / "assistant_release_checks.csv")
print(len(graded), "graded requests")
print(graded.head(3).to_string(index=False))
A = graded[graded.check == "A"]
B = graded[graded.check == "B"]

# %% [markdown]
# ## 1 · Read the aggregate before and after (4')
#
# ✏️ **Exercise** · For check A, compute `overall_a`: the number of requests and the share graded ok, before and
# after the release (a small table indexed by `period`).

# %%
try:
    # BEGIN SOLUTION
    overall_a = A.groupby("period").grade_ok.agg(requests="count", ok="mean").round(3)
    # END SOLUTION
except NotImplementedError:  # safety net
    overall_a = A.groupby("period").grade_ok.agg(requests="count", ok="mean").round(3)
print(overall_a.to_string())
change_a = round(overall_a.loc["after", "ok"] - overall_a.loc["before", "ok"], 3)
print("change after release A:", change_a)

# %% [markdown]
# 🔍 About three points fewer good answers in the week after prompt v2. A roll-back is one command. Do not run it
# yet.

# %% [markdown]
# ## 2 · Slice by language and question kind, with counts (6')
#
# A segment is a group of requests that the release could affect differently: here a language (`lang`) and a kind
# of question (`kind`). Always show the counts: a share without its count cannot be read.
#
# ✏️ **Exercise** · Write `by_segment(df, keys)` returning, for each segment and period, the number of requests,
# the segment's weight (its share of the period's requests) and its ok-share. Run it on check A by language, then by
# language and kind.

# %%
def by_segment(df: pd.DataFrame, keys: list[str]) -> pd.DataFrame:
    # BEGIN SOLUTION
    g = df.groupby(["period", *keys]).grade_ok.agg(requests="count", ok="mean")
    g["weight"] = g.requests / g.groupby(level="period").requests.transform("sum")
    return g.round(3)
    # END SOLUTION


def reference_by_segment(df, keys):
    g = df.groupby(["period", *keys]).grade_ok.agg(requests="count", ok="mean")
    g["weight"] = g.requests / g.groupby(level="period").requests.transform("sum")
    return g.round(3)


try:
    lang_a = by_segment(A, ["lang"])
except NotImplementedError:  # safety net
    by_segment = reference_by_segment
    lang_a = by_segment(A, ["lang"])
print(lang_a.unstack("period").to_string())
print(by_segment(A, ["lang", "kind"]).unstack("period").to_string())

# %% [markdown]
# 🔍 English answers are as good as before, and so are Arabic ones. What moved is the weight: the Region R2 night
# crews started using the crew assistant the same week, in Arabic, so the Arabic share of requests more than doubled. Arabic
# answers grade lower than English ones before and after the release.

# %% [markdown]
# ## 3 · Split the change into a mix part and a within-segment part (7')
#
# With weights `w` and ok-shares `r` per segment, before (0) and after (1):
#
# - **mix part** = sum over segments of `(w1 - w0) × r0`: what the new mix alone would have done to the old rates;
# - **within part** = sum over segments of `w1 × (r1 - r0)`: what changed inside the segments.
#
# The two parts add up to the whole change. A second view of the same idea: the after-week's rates at the
# before-week's mix (a **standardised** rate).
#
# ✏️ **Exercise** · Write `decompose(df, keys)` returning the total change, the mix part, the within part and the
# standardised after-rate. Use raw (unrounded) weights and rates.

# %%
def decompose(df: pd.DataFrame, keys: list[str]) -> dict:
    # BEGIN SOLUTION
    g = df.groupby(["period", *keys]).grade_ok.agg(n="count", r="mean")
    before, after = g.loc["before"], g.loc["after"]
    w0, w1 = before.n / before.n.sum(), after.n / after.n.sum()
    total = (w1 * after.r).sum() - (w0 * before.r).sum()
    mix = ((w1 - w0) * before.r).sum()
    within = (w1 * (after.r - before.r)).sum()
    standardised = (w0 * after.r).sum()
    return {"total": round(float(total), 4), "mix": round(float(mix), 4), "within": round(float(within), 4),
            "before": round(float((w0 * before.r).sum()), 4), "after_at_before_mix": round(float(standardised), 4)}
    # END SOLUTION


def reference_decompose(df, keys):
    g = df.groupby(["period", *keys]).grade_ok.agg(n="count", r="mean")
    b, a = g.loc["before"], g.loc["after"]
    w0, w1 = b.n / b.n.sum(), a.n / a.n.sum()
    return {k: round(float(v), 4) for k, v in {"total": (w1 * a.r).sum() - (w0 * b.r).sum(), "mix": ((w1 - w0) * b.r).sum(),
            "within": (w1 * (a.r - b.r)).sum(), "before": (w0 * b.r).sum(), "after_at_before_mix": (w0 * a.r).sum()}.items()}


try:
    split_a = decompose(A, ["lang", "kind"])
except NotImplementedError:  # safety net
    decompose = reference_decompose
    split_a = decompose(A, ["lang", "kind"])
print("check A:", split_a)
assert abs(split_a["mix"] + split_a["within"] - split_a["total"]) < 1e-3
K.check(abs(split_a["mix"]) > 5 * abs(split_a["within"]), "check A: the drop is the mix, not the release")

# %% [markdown]
# ## 4 · The second release: which segment moved (5')
#
# ✏️ **Exercise** · Run the same three views on check B: the aggregate, the segments with counts, the split. Name
# the segment whose ok-share fell, and save it as `moved` (a tuple of language and kind).

# %%
overall_b = B.groupby("period").grade_ok.agg(requests="count", ok="mean").round(3)
seg_b = by_segment(B, ["lang", "kind"]).unstack("period")
split_b = decompose(B, ["lang", "kind"])
print(overall_b.to_string())
print(seg_b.to_string())
print("check B:", split_b)
try:
    # BEGIN SOLUTION
    diff = (seg_b[("ok", "after")] - seg_b[("ok", "before")]).sort_values()
    moved = diff.index[0]
    # END SOLUTION
except NotImplementedError:  # safety net
    moved = ("ar", "procedure")
print("segment that moved:", moved)
assert tuple(moved) == ("ar", "procedure")
K.check(abs(split_b["within"]) > 5 * abs(split_b["mix"]), "check B: the drop is inside one segment, not the mix")

# %% [markdown]
# 🔍 Two drops of a few points each, and opposite causes. Two passages instead of three leave out the later steps
# of long Arabic procedures: the answers in that segment lost about a quarter of their good grades.

# %% [markdown]
# ## 5 · Write the two decisions in the release log (3')
#
# ✏️ **Exercise** · Write one line per release in `artifacts/D2_4/release_log.jsonl`: the release, the decision
# (`keep` or `roll back`), the evidence (the total, the mix part, the within part) and, for the release you keep,
# who must hear about the new traffic.

# %%
try:
    # BEGIN SOLUTION
    decisions = [
        {"release": "assistant-2026.11.1", "decision": "keep", "evidence": split_a,
         "note": "the drop is the mix: the Arabic share rose from 0.20 to 0.48 as the Region R2 night crews joined; "
                 "tell the field operations supervisor and add Arabic cases to the offline set"},
        {"release": "assistant-2026.11.7", "decision": "roll back", "evidence": split_b,
         "note": "Arabic procedure answers fell inside the segment; restore three passages, then test the "
                 "token saving on Arabic procedures before trying again"},
    ]
    # END SOLUTION
except NotImplementedError:  # safety net
    decisions = [{"release": "assistant-2026.11.1", "decision": "keep", "evidence": split_a},
                 {"release": "assistant-2026.11.7", "decision": "roll back", "evidence": split_b}]
with (OUT / "release_log.jsonl").open("w", encoding="utf-8") as f:
    for d in decisions:
        f.write(json.dumps(d) + "\n")
K.save_reference("D2_4_mix", {"A": split_a, "B": split_b})
print((OUT / "release_log.jsonl").read_text(encoding="utf-8"))
K.check([d["decision"] for d in decisions] == ["keep", "roll back"], "one release kept, one rolled back, each on its evidence")

# %% [markdown]
# ## ✱ Stretch · Is the change in one segment larger than its noise?
#
# A segment's ok-share on `n` requests has a standard error of about `sqrt(r × (1 - r) / n)`. Compute the standard
# error of the before-and-after difference for English procedures in check B, and say whether its change is more
# than two standard errors.

# %%
try:
    # BEGIN SOLUTION
    rows = seg_b.loc[("en", "procedure")]
    r0, r1 = rows[("ok", "before")], rows[("ok", "after")]
    n0, n1 = rows[("requests", "before")], rows[("requests", "after")]
    se = math.sqrt(r0 * (1 - r0) / n0 + r1 * (1 - r1) / n1)
    print(f"English procedures: {r0:.3f} -> {r1:.3f}, change {r1 - r0:+.3f}, standard error {se:.3f}, "
          f"{abs(r1 - r0) / se:.1f} standard errors")
    # END SOLUTION
except NotImplementedError:
    print("stretch not done")

# %% [markdown]
# ## Checkpoint
#
# 1. Every segment of check A kept its ok-share, yet the overall share fell. What would rolling back have changed?
#    <details><summary>Answer</summary>Nothing: the new crews would still ask in Arabic, and Arabic answers grade
#    lower under both releases. The roll-back would undo the citation fix of prompt v2 for no gain.</details>
# 2. Why slice by the language first, before looking at the kind of question?
#    <details><summary>Answer</summary>Because the mix moved by language: the new crews changed who asks. Slice
#    first by what could have changed in the traffic, then inside it.</details>
# 3. Check B's mix barely moved. Which number tells you the release is the cause?
#    <details><summary>Answer</summary>The within part, almost all of the change, and inside it one segment,
#    Arabic procedures, with hundreds of requests on each side.</details>
#
# ## Carry forward
#
# The release log keeps one release and rolls back the other, each with its split. Day 3 Session 3 turns a shift in
# what the system outputs into an alert, and the capstone asks you to check the mix before you roll back.

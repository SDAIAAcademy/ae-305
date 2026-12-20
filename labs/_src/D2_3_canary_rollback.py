# %% [markdown]
# # Lab 2.3 · A canary sized for the drop it must see
#
# Day 2 · Session 3 (The statistics of a canary decision) · 25 min.
#
# The provider's new snapshot `steady-2026-10-14` (the unrecorded change of Lab 1.1) passed the crew assistant's offline gate.
# The electricity distributor (the case organisation) releases it through a canary. Before you trust any canary verdict you measure how noisy one window is:
# how many requests it takes to see a 10-point or a 5-point drop in the share of good answers, and how often a
# candidate that is no worse would be rolled back by chance. Then you write the analysis with those minimums, set
# stages whose pauses deliver them, and read where and why the canary rolled back.
#
# **Reference state.** `data/replay/canary_traffic.jsonl`: 4,800 recorded requests, each with the stable
# version's and the candidate's latency and grade (the calibrated grader's verdict), so any share of traffic can
# be replayed through either version. `K.run_rollout` follows the step semantics of Argo Rollouts.
#
# **Tasks**
# - [ ] 1 · The noise in one window (6')
# - [ ] 2 · Analyse a window at the drop it can see (7')
# - [ ] 3 · Stages that deliver the sample (6')
# - [ ] 4 · Read where and why it rolled back (6')
# - [ ] ✱ Stretch · Write the same analysis as an Argo Rollouts AnalysisTemplate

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
import random

OUT = K.lab_dir("D2_3")
traffic = K.read_jsonl(K.DATA / "replay" / "canary_traffic.jsonl")
print(len(traffic), "requests over", round(traffic[-1]["t_min"]), "minutes")
print(traffic[0])
SLO_P95_MS = 2500        # The crew assistant's latency objective: 95% of answers within 2.5 seconds
MIN_LATENCY_SAMPLE = 50  # fewer requests than this is not evidence about latency either way

# %% [markdown]
# ## 1 · The noise in one window (6')
#
# The canary and the stable version answer the same requests, so quality is compared pair by pair. A pair where
# both are graded ok, or both fail, says nothing about which version is better: only the **discordant** pairs
# carry information. With a share `d` of discordant pairs, the paired difference of one request has a standard
# deviation of about `sqrt(d)`, and a window of `n` requests sees a drop `delta` at about two standard errors when
#
# `n = 4 × d / delta²`
#
# Half the drop needs four times the requests. At that size a true drop of `delta` sits on the two-standard-error
# line, so it is seen about half the time; to catch it eight times in ten, use about `8 × d / delta²`.
#
# ✏️ **Exercise** · From the first 30 minutes, which ran in shadow (every request answered by both, users saw
# only stable), compute `d`, then `N_FOR_10` and `N_FOR_5`: the requests a window needs to see a 10-point and a
# 5-point drop, rounded up.

# %%
import math

shadow = [r for r in traffic if r["t_min"] < 30]
try:
    # BEGIN SOLUTION
    d = sum(r["stable"]["grade_ok"] != r["canary"]["grade_ok"] for r in shadow) / len(shadow)
    N_FOR_10 = math.ceil(4 * d / 0.10 ** 2)
    N_FOR_5 = math.ceil(4 * d / 0.05 ** 2)
    # END SOLUTION
except NotImplementedError:  # safety net
    ref = K.reference("D2_3_noise")
    d, N_FOR_10, N_FOR_5 = ref["discordant_share"], ref["n_for_10_points"], ref["n_for_5_points"]
print(f"{len(shadow)} pairs in shadow; discordant share {d:.3f}; a 10-point drop needs {N_FOR_10} requests, "
      f"a 5-point drop {N_FOR_5}")

# %% [markdown]
# How often would a quality trigger of 5 points roll back a candidate that is no worse, on a window of 70
# requests (what the 5% stage delivers in an hour)? The cell resamples 70 shadow pairs 2,000 times: once with one
# look at the end of the window, once looking after every 10 requests, from the 20th, and stopping at the first look
# that fails.

# %%
rng = random.Random(305)


def drop(pairs):
    return (sum(p["stable"]["grade_ok"] for p in pairs) - sum(p["canary"]["grade_ok"] for p in pairs)) / len(pairs)


one_look = peeking = 0
for _ in range(2000):
    w = [rng.choice(shadow) for _ in range(70)]
    one_look += drop(w) > 0.05
    peeking += any(drop(w[:k]) > 0.05 for k in range(20, 71, 10))
noise = {"discordant_share": round(d, 3), "n_for_10_points": N_FOR_10, "n_for_5_points": N_FOR_5,
         "shadow_ok": {v: round(sum(r[v]["grade_ok"] for r in shadow) / len(shadow), 3) for v in ("stable", "canary")},
         "false_rollback_one_look_70": round(one_look / 2000, 3), "false_rollback_peeking_70": round(peeking / 2000, 3)}
K.save_reference("D2_3_noise", noise)
print(json.dumps(noise, indent=1))
K.check(N_FOR_5 > 3 * N_FOR_10, "half the drop needs about four times the requests")

# %% [markdown]
# 🔍 In shadow the candidate graded slightly better than stable, yet one window in about ten would show a 5-point
# drop by chance, and more when you look after every few requests. A trigger tighter than the window's noise rolls
# back good releases; looking again and again rolls back more.

# %% [markdown]
# ## 2 · Analyse a window at the drop it can see (7')
#
# At the end of each pause the controller hands the analysis the requests the canary served in that pause, each
# with the stable version's outcome on the same request (`r["stable"]`).
#
# ✏️ **Exercise** · Write `analyse(window)` returning `(verdict, why)`: `"inconclusive"` below `N_FOR_10`
# requests; `"fail"` when the canary's p95 latency is above `SLO_P95_MS`; then judge quality at the drop the window
# can see: 5 points when it has at least `N_FOR_5` requests, otherwise 10 points, and `"fail"` when the canary's
# ok-share is lower than stable's on the same requests by more than that; otherwise `"pass"`. Put the numbers and
# the drop you judged in `why`: they are what the release log will say.

# %%
def analyse(window: list[dict]) -> tuple[str, str]:
    # BEGIN SOLUTION
    n = len(window)
    if n < max(N_FOR_10, MIN_LATENCY_SAMPLE):
        return "inconclusive", f"{n} requests, fewer than {N_FOR_10}"
    p95 = K.p95([r["latency_ms"] for r in window])
    ok = sum(r["grade_ok"] for r in window) / n
    ok_stable = sum(r["stable"]["grade_ok"] for r in window) / n
    allowed = 0.05 if n >= N_FOR_5 else 0.10
    arabic = sum(r["lang"] == "ar" for r in window) / n
    why = (f"n={n}, p95 {p95:.0f} ms, ok {ok:.3f} against stable {ok_stable:.3f}, quality judged at a "
           f"{allowed:.2f} drop, Arabic {arabic:.0%}")
    if p95 > SLO_P95_MS:
        return "fail", f"latency trigger: {why}"
    if ok < ok_stable - allowed:
        return "fail", f"quality trigger: {why}"
    return "pass", why
    # END SOLUTION


# %%
probe = [dict(r["canary"], i=r["i"], lang=r["lang"], stable=r["stable"]) for r in traffic[:40]]
try:
    print(analyse(probe))
except NotImplementedError:  # safety net: the reference analysis
    def analyse(window):
        n = len(window)
        if n < max(N_FOR_10, MIN_LATENCY_SAMPLE):
            return "inconclusive", f"{n} requests"
        p95 = K.p95([r["latency_ms"] for r in window])
        ok = sum(r["grade_ok"] for r in window) / n
        ok_s = sum(r["stable"]["grade_ok"] for r in window) / n
        allowed = 0.05 if n >= N_FOR_5 else 0.10
        why = f"n={n}, p95 {p95:.0f} ms, ok {ok:.3f} against stable {ok_s:.3f}, judged at {allowed:.2f}"
        if p95 > SLO_P95_MS:
            return "fail", "latency trigger: " + why
        if ok < ok_s - allowed:
            return "fail", "quality trigger: " + why
        return "pass", why
    print(analyse(probe))
assert analyse(probe)[0] == "inconclusive"

# %% [markdown]
# ## 3 · Stages that deliver the sample (6')
#
# A stage delivers about `weight × requests per minute × pause` requests to the canary. The first stage is there to
# catch a large failure early, so 10 points is enough; from 25% on, the policy wants a window that can see 5 points.
#
# ✏️ **Exercise** · Measure the requests per minute in the first hour. Compute `PAUSE_25`, the minutes the 25%
# stage must last to deliver `N_FOR_5` requests, rounded up to a multiple of 15. Then write `STEPS` in the Argo
# Rollouts style: 5% for 60 minutes, 25% for `PAUSE_25`, 50% for 30, then 100%. Run the rollout.

# %%
try:
    # BEGIN SOLUTION
    rate = sum(r["t_min"] < 60 for r in traffic) / 60
    PAUSE_25 = 15 * math.ceil(N_FOR_5 / (0.25 * rate) / 15)
    STEPS = [{"setWeight": 5}, {"pause": 60}, {"setWeight": 25}, {"pause": PAUSE_25},
             {"setWeight": 50}, {"pause": 30}, {"setWeight": 100}]
    # END SOLUTION
except NotImplementedError:  # safety net
    rate, PAUSE_25 = sum(r["t_min"] < 60 for r in traffic) / 60, 60
    STEPS = [{"setWeight": 5}, {"pause": 60}, {"setWeight": 25}, {"pause": 60}, {"setWeight": 50}, {"pause": 30}, {"setWeight": 100}]
print(f"{rate:.1f} requests a minute; the 5% stage delivers about {0.05 * rate * 60:.0f} in an hour; "
      f"the 25% stage needs {PAUSE_25} minutes")
log = K.run_rollout(traffic, STEPS, analyse)
for e in log:
    print(e)

# %% [markdown]
# ## 4 · Read where and why it rolled back (6')
#
# ✏️ **Exercise** · Find the abort event, then add one line to the release log (`artifacts/D2_3/release_log.jsonl`)
# with the release, the decision `rolled back`, the stage, the stated metric and the numbers.

# %%
abort = next((e for e in log if e["event"].startswith("abort")), None)
try:
    # BEGIN SOLUTION
    stage = [e for e in log if e["event"].startswith("analysis")][-1]
    entry = {"release": "assistant-2026.11.4", "change": "model snapshot steady-2026-09-12 to steady-2026-10-14",
             "decision": "rolled back", "stage": stage["event"], "metric": abort["why"].split(":")[0],
             "evidence": abort["why"], "at_minute": abort["t_min"]}
    # END SOLUTION
except NotImplementedError:  # safety net
    entry = {"release": "assistant-2026.11.4", "decision": "rolled back", "evidence": abort["why"] if abort else None}
with (OUT / "release_log.jsonl").open("w", encoding="utf-8") as f:
    f.write(json.dumps(entry) + "\n")
print(json.dumps(entry, indent=1))
assert abort is not None and "25" in [e for e in log if e["event"].startswith("analysis")][-1]["event"]
K.check(True, "the canary rolled back at 25% on a stated trigger, with the sample and the drop it could see")

# %% [markdown]
# 🔍 The 5% stage passed at the drop it could see, and the shadow looked better than stable. What changed at minute
# 70, and why did neither the offline gate nor the shadow see it? (Compare the Arabic share in the passing and the
# failing windows.)

# %% [markdown]
# ## ✱ Stretch · The same analysis for Argo Rollouts
#
# On a cluster, the analysis is an `AnalysisTemplate` that queries a metrics backend (Prometheus) and the canary
# steps live in the `Rollout`. Write the template for the latency trigger into `artifacts/D2_3/analysis.yaml` and
# compare it with `labs/cluster/analysis-template.yaml`.

# %%
try:
    # BEGIN SOLUTION
    TEMPLATE = """apiVersion: argoproj.io/v1alpha1
kind: AnalysisTemplate
metadata:
  name: assistant-latency
spec:
  metrics:
    - name: p95-latency
      interval: 5m
      failureLimit: 0
      successCondition: result[0] <= 2.5
      provider:
        prometheus:
          address: http://prometheus.monitoring:9090
          query: |
            histogram_quantile(0.95, sum(rate(assistant_answer_seconds_bucket{track="canary"}[5m])) by (le))
"""
    (OUT / "analysis.yaml").write_text(TEMPLATE, encoding="utf-8")
    print((K.LABS / "cluster" / "analysis-template.yaml").read_text(encoding="utf-8")[:400])
    # END SOLUTION
except NotImplementedError:
    print("stretch not done")

# %% [markdown]
# ## Checkpoint
#
# 1. The shadow's discordant share was about 0.162. How many requests does a window need to see a 2.5-point drop?
#    <details><summary>Answer</summary>About 4 × 0.162 / 0.025² ≈ 1,040: half of 5 points needs four times the
#    260 requests.</details>
# 2. Why compare quality with the stable version's outcome on the same requests, not with last week's average?
#    <details><summary>Answer</summary>The mix of questions changes through the day; a paired comparison removes
#    the mix and leaves the version, and only the discordant pairs add noise.</details>
# 3. A colleague wants to check the canary after every 10 requests and roll back at the first look that is 5
#    points worse. What happens to good releases?
#    <details><summary>Answer</summary>More of them are rolled back by chance: each look is another chance for
#    noise to cross the line. Decide once, at the end of a window sized for the drop.</details>
#
# ## Carry forward
#
# The release log now holds two shipped releases (Lab 2.2) and one rolled back on a stated metric, with the sample
# and the drop it could see: the evidence LO3 asks for, in the shape the capstone uses.

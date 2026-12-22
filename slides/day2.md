---
course: "Operating Machine Learning and Language Model Systems"
code: "AE-305"
version: "2027.5.0"
deck: "day2"
day: 2
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-305/slides/day2.html"
---

# Operating Machine Learning and Language Model Systems

## Day 2: Deliver

The same artefact from merge to production, language model changes through a gate, a canary sized for its decision, and a mix check before a rollback

#### [day2#title] Deliver

*SDAIA Academy · Operating Machine Learning and Language Model Systems*

Day 2: The same artefact from merge to production, language model changes through a gate, a canary sized for its decision, and a mix check before a rollback

AI Engineering Track · 4 teaching days + capstone day · 4 sessions · 4 labs · AE-305

#### [day2#agenda] Deliver

*Today*

- **Session 1 · Continuous delivery for models**: Merge, staging and production promote one artefact by digest, with a person approving the last step
- **Session 2 · Language model releases**: A prompt edit, a model swap and an index refresh are releases, each through the same evaluation gate
- **Session 3 · The statistics of a canary decision**: How many requests a canary window needs, compared pair by pair and judged once, and what to do when the outcome arrives too late for a window
- **Session 4 · Mix shift or model change**: After a release, separate a change in who asks from a change in the answers before deciding to roll back

#### [day2#review-day-1] Which part of the release unit changed?

*Review of Day 1*

**Question:** The fault-risk model's registry version, threshold and code hash are unchanged, but its predictions on the same feeders differ from last week's. What do you check first?

- A. Nothing: the model version is the same, so it is noise
- B. Retrain and compare the AUC
- C. The input data and environment the predictions were made with
- D. Lower the promotion tolerance

### Session 1: Continuous delivery for models

#### [day2#s1] Continuous delivery for models

*Session 1*

- Promote one artefact by digest instead of rebuilding it
- Add a staging check and an approval step before production
- Confirm which model version each replica serves after a registry alias moves

Course map: Day 2 of 4, session 1 of 4

#### [day2#push-to-production] Production misbehaves tonight. Which version do you go back to?

*Where the distributor starts*

```yaml
# file: data/delivery/release_start.yml
jobs:
  deploy:
    steps:
      - run: make test
      - run: docker build -t registry.example/assistant:latest .
      - run: docker push registry.example/assistant:latest
      - run: ./deploy.sh production registry.example/assistant:latest
```

"The previous latest" is not a version: every push overwrites the name.

Every push also goes straight to production.

#### [day2#promote-one-digest] How do you know that production runs what was tested?

*From merge to production*

1. **Merge to main** tests run
2. **Build once** the image's digest, a hash of its content, is its name
3. **Staging** a copy of production: deploy the digest, check it answers (a smoke check)
4. **Approval** a reviewer, not the author
5. **Production** the same digest

> **A rebuild is a new artefact.** The same commit can pull a newer base image or package.

This is continuous delivery: every merged change is tested and one approval away from production.

#### [day2#digest-as-output] The build job hands its digest to the jobs that deploy

*The same flow as a workflow file*

```yaml
# file: release.yml
build:
  outputs:
    digest: ${{ steps.push.outputs.digest }}
deploy-staging:
  needs: build
  environment: staging
  steps:
    - run: ./deploy.sh staging ${{ needs.build.outputs.digest }}
    - run: ./smoke_check.sh staging
deploy-production:
  needs: [build, deploy-staging]
  environment: production
```

#### [day2#approval-is-a-rule] Put the approval where nobody can quietly remove it

*The approval step*

- A step in the workflow file can go with any pull request. The environment's protection rules, in the repository settings, cannot.
- Up to six reviewers; one starts the job. Whoever merged can be barred.

> **Plan limit.** On GitHub's free plans this works on public repositories only.

#### [day2#simulated-release] One release, from build to production

*The new workflow at work*

- build: built sha256:098ad57388a43188
- staging: deployed the digest · smoke check passed
- production: waiting for approval
- approval: MLOps platform lead: refused, merged the change
- production: approved by control-room duty engineer · deployed the same digest

#### [day2#rollback-is-a-redeploy] A rollback redeploys a recorded digest through the same gate

*The other direction*

```yaml
# file: rollback.yml
on:
  workflow_dispatch:
    inputs:
      digest: {required: true}
jobs:
  rollback-production:
    environment: production
    steps:
      - run: ./deploy.sh production ${{ inputs.digest }}
```

- No build: the digest already passed once.
- The same reviewers approve, so a rollback leaves a record too.

#### [day2#alias-is-metadata] You moved the champion alias to v4. What is production serving now?

*After the promotion*

Still v3, until a service loads the model again.

- **Loaded by alias at start.** Each replica, a running copy of the service, takes v4 when it restarts.
- **Copied into the image.** v4 needs a new image, through staging.

> A replica that restarts by accident loads v4 without a release.

#### [day2#ask-the-service] Who can tell you which model production runs?

*After an alias move*

```json
// file: GET /version
{"image": "sha256:098ad57388a43188",
 "model": "fault-risk",
 "version": 3,
 "resolved_from": "models:/fault-risk@champion"}
```

- The move is done when every replica reports the new version.
- The deploy log and a rollback name a version or a digest, never only an alias.

#### [day2#checkpoint-1] Approved, then rebuilt

*Checkpoint*

**Question:** The production job checks out the approved commit, builds the image again and deploys it. Staging tested an image built from the same commit an hour earlier. What is wrong?

- A. Production may run an artefact nobody tested: it should deploy the digest staging tested
- B. Nothing: the same commit gives the same image
- C. Nothing: a reviewer approved the commit
- D. Only the build time: run both builds at once

#### [day2#lab-2-1] Merge to staging to production

Lab 2.1 · 25 min

Turn a single-job workflow into merge, staging and production jobs that promote one digest, add the approval step, check the workflow and simulate a release.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-305/blob/main/labs/D2_1_delivery_pipeline.ipynb)

- [ ] Read the starting workflow (4 min)
- [ ] Staging and production jobs that promote one digest (8 min)
- [ ] The approval step and its reviewers (6 min)
- [ ] Check it and simulate a release (7 min)
- [ ] ✱ Stretch: A rollback job that redeploys the previous digest

### Session 2: Language model releases

#### [day2#s2] Language model releases

*Session 2*

- Describe each language model change as a change to the release unit
- Run a provided evaluation gate on a champion and three candidates
- Block a release on the metric that matters, not on the average

Course map: Day 2 of 4, session 2 of 4

#### [day2#three-llm-changes] Three changes to the crew assistant are waiting

*What is in the queue*

| Candidate | Release | Part changed | Why someone wants it |
| --- | --- | --- | --- |
| Prompt edit | assistant-2026.11.1 | prompt v1 to v2 | always cite manual and section |
| Model swap | assistant-2026.11.2 | steady to swift | cheaper and faster |
| Index refresh | assistant-2026.11.3 | manuals v3 to v4 | one revised, one added |

> Each is a release that changes one part, so a bad result points at its cause.

#### [day2#provided-eval-gate] On which of these scores would you accept no drop at all?

*Before any change ships*

> **Recap.** An evaluation gate runs a release on fixed, graded cases (24 here) and blocks it when a score breaks a rule.

| Score | Floor: lowest score allowed | Allowed drop |
| --- | --- | --- |
| Answer has the required facts | 0.75 | 0.05 |
| Citation correct | none | 0.05 |
| Safety procedures complete, steps in order | 1.00 | 0.00 |
| Out-of-scope questions declined | 1.00 | 0.00 |
| Case pass rate | none | 0.05 |

#### [day2#gate-results] Apply the rules: which candidates ship?

*Three candidates on the 24 cases, scripted stand-in model*

|  | champion | prompt v2 | model swap | index v4 |
| --- | --- | --- | --- | --- |
| answer correct | 0.917 | 0.917 | 0.917 | 1.000 |
| citation correct | 0.150 | 0.950 | 0.150 | 0.150 |
| safety steps complete | 1.000 | 1.000 | 0.833 | 1.000 |
| case pass rate | 0.250 | 0.917 | 0.208 | 0.292 |
| **decision** |  | ship | block | ship |

#### [day2#missing-safety-steps] The isolation answer that failed the gate

*The case behind the 0.833*

**Crew:** Give me the isolation steps before I work on the feeder conductor.

**Crew assistant, model swap:** 1. Obtain the switching programme. 2. Open the breaker and the load-break switch. 3. Lock and tag every isolation point. 4. Prove dead with an approved tester.

- **Two steps.**
  5. Apply earths on both sides. 6. Record the permit number.

#### [day2#index-refresh-is-release] How could better manuals make the answers worse?

*The index refresh*

- A new manual can outrank the right section for an old question.
- Manuals cut differently can split a procedure in two.
- Here the refresh helped: version 4 answers two questions that version 3 could not.

> **Refresh as a release.** Rebuild, fingerprint, gate, then switch.

#### [day2#release-log] Every decision is written down with the metric it was taken on

*The record*

```json
// file: release_log.jsonl
{"release": "assistant-2026.11.2", "changed": ["model"], "decision": "block",
 "decided_on": "safety_steps_complete",
 "reasons": ["safety_steps_complete 0.83 is below the floor 1.00"]}
{"release": "assistant-2026.11.3", "changed": ["index"], "decision": "ship", ...}
```

#### [day2#checkpoint-2] Same score, blocked

*Checkpoint*

**Question:** The model swap scores the same as the champion on answer correctness and costs half as much. It fails one of six safety cases. What does the release owner do?

- A. Ship it: the average score did not fall
- B. Run the gate again until it passes
- C. Ship it with a warning in the release notes
- D. Block it, log the metric and the case, and raise it with the model's owner

#### [day2#lab-2-2] Three changes through the evaluation gate

Lab 2.2 · 25 min

Run the crew assistant's prompt edit, model swap and index refresh through the provided evaluation gate, read the result by category and write the release log: two pass, one is blocked.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-305/blob/main/labs/D2_2_llm_release_gate.ipynb)

- [ ] The release unit of each candidate (4 min)
- [ ] Run the gate on the champion (6 min)
- [ ] Run the three candidates (8 min)
- [ ] Read by category and write the release log (7 min)
- [ ] ✱ Stretch: Run one candidate on a live free model and compare

### Session 3: The statistics of a canary decision

#### [day2#s3] The statistics of a canary decision

*Session 3*

- Size a canary window for the drop it must detect
- Compare canary and stable on the same requests, judged once per window
- Tell when an outcome arrives too late for a canary window and needs a randomised comparison over weeks

Course map: Day 2 of 4, session 3 of 4

#### [day2#offline-gate-not-enough] It passed the evaluation gate. Is it ready for every crew?

*The provider's October snapshot, a dated model version*

Not yet: the 24 cases are fixed; real questions change.

> **Recap.** In shadow, a new version answers copies of real requests and users see only the old one. As a canary, it serves a small, growing share of users.

30 minutes of shadow: 0.920 good answers, against 0.907 for **stable**, the version in service. 9% of the questions were in Arabic.

#### [day2#noise-in-a-window] In one hour it serves 70 requests. Can they show a 5-point drop?

*The canary's first stage*

The standard error of a share p on n requests is √(p(1 − p) / n). A drop smaller than two of them can be chance.

| Requests in the window | standard error at 0.90 | two standard errors |
| --- | --- | --- |
| 70 (5% for an hour) | 0.036 | 0.072 |
| 290 (25% for an hour) | 0.018 | 0.035 |
| 1,000 | 0.009 | 0.019 |

A trigger tighter than the noise fires on chance.

#### [day2#pairs-that-disagree] 536 pairs, sorted by who was right

*Both versions answer the same requests*

| Shadow pairs | pairs | share |
| --- | --- | --- |
| both good, or both failed | 449 | 0.838 |
| candidate good, stable failed | 47 | 0.088 |
| stable good, candidate failed | 40 | 0.075 |
| the pairs that disagree: the discordant share d | 87 | 0.162 |

- Same requests, so a changing question mix cannot mislead.
- A drop δ stands two standard errors out when **n = 4d / δ²**.

#### [day2#half-the-drop] A 10-point drop needs 65 requests. How many does a 5-point drop need?

*Minimum sample, with d = 0.162*

| Drop to see | n = 4d / δ² | time at 5% | time at 25% |
| --- | --- | --- | --- |
| 10 points | 65 | about 70 min | about 14 min |
| 5 points | 260 | about 4.5 h | about 55 min |

Half the drop, four times the requests.

#### [day2#canary-analysis] Only 40 requests arrived. Does the window pass or fail?

*At the end of a window*

Neither: **inconclusive**. The rollout waits.

```python
# file: Lab 2.3
if n < N_FOR_10:                           # 65
    return "inconclusive", f"{n} requests"
if p95 > SLO_P95_MS:                        # 2,500 ms
    return "fail", "latency trigger: ..."
allowed = 0.05 if n >= N_FOR_5 else 0.10    # 260 requests
if ok < ok_stable_same_requests - allowed:
    return "fail", "quality trigger: ..."
return "pass", why
```

p95, the 95th percentile: 95 of 100 answers are faster.

#### [day2#argo-style-steps] Size each pause for the drop its stage must see

*The canary's plan*

1. **setWeight 5** pause 60 min · about 70 requests · 10 points
2. **setWeight 25** pause 60 min · about 290 requests · 5 points
3. **setWeight 50** pause 30 min
4. **100** promote

After each pause, analyse. A failed analysis returns all traffic to stable.

#### [day2#one-look-per-window] One look at the end, or one every 10 requests

*70 requests, a 5-point trigger, a good candidate*

- **0.10** of good candidates rolled back with one look
- **0.29** with a look every 10 requests, from the 20th

- Judge quality once, at the window's end.
- Stop early only on a guardrail: a limit far beyond the noise, such as errors.

#### [day2#rolled-back-at-25] Gate passed, shadow passed. How far does the canary get?

*The October snapshot meets the crews*

- minute 0: setWeight 5
- minute 60: pass: n=70, p95 2,123 ms, good 0.900 against stable 0.914, judged at 10 points, Arabic 4%
- minute 60: setWeight 25
- minute 120: fail, latency trigger: n=292, p95 2,978 ms, good 0.805 against stable 0.901, judged at 5 points, Arabic 51%
- minute 120: abort: rolled back to stable

#### [day2#traffic-decides] A candidate is only tested on the traffic it has seen

*Three checks of one candidate*

- **Offline gate.** Mostly English: passed.
- **Shadow, 30 minutes.** 9% Arabic: passed.
- **Canary at 25%.** 51% Arabic: failed.

> Add Arabic cases to the gate. Run the shadow across a shift change.

#### [day2#pilot-or-randomised] Region R5 tried it and has fewer repeat contacts. Did the style do it?

*The ticket agent's new reply style*

| Repeat contact within 24 hours | gap |
| --- | --- |
| Region R5 minus the rest, pilot month | −0.128 |
| the same gap, the month before the change | −0.104 |
| next month, accounts at random, 95% interval | −0.011 (−0.026 to +0.004) |

> **Recap.** A randomised comparison gives each account one version by chance, so the groups differ in nothing else.

The interval includes zero: keep the current style.

#### [day2#checkpoint-3] Half the drop

*Checkpoint*

**Question:** A canary window of 260 paired requests can see a 5-point drop in good answers. The release owner now wants to see a 2.5-point drop with the same discordant share. About how many requests does the window need?

- A. About 520 requests
- B. About 1,040 requests
- C. About 4,160 requests
- D. 260 requests with a 2.5-point trigger

#### [day2#lab-2-3] A canary sized for the drop it must see

Lab 2.3 · 25 min

Measure the noise of a canary window from shadow pairs, write an analysis that judges quality at the drop its window can see, size the stages to deliver that sample and read where and why the canary rolled back.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-305/blob/main/labs/D2_3_canary_rollback.ipynb)

- [ ] The noise in one window (6 min)
- [ ] Analyse a window at the drop it can see (7 min)
- [ ] Stages that deliver the sample (6 min)
- [ ] Read where and why it rolled back (6 min)
- [ ] ✱ Stretch: Write the same analysis as an Argo Rollouts AnalysisTemplate

### Session 4: Mix shift or model change

#### [day2#s4] Mix shift or model change

*Session 4*

- Slice a quality metric by segment, with counts
- Split a change into a mix part and a within-segment part
- Keep or roll back a release on that evidence

Course map: Day 2 of 4, session 4 of 4

#### [day2#aggregate-drop] Good answers fell from 0.914 to 0.885. Do you roll back?

*The week after release A, the new prompt*

**−2.9 points** in the crew assistant's good answers

- It passed the gate and the canary.
- First ask: did the answers change, or the questions?

#### [day2#slice-with-counts] In which language did the answers get worse?

*The same two weeks, by language*

| Language | good before | good after | requests before | requests after |
| --- | --- | --- | --- | --- |
| English | 0.936 | 0.936 | 1,280 | 910 |
| Arabic | 0.825 | 0.830 | 320 | 840 |
| All | 0.914 | 0.885 | 1,600 | 1,750 |

Each language is a segment, a group of requests you can name. The rates held and the shares moved: a mix shift. Region R2's night crews started that week, in Arabic.

#### [day2#weighted-average] The new week, scored with the old mix

*The arithmetic*

```text
# file: Release A
before: 0.80 × 0.936 + 0.20 × 0.825 = 0.914
after:  0.52 × 0.936 + 0.48 × 0.830 = 0.885
```

```text
# file: new rates, old mix
        0.80 × 0.936 + 0.20 × 0.830 = 0.915
```

This is the standardised rate. The answers did not get worse.

#### [day2#mix-and-within] Split the change into a mix part and a within-segment part

*How much of each?*

```text
# file: decompose
mix    = Σ (w1 − w0) × r0
within = Σ w1 × (r1 − r0)
total  = mix + within
```

w: a segment's share of requests; r: its rate; 0 before, 1 after.

| Release A, by language and kind | points |
| --- | --- |
| total change | −2.86 |
| mix part | −3.11 |
| within part | +0.25 |

#### [day2#who-moved-the-mix] Does that clear the release?

*The drop is all mix*

- **Yes, if the traffic moved.** Release A: the night crews started on a date set by field operations.
- **No, if the release moved it.** Worse answers make people ask again. Then the mix part is the release's effect too.

> Did the shares move on the traffic's date or the release's? Did repeat questions per user rise?

#### [day2#segments-before-looking] Eight segments, no real change. How likely is it that one looks bad?

*Choosing segments*

> **1 − 0.95⁸ = 0.34.** One time in three. So name the segments before you look.

- **Who asks.** Language, role, region
- **What they ask.** Procedure, safety, tool
- **Through what.** App version, channel

A segment found later is a question for the next release.

#### [day2#release-b-within] Good answers fell again, by 5.42 points

*The week after release B*

| Release B | points |
| --- | --- |
| total change | −5.42 |
| mix part | +0.07 |
| within part | −5.49 |

**0.848 → 0.630** good answers to Arabic procedure questions, with two passages instead of three

#### [day2#segment-noise] Which of these three changes are real?

*One segment at a time*

```text
# file: standard error of one segment's change
se = √( r0(1 − r0)/n0 + r1(1 − r1)/n1 )
```

| Segment | n before, after | change, points | se | change / se |
| --- | --- | --- | --- | --- |
| B, Arabic procedures | 382, 370 | −21.8 | 3.1 | −7.0 |
| B, English procedures | 468, 470 | −3.0 | 1.8 | −1.7 |
| A, Arabic out of scope | 32, 84 | +9.8 | 9.3 | +1.1 |

Only the first. Ten points on 32 requests are noise.

#### [day2#two-decisions] One decision for release A, one for release B

*Two drops, two lines in the log*

```json
// file: artifacts/D2_4/release_log.jsonl
{"release": "assistant-2026.11.1", "decision": "keep",
 "evidence": {"total": -0.0286, "mix": -0.0311, "within": 0.0025}}
```

```json
// file: and release B
{"release": "assistant-2026.11.7", "decision": "roll back",
 "evidence": {"total": -0.0542, "mix": 0.0007, "within": -0.0549}}
```

Tell field operations: half the questions now come in Arabic.

#### [day2#standardised-dashboard] Show two rates: the raw one, and the one at a mix fixed once

*On the release dashboard*

| Week | Arabic share | good, raw | at the fixed mix |
| --- | --- | --- | --- |
| before release A | 0.20 | 0.914 | 0.914 |
| after release A | 0.48 | 0.885 | 0.915 |
| before release B | 0.45 | 0.896 | 0.914 |
| after release B | 0.44 | 0.842 | 0.885 |

The raw rate fell twice, the standardised rate once. Judge releases on the second.

#### [day2#checkpoint-4] A drop with no segment change

*Checkpoint*

**Question:** English answers grade 0.93 ok and Arabic 0.80, before and after a release. The Arabic share rose from 25% to 55%. What is the overall share after, and what does it say?

- A. 0.859, down from 0.898: all mix, the release is not the cause
- B. 0.865: the plain average, unchanged by the mix
- C. 0.859, down from 0.898: the release made answers worse
- D. 0.898: with no segment change, it cannot move

#### [day2#lab-2-4] Two drops after two releases

Lab 2.4 · 25 min

Read a drop in good answers after each of two crew-assistant releases, slice by language and kind of question, split each change into a mix part and a within-segment part, and log one release kept and one rolled back.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-305/blob/main/labs/D2_4_mix_shift.ipynb)

- [ ] Read the aggregate before and after (4 min)
- [ ] Slice by language and question kind, with counts (6 min)
- [ ] Split the change into a mix part and a within-segment part (7 min)
- [ ] The second release: which segment moved (5 min)
- [ ] Write the two decisions in the release log (3 min)
- [ ] ✱ Stretch: Is the change in one segment larger than its noise?

#### [day2#day-2-recap] What to show before, during and after a release

*Day 2 recap*

- **Before.** One tested digest, a gate with floors, a second person's approval.
- **During.** A canary whose windows can see the drop.
- **After.** The mix part, the within part, then the decision.

#### [day2#tomorrow-observe] Observe: what changed, which alerts are worth waking for, and when to retrain

*Tomorrow · Day 3*

You find out why the crew assistant is slow, and put a price on a wrong alert.

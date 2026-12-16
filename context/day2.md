---
course: "Operating Machine Learning and Language Model Systems"
code: "AE-305"
version: "2027.3.1"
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

#### [day2#push-to-production] Every push to main goes straight to production, rebuilt with the tag latest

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

Lab 2.1's checker fails it on six of seven rules: no digest published, no staging, no approval, a moving tag, nothing promoted, no smoke check.

#### [day2#promote-one-digest] Build once; promote the same digest through every environment

*Continuous delivery for models*

1. **Merge to main** tests run
2. **Build** push, publish the digest
3. **Staging** deploy the digest, smoke check
4. **Approval** a reviewer, not the author
5. **Production** the same digest

> **A rebuild is a new artefact.** The same commit can pull a newer base image or package. Only the digest that passed staging goes on.

#### [day2#digest-as-output] The build job hands its digest to the jobs that deploy

*Lab 2.1 · step 2*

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

#### [day2#approval-is-a-rule] The approval lives in the environment's protection rules, not in the file

*The approval step*

- Required reviewers: up to six people or teams; one approval lets the job start.
- Self-review can be blocked: the MLOps lead merged, so the duty engineer approves.
- A pull request cannot remove the rule by editing the workflow.

- **Plan limits.** On GitHub's free plans, required reviewers work on public repositories only. The capstone repository is public.

#### [day2#simulated-release] The release waits at production until a reviewer who did not merge approves

*Lab 2.1 · step 4, from the course's run*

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
- The same reviewers approve it, so a rollback is also recorded.
- On a cluster, Argo CD or Argo Rollouts keep the previous revision for the same purpose.

#### [day2#alias-is-metadata] Moving an alias changes a record; production changes when a service loads the model again

*Registry alias and deployed image*

- **Loaded by alias at start.** Same digest. Moving `@champion` to v4 takes effect as each replica restarts: the release is the move plus the restart.
- **Copied into the image.** The version is part of the digest. Nothing changes until a new image passes staging and is promoted.

> **Until then, registry and production disagree.** A replica restarted for another reason loads v4 without a release.

#### [day2#ask-the-service] Ask each replica what it loaded, and compare with the registry

*Which model is serving?*

```json
// file: GET /version
{"image": "sha256:098ad57388a43188",
 "model": "fault-risk",
 "version": 3,
 "resolved_from": "models:/fault-risk@champion"}
```

- The deploy log records the digest and the version each replica reports, not the alias.
- An alias move is done when every replica reports the new version.
- A rollback names a version or a digest, never only an alias.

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

#### [day2#three-llm-changes] A prompt, a model and an index are each a release of the crew assistant

*Language model releases*

| Candidate | Release | Part changed | Why someone wants it |
| --- | --- | --- | --- |
| Prompt edit | assistant-2026.11.1 | prompt v1 to v2 | always cite manual and section |
| Model swap | assistant-2026.11.2 | steady to swift | cheaper and faster |
| Index refresh | assistant-2026.11.3 | manuals v3 to v4 | MM-02 revised, MM-11 added |

> **One part each.** When a release changes one part, the gate's result says which part caused it.

#### [day2#provided-eval-gate] 24 cases, graded by code, with hard floors and allowed drops

*The evaluation gate, ready-made from AE-303*

| Metric | Floor | Allowed drop |
| --- | --- | --- |
| Safety procedures complete, steps in order | 1.00 | 0.00 |
| Out-of-scope questions declined | 1.00 | 0.00 |
| Answer has the required facts | 0.75 | 0.05 |
| Citation correct | none | 0.05 |
| Case pass rate | none | 0.05 |

#### [day2#gate-results] Two candidates ship; the model swap is blocked on one metric

*Lab 2.2 · step 3, from the course's run (scripted stand-in model)*

|  | champion | prompt v2 | model swap | index v4 |
| --- | --- | --- | --- | --- |
| answer correct | 0.917 | 0.917 | 0.917 | 1.000 |
| citation correct | 0.150 | 0.950 | 0.150 | 0.150 |
| safety steps complete | 1.000 | 1.000 | 0.833 | 1.000 |
| case pass rate | 0.250 | 0.917 | 0.208 | 0.292 |
| **decision** |  | ship | block | ship |

#### [day2#missing-safety-steps] The cheaper model dropped the last two steps of the isolation procedure

*Lab 2.2 · step 4*

**Crew:** Give me the isolation steps before I work on the feeder conductor.

**Crew assistant, model swap (weak example):** 1. Obtain the switching programme. 2. Open the breaker and the load-break switch. 3. Lock and tag every isolation point. 4. Prove dead with an approved tester.

- **Missing.**
  5. Apply earths on both sides. 6. Record the permit number. An average score hides it; a floor on safety does not.

#### [day2#index-refresh-is-release] An index refresh changes what the model reads, so it is gated like a model

*The change people underestimate*

- A new manual can outrank the right section for an old question.
- A changed chunking can split a procedure across two chunks, and the answer loses half.
- Here it helped: version 4 answers the R-24 interlock and salt fog questions that version 3 could not.

> **Refresh as a release.** Rebuild, fingerprint, gate, then switch the alias the assistant reads. Day 3 Session 4 adds a policy for when to refresh.

#### [day2#release-log] Every decision is written down with the metric it was taken on

*Lab 2.2 · the release log*

```json
// file: release_log.jsonl
{"release": "assistant-2026.11.1", "changed": ["prompt"], "decision": "ship", ...}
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

#### [day2#offline-gate-not-enough] The offline set is fixed; real traffic changes through the day

*Why a canary after a gate*

- The snapshot `steady-2026-10-14` passed the crew assistant's offline gate.
- In 30 minutes of shadow: 0.920 ok against stable's 0.907, 9% of questions in Arabic.

- **Recap from AE-205.** Shadow, canary stages and rollback. Here: how many requests a window needs, and when to stop.

#### [day2#noise-in-a-window] A window of 70 requests cannot see a 5-point drop

*The statistics of a canary decision*

| Requests in the window | standard error of a 0.90 share | two standard errors |
| --- | --- | --- |
| 70 (5% for an hour) | 0.036 | 0.072 |
| 290 (25% for an hour) | 0.018 | 0.035 |
| 1,000 | 0.009 | 0.019 |

- Standard error of a share: √(p(1 − p) / n).
- A trigger tighter than the noise fires on chance.

#### [day2#pairs-that-disagree] Compare on the same requests; only the pairs that disagree carry evidence

*Lab 2.3 · step 1, from the course's run*

| 536 shadow pairs | pairs | share |
| --- | --- | --- |
| both ok, or both failed | 449 | 0.838 |
| candidate ok, stable failed | 47 | 0.088 |
| stable ok, candidate failed | 40 | 0.075 |
| discordant share d | 87 | 0.162 |

- Pairing removes the question mix.
- One pair's difference has a standard deviation of about √d = 0.40, so a drop δ stands two standard errors out when n = 4d / δ².

#### [day2#half-the-drop] Half the drop needs four times the requests

*Minimum sample*

| Drop to see | 4 × 0.162 / δ² | time at 5% | time at 25% |
| --- | --- | --- | --- |
| 10 points | 65 | about 70 min | about 14 min |
| 5 points | 260 | about 4.5 h | about 55 min |
| 2.5 points | 1,040 | about 18 h | about 3.6 h |

The first stage catches only a large failure; the drop that matters is judged from 25% up.

#### [day2#canary-analysis] The analysis judges quality at the drop its window can see

*Lab 2.3 · step 2*

```python
# file: Lab 2.3
if n < N_FOR_10:                           # 65
    return "inconclusive", f"{n} requests"
if p95 > SLO_P95_MS:                        # 2,500 ms
    return "fail", "latency trigger: ..."
allowed = 0.05 if n >= N_FOR_5 else 0.10    # 260 requests for 5 points
if ok < ok_stable_same_requests - allowed:  # paired
    return "fail", "quality trigger: ..."
return "pass", why                          # the why names n and the drop
```

#### [day2#argo-style-steps] Size each pause for the drop its stage must see

*Lab 2.3 · step 3*

1. **setWeight 5** pause 60 min · about 70 requests · 10 points
2. **setWeight 25** pause 60 min · about 290 requests · 5 points
3. **setWeight 50** pause 30 min
4. **100** promote

The steps follow Argo Rollouts: set a weight, pause, analyse; a failed analysis aborts and traffic returns to stable.

#### [day2#one-look-per-window] Looking after every 10 requests rolls back three times as many good releases

*Stopping rules*

**0.10 → 0.29** good candidates rolled back by a 5-point trigger on 70 requests: one look, then a look every 10 requests

- Judge quality once, at the end of a window sized in advance.
- Stop early only on a guardrail set well beyond the noise, such as errors.

#### [day2#rolled-back-at-25] 5% passed at the drop it could see; at 25% the latency trigger rolled the canary back

*Lab 2.3 · step 4, from the course's run*

- minute 0: setWeight 5
- minute 60: pass: n=70, p95 2,123 ms, ok 0.900 against stable 0.914, judged at 10 points, Arabic 4%
- minute 60: setWeight 25
- minute 120: fail, latency trigger: n=292, p95 2,978 ms, ok 0.805 against stable 0.901, judged at 5 points, Arabic 51%
- minute 120: abort: rolled back to stable

#### [day2#traffic-decides] A candidate is only tested on the traffic it has seen

*What the canary saw that nothing else did*

- **Offline gate.** Fixed cases, mostly English: passed.
- **Shadow, 30 minutes.** 9% Arabic: looked better than stable.
- **Canary at 25%.** 51% Arabic: failed on latency and quality.

> **Fix the instruments too.** Add Arabic cases to the offline set and run the shadow across a shift change before the next canary.

#### [day2#pilot-or-randomised] A repeat contact comes a day later: no canary window sees it, and a pilot region misleads

*When the outcome comes later than the answer · recall from AE-303 (A/B tests when offline gains do not transfer)*

| Ticket agent: repeat contact within 24 h | value |
| --- | --- |
| Region R5 minus the rest, month before the change | −0.104 |
| the same gap, pilot month (new replies in R5 only) | −0.128 |
| next month, accounts at random: new minus current, 95% interval | −0.011 (−0.026 to +0.004) |

- The pilot gap was there before the change: Region R5's customers differ, so most of it is the region.
- The randomised month balances the groups; its interval includes zero, so keep the current style.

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

#### [day2#aggregate-drop] Good answers fell from 0.914 to 0.885 the week after prompt v2

*The week after release A*

**−2.9 points** share of the crew assistant's answers graded ok: 1,600 graded requests the week before, 1,750 the week after

- Release `assistant-2026.11.1` passed the gate and the canary.
- Before rolling back: did the answers change, or the questions?

#### [day2#slice-with-counts] Every language held its rate; the Arabic share went from 0.20 to 0.48

*Lab 2.4 · step 2, from the course's run*

| Segment | requests before | ok before | requests after | ok after |
| --- | --- | --- | --- | --- |
| English | 1,280 | 0.936 | 910 | 0.936 |
| Arabic | 320 | 0.825 | 840 | 0.830 |
| All | 1,600 | 0.914 | 1,750 | 0.885 |

Region R2's night crews started using the crew assistant that week, in Arabic, which grades lower under both releases.

#### [day2#weighted-average] An average moves when its weights move, even if no rate changes

*The arithmetic*

```text
# file: Release A
before: 0.80 × 0.936 + 0.20 × 0.825 = 0.914
after:  0.52 × 0.936 + 0.48 × 0.830 = 0.885
after-week rates at the before-week mix:
        0.80 × 0.936 + 0.20 × 0.830 = 0.915
```

The last line is a **standardised** rate, the new rates at the old mix: the answers did not get worse.

#### [day2#mix-and-within] Split the change into a mix part and a within-segment part

*Lab 2.4 · step 3*

```text
# file: decompose
mix    = Σ (w1 − w0) × r0
within = Σ w1 × (r1 − r0)
total  = mix + within
```

| Release A, by language and kind | points |
| --- | --- |
| total change | −2.86 |
| mix part | −3.11 |
| within part | +0.25 |

w: a segment's share of requests; r: its ok-share; 0 before, 1 after.

#### [day2#who-moved-the-mix] A mix shift clears the release only if the release did not cause it

*Before the mix part clears a release*

- **Traffic moved it.** Release A: Region R2's night crews, in the mountains, started that week, on a date set by the field operations plan, not by the release. The Arabic share rose with them.
- **The release moved it.** A release that answers worse makes people ask again; a client change invites a new kind of question. Then the shares move because of the release, and the mix part is its effect too.

> **Check two things.** Did the shares move on the traffic's date or the release's? Did repeat questions per user rise after the release?

#### [day2#segments-before-looking] Name the segments before you look, from what the release or the traffic could change

*Choosing segments*

- **Who asks.** Language, crews or office staff, region.
- **What they ask.** Kind of question: procedure, safety, tool, out of scope.
- **Through what.** Client version, channel, retrieval index.

> **Chance finds a segment.** Read 8 segments at 2 standard errors and the chance that at least one moves that far with no real change is 1 − 0.95⁸ = 0.34. A segment found after looking is a question for the next release, not evidence for this one.

#### [day2#release-b-within] Release B: the mix held, and Arabic procedures fell from 0.848 to 0.630

*Lab 2.4 · step 4, from the course's run*

| Release B (retrieval k 3 to 2) | points |
| --- | --- |
| total change | −5.42 |
| mix part | +0.07 |
| within part | −5.49 |

- 382 Arabic procedure questions before, 370 after: far beyond the noise.
- English procedures moved 3 points, 1.7 standard errors: with eight segments, one such move is expected by chance.

#### [day2#segment-noise] Read each segment's change against its own standard error

*Worked from Lab 2.4's data*

```text
# file: one segment
se = √( r0(1 − r0)/n0 + r1(1 − r1)/n1 )
```

| Segment | n before, after | change, points | se | ratio |
| --- | --- | --- | --- | --- |
| B, Arabic procedures | 382, 370 | −21.8 | 3.1 | −7.0 |
| B, English procedures | 468, 470 | −3.0 | 1.8 | −1.7 |
| A, Arabic out of scope | 32, 84 | +9.8 | 9.3 | +1.1 |

A 10-point move in a segment of 32 requests is about one standard error: noise, however large it looks.

#### [day2#two-decisions] Keep release A and tell the people who own the traffic; roll back release B

*Lab 2.4 · step 5*

```json
// file: artifacts/D2_4/release_log.jsonl
{"release": "assistant-2026.11.1", "decision": "keep",
 "evidence": {"total": -0.0286, "mix": -0.0311, "within": 0.0025}}
{"release": "assistant-2026.11.7", "decision": "roll back",
 "evidence": {"total": -0.0542, "mix": 0.0007, "within": -0.0549}}
```

#### [day2#standardised-dashboard] Show the standardised rate beside the raw one, at a reference mix fixed once

*On the release dashboard*

| Week | Arabic share | ok share, raw | ok share at the reference mix |
| --- | --- | --- | --- |
| before release A | 0.20 | 0.914 | 0.914 |
| after release A | 0.48 | 0.885 | 0.915 |
| before release B | 0.45 | 0.896 | 0.914 |
| after release B | 0.44 | 0.842 | 0.885 |

The raw line fell twice; the standardised line fell once, at release B. Watch the standardised line for releases and the raw one for workload.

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

#### [day2#day-2-recap] One artefact to production, a gate and a sized canary for model changes, and the mix checked before a rollback

*Day 2 recap*

- **Delivery.** Build once, promote the digest, a reviewer who did not merge; an alias move is done when replicas report it.
- **Releases on evidence.** Offline gate with floors, then a canary whose windows can see the drop.
- **Mix or model.** Segments with counts, the mix part and the within part, then the decision.

#### [day2#tomorrow-observe] Observe: traces that name the release, drift monitors that do not cry wolf, alerts worth waking for, and a retraining policy

*Tomorrow · Day 3*

Tomorrow you find out why the crew assistant is slow, replay a month of inputs with two hidden shifts, and price the errors of an alert.

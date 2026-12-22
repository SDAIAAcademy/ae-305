# Changes

## 2027.5.0 (2026-12-22)

- Changed: two slides now show the figures of the full lab run, which participants see by default, not those of quick mode. Day 1 `reproduced-row-by-row`: predictions up to 0.65 apart (was 0.50). Day 3 `end-to-end`: champion 0.830, 0.742 and 0.879, challenger 0.872, 0.919 and 0.873 for all, Region R5 and Region R2 (were 0.837, 0.738, 0.877 and 0.866, 0.902, 0.863), so Region R2 is 0.006 lower (was 0.014). The gate decides the same. The Day 3 notes say that v4 there is the challenger B of Day 1, which Lab 1.4 registers as v5.
- Changed (lab code): the workflow checker of Lab 2.1 has one more rule. A deploy job must list in `needs` the job whose digest it reads, because GitHub leaves the digest empty otherwise. A production job that needs only `deploy-staging` passed before and fails now. The reference workflow passes all ten rules, and the distributor's old file still fails six of seven.
- Added: the README and the rubric slide of the capstone deck state the marks (repository 75%, live defence 25%) and the pass rule (70% overall, with at least 60% on the capstone rubric).

## 2027.4.1 (2026-12-20)

Facts checked against the labs' full runs and official documentation, and corrected. Slide ids, checkpoint and practice keys, outcomes, lab data and every computed value are unchanged.

- Day 1: `content-addressed-data`, Lab 1.2 and `opskit.py` no longer say that lakeFS names data files by their hash; it names commits so.
- Day 2: `one-look-per-window` and Lab 2.3 say that the looks start at the 20th request, which makes six looks, not seven. The notes of `index-refresh-is-release` say that E20 still fails as a case on index v4.
- Day 3: `page-or-ticket` and Lab 3.3 say that no output incident started on a Friday; the infrastructure incident did. The rules file of `alert-rules-with-prices` and Lab 3.3 names its figures `alerts_per_week` (0.38) and `alert_precision` (0.60), since two of the five alerts become tickets. `checkpoint-3` asks for the choice on cost alone, and its notes compare both thresholds with the page budget. The notes of `page-budget` say "of these two".
- Day 4: `two-complaints`, the preview at the end of day 3, Lab 4.2, the capstone README and INC-0419 speak of two tickets for one report, not two crews: the first ticket never reached a crew. The notes of `runaway-session` count 79 status requests in 80 calls.
- Labs: Lab 2.1 asks for `needs: [build, deploy-staging]`, without which the digest is empty; Lab 2.3's first answer uses 0.162 and 260 requests; Lab 2.4 says about a quarter of the good grades, not a fifth.
- Cluster files: the 25% stage pauses 60 minutes, as in Lab 2.3, and the READMEs say that the quality trigger is a fixed floor.
- Practice: one option of `q-d3-labels-wait` and of day 3's `checkpoint-4` reworded, so that only the key is right; the explanation of `q-d2-peeking` counts eleven looks.

## 2027.4.0 (2026-12-19)

Revised to the pacing standard: one idea a slide, shown step by step, with the question asked before its answer. Slide ids, checkpoint keys, outcomes and measured figures are unchanged.

- Added: `course-map` after the agenda of day 1 and `course-assumes`, a three-line refresher (retrieval index, tool schema, harness), at the start of session 1. Other assumed ideas are recalled in one line on the slide that first needs them.
- Added: 63 terms, each defined once where the room first meets it (`terms` in course.json).
- Changed: content slides of all days reveal in steps that the notes follow press by press; about half the headings now ask the question the slide answers. Wording of days 2 and 3 tightened to at most 2,600 words each.
- Changed: `trigger-and-labels` lists its signals by date; `ai-policy-and-models` no longer mentions supervised entry and exit checks, which the course does not have.
- Changed: the capstone deck's `what-next` names AE-403, which builds on this course.
- Labs: two sentences in Labs 2.2 and 3.1 no longer assume labs of other courses; Lab 3.1 spells out the Personal Data Protection Law. No code changed.
- Practice: one option of `q-d4-harness-setting` reworded, since its session comes before the regression suite; the key is unchanged.
- Practice: `q-d1-index-part` and `q-d2-index-gate` say "pieces" where one wrong option said "chunks"; the keys are unchanged.
- README: outcomes LO3, LO4 and LO6, the case-study data and the prerequisites now match course.json. The labs README says the two runs are two weeks apart, as their dates do.

## 2027.3.1 (2026-12-15)

- Lab kit: `opskit.py` trains the fault-risk model on one OpenMP thread (`OMP_NUM_THREADS`, default 1; set it in `.env` or the shell to use more). With a thread per core, training on a busy machine was many times slower (756 s against 21.8 s with one thread in the course's test run). The models are identical with 1, 2, 4 and the default 14 threads, so every decision and figure on the slides is unchanged; Labs 1.2, 1.3, 1.4 and 3.4 were run again. The labs README lists the setting.

## 2027.3.0 (2026-12-14)

Aligned with AE-205: AE-305 now starts where AE-205's release and monitoring basics end.

- Changed: day 2, session 3 is now "The statistics of a canary decision": noise in one window, paired disagreements, sample size for a given drop, one look per window. New slides `noise-in-a-window`, `pairs-that-disagree`, `half-the-drop` and `one-look-per-window`; `canary-analysis`, `argo-style-steps` and `rolled-back-at-25` rewritten; `offline-gate-not-enough` is the one recall slide from AE-205; `shadow-then-canary` removed. Lab 2.3 is now "A canary sized for the drop it must see".
- Replaced: day 2, session 4 "Cost and capacity signals" (cost and capacity are taught in AE-205 and AE-312) with "Mix shift or model change": `aggregate-drop`, `slice-with-counts`, `weighted-average`, `mix-and-within`, `release-b-within`, `two-decisions`, a new checkpoint and Lab 2.4 "Two drops after two releases" (`D2_4_mix_shift`). Removed the cost slides and the `D2_4_cost_signals` lab.
- Changed: day 3, session 1 is now "Traces that name the release": release attributes on the root span, the trace compared with the release record, and which part changed. New slides `release-on-root-span`, `trace-vs-record` and `which-part-changed`; `trace-and-spans` is the one recall slide from AE-205; `time-breakdown` removed. Lab 3.1 re-aimed to the same task.
- Replaced: day 3, session 3 "Online evaluation and review queues" (taught in AE-303) with "Alerts worth waking for": thresholds chosen by expected cost, a page budget, pages and tickets, and output alerts while infrastructure is healthy. New slides `price-two-errors`, `output-not-infra`, `replay-thresholds`, `page-budget`, `page-or-ticket`, `alert-rules-with-prices`, a new checkpoint and Lab 3.3 "Alerts worth waking for" (`D3_3_alert_costs`). Removed the review-queue slides and the `D3_3_online_eval` lab.
- Added: registry stage against the running image, `alias-is-metadata` and `ask-the-service` (day 2, session 1); lineage as a promotion criterion, `lineage-before-metrics` (day 1, session 4).
- Data: `labs/prepare_data.py` writes `data/monitor/assistant_release_checks.csv`, `classifier_quarter.csv` and `classifier_incidents.json`, and no longer writes the live trace files. Every other generated file is unchanged.
- Course: AE-302 added to the prerequisites in place of the general tool-calling line; LO3, LO4 and LO6 rewritten; day 1 session 4 tagged LO1 and LO2, day 3 session 4 tagged LO2, the day 4 budget slides tagged LO5; sources add the KServe Open Inference Protocol and the SRE book's chapter on monitoring.
- Practice: 20 exam-style questions added, one or two per session; 10 questions of the removed topics retired; `q-d2-min-sample` and `q-d1-promote-alias` updated; the options of 27 older questions evened out so that the key is not usually the longest.
- Capstone: the observability requirement asks for one monitor or alert of the participant's own, such as a drift monitor or an alert threshold chosen by expected cost; the rubric and the timeline follow.
- Case: the invented organisation and system names are replaced by descriptions (an electricity distribution company, the case organisation; the crew assistant; the ticket agent). Modules `assistant.py` and `agent.py`, data folders `data/assistant/` and `data/agent/`, attributes `ops.*`, release ids `rel-…` and bundle versions `ticket-agent-…`; data regenerated with seed 305, recorded sessions and reference results refreshed, and the slides' hashes and token counts updated from the new run.
- Review fixes: the six feeder areas of the case are coded regions R1 to R6 (R2 in the mountains, R5 on the coast) everywhere: generator, data, tool schema, evaluation set, manuals, recorded sessions, capstone week, labs, slides and questions. The codes keep the old alphabetical order and the model's one-hot column order, so every batch, metric and decision is unchanged (each regenerated file equals the old one with the codes mapped); the region tables read R1 to R6. Moved by the recode only: the release-manifest hashes of Lab 1.1 (the tool schema lists the depots), one token per recorded agent call (3,605 not 3,606), and the randomised month of `randomise-assignment`, whose account ids carry the region code (n 6,258 and 6,142, difference -0.011, interval -0.026 to +0.004). The generator's docstring points to the planted problems in labs/README.md.
- Review fixes: data contracts belong to AE-306, so day 1, session 3 keeps one recall slide, `contract-recall` (the producer's contract, supplied in `contracts.py`), in place of `data-contract` and `contract-as-schema`, and teaches the consumer's side: `every-failure-counted` (lazy validation, failures counted by column and check) and `batch-rules` (row count, duplicate keys, month). Lab 1.3 runs the supplied contract (`contract_failures`, new in `contracts.py`) instead of writing it; steps of 5, 6, 8 and 6 minutes. The session summary and outcomes, `checkpoint-3`, the day 1 recap, the trainer notes, `q-d1-contract-before-train`, `q-d1-contract-three` (three failing checks, not two) and the READMEs follow.
- Review fixes: `simulated-release` and `ask-the-service` show the image digest Lab 2.1 prints, sha256:098ad57388a43188 (the slides still had the digest of the module name used before the case renaming).
- Review fixes: randomised live comparisons belong to AE-303, so `pilot-region-not-evidence` and `randomise-assignment` become one recall slide, `pilot-or-randomised` (an outcome that arrives a day later needs weeks, not a canary window), and the third outcome of day 2, session 3 says so. Day 2, session 4 gains `who-moved-the-mix` (a mix part clears a release only if the release did not cause the mix), `segments-before-looking` (1 - 0.95^8 = 0.34), `segment-noise` (the standard error of each segment, recomputed from Lab 2.4's data) and `standardised-dashboard` (raw against standardised rate over four weeks: 0.914, 0.915, 0.914, 0.885); practice question `q-d2-segment-noise`.
- Review fixes: the OpenTelemetry GenAI conventions (now in the semantic-conventions-genai repository) name a retrieval span `retrieval`, with `gen_ai.retrieval.top_k`; Lab 3.1, `trace-and-spans`, `genai-conventions` and `tracer-and-exporter` follow (was `retrieval manuals`).
- Review fixes: day 3, session 3 gains `price-sensitivity` (0.10 stays cheapest for a missed day from SAR 267 to 6,400; the stretch's grid stops at 5,000), `ramp-seen-late` (the two missed days at 0.10 are the dust ramp's) and `quiet-days-baseline` (normal Fridays: mean score PSI 0.098 on 1,200 feeders against 0.043 on full days), all recomputed from Lab 3.3's data; the notes of `output-not-infra` no longer call the reference rolling; practice question `q-d3-price-range`.
- Review fixes: day 4, session 2 marks `checkpointed-graph` and `idempotency-key` as recalls of AE-302 and adds the operating side: `deploy-and-open-runs` (drain within the grace period, 30 s by default on Kubernetes, and resume the open threads at start-up) and `thread-across-releases` (record the bundle on each thread; retire a bundle when no open thread names it); its summary and first outcome follow. Day 4, session 4 is tagged LO5 only (LO6 is mix shift). The LiteLLM notes mention the per-session agent budget of the current documentation.
- Review fixes: Lab 4.4's runaway session runs to 80 steps in both modes, as its text and `runaway-session` say (full mode ran 200 steps, 1.00 SAR and 8,885 tokens on the last call, against the slide's 80 calls and 0.169 SAR).
- Review fixes: `lineage-chain` shows the data snapshot Lab 1.2 prints after the recode (aedaff45…, 32,400 rows), and Lab 1.4's reference decisions name Region R2.
- Review fixes: Labs 1.2, 1.4 and 3.4 build the reference registry and say "about a minute"; on a slow or busy machine it takes far longer, so their setup cells now point to quick mode (`OPS_QUICK=1` in `.env`, then restart the kernel): smaller models, the same decisions, numbers a little different from the slides (checked by running Labs 1.4 and 3.4 in both modes).

## 2027.2.0 (2026-11-24)

- Added: a randomised live comparison of the ticket agent's reply style against a pilot region, `pilot-region-not-evidence` and `randomise-assignment` (day 2, session 3).
- Added: evidence for a replacement model scored in shadow while outcomes are late, `shadow-early-outcomes` and `shadow-more-evidence` (day 3, session 2).
- Added: choosing a retraining interval from the cost of runs and the loss from an ageing model, `retraining-interval` and `interval-follows-decay` (day 3, session 4).
- Added: three practice questions, `q-d2-random-assign`, `q-d3-shadow-evidence` and `q-d3-retrain-interval`.
- Added: `labs/_tools/decision_figures.py`, the script that computes the figures of these slides.
- Tightened: `argo-style-steps` (day 2); `rolling-blind-spot` and `retrain-cost` (day 3), with the detail moved to the notes.

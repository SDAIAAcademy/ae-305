# Changes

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

## 2027.2.0 (2026-11-24)

- Added: a randomised live comparison of the ticket agent's reply style against a pilot region, `pilot-region-not-evidence` and `randomise-assignment` (day 2, session 3).
- Added: evidence for a replacement model scored in shadow while outcomes are late, `shadow-early-outcomes` and `shadow-more-evidence` (day 3, session 2).
- Added: choosing a retraining interval from the cost of runs and the loss from an ageing model, `retraining-interval` and `interval-follows-decay` (day 3, session 4).
- Added: three practice questions, `q-d2-random-assign`, `q-d3-shadow-evidence` and `q-d3-retrain-interval`.
- Added: `labs/_tools/decision_figures.py`, the script that computes the figures of these slides.
- Tightened: `argo-style-steps` (day 2); `rolling-blind-spot` and `retrain-cost` (day 3), with the detail moved to the notes.

---
course: "Operating Machine Learning and Language Model Systems"
code: "AE-305"
version: "2027.3.1"
deck: "day3"
day: 3
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-305/slides/day3.html"
---

# Operating Machine Learning and Language Model Systems

## Day 3: Observe

Traces that name the release, drift monitors that do not cry wolf, alerts priced by their errors, and a retraining policy

#### [day3#title] Observe

*SDAIA Academy · Operating Machine Learning and Language Model Systems*

Day 3: Traces that name the release, drift monitors that do not cry wolf, alerts priced by their errors, and a retraining policy

AI Engineering Track · 4 teaching days + capstone day · 4 sessions · 4 labs · AE-305

#### [day3#agenda] Observe

*Today*

- **Session 1 · Traces that name the release**: Spans for each step of a language model request that carry the release unit, so a change is traced to the part that changed
- **Session 2 · Drift, skew and delayed labels**: Monitors on inputs while labels are late, tuned so that a real shift alerts and a noisy day does not
- **Session 3 · Alerts worth waking for**: Thresholds chosen by the expected cost of misses and false pages, a page budget, routing, and alerts on what the model outputs
- **Session 4 · Retraining and refresh policies**: Retrain on a trigger only when labels are ready, the cost is known and a person approves

#### [day3#review-day-2] Which evidence rolled the canary back?

*Review of Day 2*

**Question:** A new snapshot passed the offline gate and its shadow run, then the canary at 25% rolled back. What made the difference?

- A. The offline gate was run again with more cases
- B. Real traffic at 25% included the Arabic-heavy shift the earlier evidence never saw
- C. The shadow run had failed and was ignored
- D. A reviewer refused the release at 25%

### Session 1: Traces that name the release

#### [day3#s1] Traces that name the release

*Session 1*

- Add GenAI spans for retrieval, model and tool calls
- Record every part of the release unit on the root span
- Attribute a change in behaviour by comparing traces with the release record

Course map: Day 3 of 4, session 1 of 4

#### [day3#assistant-is-slow] Crews say the crew assistant has been slow since September, and everyone blames the model

*The complaint*

- The crew assistant is a release unit: prompt, model, index, tools and runtime settings.
- The release log shows no release since 1 October.
- The question is not only which step is slow, but which part of the release changed.

- **Guessing costs.** Swapping to a faster model would cost a release, an evaluation and a gate, and fix nothing.

#### [day3#trace-and-spans] One trace per request; one span per step, nested under the request

*Recap from AE-205*

- invoke_agent crew-assistant: 612 ms · release assistant-2026.10.1
- · retrieval: 278 ms · index v3 · 3 hits
- · chat steady: 91 ms · 327 tokens in, 16 out
- · execute_tool get_feeder_status: 150 ms
- · chat steady: 93 ms · 367 tokens in, 15 out

"What is the status of feeder F-0213?", from the course's run with the production configuration and the scripted stand-in model.

#### [day3#genai-conventions] Name spans and attributes the way back ends already understand

*OpenTelemetry GenAI semantic conventions*

| Operation | Span name | Attributes |
| --- | --- | --- |
| invoke_agent | invoke_agent crew-assistant | gen_ai.agent.name |
| retrieval | retrieval | gen_ai.retrieval.top_k; the index version and the hits as the distributor's own attributes |
| chat | chat steady | gen_ai.request.model, gen_ai.response.model, gen_ai.usage.input_tokens and output_tokens |
| execute_tool | execute_tool get_feeder_status | gen_ai.tool.name, an error status |

> **Status: Development.** The conventions moved to their own repository and can still change. Pin the version you follow.

#### [day3#tracer-and-exporter] A provider, a processor, an exporter, then a span around each step

*Lab 3.1 · steps 1 and 2*

```python
# file: Lab 3.1
exporter = InMemorySpanExporter()           # production: OTLP to a collector
provider = TracerProvider()
provider.add_span_processor(SimpleSpanProcessor(exporter))
tracer = provider.get_tracer("ops.assistant")

class TracedAssistant(assistant.Assistant):
    def retrieve(self, question):
        with tracer.start_as_current_span("retrieval") as span:
            span.set_attribute("gen_ai.operation.name", "retrieval")
            return super().retrieve(question)
```

#### [day3#release-on-root-span] The root span names every part of the release the process loaded

*Lab 3.1 · step 3*

| Attribute | Computed from |
| --- | --- |
| ops.release | the release id |
| ops.prompt_sha256 | the prompt text in memory |
| ops.index_fingerprint | the index sections loaded |
| ops.model | the model the release asks for |
| ops.config_sha256 | runtime settings: retrieval k, temperature, cache_index |

A release id cannot show a setting changed under it; hashes of what was loaded can.

#### [day3#trace-vs-record] Production's traces match the release record on four parts and differ on one

*Lab 3.1 · step 4, from the course's run*

| Part | Record | Traces |
| --- | --- | --- |
| release, prompt, index, model | as approved | same |
| config_sha256 | 72bc3313c1e7 | b2398667352f |

| Item | Value |
| --- | --- |
| retrieval | 0.68 |
| chat | 0.27 |
| execute_tool | 0.05 |

Production runs `cache_index=False`, set in a September incident: the index is rebuilt on every request.

#### [day3#measure-again] Restore the setting as a configuration release, then measure with the same spans

*Lab 3.1 · step 5*

**about 400 → 100 ms** median request, ten questions; the traces now match the record

```json
// file: artifacts/D3_1/config_release.json
{"kind": "configuration release",
 "change": "cache_index False to True",
 "approved_by": "the release owner"}
```

#### [day3#which-part-changed] The part that changed decides who acts

*Attribution*

| On the trace | Likely change | Next step |
| --- | --- | --- |
| response model ≠ request model | the provider moved an alias | pin the snapshot |
| prompt or index hash differs | an edit outside a release | roll back to the record |
| configuration hash differs | a setting changed in production | restore, log a release |
| all match the record | the traffic changed | check the mix (Lab 2.4) |

#### [day3#no-pii-in-spans] Spans travel far: keep questions and answers out, or redact them first

*What not to record*

- Traces are copied to a collector and kept for weeks, read by people outside the team.
- Crew questions sometimes hold a customer's phone, account number or national ID.
- Record content only when a purpose needs it, and redact before it is recorded.

```text
# file: stretch
Outage on F-0213; customer called from [phone]
about account [account], ID [national-id].
```

#### [day3#checkpoint-1] Which part changed

*Checkpoint*

**Question:** After a slowdown, the crew assistant's traces show the release id, prompt hash, index fingerprint and model of the release record, and a different configuration hash. Request and response models match. What do you do first?

- A. Compare the runtime settings with the record, restore them and log a configuration release
- B. Pin the provider's model snapshot
- C. Check whether the traffic mix changed
- D. Roll back the last prompt edit

#### [day3#lab-3-1] Traces that name the release

Lab 3.1 · 25 min

Instrument the crew assistant with GenAI spans, put the release unit on the root span, compare production's traces with the release record to find an unrecorded configuration change, and restore it as a configuration release.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-305/blob/main/labs/D3_1_tracing.ipynb)

- [ ] A tracer with an in-memory exporter (3 min)
- [ ] GenAI spans for retrieval, model and tool (6 min)
- [ ] The release unit on the root span (5 min)
- [ ] Production's traces against the release record (7 min)
- [ ] Restore the configuration and log it as a release (4 min)
- [ ] ✱ Stretch: Redact phone numbers and account numbers in span attributes

### Session 2: Drift, skew and delayed labels

#### [day3#s2] Drift, skew and delayed labels

*Session 2*

- Compute a drift statistic per feature per day
- Tell drift from training and serving skew
- Tune thresholds and persistence to remove false alarms

Course map: Day 3 of 4, session 2 of 4

#### [day3#labels-arrive-late] A fault is known 30 days after the score, and later in the mountains

*Why watch inputs*

1. **Day 0** the feeder is scored
2. **Day 30** most labels known
3. **About day 60** Region R2 (mountains) inspections entered

Until the labels arrive, the only signals are the inputs and the scores. A first cut of the labels is not the truth: Lab 1.4's challenger A learned from one.

#### [day3#psi] The population stability index compares a day's distribution with a reference

*A drift statistic*

```python
# file: Lab 3.2
edges = quantiles(reference, deciles)
ref = share of reference per bin
cur = share of today per bin
psi = sum((cur - ref) * ln(cur / ref))
```

| PSI | Rule of thumb |
| --- | --- |
| below 0.1 | stable |
| 0.1 to 0.25 | a moderate move |
| above 0.25 | a large move |

#### [day3#naive-alerts] PSI above 0.1 against the first week: 51 alerts in 23 days

*Lab 3.2 · steps 1 and 2, from the course's run*

| Item | Value |
| --- | --- |
| temperature | 20 |
| load | 20 |
| dust | 11 |

The heat spike of day 8, the quiet day 17 (120 feeders) and October's seasonal cooling all alert, next to the two real shifts.

#### [day3#three-tuning-rules] Each tuning rule removes one kind of false alarm

*Lab 3.2 · step 3*

- **Rolling reference.** The previous seven days: the season is absorbed, a step is not.
- **Minimum sample.** Fewer than 200 feeders: not judged.
- **Persistence.** Above 0.2 on three judged days in a row.

**51 → 2** alerts: load from day 12 (fired day 14), dust from day 22 (fired day 24)

#### [day3#drift-or-skew] Load stepped up about 10% overnight while temperatures fell: the meters changed, not the grid

*Drift or skew*

- **Skew.** Serving computes a feature differently from training. Here: recalibrated meters read high from day 12. Fix the data; retraining would learn the error.
- **Drift.** The world changes. Here: dust rises from day 21. Watch the labels and consider retraining when they arrive.

Stretch: the median ratio of serving load to the same feeder's batch load steps by about 10% on day 12.

#### [day3#rolling-blind-spot] A rolling reference absorbs a slow drift, so keep one fixed comparison too

*What the tuned monitor cannot see*

- Daily: rolling seven-day reference, for steps and fast changes.
- Monthly: against the training snapshot, for slow moves that matter.
- When labels arrive: the model's own metrics by region, which inputs cannot replace.

> **Three files leave the lab.** The dashboard, the alert rules, and the note: shifts found, alarms removed, what is no longer visible. The model owner signs the note.

#### [day3#shadow-early-outcomes] After 14 days of shadow scoring, the outcomes in hand are not a fair sample

*A replacement scored in shadow*

**338 of 499** faults of the month reported after 14 days, in a replayed month where both models score every feeder

| Region R2's share | value |
| --- | --- |
| of the faults reported so far | 0.10 |
| of all the month's faults | 0.24 |

Early AUC: champion 0.706, replacement 0.724. The missing outcomes sit in Region R2, where the replacement differs most, so this gap says little.

#### [day3#shadow-more-evidence] Add evidence that does not wait: a backtest, the disagreements and a sample inspected now

*What to add while the outcomes are late*

| Evidence | Result | What it tells you |
| --- | --- | --- |
| Backtest on the last month with complete labels | AUC 0.731 → 0.742; Region R2 0.740 → 0.827 | the gain, by region, on mature outcomes |
| Shadow agreement on today's feeders | top-10% overlap 0.48; 38% of the replacement-only feeders in Region R2 | where the two lists differ |
| 40 random feeders from each disagreement list, inspected now | defects 13 (replacement only), 8 (champion only) | an early, unbiased check on the disagreement |

Promote on the backtest and the inspected sample, and still score the shadow fortnight when its outcomes mature.

#### [day3#checkpoint-2] One hot day

*Checkpoint*

**Question:** Temperature's PSI is 1.56 on day 8, then below 0.1 the next day. The monitor needs three days in a row above 0.2. What happens, and is it right?

- A. An alert fires: 1.56 is far above 0.2
- B. No alert: a one-day heat spike is weather, and it is logged
- C. The monitor is broken and must be retuned
- D. Retrain to include the hot day

#### [day3#lab-3-2] Two shifts in a replayed month

Lab 3.2 · 25 min

Replay a month of classifier inputs with two planted shifts, alert naively and count the false alarms, then tune the threshold and persistence until only the two shifts alert.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-305/blob/main/labs/D3_2_drift_monitors.ipynb)

- [ ] Drift per feature per day (7 min)
- [ ] Naive alerts and their false alarms (5 min)
- [ ] Tune threshold and persistence (8 min)
- [ ] The note: shifts found, alarms removed (5 min)
- [ ] ✱ Stretch: Measure skew between the training snapshot and serving for one feature

### Session 3: Alerts worth waking for

#### [day3#s3] Alerts worth waking for

*Session 3*

- Price the two errors of an alert and choose its threshold by expected cost
- Check a threshold against a page budget and route weak evidence to a ticket
- Alert on the output distribution when infrastructure metrics are normal

Course map: Day 3 of 4, session 3 of 4

#### [day3#price-two-errors] An alert makes two kinds of error; put a price on each

*Alerts by expected cost*

| Error | What it costs | SAR |
| --- | --- | --- |
| false page | 2 on-call hours at 400 | 800 |
| missed day | 3 feeders not inspected, 500 each | 1,500 |
| ticket | 15 minutes in working hours | 100 |

Session 2 tuned input monitors by rules; here the page on the outputs is set by what its errors cost.

#### [day3#output-not-infra] On 24 August the classifier was fast, returned no errors, and was wrong

*What to alert on*

| First day of | p95 ms | errors | score PSI | high-risk share |
| --- | --- | --- | --- | --- |
| INC-0381, schema change | 435 | 0.14% | 0.215 | 0.080 |
| INC-0396, load skew | 397 | 0.20% | 0.111 | 0.115 |
| INC-0402, node failure | 2,900 | 7.1% | 0.066 | 0.098 |

Infrastructure alerts watch the service; only an output alert sees a model that answers quickly and wrongly.

#### [day3#replay-thresholds] Replay a quarter: the cheapest threshold is neither the quietest nor the most sensitive

*Lab 3.3 · steps 2 and 3, from the course's run*

| Score PSI above | pages | false pages | missed days | cost, SAR |
| --- | --- | --- | --- | --- |
| 0.06 | 13 | 10 | 1 | 9,500 |
| 0.08 | 9 | 6 | 2 | 7,800 |
| 0.10 | 5 | 2 | 2 | 4,600 |
| 0.12 | 7 | 1 | 5 | 8,300 |
| 0.15 | 3 | 1 | 21 | 32,300 |
| 0.20 | 4 | 0 | 24 | 36,000 |

#### [day3#price-sensitivity] The choice holds while a missed day costs between a third of a false page and eight

*Lab 3.3 · stretch, worked to the exact limits*

```text
# file: f = 800 for a false page, m for a missed day
0.10 against 0.12:  2f + 2m  <  1f + 5m   when  m > f / 3 = 267
0.10 against 0.06:  2f + 2m  <  10f + 1m  when  m < 8f    = 6,400
0.08 never wins: more false pages than 0.10 and the same missed days
```

Agree the ratio of the two prices, not the exact figures: for a missed day anywhere from SAR 267 to 6,400, 0.10 stays the cheapest. Rerun the replay when a price leaves that range.

#### [day3#ramp-seen-late] A step is seen on its first day; a ramp only when it crosses the line

*Lab 3.3 · step 2, the delays*

| Output incident | Shape | score PSI, day 1 | first day above 0.10 |
| --- | --- | --- | --- |
| INC-0381, schema change | a step | 0.215 | 1 |
| INC-0396, meters reading high | small and steady | 0.111 | 1 |
| INC-0408, dust across the south | a ramp | 0.058 | 3 |

Both missed days at 0.10 are the ramp's first two. Lowering the daily line would page on Fridays; the fixed weekly comparison of Session 2 is the check for ramps, routed to a ticket.

#### [day3#page-budget] A pager that is mostly wrong gets ignored: set a page budget and a precision floor

*Alert fatigue*

| Threshold | pages a week | share real |
| --- | --- | --- |
| 0.06 | 0.99 | 0.23 |
| 0.10 | 0.38 | 0.60 |

- The on-call agreement of the electricity distributor (the case organisation): at most one page a week from this monitor, at least half of them real.
- The expected cost ignores what fatigue does next: real pages answered late.
- Count pages per person per week across all monitors, not per monitor.

#### [day3#quiet-days-baseline] A Friday has its own normal: score PSI on 1,200 feeders runs about twice as high

*Lab 3.3 · step 4, the evidence for routing*

| Days outside every incident | days | mean score PSI | highest | above 0.10 |
| --- | --- | --- | --- | --- |
| full days, 4,800 feeders scored | 43 | 0.043 | 0.080 | 0 |
| Fridays, 1,200 feeders scored | 7 | 0.098 | 0.160 | 2 |

Fewer feeders, and not a random quarter of them: the same distance means less on a Friday. A line set for full days crosses on quiet ones with nothing wrong.

#### [day3#page-or-ticket] Route by evidence: on a low-volume day, the same alert opens a ticket

*Lab 3.3 · step 4*

- Both false pages at 0.10 fell on Fridays, when a maintenance freeze leaves 1,200 feeders to score instead of 4,800.
- No incident started on a Friday, so routing those days to a ticket delays nothing.

**4,600 → 3,200 SAR** the quarter's cost at threshold 0.10, with Friday alerts as tickets at 100 SAR each

#### [day3#alert-rules-with-prices] The alert rules carry the prices that chose them

*Lab 3.3 · step 5*

```json
// file: artifacts/D3_3/alerts.json
{"rules": [
  {"name": "infrastructure", "when": "p95_ms > 1000 or error_rate > 0.01",
   "route": "page"},
  {"name": "output distribution",
   "when": "score_psi > 0.1 or high_risk_share outside 0.08 to 0.12",
   "route": "page; ticket on days with fewer than 2,000 feeders scored"}],
 "chosen_by": {"cost_false_page_sar": 800, "cost_missed_day_sar": 1500,
               "quarter_cost_sar": 3200, "pages_per_week": 0.38}}
```

#### [day3#checkpoint-3] Two thresholds, one price list

*Checkpoint*

**Question:** Over a quarter, threshold X gives 6 false pages and 2 missed days; threshold Y gives 1 false page and 5 missed days. A false page costs SAR 800 and a missed day SAR 1,500. Which do you choose?

- A. Y: five fewer false pages
- B. Y: 6 errors in all against 8
- C. X: SAR 7,800 against SAR 8,300
- D. Y: X's false pages break a budget of one page a week

#### [day3#lab-3-3] Alerts worth waking for

Lab 3.3 · 25 min

Replay a quarter of the classifier's monitor values against its incidents, price misses and false pages, choose the threshold with the lowest expected cost, check the page budget, route low-volume days to a ticket and show the output alert firing while infrastructure is normal.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-305/blob/main/labs/D3_3_alert_costs.ipynb)

- [ ] Price the two errors (4 min)
- [ ] Misses and false pages for each threshold (7 min)
- [ ] Choose the threshold by expected cost (5 min)
- [ ] Page budget and routing (4 min)
- [ ] An output alert on days the infrastructure is normal (5 min)
- [ ] ✱ Stretch: How wrong can the prices be before the choice changes?

### Session 4: Retraining and refresh policies

#### [day3#s4] Retraining and refresh policies

*Session 4*

- Write a trigger from drift or a schedule that waits for labels
- Estimate the cost of a retraining run
- Require human approval and log the decision

Course map: Day 3 of 4, session 4 of 4

#### [day3#retrain-script] A script retrains on a fixed day each month, whatever the data says

*What the distributor does today*

- It trained challenger A on August's first cut of labels, before the Region R2 inspections.
- It would retrain on the load skew of day 12 if it ran then.
- It promotes without anyone reading the evidence.

- **A policy says.** when to consider retraining, whether the data is ready, what it costs, and who approves.

#### [day3#trigger-and-labels] A trigger proposes; complete labels and the triage decide

*Lab 3.4 · step 1, from the course's run*

| Date | Signal | Decision | Why |
| --- | --- | --- | --- |
| 20 Sep | drift: dust | wait | August labels complete on 2 October |
| 14 Oct | drift: load | no | skew: fix the data with its owner |
| 3 Oct | schedule | retrain | August labels complete |
| 3 Nov | schedule | retrain | September labels complete |

#### [day3#retrain-cost] One retraining run costs 14 node-hours: about 6.3 riyals, of 25.8 left in the budget

*Lab 3.4 · step 2*

**6.31 SAR** extra node-hours on 3 October at the assumed price

- Compute is the small part here.
- The larger costs: the reviewer's hour, a worse model in one region, a rollback.

#### [day3#retraining-interval] Choose the interval where the cost of runs and the loss from an ageing model add up least

*How often to retrain on a schedule*

```text
# file: Per year
runs  = 12 / k × 1,500 SAR
stale = 12 × 1,920 SAR × (k - 1) / 2
        (AUC falls 0.008 a month;
         0.01 AUC = 2 missed faults
         at 1,200 SAR each)
```

| Every k months | runs | stale | total |
| --- | --- | --- | --- |
| 1 | 18,000 | 0 | 18,000 |
| 2 | 9,000 | 11,520 | 20,520 |
| 3 | 6,000 | 23,040 | 29,040 |
| 6 | 3,000 | 57,600 | 60,600 |

#### [day3#interval-follows-decay] When the model ages four times slower, every three months is cheapest

*The same sum, a slower model*

- **Dusty months.** AUC falls 0.008 a month: monthly, 18,000 SAR a year.
- **Cool months.** AUC falls 0.002 a month: every 3 months, 11,760 SAR; monthly would cost 18,000.
- **A trigger still applies.** The interval is the longest wait; drift with complete labels can start a run sooner.

#### [day3#human-approval] The pipeline trains and gates on its own; a person approves the promotion

*Lab 3.4 · step 3*

- retrain pipeline: refused: the requester cannot approve its own request
- field operations supervisor: refused: not an approver of fault-risk
- fault-risk model owner: approved, with the batch, the trigger, the cost and the gate result

#### [day3#end-to-end] August promotes v4; September stops at validation, before any training

*Lab 3.4 · step 4, from the course's run*

- 2026-08: load · validate · train · gate · approve · promote: v3 → v4
- 2026-09: load · validate: 36 duplicates, 807 loads out of range, 14 bad region codes

| AUC | all | Region R5 | Region R2 |
| --- | --- | --- | --- |
| champion v3 | 0.837 | 0.738 | 0.877 |
| challenger v4 | 0.866 | 0.902 | 0.863 |

#### [day3#index-refresh-policy] An index refresh needs a trigger, a ready evaluation, a cost and an approver too

*Stretch · the same policy for the crew assistant's index*

- Trigger: the manuals' fingerprint changed (v3 to v4).
- Ready: every changed manual (MM-02, MM-11) has a case in the evaluation set.
- Then the gate of Lab 2.2, and the field operations supervisor approves.

#### [day3#checkpoint-4] A drift alert on the 20th

*Checkpoint*

**Question:** On 20 September a drift alert fires on dust for August's feeders. August's labels are complete on 2 October; a first cut exists. What does the policy do?

- A. Retrain now on the first cut
- B. Ignore the alert: the schedule will retrain anyway
- C. Lower the champion's threshold until labels arrive
- D. Wait for the complete labels, then retrain and gate

#### [day3#lab-3-4] A retraining trigger with a cost and an approval

Lab 3.4 · 25 min

Write the retraining trigger with a cost estimate and a human approval, and test it end to end: the drifted batch promotes a new champion, the corrupt batch stops, both with registry lineage.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-305/blob/main/labs/D3_4_retraining_policy.ipynb)

- [ ] Drift or schedule, and labels ready (6 min)
- [ ] The cost estimate (5 min)
- [ ] Human approval (5 min)
- [ ] Test on the drifted and the corrupt batch (9 min)
- [ ] ✱ Stretch: Treat the manuals index refresh as a release under the same policy

#### [day3#day-3-recap] Traces name the part that changed, tuned monitors find real shifts, alerts are priced, a policy decides retraining

*Day 3 recap*

- **Traces.** configuration hash, about 400 → 100 ms
- **Monitors.** 51 → 2 alerts
- **Alerts.** threshold 0.10, 3,200 SAR a quarter
- **Retraining.** labels, cost, approval

#### [day3#tomorrow-agents] Operate agents: one versioned bundle, durable state, a replayed incident and a kill switch

*Tomorrow · Day 4*

Tomorrow the ticket agent closes a ticket on stale data, creates duplicates after a crash and loops on a pending outage. You replay, fix and stop it.

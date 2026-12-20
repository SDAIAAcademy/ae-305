---
course: "Operating Machine Learning and Language Model Systems"
code: "AE-305"
version: "2027.4.1"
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

#### [day3#assistant-is-slow] The crew assistant has been slow since September. Where do you look first?

*The complaint*

- The crews blame the model.
- The release log shows no release since 1 October.
- Swapping the model costs a release, an evaluation and a gate, for a guess.
- Two questions come first. Which step is slow? Which part of the release changed?

#### [day3#trace-and-spans] One question took 612 milliseconds. Where did they go?

*"What is the status of feeder F-0213?"*

> **Recap.** A trace is the record of one request. A span is one timed step in it.

- invoke_agent crew-assistant: 612 ms · release assistant-2026.10.1
- · retrieval: 278 ms · index v3 · 3 hits
- · chat steady: 91 ms · 327 tokens in, 16 out
- · execute_tool get_feeder_status: 150 ms
- · chat steady: 93 ms · 367 tokens in, 15 out

The outer span, around all the others, is the root span. Here it also names the release.

#### [day3#genai-conventions] Name spans and attributes the way other tools already expect

*What to call a span*

OpenTelemetry is the open standard for recording traces. Its semantic conventions fix the names.

| Span name | Attributes |
| --- | --- |
| invoke_agent crew-assistant | gen_ai.agent.name |
| retrieval | gen_ai.retrieval.top_k; index version and hits under our own names |
| chat steady | gen_ai.request.model, gen_ai.response.model, gen_ai.usage.\* |
| execute_tool get_feeder_status | gen_ai.tool.name, an error status |

> **Status: Development.** These names can still change: pin the version you follow.

#### [day3#tracer-and-exporter] Set up the recording once, then put a span around each step

*In code*

```python
# file: Lab 3.1, set up
exporter = InMemorySpanExporter()           # production: OTLP to a collector
provider = TracerProvider()
provider.add_span_processor(SimpleSpanProcessor(exporter))
tracer = provider.get_tracer("ops.assistant")
```

```python
# file: then one span a step
class TracedAssistant(assistant.Assistant):
    def retrieve(self, question):
        with tracer.start_as_current_span("retrieval") as span:
            span.set_attribute("gen_ai.operation.name", "retrieval")
            return super().retrieve(question)
```

#### [day3#release-on-root-span] Is the release id enough?

*What the root span says about the release*

No. It says what was approved. A part changed by hand in production keeps the same id.

| Attribute | Computed from |
| --- | --- |
| ops.prompt_sha256 | the prompt text in memory |
| ops.index_fingerprint | the index sections loaded |
| ops.model | the model the release asks for |
| ops.config_sha256 | settings: retrieval k, temperature, cache_index |

Hash what the process loaded, not the file that was approved.

#### [day3#trace-vs-record] Which part is not the one that was approved?

*The slow requests against the release record*

| Part | Same as the record? |
| --- | --- |
| release id | yes |
| prompt | yes |
| index | yes |
| model | yes |
| configuration | no: 72bc33… became b23986… |

Share of request time

| Item | Value |
| --- | --- |
| retrieval | 0.68 |
| chat | 0.27 |
| execute_tool | 0.05 |

`cache_index=False`, set during a September incident: the index is rebuilt on every request.

#### [day3#measure-again] It is one word in a settings file. Do you just edit it?

*Putting the setting back*

```json
// file: artifacts/D3_1/config_release.json
{"kind": "configuration release",
 "change": "cache_index False to True",
 "approved_by": "the release owner"}
```

**about 400 → 100 ms** median request, ten questions; the traces match the record again

#### [day3#which-part-changed] The part that changed decides who acts

*Reading other traces*

| On the trace | Likely change | Next step |
| --- | --- | --- |
| configuration hash differs | a setting changed in production | restore, log a release |
| response model ≠ request model | the provider moved an alias | pin the dated model |
| prompt or index hash differs | an edit outside a release | roll back to the record |
| all match the record | the traffic changed | check the mix, as on Day 2 |

#### [day3#no-pii-in-spans] Crews type customer details into their questions

*What a span may keep*

- Traces are copied to a collector, kept for weeks and read by people outside the team.
- So keep questions and answers out, unless a stated purpose needs them. Then redact first.

```text
# file: redacted before it is recorded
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

#### [day3#labels-arrive-late] When do you learn whether the score was right?

*The classifier scores a feeder today*

1. **Day 0** the feeder is scored
2. **Day 30** most labels known
3. **About day 60** Region R2 (mountains) inspections entered

Until then, only the inputs and the scores can warn you.

#### [day3#psi] One number says how far today's data has moved

*Measuring a move*

The population stability index, PSI, compares a day's distribution with a reference. Identical gives 0.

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

#### [day3#naive-alerts] Alert whenever PSI passes 0.1 against the first week. How many alerts?

*Three features, 23 days, two real shifts*

**51.**

| Item | Value |
| --- | --- |
| temperature | 20 |
| load | 20 |
| dust | 11 |

A heat spike on day 8, a quiet day 17 (120 feeders) and October's cooling alert too.

#### [day3#three-tuning-rules] One rule for each false cause

*The season, the quiet day, the heat spike*

- **Rolling reference.** Compare with the previous seven days: it absorbs a season, not a step.
- **Minimum sample.** Do not judge a day with fewer than 200 feeders.
- **Persistence.** Alert only above 0.2 on three judged days in a row.

**51 → 2** alerts: load from day 12 (fired day 14), dust from day 22 (fired day 24)

#### [day3#drift-or-skew] Load stepped up 10% overnight while the weather cooled. Did the grid change?

*The two alerts that remain*

- **No: skew.** Recalibrated meters read high. Skew: serving data is made differently from training data. Fix the data; retraining would learn the error.
- **Dust: drift.** Dust did rise: the world changed. Consider retraining when its labels arrive.

#### [day3#rolling-blind-spot] What a rolling reference does not see

*After the tuning*

- A slow shift: the reference moves along with it.
- So compare once a month with the training snapshot, which does not move.
- When labels arrive, check the model's metrics by region.

#### [day3#shadow-early-outcomes] So far it scores an AUC of 0.724, the champion 0.706. Do you promote it?

*A replacement, 14 days in shadow*

**338 of 499** of the month's faults reported after 14 days

| Region R2's share |  |
| --- | --- |
| of the faults reported so far | 0.10 |
| of all the month's faults | 0.24 |

Not yet. The missing outcomes sit where the two models differ most.

#### [day3#shadow-more-evidence] Evidence that does not have to wait

*While the outcomes are late*

| Evidence | Result, champion and replacement |
| --- | --- |
| A backtest: score the last month whose labels are complete | AUC 0.731 and 0.742; Region R2 0.740 and 0.827 |
| Where today's two top-10% lists disagree | overlap 0.48; of the feeders that only the replacement lists, 38% are in Region R2 |
| 40 random feeders from each disagreement, inspected now | defects: 8 and 13 |

Promote on the first and the third. Score the fortnight again when its outcomes are in.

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

#### [day3#price-two-errors] Which costs more: a false alarm, or a day with a problem nobody saw?

*An alert can be wrong in two ways*

A page wakes the engineer on call. A false page wakes them for nothing.

| Error | What it costs | SAR (Saudi riyals) |
| --- | --- | --- |
| false page | 2 on-call hours at 400 | 800 |
| missed day | 3 feeders not inspected, 500 each | 1,500 |

Expected cost of a threshold = false pages × 800 + missed days × 1,500.

#### [day3#output-not-infra] Three incidents. Which of them would an alert on latency and errors see?

*What to alert on*

| First day of | p95 ms | errors | score PSI (PSI of the day's scores) | high-risk share |
| --- | --- | --- | --- | --- |
| INC-0381, schema change | 435 | 0.14% | 0.215 | 0.080 |
| INC-0396, load skew | 397 | 0.20% | 0.111 | 0.115 |
| INC-0402, node failure | 2,900 | 7.1% | 0.066 | 0.098 |

A model can answer fast and be wrong. Only an output alert, on the scores themselves, sees it.

#### [day3#replay-thresholds] Six thresholds, replayed over one past quarter

*Where to draw the line for a page*

| Score PSI above | pages | false pages | missed days | cost, SAR |
| --- | --- | --- | --- | --- |
| 0.06 | 13 | 10 | 1 | 9,500 |
| 0.08 | 9 | 6 | 2 | 7,800 |
| 0.10 | 5 | 2 | 2 | 4,600 |
| 0.12 | 7 | 1 | 5 | 8,300 |
| 0.15 | 3 | 1 | 21 | 32,300 |
| 0.20 | 4 | 0 | 24 | 36,000 |

The cheapest is neither the quietest nor the most sensitive.

#### [day3#price-sensitivity] How wrong can a price be before 0.10 stops being the cheapest?

*The two prices are estimates*

```text
# file: f = 800 for a false page, m for a missed day
0.10 against 0.12:  2f + 2m  <  1f + 5m   when  m > f / 3 = 267
0.10 against 0.06:  2f + 2m  <  10f + 1m  when  m < 8f    = 6,400
```

A missed day may cost anything from SAR 267 to 6,400. Agree the ratio, not the exact figures.

#### [day3#ramp-seen-late] Which of them is seen last?

*Three output incidents, the line at 0.10*

| Incident | Shape | score PSI, day 1 | first day above 0.10 |
| --- | --- | --- | --- |
| schema change | a step | 0.215 | 1 |
| meters reading high | small and steady | 0.111 | 1 |
| dust across the south | a ramp | 0.058 | 3 |

Both missed days belong to the ramp. The fixed comparison of Session 2 is its check, as a ticket.

#### [day3#page-budget] At 0.06 a page comes every week, and three in four are false. What does the engineer do?

*The cost the sum leaves out*

- Stops trusting the pager: alert fatigue. Real pages are answered late.
- So set a page budget: here, at most one page a week, at least half of them real.

| Threshold | pages a week | share real |
| --- | --- | --- |
| 0.06 | 0.99 | 0.23 |
| 0.10 | 0.38 | 0.60 |

#### [day3#quiet-days-baseline] The two false pages at 0.10 both came on a Friday

*Looking for the cause*

| Days outside every incident | days | mean score PSI | highest | above 0.10 |
| --- | --- | --- | --- | --- |
| full days, 4,800 feeders scored | 43 | 0.043 | 0.080 | 0 |
| Fridays, 1,200 feeders scored | 7 | 0.098 | 0.160 | 2 |

Fewer feeders, and not a random quarter of them, so PSI runs about twice as high with nothing wrong.

#### [day3#page-or-ticket] A Friday alert should not wake anyone

*Routing an alert*

- Open a ticket, read in working hours: 100 SAR.
- No output incident started on a Friday, so nothing is delayed.

**4,600 → 3,200 SAR** the quarter's cost at 0.10

#### [day3#alert-rules-with-prices] The alert rules carry the prices that chose them

*Writing it down*

```json
// file: artifacts/D3_3/alerts.json
{"rules": [
  {"name": "infrastructure", "when": "p95_ms > 1000 or error_rate > 0.01",
   "route": "page"},
  {"name": "output distribution",
   "when": "score_psi > 0.1 or high_risk_share outside 0.08 to 0.12",
   "route": "page; ticket on days with fewer than 2,000 feeders scored"}],
```

```json
// file: and why
 "chosen_by": {"cost_false_page_sar": 800, "cost_missed_day_sar": 1500,
               "quarter_cost_sar": 3200, "alerts_per_week": 0.38}}
```

#### [day3#checkpoint-3] Two thresholds, one price list

*Checkpoint*

**Question:** Over a quarter, threshold X gives 6 false pages and 2 missed days; threshold Y gives 1 false page and 5 missed days. A false page costs SAR 800 and a missed day SAR 1,500. Which do you choose on cost alone?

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

#### [day3#retrain-script] A script retrains and promotes on a fixed day each month

*What the distributor does today*

- Labels may be missing: it trained challenger A on August's first cut.
- The data may be wrong: it would learn the meters' high load.
- Nobody reads the evidence before the promotion.

> **A retraining policy** says when to consider a run, whether the data is ready, what it costs and who approves.

#### [day3#trigger-and-labels] Four signals this autumn: run, wait or no

*When to consider a run*

| Date | Signal | Decision | Why |
| --- | --- | --- | --- |
| 20 Sep | dust moved | wait | August's labels are complete on 2 October |
| 3 Oct | schedule | retrain | they are complete |
| 14 Oct | load moved | no | skew: its owner fixes the data |
| 3 Nov | schedule | retrain | September's are complete |

A retraining trigger, an event or a date, only proposes. Complete labels and the cause decide.

#### [day3#retrain-cost] The 3 October run used 14 extra node-hours. Is that the expensive part?

*What it costs*

**6.31 SAR** for 14 node-hours (one machine for one hour each)

No. The reviewer's hour, a model that is worse in one region, or a rollback costs far more.

#### [day3#retraining-interval] How many months should pass between scheduled runs?

*Runs cost money; an ageing model misses faults*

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

#### [day3#interval-follows-decay] AUC now falls 0.002 a month, not 0.008. Is monthly still the cheapest?

*The same sum in the cool months*

- No: every 3 months costs 11,760 SAR a year, monthly 18,000.
- The interval is the longest wait. A trigger with complete labels can start a run sooner.

#### [day3#human-approval] Three parties try to approve the new model

*The last step before promotion*

- retrain pipeline: refused: the requester cannot approve its own request
- field operations supervisor: refused: not an approver of fault-risk
- fault-risk model owner: approved, with the batch, the trigger, the cost and the gate result

#### [day3#end-to-end] Challenger v4 is worse in Region R2. Does it pass the gate?

*The pipeline, run on August's batch*

| AUC | all | Region R5 | Region R2 |
| --- | --- | --- | --- |
| champion v3 | 0.837 | 0.738 | 0.877 |
| challenger v4 | 0.866 | 0.902 | 0.863 |

- 2026-08: load · validate · train · gate · approve · promote: v3 → v4
- 2026-09: load · validate: stopped

#### [day3#index-refresh-policy] The same policy, applied to an index refresh

*The crew assistant's index*

- **A trigger.** The manuals' fingerprint changed.
- **Ready data.** Every changed manual has a case in the evaluation set.
- **A gate, a cost and an approver.** Day 2's evaluation gate, the price of the rebuild, then the field operations supervisor.

#### [day3#checkpoint-4] A drift alert on the 20th

*Checkpoint*

**Question:** On 20 September a drift alert fires on dust for August's feeders. August's labels are complete on 2 October; a first cut exists. What does the policy do?

- A. Retrain now on the first cut
- B. Close the alert as noise: August needs no retraining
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

#### [day3#day-3-recap] What each session of today gave the distributor

*Day 3 recap*

- **Traces.** the part that changed; 400 → 100 ms
- **Monitors.** 51 → 2 alerts
- **Alerts.** a line chosen by cost, 3,200 SAR a quarter
- **Retraining.** labels, cost, approval

#### [day3#tomorrow-agents] Operate agents: name one, resume it, replay its incident, switch it off

*Tomorrow · Day 4*

The ticket agent closes a report too early, opens two tickets for one report and runs up a bill. You find out why, and stop it.

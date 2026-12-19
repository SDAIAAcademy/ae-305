---
course: "Operating Machine Learning and Language Model Systems"
code: "AE-305"
version: "2027.4.0"
deck: "day4"
day: 4
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-305/slides/day4.html"
---

# Operating Machine Learning and Language Model Systems

## Day 4: Operate agents

The agent as a versioned bundle, durable and idempotent, replayed when it fails and stopped when it runs away

#### [day4#title] Operate agents

*SDAIA Academy · Operating Machine Learning and Language Model Systems*

Day 4: The agent as a versioned bundle, durable and idempotent, replayed when it fails and stopped when it runs away

AI Engineering Track · 4 teaching days + capstone day · 4 sessions · 4 labs · AE-305

#### [day4#agenda] Operate agents

*Today*

- **Session 1 · An agent is a bundle**: Prompt, tools, harness settings and sandbox policy are versioned together, apart from the session log
- **Session 2 · Durable execution and safe retries**: Keep an agent's runs whole through crashes, deployments and retries: resume from checkpoints, key every write
- **Session 3 · Replay to reproduce incidents**: Recorded model and tool responses make an incident reproducible and turn it into a regression case
- **Session 4 · Budgets, gateways and kill switches**: Step and spend limits at the gateway, a kill switch per agent version, and sessions that survive the stop

#### [day4#review-day-3] Which alarm should stay?

*Review of Day 3*

**Question:** Three input alerts fired last week: dust high for one day, load 10% higher every day since Tuesday's meter recalibration, temperature slowly falling over a month. Which one needs action today?

- A. Dust, because its PSI was the largest
- B. Temperature, because it moved for a month
- C. Load: a step since a known change, likely skew, so call the data owner
- D. None: inputs do not matter until labels arrive

### Session 1: An agent is a bundle

#### [day4#s1] An agent is a bundle

*Session 1*

- Separate the session log, the harness and the sandbox
- Version an agent as one bundle with a content hash
- Run the agent only from a released bundle

Course map: Day 4 of 4, session 1 of 4

#### [day4#meet-agent] The ticket agent at work on one report

*A customer writes: no power*

1. **Report** "no power, account ACC-…"
2. **find_customer** feeder, region
3. **get_outage** active, restored, pending, none
4. **Write** link, open a ticket and notify, or close

Each turn the model returns one action as JSON. The harness runs it and logs it.

#### [day4#harness-sandbox-log] The agent must never read out a phone number. Where does that rule live?

*Three things people mix up*

- **Harness.** Runs the loop: steps, retries, timeouts.
- **Sandbox.** Limits it: allowed tools, readable fields, no network.
- **Session log.** Records what one session did.

In two places: the prompt asks, the sandbox enforces.

#### [day4#bundle-version] One version for the agent's files

*The agent's release*

```json
// file: releases/ticket-agent-9533c63d06ce/manifest.json
{"version": "ticket-agent-9533c63d06ce",
 "files": {"harness.yaml": "009f1726…", "prompt.md": "60ec24af…",
           "sandbox.yaml": "30f31ccf…", "tools.json": "ad9380b7…"},
 "released_by": "MLOps platform lead"}
```

These four files are the agent's bundle. Its version is a hash of their hashes, as in Day 1's manifest.

#### [day4#one-tool-schema] One property is added to one tool. Is that a new release?

*A small edit*

**9533c63 → f4f5399** after adding `customer_words` to create_ticket

- Only `tools.json` differs, but the model now sees a different tool list.
- So its recorded cases run again before it is released: Session 3.

#### [day4#run-from-release] A customer complains next month. How do you know which version answered?

*A session, as it is logged*

- find_customer: ACC-40000137 → feeder F-2414, Region R6
- get_outage: F-2414 → none
- create_ticket: → OT-31001
- notify_crew: OT-31001 → notified
- final: I opened ticket OT-31001 for your feeder F-2414 and sent it to the duty crew.
- bundle: ticket-agent-9533c63d06ce

Run only from the released folder, or the name in the log is not what ran.

#### [day4#bundle-in-manifest] One line in the release manifest for each system

*Back to Day 1's manifest*

| System | Its line in the release manifest |
| --- | --- |
| Fault-risk classifier | registry version behind the champion alias, data snapshot, code hash |
| Crew assistant | release file: prompt, model, index fingerprint, tool schemas |
| Ticket agent | bundle version: prompt, tools, harness, sandbox |

#### [day4#checkpoint-1] A setting, not a prompt

*Checkpoint*

**Question:** A developer raises the ticket agent's `max_steps` from 10 to 30 in `harness.yaml` and says no release is needed because the prompt did not change. What do you answer?

- A. Agree: only the prompt changes what the agent does
- B. It is a new bundle version: harness settings change behaviour and cost
- C. It is enough to note it in the session log
- D. Only a sandbox change needs a release

#### [day4#lab-4-1] The ticket agent as one versioned bundle

Lab 4.1 · 25 min

Package the ticket agent's prompt, tool schemas, harness settings and sandbox policy as one bundle with a content version, change one tool and watch the version move, then run the agent from the bundle.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-305/blob/main/labs/D4_1_agent_bundle.ipynb)

- [ ] What changes the ticket agent's behaviour (5 min)
- [ ] Build the bundle and its version (8 min)
- [ ] Change one tool schema (6 min)
- [ ] Run the agent from the bundle (6 min)
- [ ] ✱ Stretch: Refuse to start when the running bundle is not the released one

### Session 2: Durable execution and safe retries

#### [day4#s2] Durable execution and safe retries

*Session 2*

- Resume an agent's open runs from their checkpoints after a crash or a deployment
- Explain why a retry after a timeout can repeat a write
- Make a write tool idempotent with a key

Course map: Day 4 of 4, session 2 of 4

#### [day4#two-complaints] A crew was sent twice to the same feeder

*What reached the platform lead this month*

- **Restart.** A deployment restarted the agent after it created the ticket, before it notified the crew. The session started over.
- **Retry.** The ticket service gave no answer in time. The harness sent the request again.

#### [day4#checkpointed-graph] How can a run continue after its process has died?

*The first complaint: a restart*

> **Recap.** A checkpointer saves a run's state after every step, under a thread id.

```python
# file: Lab 4.2
g = StateGraph(Ticket)
g.add_node("find_customer", find_customer)   # ... get_outage, create_ticket, notify_crew
g.add_edge(START, "find_customer")
graph = g.compile(checkpointer=SqliteSaver(sqlite3.connect("checkpoints.db")))
graph.invoke({"account": "ACC-40000137"}, {"configurable": {"thread_id": "S-4202"}})
```

```python
# file: after the crash
graph.invoke(None, {"configurable": {"thread_id": "S-4202"}})
```

Going on from the last saved step is durable execution.

#### [day4#restart-vs-resume] How many tickets does each way back leave?

*The process died before notify_crew*

| After the crash | Tickets | Crew notified |
| --- | --- | --- |
| restart from the beginning | 2 | OT-31001 no, OT-31002 yes |
| resume the saved thread | 1 | OT-31001 yes |

On resume, only `notify_crew` was left to run.

#### [day4#timeout-is-not-failure] The ticket service did not answer. Was the ticket written?

*The second complaint: a retry*

- create_ticket: sent to the ticket service
- timeout: no answer within 5 s
- in the service: OT-31001 was written
- retry: create_ticket → OT-31002
- notify_crew: OT-31002 · OT-31001 is never notified

A saved state does not help: the retry happens inside one step.

#### [day4#idempotency-key] How can the service tell that it has seen this request before?

*Making a retry safe*

> **Recap.** An idempotency key names one intended write. A repeat with the same key returns the first result.

```python
# file: Lab 4.2
key = hash(session_id, "create_ticket", args)
# same intent, same key, on every retry
# a different report gets a different key
```

- timeout: after the write
- retry: OT-31001, replayed: true
- tickets: one, notified

#### [day4#two-fixes] Match each failure to its fix

*Both complaints*

- **The process dies between two steps.** Saved state. Resume; finished steps do not run again.
- **The answer to one write is lost.** Idempotency key. Retry; the service does not write twice.

> **Every agent that writes needs both.**

#### [day4#deploy-and-open-runs] You deploy a new version while runs are open

*Releasing the agent*

- **Short runs: drain.** Take no new sessions, and let runs finish before the process stops. Kubernetes waits 30 seconds by default.
- **Waiting runs: resume.** A run that waits for a person cannot finish in time. The new process resumes every open thread.

```python
# file: on start
for thread_id in open_sessions():                 # the agent's own session table
    cfg = {"configurable": {"thread_id": thread_id}}
    if graph.get_state(cfg).next:                  # a step is still to run
        graph.invoke(None, cfg)
```

#### [day4#thread-across-releases] A run saved under one bundle wakes up under the next. What can break?

*A thread can outlive its release*

- The saved state holds field names and the name of the next step. A release that renames one may not resume the run.
- So write the bundle version on each thread when it starts.

> **The rule.** Resume a thread with the bundle that started it, or migrate it on purpose. Retire a bundle only when no open thread names it.

#### [day4#checkpoint-2] Checkpointed, still duplicated

*Checkpoint*

**Question:** The ticket agent's flow now has a checkpointer. A ticket service timeout still produced two tickets for one report. Why?

- A. The checkpointer was not saving
- B. The ticket database lost the first ticket
- C. The retry ran inside one step, and the service had no key to recognise it
- D. The model asked for two tickets

#### [day4#lab-4-2] Crash, resume, and no duplicate tickets

Lab 4.2 · 25 min

Run the ticket agent's ticket flow as a checkpointed graph, crash it mid-task and resume, then reproduce the duplicate ticket a retry creates and fix the tool with an idempotency key.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-305/blob/main/labs/D4_2_durable_retries.ipynb)

- [ ] The ticket graph with a checkpointer (6 min)
- [ ] Crash mid-task and resume (6 min)
- [ ] A retry after a timeout: two tickets (6 min)
- [ ] An idempotency key: one ticket (7 min)
- [ ] ✱ Stretch: Resume the session from a second process

### Session 3: Replay to reproduce incidents

#### [day4#s3] Replay to reproduce incidents

*Session 3*

- Replay a recorded session deterministically
- Find the cause of an incident in the replayed trace
- Add the incident to the regression suite

Course map: Day 4 of 4, session 3 of 4

#### [day4#inc-0412] A customer in Region R2 gets this answer. What would you want to check?

*INC-0412 · invented for the course*

**Customer:** Salam, my house has had no power for two hours. Account ACC-40005754.

**Ticket agent:** Power is restored on your feeder F-3350. If you are still without power, reply to this message.

- **40 minutes later.** The customer calls again. The outage never ended, and the agent had closed the report.

#### [day4#read-the-trace] The recorded session, step by step

*INC-0412 from the inside*

- 1 find_customer: → F-3350, Region R2
- 2 get_outage: → restored, ticket OT-30412, age 140 minutes
- 3 close_report: → closed
- 4 final: Power is restored on your feeder F-3350.

- Step 2: the status was 140 minutes old. The service had read a copy of its database that had fallen behind.
- Step 3: nothing in the harness asked how old it was. The model did what its prompt says.

#### [day4#replay-not-rerun] You send the same report today. Does the failure come back?

*Reproducing the incident*

- Probably not: the copy has caught up, and a hosted model may answer differently.
- Replay from the recording instead: feed the stored model outputs and tool responses through the harness.
- No model, no services, and the same wrong answer every time.

#### [day4#freshness-guard] Would one more line in the prompt prevent this?

*After the replay*

Most of the time. A guard, a check in the harness, runs before every tool call and can refuse it.

```python
# file: Lab 4.3
def freshness_guard(action, history):
    if action["tool"] != "close_report":
        return None
    last = latest get_outage result in history
    if last["status"] != "restored":
        return "not restored"
    if last["age_minutes"] > 15:
        return f"status is {last['age_minutes']} minutes old: confirm with the control room"
```

Replayed with the guard: refused at step 3, "status is 140 minutes old (limit 15)".

#### [day4#regression-suite] The guard stops the incident. How do you know it stops nothing else?

*Testing the fix*

Replay every recorded case on each change: a regression suite.

| Case | Without the guard | With the guard |
| --- | --- | --- |
| new outage, known outage, record change, unknown account | pass | pass |
| restored 6 minutes ago | pass | pass |
| INC-0412: restored 140 minutes ago | fail | pass |

#### [day4#suite-new-bundle] A new bundle may no longer close reports

*The same six cases, another change*

- "Restored 6 minutes ago" now fails: closing goes to a person. The other five pass.
- That is the change the release intends. Update the expected result in the same change, with the reason.

#### [day4#checkpoint-3] Reproduce it

*Checkpoint*

**Question:** The team wants to reproduce INC-0412 by sending the same customer report to the ticket agent today. Why will that probably not show the failure?

- A. The replica has caught up and the model may answer differently: only the recording holds what happened
- B. The customer's account has been deleted
- C. The new guard will block it
- D. Agents never behave the same way twice

#### [day4#lab-4-3] Replay incident INC-0412

Lab 4.3 · 25 min

Replay the recorded session in which the ticket agent told a customer that power was back while the outage was live, find the cause in the trace, fix the harness and add the case to the regression suite.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-305/blob/main/labs/D4_3_replay_incident.ipynb)

- [ ] Read the recorded trace (5 min)
- [ ] Replay it: the same wrong answer (7 min)
- [ ] Fix the harness (7 min)
- [ ] The new regression case and the suite (6 min)
- [ ] ✱ Stretch: Replay the whole suite against a new bundle

### Session 4: Budgets, gateways and kill switches

#### [day4#s4] Budgets, gateways and kill switches

*Session 4*

- Set step and spend limits at a gateway
- Stop a runaway agent with a kill switch
- Keep the stopped sessions and hand them to a person

Course map: Day 4 of 4, session 4 of 4

#### [day4#runaway-session] The outage service keeps answering "pending"

*14 October, one report*

**80 calls · 0.169 SAR** in one session, in a version with no step limit

- Each call resends the conversation: from 124 input tokens to 3,605. The cost grows with the square of the length.
- For three days, the cost per resolved report rose about eightfold.

#### [day4#gateway-policy] The harness has a step limit, and one version forgot it

*Stopping a loop*

Set it in the gateway too: the one door every model call passes, for every version.

```python
# file: Lab 4.4
def policy(state):
    if state["session_steps"] >= 12:      return "step limit"
    if state["session_spend"] >= 0.01:    return "session spend limit"
    if state["day_spend"] >= 2.90:        return "daily budget"   # 90 SAR / 31 days
```

The same session: stopped after 12 calls, 0.0056 SAR.

#### [day4#kill-switch] Two sessions in a row are stopped. Do you wait for the third?

*The limit at work*

- S-4411: ticket-agent-2026.10.2 · step limit, 12 calls
- S-4412: ticket-agent-2026.10.2 · step limit, 12 calls
- switched off: ticket-agent-2026.10.2, by MLOps platform lead
- S-4413 to S-4416: refused before the first call

A kill switch stops one version at once; the previous version or a person keeps serving.

24 model calls instead of 72.

#### [day4#sessions-kept] Six sessions were cut off, each with a customer waiting

*After the switch*

- Every session is in the store, with its messages and status.
- Customer care gets the account, the steps, the spend and the last tool result.
- The same sessions can be replayed for the incident note.

**6 of 6** handed over, none lost

#### [day4#litellm-budgets] LiteLLM puts budgets on keys: give each version its own key

*The same limits in a ready-made gateway*

```json
// file: POST /key/generate
{"models": ["steady"], "max_budget": 2.9, "budget_duration": "1d",
 "metadata": {"agent": "ticket-agent", "version": "ticket-agent-2026.10.2"}}
```

- To switch the version off, delete its key.
- Budgets need the proxy's database (PostgreSQL). Keep the step limit in the harness and the policy.

#### [day4#agent-runbook] One row for each system, filled from this week's labs

*Written before the incident*

> **Recap.** A runbook says how to detect a problem, who decides, how to roll back and how to stop.

| System | Detect | Decide | Roll back | Stop |
| --- | --- | --- | --- | --- |
| Classifier | contract, drift and output alerts, regional AUC | Model owner | move the champion alias back | pause the retraining trigger |
| Crew assistant | canary, mix check, release spans | MLOps lead, with field operations | abort the rollout, redeploy the last digest | pin the previous release |
| Ticket agent | gateway stops, spend per resolved report | MLOps lead or duty engineer | release the previous bundle | kill switch for the version, then the handover |

#### [day4#checkpoint-4] Six sessions looping

*Checkpoint*

**Question:** Every session of the ticket agent's new version loops on the same pending status. Each stops at the step limit. What does the duty engineer do?

- A. Nothing: the step limit already stops each session
- B. Stop the whole ticket agent, every version
- C. Raise the step limit so sessions can finish
- D. Turn on the kill switch for that version and hand its sessions to people

#### [day4#lab-4-4] Limits and a kill switch at the gateway

Lab 4.4 · 25 min

Let a runaway ticket-agent session loop without limits, then set step and spend limits at the gateway, stop the agent version with the kill switch and hand its sessions to a person without losing them.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-305/blob/main/labs/D4_4_budgets_killswitch.ipynb)

- [ ] The runaway session without limits (4 min)
- [ ] Step and spend limits (8 min)
- [ ] The kill switch (7 min)
- [ ] Sessions kept and handed over (6 min)
- [ ] ✱ Stretch: The same limits as a LiteLLM proxy configuration

#### [day4#day-4-recap] Four things you can now do with an agent

*Day 4 recap*

- **Name it.** four files, one bundle version
- **Resume it.** saved state and idempotency key
- **Replay it.** a guard and a sixth case
- **Stop it.** limits, switch, handover

#### [day4#capstone-kickoff] A release week at the distributor: decide on each event, on evidence

*Capstone kickoff*

- **Monday and Tuesday.** The scheduled retrain meets the corrupt September batch, then the corrected one. Does it pass the gate?
- **Wednesday.** The provider updates the crew assistant's model: gate, canary, ship or roll back.
- **Thursday.** A ticket-agent incident: replay, fix, add the case, keep the sessions.

Start from `labs/capstone/`. Submit a public repository with the pipeline logs, the release log, the runbook and timestamped traces.

#### [day4#tomorrow-capstone] Capstone: defend your release week for eight minutes

*Tomorrow · Day 5*

Show the release log and the runbook, then diagnose one fault the assessor injects, live, from your traces and logs.

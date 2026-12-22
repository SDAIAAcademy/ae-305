---
course: "Operating Machine Learning and Language Model Systems"
code: "AE-305"
version: "2027.5.0"
scope: "course"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-305/"
---

# Operating Machine Learning and Language Model Systems

Run models, assistants and agents in production as versioned releases that are gated, observed and safe to roll back

Participants run three systems of a fictional electricity distribution company in production: a fault-risk classifier retrained on monthly batches with planted drift, a field-crew assistant with retrieval and two tools, and an outage-ticket agent. They version everything that changes behaviour as one release unit, build pipelines with validation and lineage-checked promotion gates, release through canary stages sized for the drop they must see, separate a shift in traffic mix from a change in the model before a rollback, trace each request to the release that served it, set alerts by the expected cost of their errors, and keep the agent alive through crashes and runaway loops. The graders and the evaluation gate are supplied ready-made.

- **Audience:** Practitioners. Engineers who have completed the level 200 set or can show equivalent work: a deployed model or language model application they built and can explain.
- **Prerequisites:** AE-205 Deploying AI Services: Containers, Serving and Monitoring; AE-203 Building Applications on Language Models; AE-302 Agentic Systems Engineering: Loops, Context and Harnesses; Builds a container image and a continuous-integration workflow; Reads an evaluation report with pass rates and intervals; Setup: a laptop CPU with uv, or Google Colab; a free OpenRouter key is optional, since every lab also runs on a scripted stand-in model. Nothing downloads a model. Run 00_setup_check before Day 1; see labs/README.md.
- **Case study:** An electricity distribution company: The case organisation is a fictional electricity distributor with six regions and 4,800 feeders that runs three systems: a feeder fault-risk classifier retrained on monthly batches, the crew assistant, a field-crew assistant over the maintenance manuals with two tools, and the ticket agent, an outage-ticket agent. Participants version, gate, release, observe and repair all three on synthetic data generated with a fixed seed: twelve monthly batches with one corrupt and one drifted, two versions of the manuals, a replayed month of traffic with two planted shifts, graded requests around two releases, a quarter of monitor values with its incidents, recorded agent traces with one incident, and a month of cost logs.

## Outcomes

- LO1 (Applied): Prepare a release manifest that versions data, code, configuration, model, prompt, retrieval index and tool schemas as one unit, given two runs of the three systems that behave differently
- LO2 (Performance): Build a retraining pipeline, started by a drift or schedule trigger, with data validation and a promotion gate that compares challenger and champion overall and by region, given monthly feeder batches, one of them corrupt and one drifted
- LO3 (Performance): Deliver language model changes through an evaluation gate and a canary whose stages are sized for the drop they must detect, with an automatic rollback trigger, given a prompt edit, a model swap and an index refresh, one of which regresses
- LO4 (Applied): Instrument requests with spans that carry the release unit, configure drift and skew monitors, and set alert thresholds on output distributions by the expected cost of misses and false pages, given replayed traffic with planted shifts and a quarter of monitor values with its incidents
- LO5 (Performance): Diagnose an agent incident by replaying recorded traces and fix it with idempotent tools, durable state or a budget, given a recorded failure of the ticket agent
- LO6 (Applied): Explain a change in a quality metric after a release by separating the shift in traffic mix from the change within segments, and decide whether to keep or roll back the release, given graded requests from the weeks before and after two releases

## Day 1: Version and build

One release unit, a reproducible model, a pipeline that stops on bad data, and a gate by region

#### [day1#title] Version and build

*SDAIA Academy · Operating Machine Learning and Language Model Systems*

Day 1: One release unit, a reproducible model, a pipeline that stops on bad data, and a gate by region

AI Engineering Track · 4 teaching days + capstone day · 4 sessions · 4 labs · AE-305

#### [day1#agenda] Version and build

*Today*

- **Session 1 · What changes behaviour**: Data, code, configuration, model, prompt, index and tool schemas move together as one release unit
- **Session 2 · Registries and lineage**: A registry entry is useful only if it leads back to the exact data, code and parameters
- **Session 3 · Pipelines with validation**: The producer's data contract, run as the step before training, stops the run instead of training on a broken batch
- **Session 4 · Promotion gates**: A challenger replaces the champion only when it is better overall and not worse in any region

#### [day1#course-map] The course at a glance

*Operating Machine Learning and Language Model Systems*

#### [day1#four-days-three-systems] Four days with three systems, then a release week

*The course at a glance*

- **Day 1 · Version and build.** Name exactly what ran. Stop bad data. Replace a model only with a better one.
- **Day 2 · Deliver.** Release what was tested, to a little traffic first. Know when to go back.
- **Day 3 · Observe.** See which part changed, wake people only when it matters, decide when to retrain.
- **Day 4 · Operate agents.** Name, resume, replay and stop an agent.

> **Day 5 · Capstone.** A simulated release week. Decide on each event, then defend your decisions with one more fault injected live.

#### [day1#three-systems] An electricity distribution company runs three systems in production

*One case study all week*

A fictional distributor, the case organisation: six regions, 4,800 feeders (the lines that carry power to customers), field crews and a control room.

- **Fault-risk classifier.** Scores every feeder; the top of the list is inspected first. Retrained on monthly batches.
- **Crew assistant.** Answers field crews from the maintenance manuals, with two tools.
- **Ticket agent.** Finds the customer, checks the outage, opens or closes tickets.

#### [day1#ai-policy-and-models] Evidence first, free hosted models, AI as a tutor

*How this course works*

- **Evidence first.** You take every release decision in the labs on a log or a metric, and write it down.
- **No language model on your laptop.** Labs call a free hosted model, or a scripted stand-in when no key works. The classifier trains on your processor or in Colab.
- **AI as a tutor.** An assistant may explain logs and give hints. It does not write your pipeline or alert rules.

> **Without AI.** In the capstone defence you find the injected fault yourself.

#### [day1#setup-check] One notebook proves your setup: 00_setup_check

*Before Session 1*

```bash
# file: terminal
git clone https://github.com/SDAIAAcademy/ae-305
cd ae-305/labs
uv sync
uv run jupyter lab   # open 00_setup_check.ipynb
```

- It lists the packages and finds the course data.
- It asks the crew assistant one question. "scripted stand-in" is a pass: every lab runs on it.
- In Colab, open the notebook from the course site; the first cell installs what is missing.

### Session 1: What changes behaviour

#### [day1#s1] What changes behaviour

*Session 1*

- Name every part that changes the behaviour of a model, an assistant and an agent
- Pin a provider model to an identifier that does not move
- Write a release manifest and diff two of them

Course map: Day 1 of 4, session 1 of 4

#### [day1#course-assumes] What this course assumes you know

*Refresher*

- A retrieval index holds documents cut into searchable pieces; an assistant answers from the pieces it finds.
- A tool schema tells a model what a tool does and which arguments it takes.
- A harness is the code around an agent's model: it runs the loop and the tools, and sets the limits.

More depth: AE-203, AE-302.

#### [day1#behaviour-changed-code-did-not] Two of the three systems now behave differently. What changed?

*The same systems, two weeks apart*

- **212 → 268** feeders the classifier flagged for inspection
- **3** of the crew assistant's weekly test answers changed

- **The question of the day.** What exactly was running on each date? If no file can answer, you cannot explain, reproduce or undo a change.

#### [day1#what-changes-behaviour] What would you have to record to explain any change in behaviour?

*One list for three systems*

| Part | Classifier | Crew assistant | Ticket agent |
| --- | --- | --- | --- |
| Data | training snapshot | the manuals | customer and outage services |
| Code | trainer, features | retrieval, tool code | harness |
| Configuration | threshold | passages read, temperature | step limit, retries |
| Model | trained version | provider's model id | provider's model id |
| Prompt |  | system prompt | system prompt |
| Retrieval index |  | index build |  |
| Tool schemas |  | two tools | six tools |

All seven, versioned together, are the release unit.

#### [day1#alias-is-a-pointer] Both runs asked for the same model. Did the same model answer?

*Asking a provider for a model*

- run A asked: `hosted/steady-latest`
- answered by: `hosted/steady-2026-09-12`
- run B asked: `hosted/steady-latest`
- answered by: `hosted/steady-2026-10-14`

- An alias is a name that its owner can point at another model.
- The response says which model answered: record that field on every call.
- Put a dated name in the release, and change it only through a release.

#### [day1#manifest-by-hash] Give seven parts one name

*Naming a release*

A hash is a short fingerprint of content. Hash each part:

```python
# file: Lab 1.1
parts = {
  "classifier": {"model": "fault-risk v3", "threshold": 0.35, ...},
  "assistant": {"prompt": sha("prompt.txt"), "tools": sha("tools.json"),
           "index": "v3", "index_fingerprint": Index("v3").fingerprint(),
           "model_requested": rel["model"], "model_resolved": log["response_model"]},
  "agent": {f: sha(f) for f in bundle_files},
}
```

```python
# file: then hash the whole
release_id = "rel-" + sha_json(parts)[:12]
```

This record is the release manifest. Change any part and the name changes.

#### [day1#diff-against-change-log] Two parts differ. Which change did somebody intend?

*Two manifests side by side*

| Difference | Run A | Run B | In the change log? |
| --- | --- | --- | --- |
| `classifier.threshold` | 0.35 | 0.30 | yes: approved by the model owner |
| `assistant.model_resolved` | steady-2026-09-12 | steady-2026-10-14 | no |

> **The unrecorded change.** Nobody at the distributor changed the crew assistant. The provider moved the alias between the runs.

#### [day1#maturity-manual-to-automated] Place your own organisation on four levels

*From manual to automated*

1. **Manual**: a notebook and a copied file (no record)
2. **Versioned**: every release has a manifest (Day 1)
3. **Pipelined**: checks and delivery run by themselves (Days 1 and 2)
4. **Closed loop**: what you observe starts the next run (Day 3)

#### [day1#checkpoint-1] Same model name, different answers

*Checkpoint*

**Question:** The crew assistant's release file names `hosted/steady-latest` on both dates, and its answers changed. What should the release record so this cannot hide again?

- A. Nothing more: the model name is already in the release
- B. The identifier the provider answered with, and a pinned dated identifier in the release
- C. The date and time of every call
- D. A message to the team whenever answers look different

#### [day1#lab-1-1] A release manifest and the unrecorded change

Lab 1.1 · 25 min

Hash every part of two recorded runs of the distributor's three systems into release manifests, diff them and find the change that no change log recorded.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-305/blob/main/labs/D1_1_release_manifest.ipynb)

- [ ] Read the two run folders (4 min)
- [ ] Hash every part that changes behaviour (7 min)
- [ ] Build the manifest for each run (6 min)
- [ ] Diff the manifests against the change log (8 min)
- [ ] ✱ Stretch: A check that refuses a manifest whose model is a moving alias

### Session 2: Registries and lineage

#### [day1#s2] Registries and lineage

*Session 2*

- Read a model version, its alias and its lineage tags
- Rebuild a data snapshot from its content hash
- Reproduce a colleague's model and prove it matches

Course map: Day 1 of 4, session 2 of 4

#### [day1#registry-recap] Three models are stored, and one of them is in service

*Where trained models are kept*

> **Recap.** A model registry keeps every trained version of a model, with the run that made it.

- **Version.** One trained model and its metrics. It never changes.
- **Alias.** A movable name. Champion is the version in service, loaded as `models:/fault-risk@champion`.
- **Tags.** Notes on a version: its data, its code, who made it, why it was promoted.

#### [day1#lineage-chain] From the name champion back to the exact data and code

*The model owner is on leave*

1. **Alias** champion
2. **Version 3** registered in August
3. **Run** parameters and metrics
4. **Data** aedaff45… (32,400 rows)
5. **Code** trainer hash

- Experiment tracking records every training run: parameters, metrics, files.
- The whole chain is the model's lineage. An entry that cannot be rebuilt is a file with a name.

#### [day1#content-addressed-data] Which rows did training_latest.csv hold last month?

*Data versioning*

```python
# file: opskit.snapshot
data = df.to_csv(index=False).encode()
h = sha256(data)
path = store / h[:2] / f"{h}.csv"
if not path.exists():
    path.write_bytes(data)
```

- Nobody can say. Name the file by its content instead.
- The same rows give the same name on any machine. The stored file is a data snapshot.
- DVC and lakeFS build on this, and add remote storage, branches and clean-up.

#### [day1#params-come-back-as-strings] You retrain with the recorded parameters. What goes wrong?

*Reading a run back*

- params: `{"max_iter": "150", "learning_rate": "0.05", "recent_weight": "4"}`
- retrain: `TypeError`, or worse, a silent change of meaning

- **Every value came back as text.** Keep a typed list of the training parameters and convert each one when you read it.

#### [day1#reproduced-row-by-row] What proves that you rebuilt the same model?

*After the retraining*

> **Recap.** AUC, the area under the ROC curve, says how well scores rank real faults above the rest: 1 is perfect, 0.5 is chance. A holdout is data kept out of training.

- **=** data hash
- **=** training code hash
- **0.0** largest difference in predicted risk, over 1,200 holdout feeders

The same code on "the latest training file" gives another hash, and predictions up to 0.65 apart.

#### [day1#environment-is-part] Same data, same code, another laptop

*What lineage still misses*

- The libraries: another scikit-learn version can grow different trees.
- `labs/uv.lock` pins every package; the capstone repository commits its own lock file.
- A container image pins the operating system and Python as well.

> **In Colab** the libraries are Colab's, so a rebuild can differ from your laptop's by a few thousandths. Now you can name that difference: the environment changed.

#### [day1#checkpoint-2] Reproduced, or just similar?

*Checkpoint*

**Question:** You retrain the fault-risk model from the shared training file and get the same AUC to three decimals, but the data hash differs from the registry tag. What do you conclude?

- A. It is reproduced: the AUC matches
- B. The hash function is unreliable across machines
- C. Update the registry tag to the new hash
- D. It is a different model: rebuild the snapshot from the months in the lineage

#### [day1#lab-1-2] Reproduce a model from the registry

Lab 1.2 · 25 min

Find the champion fault-risk model in the registry, follow its tags to the data snapshot and the trainer commit, retrain it and show that the metric and the predictions match.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-305/blob/main/labs/D1_2_registry_lineage.ipynb)

- [ ] Find the champion and read its lineage (6 min)
- [ ] Rebuild the data snapshot and check its hash (6 min)
- [ ] Retrain with the recorded parameters (7 min)
- [ ] Compare metric and predictions (6 min)
- [ ] ✱ Stretch: Show why the latest training file does not reproduce the model

### Session 3: Pipelines with validation

#### [day1#s3] Pipelines with validation

*Session 3*

- Run a supplied data contract on every batch and count every failure
- Add the batch checks a row schema cannot express: row count, duplicate keys, month
- Make validation a pipeline step that stops the run with a report for the data owner

Course map: Day 1 of 4, session 3 of 4

#### [day1#corrupt-batch-trains-fine] Three faults in one file. Which of them stops the training?

*The September batch*

- Region R1's load arrived as a fraction: feeder F-0801 reads `0.815`, not 81.5.
- 36 rows arrived twice.
- 14 Region R5 rows carry the code `"R5 "`, with a trailing space.

- **None of them.** Every value is a valid number or string. The model learns that Region R1 never has load, and its metric on the same broken data can look fine.

#### [day1#contract-recall] Who decides what a good batch looks like?

*Before any check*

> **Recap.** A data contract is what a producer promises about every delivery, written so that code can check it.

- **The producer.** Here, the SCADA team (supervisory control and data acquisition: the systems that read the meters). Its contract comes as a pandera schema in `contracts.py`: types, six region codes, load 20 to 150 percent of rating, no nulls.
- **The consumer.** This pipeline. It runs the contract on every delivery and does not edit it.

#### [day1#every-failure-counted] Two ways to run the same contract

*When a batch breaks the contract*

Stop at the first, and the owner fixes one column, sends the file again, and the next run stops on the second.

Lazy validation collects every failure before it stops.

```python
# file: Lab 1.3
try:
    SCHEMA.validate(df, lazy=True)
except pa.errors.SchemaErrors as e:
    e.failure_cases.groupby(
        ["column", "check"]).size()
```

| September batch | rows |
| --- | --- |
| `load_peak_pct` in range 20 to 150 | 807 |
| `region` one of R1 to R6 | 14 |

#### [day1#batch-rules] Every row passes. How can the batch still be wrong?

*What a row cannot show*

- **Row count.** Half a file passes every row rule. Expect 4,800 feeders, within 2%.
- **Duplicate keys.** One row per feeder: September has 36 feeders twice, each row valid on its own.
- **The month.** Every row carries the month the file claims, or a re-sent July passes as September.

#### [day1#validation-step-stops-run] The steps of the run, in order

*The retraining pipeline*

1. **load** the batch
2. **validate** contract and batch rules
3. **train** only if valid
4. **compare** with the champion, Session 4

A failed check stops the run, writes a report and leaves the champion untouched.

An orchestrator, the tool that runs the steps (Prefect, Airflow, Kubeflow Pipelines), records this run as stopped, not failed.

#### [day1#three-batches-result] July, August, September: what each run log says

*The pipeline on three deliveries*

- 2026-07: load ok · validate ok · train ok → SUCCEEDED
- 2026-08: load ok · validate ok · train ok → SUCCEEDED
- 2026-09: load ok · validate STOPPED: 3 contract problems
- report: 36 duplicate feeder_id rows · load_peak_pct: 807 rows outside 20 to 150 · region: 14 rows not an allowed code

#### [day1#report-dont-repair] One line of code would drop the duplicates. Should the pipeline run it?

*After the stop*

- **A quiet repair.** Dropping duplicates, multiplying small loads by 100, stripping spaces: each hides a broken export that will break again.
- **Stop, quarantine, report.** Quarantine the failing rows: keep them apart, unused. Send the counts and one example. Retrain when the corrected batch arrives.

#### [day1#checkpoint-3] Where does validation go?

*Checkpoint*

**Question:** A batch delivers one region's load as a fraction instead of a percentage. Where should the pipeline catch it?

- A. In a validation step before training that stops the run and names the column
- B. In the comparison with the champion, when the new model's AUC drops
- C. When crews complain about the inspection list
- D. In a cleaning step that multiplies values below 2 by 100

#### [day1#lab-1-3] A validation step that stops training

Lab 1.3 · 25 min

Run the feeder batch's supplied contract (a pandera schema) lazily, add batch checks and make validation the step before training; on three monthly batches, two train and the corrupt one stops with a report.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-305/blob/main/labs/D1_3_validation_step.ipynb)

- [ ] Run the supplied contract (5 min)
- [ ] Batch checks: row count, duplicates and month (6 min)
- [ ] The step that stops the run (8 min)
- [ ] Run the pipeline on three batches (6 min)
- [ ] ✱ Stretch: Quarantine the failing rows and write the report for the data owner

### Session 4: Promotion gates

#### [day1#s4] Promotion gates

*Session 4*

- Check a challenger's lineage before comparing its metrics
- Compare champion and challengers overall and by region on the same holdout, with a stated tolerance
- Promote by moving the registry alias, with the reason logged

Course map: Day 1 of 4, session 4 of 4

#### [day1#salt-fog-drift] Salt fog started tripping coastal lines. How well does the champion cope?

*August in Region R5, on the coast*

From August, overhead feeders within 10 km of the coast fault far more often. The champion was trained on November to July.

**0.742** champion's AUC in Region R5 on the August holdout (0.830 overall)

- The world changed after training: that is drift.
- Two challengers, candidates to replace the champion, were trained on February to August.

#### [day1#champion-challenger-gate] What a challenger must show before it replaces the champion

*Champion and challenger*

- **On the same holdout.** The quarter of feeders no model trained on, in the newest month whose outcomes are complete.
- **Better overall.** A higher AUC than the champion's.
- **Not worse in any region.** No region more than 0.03 lower: an average can hide a region that pays for everyone else's gain.

> **Fixed before the release.** These rules are the promotion gate: promote only what passes.

#### [day1#auc-by-region-table] Which challenger would you promote?

*AUC on 1,200 August holdout feeders*

|  | all | R1 | R2 | R3 | R4 | R5 | R6 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| champion | 0.830 | 0.814 | 0.879 | 0.748 | 0.889 | 0.742 | 0.774 |
| challenger A | 0.851 | 0.812 | 0.810 | 0.809 | 0.888 | 0.917 | 0.784 |
| challenger B | 0.872 | 0.815 | 0.873 | 0.811 | 0.890 | 0.919 | 0.779 |

Both win overall. A loses 0.069 in Region R2 and fails the gate; B passes.

#### [day1#first-cut-delayed-labels] Why did challenger A get worse in Region R2?

*Looking for the cause*

- The first cut of the August batch came before the inspections of the most wooded mountain feeders were entered.
- Their labels, fault or no fault, read 0. So A learned that those feeders are safe.
- The complete batch came three weeks later; B was trained on it.

- **A data problem no contract catches.** 0 is a valid label.

#### [day1#lineage-before-metrics] The gate reads the lineage before it reads a metric

*Lineage as a promotion criterion*

| Before any comparison, the challenger has | A | B |
| --- | --- | --- |
| a data hash that rebuilds its training data | yes | yes |
| a recorded commit | yes | yes |
| the champion's evaluation set: same holdout month and seed | yes | yes |
| complete labels for every training month | no: August first cut | yes |

One missing line stops the promotion before any AUC is read.

#### [day1#promote-by-alias] Promote a model so that you can undo it

*Challenger B passed*

```python
# file: Lab 1.4
old = client.get_model_version_by_alias("fault-risk", "champion").version
new = client.get_model_version_by_alias("fault-risk", "challenger-b").version
client.set_registered_model_alias("fault-risk", "previous-champion", old)
client.set_registered_model_alias("fault-risk", "champion", new)
```

```python
# file: and write down why
client.set_model_version_tag("fault-risk", new, "promoted_reason",
    "passed overall and in every region (holdout 2026-08, tolerance 0.03)")
```

#### [day1#tolerance-is-noise] Why not reject every challenger that is worse anywhere?

*The 0.03 in the gate*

- A region has 200 holdout feeders, 16 to 81 of them with a fault in August.
- Draw them again at random, with repeats, many times: a region's AUC moves by a few hundredths. This is a bootstrap.
- So a rule with no tolerance rejects good models on noise.

> **Region R2.** B is 0.006 worse: noise. A is 0.069 worse: not noise.

#### [day1#checkpoint-4] Better on average

*Checkpoint*

**Question:** Challenger A beats the champion overall (0.851 against 0.830) and is 0.069 worse in Region R2. The tolerance is 0.03. What happens?

- A. Promote it: the overall gain is larger than one region's loss
- B. Raise the tolerance to 0.07 for this release
- C. Reject it, record the region and the cause, and look at challenger B
- D. Use A everywhere except Region R2

#### [day1#lab-1-4] Champion, challenger and the regional gate

Lab 1.4 · 25 min

Compare the champion with two challengers overall and by region; one is better overall but worse in Region R2, one passes both; promote only the one that passes.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-305/blob/main/labs/D1_4_promotion_gate.ipynb)

- [ ] Score the champion and two challengers (6 min)
- [ ] AUC overall and by region (6 min)
- [ ] The gate rule (7 min)
- [ ] Promote by moving the alias (6 min)
- [ ] ✱ Stretch: A bootstrap interval for the regional gap

#### [day1#day-1-recap] Three things to put first in the capstone repository

*Day 1 recap*

- **One release unit.** Seven parts, hashed together; the served model recorded.
- **Lineage you can rebuild.** Alias, version, run, data hash, code hash.
- **Two gates.** Validation before training; a regional comparison before promotion.

#### [day1#tomorrow-deliver] Deliver: how a tested change reaches production, and when to take it back

*Tomorrow · Day 2*

Nothing new to install. Three changes to the crew assistant are waiting, and so is the model behind today's unrecorded change.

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
| champion v3 | 0.830 | 0.742 | 0.879 |
| challenger v4 | 0.872 | 0.919 | 0.873 |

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

#### [day4#two-complaints] Two tickets were opened for one report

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

## Capstone: Capstone: a release week and its defence

Eight minutes per participant: the release log, the runbook and one injected fault diagnosed live; questions are inside the eight minutes

#### [capstone#title] Capstone: a release week and its defence

*SDAIA Academy · Operating Machine Learning and Language Model Systems*

Capstone: Eight minutes per participant: the release log, the runbook and one injected fault diagnosed live; questions are inside the eight minutes

AI Engineering Track · 4 teaching days + capstone day · 8 min talk and demo · AE-305

#### [capstone#agenda] How the presentations run

*Capstone*

- **Expectations and final prep**: the rubric, a last rehearsal, then the first presentations
- **Presentations**: eight minutes each, questions included
- **Review and closing**: peer feedback, the trainer's review, what next

#### [capstone#rubric] The rubric

*How presentations are scored*

| Item | Value |
| --- | --- |
| Pipelines and gates | 25% |
| Delivery and rollback | 20% |
| Observability | 20% |
| Agent operations | 20% |
| Runbook and reproducibility | 15% |

> **Show results from at least two measured runs.** A claim without a number is a plan, not a result.

> **The result.** The repository is 75%, the live defence 25%. To pass: 70% overall, with at least 60% on this rubric.

#### [capstone#format] 8 minutes for each defence, questions included

*Format*

- **1 · The release log · 2 min.** Each decision of the week, the metric it was taken on, the evidence file.
- **2 · The injected fault · 5 min.** Find it from traces and logs, say what you would do and who decides, do the first step.
- **3 · The runbook · 1 min.** What this week would change in it.

> **Peer feedback.** After each defence, everyone writes one strength, one question and one suggestion.

#### [capstone#release-week] Four events, four decisions, each on a stated metric

*What every repository shows*

| Day | Event | The reference run decided |
| --- | --- | --- |
| Monday | scheduled retrain on the corrupt September batch | stopped at validation: duplicates, Region R1 load as fractions, bad region codes |
| Tuesday | the corrected re-delivery | gate rejects: Region R1 0.037 below the champion, tolerance 0.03 |
| Wednesday | the provider's new snapshot for the crew assistant | shipped: offline gate, then 5%, 25% and 50% passed |
| Thursday | INC-0419, two tickets for one report | open until the participant's fix gives one ticket |

#### [capstone#running-order] Who presents when

*Running order*

| # | Presenter | Project |
| --- | --- | --- |
| 1 |  |  |
| 2 |  |  |
| 3 |  |  |
| 4 |  |  |
| 5 |  |  |
| 6 |  |  |
| 7 |  |  |
| 8 |  |  |

#### [capstone#final-prep] Final prep · 20 minutes

*Before the first presentation*

Rehearse once, record a backup, try the demo on this screen.

#### [capstone#now-presenting] Talk and demo

*Now presenting*

#### [capstone#review] What the presentations showed

*Trainer review*

- **Strongest patterns.** What several projects got right.
- **Common gaps.** What most projects would fix next.
- **One surprise.** Something nobody expected.

#### [capstone#what-next] Keep going

*After the course*

- **Your project stays yours:** keep it reproducible and add the next improvement you named today
- **The follow-up task, within 30 days:** write a release manifest and one gate for a system you run, and send the evidence
- **Next on this path:** AE-403 Reliability Engineering for AI Services

#### [capstone#thanks] Thank you

*SDAIA Academy*

Operating Machine Learning and Language Model Systems

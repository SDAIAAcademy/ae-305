---
course: "Operating Machine Learning and Language Model Systems"
code: "AE-305"
version: "2027.4.0"
deck: "day1"
day: 1
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-305/slides/day1.html"
---

# Operating Machine Learning and Language Model Systems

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
- DVC and lakeFS work this way, and add remote storage, branches and clean-up.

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

The same code on "the latest training file" gives another hash, and predictions up to 0.50 apart.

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

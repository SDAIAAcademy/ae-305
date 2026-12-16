---
course: "Operating Machine Learning and Language Model Systems"
code: "AE-305"
version: "2027.3.1"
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

#### [day1#four-days-three-systems] Four days of operating three systems, then a release week as the capstone

*The course at a glance*

- **Day 1 · Version and build.** The release unit, the registry, validation, promotion gates.
- **Day 2 · Deliver.** Delivery with approval, language model releases, canary sizing and rollback, mix or model.
- **Day 3 · Observe.** Traces that name the release, drift monitors, alerts by expected cost, retraining policies.
- **Day 4 · Operate agents.** Bundles, durable execution, replay, budgets and kill switches.

> **Day 5 · Capstone.** A simulated release week: a corrupt batch, a provider model update and an agent incident arrive. You gate, ship or roll back each, then defend it with one more fault injected live.

#### [day1#three-systems] An electricity distribution company runs three systems in production

*One case study all week*

A fictional distributor, the case organisation: six regions, 4,800 feeders, crews in the field and a control room. You operate:

- **Fault-risk classifier.** Scores every feeder monthly; the top of the list is inspected first. Retrained on monthly batches.
- **Crew assistant.** The field-crew assistant: retrieval over the maintenance manuals and two tools.
- **Ticket agent.** The outage-ticket agent: finds the customer, checks the outage, opens or closes tickets.

#### [day1#ai-policy-and-models] Operate with evidence, on free hosted models, with AI as a tutor

*How this course works*

- **Evidence first.** Every release decision in the labs is taken on a log, a metric or a trace, and written down.
- **No model on your laptop.** Language model labs call a free hosted model, or a scripted stand-in when no key works. Training runs on a laptop processor or Colab.
- **AI as a tutor.** An assistant may explain logs and give hints. It does not write your pipeline or alert definitions.

> **Supervised checks.** The entry and exit checks are done without AI: reading a pipeline log and a trace, and choosing a rollback trigger.

#### [day1#setup-check] One notebook proves your setup: 00_setup_check

*Before Session 1*

```bash
# file: terminal
git clone https://github.com/SDAIAAcademy/ae-305
cd ae-305/labs
uv sync
uv run jupyter lab   # open 00_setup_check.ipynb
```

- It lists the packages, finds the twelve monthly batches, the manuals and the recorded agent sessions.
- It asks the crew assistant one question. "scripted stand-in" is a pass: every lab runs on it.
- In Colab, open the notebook from the course page; the first cell installs what Colab lacks.

### Session 1: What changes behaviour

#### [day1#s1] What changes behaviour

*Session 1*

- Name every part that changes the behaviour of a model, an assistant and an agent
- Pin a provider model to an identifier that does not move
- Write a release manifest and diff two of them

Course map: Day 1 of 4, session 1 of 4

#### [day1#behaviour-changed-code-did-not] Nothing was deployed, yet two systems behave differently

*Two runs, two weeks apart*

- **212 → 268** feeders the classifier flagged for inspection
- **3** of the crew assistant's weekly probe answers changed

- **The question of the day.** What exactly was running on each date? If you cannot answer from a file, you cannot explain, reproduce or roll back.

#### [day1#what-changes-behaviour] Seven things change behaviour, and all seven are versioned together

*The release unit*

| Part | Classifier | Crew assistant | Ticket agent |
| --- | --- | --- | --- |
| Data | training snapshot | the manuals | customer and outage services |
| Code | trainer, features | retrieval, tool code | harness |
| Configuration | threshold | k, temperature | step limit, retries |
| Model | registry version | provider model id | provider model id |
| Prompt |  | system prompt | system prompt |
| Retrieval index |  | index build |  |
| Tool schemas |  | two tools | six tools |

#### [day1#alias-is-a-pointer] An alias is a pointer that the provider can move

*Provider model identifiers*

- run A asked: `hosted/steady-latest`
- answered by: `hosted/steady-2026-09-12`
- run B asked: `hosted/steady-latest`
- answered by: `hosted/steady-2026-10-14`

- Release files that name the alias look identical on both dates.
- The response says which model answered: record that field on every call.
- Pin a dated identifier in the release, and change it only through a release.

#### [day1#manifest-by-hash] The manifest hashes every part; its own id is the hash of all of them

*Lab 1.1 · steps 2 and 3*

```python
# file: Lab 1.1
parts = {
  "classifier": {"registry": "fault-risk@champion v3", "threshold": 0.35, ...},
  "assistant": {"prompt": sha("prompt.txt"), "tools": sha("tools.json"),
           "index": "v3", "index_fingerprint": Index("v3").fingerprint(),
           "model_requested": rel["model"], "model_resolved": log["response_model"]},
  "agent": {f: sha(f) for f in bundle_files},
}
release_id = "rel-" + sha_json(parts)[:12]
```

#### [day1#diff-against-change-log] Diff the manifests, then ask the change log which changes were intended

*Lab 1.1 · step 4, from the course's run*

| Difference | Run A | Run B | In the change log? |
| --- | --- | --- | --- |
| `classifier.threshold` | 0.35 | 0.30 | yes: approved by the model owner |
| `assistant.model_resolved` | steady-2026-09-12 | steady-2026-10-14 | no |

> **The unrecorded change.** Nobody at the distributor changed the crew assistant. The provider moved the alias between the runs.

#### [day1#maturity-manual-to-automated] Each level automates one more step and keeps the evidence of it

*Maturity from manual to automated*

1. **Manual**: a notebook and a copied file (no record)
2. **Versioned**: manifest, registry, snapshots (Day 1)
3. **Pipelined**: validation, gates, delivery (Days 1 and 2)
4. **Closed loop**: monitors trigger retraining (Day 3)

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

#### [day1#registry-recap] A registry holds versions; an alias says which version does which job

*Recap from AE-205*

- **Version.** Immutable: one trained model, its run, its metrics.
- **Alias.** Mutable: `champion`, `challenger-b`. Serving loads `models:/fault-risk@champion`.
- **Tags.** The lineage: data snapshot, code hash, months, author, the reason for a promotion.

#### [day1#lineage-chain] Follow the champion back to the exact data and code

*Lineage*

1. **Alias** champion
2. **Version 3** registered in August
3. **Run** parameters and metrics
4. **Snapshot** aedaff45… (32,400 rows)
5. **Code** trainer hash

> **Reproduce before you trust.** A registry entry that cannot be rebuilt is a file with a name.

#### [day1#content-addressed-data] Name the data by its content, as DVC and lakeFS do

*Data versioning*

```python
# file: opskit.snapshot
data = df.to_csv(index=False).encode()
h = sha256(data)
path = store / h[:2] / f"{h}.csv"
if not path.exists():
    path.write_bytes(data)
```

- The same rows give the same name on any machine.
- A file called `training_latest.csv` says nothing about which rows it held last month.
- The tools add remote storage, branches and garbage collection; the idea is this one line.

#### [day1#params-come-back-as-strings] Parameters come back from the tracking store as text

*A trap in Lab 1.2*

- params: `{"max_iter": "150", "learning_rate": "0.05", "recent_weight": "4"}`
- retrain: `TypeError`, or worse, a silent change of meaning

- **Convert on purpose.** Keep a typed list of the training parameters and convert each one when you read it back.

#### [day1#reproduced-row-by-row] A reproduction matches on data hash, code hash and every prediction

*Lab 1.2 · step 4*

- **=** snapshot hash rebuilt from the months
- **=** training code hash
- **0.0** largest difference in predicted risk on 1,200 holdout feeders

The same code on "the latest training file" (up to August) gives another hash and predictions that differ by up to half the scale.

#### [day1#environment-is-part] The library versions are part of the release too

*What lineage still misses*

- The same code and data on another scikit-learn version can give different trees.
- `labs/uv.lock` pins every package; the capstone repository commits its own lock file.
- A container image digest pins the operating system and Python as well (AE-205).

> **In Colab** the libraries are Colab's, so a rebuild there can differ from your laptop's by a few thousandths: that difference is an environment change, and now you can name it.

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

#### [day1#corrupt-batch-trains-fine] A broken batch trains without an error

*The September batch*

- Region R1's load arrived as a fraction: feeder F-0801 reads `0.815`, not 81.5.
- 36 rows arrived twice.
- 14 Region R5 rows carry the code `"R5 "`, with a trailing space.

- **Training does not complain.** Every value is a valid number or string. The model learns that Region R1 never has load, and its metric on the same broken data can look fine.

#### [day1#contract-recall] The producer's contract is supplied; this pipeline runs it on every delivery

*Data contracts · recall from AE-306 (data quality tests and contracts)*

- **Agreed upstream.** The SCADA export team and the data platform wrote the feeder batch contract: types, allowed region codes, physical ranges (load 20 to 150 percent of rating), no nulls. It arrives here as a pandera schema in `contracts.py`.
- **Run here.** The retraining pipeline is one consumer. Its job is to run the contract on each batch before training, add the batch rules a row schema cannot see, and stop with a report.

#### [day1#every-failure-counted] Run it lazily: every failure, counted by column and check

*Lab 1.3 · step 1, from the course's run*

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
| July, August | none |

Without `lazy=True` the first failure raises and hides the rest: the owner fixes one column, re-delivers, and the next run stops on the second.

#### [day1#batch-rules] Some rules are about the batch, not a row

*Lab 1.3 · step 2*

- **Row count.** Within 2% of the 4,800 feeders: a half-delivered file passes every row rule.
- **Duplicate keys.** One row per feeder: September has 36 feeders twice, each row valid on its own.
- **The month.** Every row carries the month the file claims: a re-sent July passes as September otherwise.

#### [day1#validation-step-stops-run] Validation is a step that can stop the run

*Lab 1.3 · step 3*

**load** the batch → **validate** contract and batch rules → **train** only if valid → **gate** Session 4

A failed validation raises a stop, writes a report, and leaves the champion untouched. An orchestrator (Prefect, Airflow, Kubeflow Pipelines) records the run as stopped, not failed.

#### [day1#three-batches-result] July and August train; September stops at validation

*Lab 1.3 · step 4, from the course's run*

- 2026-07: load ok · validate ok · train ok → SUCCEEDED
- 2026-08: load ok · validate ok · train ok → SUCCEEDED
- 2026-09: load ok · validate STOPPED: 3 contract problems
- report: 36 duplicate feeder_id rows · load_peak_pct: 807 rows outside 20 to 150 · region: 14 rows not an allowed code

#### [day1#report-dont-repair] Report the fault to the owner; do not quietly repair it

*What the pipeline must not do*

- **Quiet repairs.** Dropping duplicates, multiplying small loads by 100, stripping spaces: each hides a broken export that will break again.
- **Stop, quarantine, report.** Keep the failing rows apart, send the counts and one example, retrain when the corrected batch arrives.

#### [day1#checkpoint-3] Where does validation go?

*Checkpoint*

**Question:** A batch delivers one region's load as a fraction instead of a percentage. Where should the pipeline catch it?

- A. In a validation step before training that stops the run and names the column
- B. In the promotion gate, when the new model's AUC drops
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

#### [day1#salt-fog-drift] Salt fog started tripping coastal lines, and the champion had never seen it

*August in Region R5, on the coast*

- From August, overhead feeders within 10 km of the coast fault far more often.
- The champion was trained on November to July: distance to the coast never mattered.
- Two challengers were trained in October on February to August.

**0.742** champion's AUC in Region R5 on the August holdout (0.830 overall)

#### [day1#champion-challenger-gate] A challenger is promoted only when it beats the champion on the same holdout

*Champion and challenger*

- **Same holdout.** The quarter of feeders no model trained on, in the newest month with complete labels.
- **Overall.** Better than the champion's AUC.
- **By region.** No region more than 0.03 worse.

> **Why regions.** Crews and customers live in regions. An average can hide a region that pays for everyone else's gain.

#### [day1#auc-by-region-table] Both challengers win overall; one loses Region R2

*Lab 1.4 · step 2, from the course's run*

|  | all | R1 | R2 | R3 | R4 | R5 | R6 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| champion | 0.830 | 0.814 | 0.879 | 0.748 | 0.889 | 0.742 | 0.774 |
| challenger-a | 0.851 | 0.812 | 0.810 | 0.809 | 0.888 | 0.917 | 0.784 |
| challenger-b | 0.872 | 0.815 | 0.873 | 0.811 | 0.890 | 0.919 | 0.779 |

#### [day1#first-cut-delayed-labels] Challenger A learned from labels that had not arrived yet

*The cause behind challenger A*

- The first cut of the August batch came before the inspections of the most wooded Region R2 feeders, in the mountains, were entered.
- Their faults read 0, so A learned that wooded mountain feeders are safe.
- The complete batch came three weeks later; challenger B was trained on it.

- **A data problem no contract catches.** 0 is a valid label. The regional comparison shows it; the lineage rule stops it earlier.

#### [day1#lineage-before-metrics] The gate reads the lineage before it reads a metric

*Lineage as a promotion criterion*

| Before any comparison, the challenger has | A | B |
| --- | --- | --- |
| a data snapshot hash that rebuilds its training frame | yes | yes |
| a recorded commit | yes | yes |
| complete labels for every training month | no: August first cut | yes |
| the champion's evaluation set: same holdout month and seed | yes | yes |

A missing or mismatched line stops the promotion before any AUC is read: a metric without its lineage cannot be compared or rebuilt.

#### [day1#promote-by-alias] Promotion moves an alias, and the old champion stays one move away

*Lab 1.4 · step 4*

```python
# file: Lab 1.4
old = client.get_model_version_by_alias("fault-risk", "champion").version
new = client.get_model_version_by_alias("fault-risk", "challenger-b").version
client.set_registered_model_alias("fault-risk", "previous-champion", old)
client.set_registered_model_alias("fault-risk", "champion", new)
client.set_model_version_tag("fault-risk", new, "promoted_reason",
    "passed overall and in every region (holdout 2026-08, tolerance 0.03)")
```

#### [day1#tolerance-is-noise] A rule with no tolerance rejects every challenger on noise

*The tolerance*

- 200 holdout feeders per region, 16 to 81 of them with a fault in August.
- Resample them and a region's AUC moves by a few hundredths.
- Challenger B is at most 0.006 worse in any region (Region R2): noise. A is 0.069 worse there: not noise.

> **Stretch.** Bootstrap the Region R6 gap of challenger B and read whether its interval includes zero.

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

#### [day1#day-1-recap] Know what ran, rebuild it, stop bad data, and gate by region

*Day 1 recap*

- **One release unit.** Seven parts, hashed together; the served model recorded.
- **Lineage you can rebuild.** Alias, version, run, snapshot hash, code hash.
- **Two gates.** Validation before training; a regional comparison before promotion.

#### [day1#tomorrow-deliver] Deliver: the same artefact to production, language model releases, a canary sized for its decision, and mix or model

*Tomorrow · Day 2*

The delivery workflow is written and simulated in a notebook, so nothing new is needed. The crew assistant's three candidate releases are waiting, and so is the model snapshot from today's unrecorded change.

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

#### [day4#meet-agent] The ticket agent is a model in a loop that reads a report, calls tools and writes tickets

*The agent*

1. **Report** "no power, account ACC-…"
2. **find_customer** feeder, region
3. **get_outage** active, restored, pending, none
4. **Write** link, open a ticket and notify, or close

Each turn the model returns one JSON action; the harness runs it through the services and logs every event.

#### [day4#harness-sandbox-log] The harness runs the loop, the sandbox limits it, the session log records it

*Three things people mix up*

- **Harness.** Steps, retries, timeouts, guards: `harness.yaml` and its code.
- **Sandbox.** Allowed tools, readable fields, no network: `sandbox.yaml`.
- **Session log.** What one session did. Produced by a run, never released.

#### [day4#bundle-version] Four files, one content version: the bundle

*Lab 4.1 · step 2*

```json
// file: releases/ticket-agent-9533c63d06ce/manifest.json
{"version": "ticket-agent-9533c63d06ce",
 "files": {"harness.yaml": "009f1726…", "prompt.md": "60ec24af…",
           "sandbox.yaml": "30f31ccf…", "tools.json": "ad9380b7…"},
 "released_by": "MLOps platform lead"}
```

The version is a hash of the four file hashes, the same idea as Day 1's release manifest.

#### [day4#one-tool-schema] Adding one property to one tool moves the version

*Lab 4.1 · step 3*

**9533c63 → f4f5399** after adding `customer_words` to create_ticket

- Only `tools.json` differs between the manifests.
- The model now sees a different tool list: a behaviour change with no prompt edit.
- So it replays the regression suite before release (Session 3).

#### [day4#run-from-release] Run from the released folder, and write the bundle version into every session log

*Lab 4.1 · step 4, from the course's run*

- find_customer: ACC-40000137 → feeder F-2414, Region R6
- get_outage: F-2414 → none
- create_ticket: → OT-31001
- notify_crew: OT-31001 → notified
- final: I opened ticket OT-31001 for your feeder F-2414 and sent it to the duty crew. · bundle ticket-agent-9533c63d06ce

#### [day4#bundle-in-manifest] The bundle version is the ticket agent's line in the release manifest

*Closing the loop with Day 1*

| System | What names its release |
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

#### [day4#two-complaints] A crew sent twice to one feeder, and a session that started again from the beginning

*What reached the MLOps lead this month*

- **Restart.** A deployment restarted the pod between creating the ticket and notifying the crew. The session started over and opened a second ticket.
- **Retry.** The ticket service committed, then timed out. The harness retried and wrote again.

#### [day4#checkpointed-graph] The checkpointer saves the state after every step, under a thread id

*Durable execution · recall from AE-302 (state graphs with checkpoints)*

```python
# file: Lab 4.2
g = StateGraph(Ticket)
g.add_node("find_customer", find_customer)   # ... get_outage, create_ticket, notify_crew
g.add_edge(START, "find_customer")
graph = g.compile(checkpointer=SqliteSaver(sqlite3.connect("checkpoints.db")))

graph.invoke({"account": "ACC-40000137"}, {"configurable": {"thread_id": "S-4202"}})
graph.invoke(None, {"configurable": {"thread_id": "S-4202"}})   # resume after a crash
```

#### [day4#restart-vs-resume] Restarting opened a second ticket; resuming ran only the missing step

*Lab 4.2 · step 2, from the course's run*

| After the crash before notify_crew | Tickets | Notified |
| --- | --- | --- |
| restart from the beginning | 2 | OT-31001 no, OT-31002 yes |
| resume the saved thread | 1 | OT-31001 yes |

On resume, the saved state's next step was `notify_crew`.

#### [day4#timeout-is-not-failure] A timeout does not say whether the write happened

*Lab 4.2 · step 3*

- create_ticket: the service commits OT-31001
- timeout: ticket service did not answer within 5 s
- retry: create_ticket → OT-31002
- notify_crew: OT-31002 · OT-31001 is never notified

#### [day4#idempotency-key] An idempotency key names one intended write; a repeat returns the first result

*Lab 4.2 · step 4 · request keys, recall from AE-302 (tool errors, retries and request keys)*

```python
# file: Lab 4.2
key = hash(session_id, "create_ticket", args)
# same intent, same key, on every retry
# a different report gets a different key
```

- timeout: after the commit
- retry: OT-31001, replayed: true
- tickets: one, notified

#### [day4#two-fixes] Checkpoints protect the steps between calls; keys protect the call itself

*Which fix for which failure*

- **Checkpoint.** The process dies between steps. Resume from the saved state; finished steps do not run again.
- **Idempotency key.** The answer to one write is lost. Retry with the same key; the service does not write twice.

> **Both, for every agent that writes.** The capstone's agent incident is a duplicate write.

#### [day4#deploy-and-open-runs] Every deployment restarts the agent: drain the short runs, resume the waiting ones

*Operating the agent*

- **Drain.** Stop taking new sessions on the old pod and let a run that is mid-step finish within the grace period before the pod stops (30 seconds by default on Kubernetes).
- **Resume.** A run waiting for a person or a slow service cannot drain. When the new pod starts, resume every open thread whose saved state still has a next step.

```python
# file: on start
for thread_id in open_sessions():                 # the agent's own session table
    cfg = {"configurable": {"thread_id": thread_id}}
    if graph.get_state(cfg).next:                  # a step is still to run
        graph.invoke(None, cfg)
```

#### [day4#thread-across-releases] A run saved under one bundle may be resumed by the next

*A thread outlives the release that started it*

- The checkpoint holds the state's fields and the name of the next node.
- A release that renames a node or a state field may not resume an old thread correctly.
- Record the bundle version on each thread when it starts.

> **The rule.** Resume a thread with the bundle that started it, or migrate it on purpose; retire the old bundle only when no open thread names it.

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

#### [day4#inc-0412] The ticket agent told a customer in Region R2 that power was back; it never was

*INC-0412 · invented for the course*

**Customer:** Salam, my house has had no power for two hours. Account ACC-40005754.

**Ticket agent (weak example):** Power is restored on your feeder F-3350. If you are still without power, reply to this message.

- **40 minutes later.** The customer calls again. The control room confirms the outage never ended. The report had been closed.

#### [day4#read-the-trace] Step 2 returned "restored", 140 minutes old, and the agent closed the report on it

*Lab 4.3 · step 1*

- 1 find_customer: → F-3350, Region R2
- 2 get_outage: → restored, ticket OT-30412, age 140 minutes
- 3 close_report: → closed
- 4 final: Power is restored on your feeder F-3350.

#### [day4#replay-not-rerun] Replay from the recording, not a rerun against today's services

*Lab 4.3 · step 2*

- The recording holds every model output and every tool response.
- Replay feeds them back through today's harness code: no model, no services.
- The same wrong answer comes back every time.

- **A rerun would not.** The replica has caught up and a hosted model can answer differently: the failure would hide.

#### [day4#freshness-guard] A guard in the harness blocks a close on a stale status

*Lab 4.3 · step 3*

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

Replayed with the guard: blocked at step 3, "status is 140 minutes old (limit 15)".

#### [day4#regression-suite] The incident becomes a sixth case; the fix keeps the other five passing

*Lab 4.3 · step 4, from the course's run*

| Case | Without the guard | With the guard |
| --- | --- | --- |
| new outage, known outage, record change, unknown account | pass | pass |
| restored 6 minutes ago | pass | pass |
| INC-0412: restored 140 minutes ago | fail | pass |

#### [day4#suite-new-bundle] A bundle without close_report changes exactly one case, as intended

*Stretch · the suite against a new bundle*

- The sandbox no longer allows `close_report`: closing goes to a person.
- Replayed suite: "restored 6 minutes ago" now fails, everything else passes.
- Update that case's expectation in the same change, with the reason.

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

#### [day4#runaway-session] The outage service answered "pending" and the ticket agent asked again 79 times

*14 October*

**80 calls · 0.169 SAR** one session with no limits, from the course's run

- Input tokens per call grew from 124 to 3,605: each call resends the conversation.
- The cost of a loop grows with the square of its length.
- For three days, the ticket agent's cost per resolved report rose about eightfold.

#### [day4#gateway-policy] Every model call passes the gateway, which checks steps, session spend and the day's budget

*Lab 4.4 · step 2*

```python
# file: Lab 4.4
def policy(state):
    if state["session_steps"] >= 12:      return "step limit"
    if state["session_spend"] >= 0.01:    return "session spend limit"
    if state["day_spend"] >= 2.90:        return "daily budget"   # 90 SAR / 31 days
```

The same runaway session: stopped by the gateway after 12 calls, 0.0056 SAR.

#### [day4#kill-switch] After two sessions hit the step limit, one switch stopped the version

*Lab 4.4 · step 3, from the course's run*

- S-4411: stopped: step limit, 12 calls
- S-4412: stopped: step limit, 12 calls
- kill switch: ticket-agent-2026.10.2, by MLOps platform lead
- S-4413 to S-4416: refused before the first call

24 model calls instead of 72: the switch saved 48.

#### [day4#sessions-kept] Stopping the agent must not drop the customers it was serving

*Lab 4.4 · step 4*

- Every session is in the store with its messages and status.
- Six stopped sessions go to customer care with the account, steps, spend and last tool result.
- The same sessions can be replayed for the post-incident note.

**6 of 6** stopped sessions handed over, none lost

#### [day4#litellm-budgets] LiteLLM puts budgets on keys, users and teams; one key per version makes the switch a deletion

*Stretch · the same limits in a proxy*

```json
// file: POST /key/generate
{"models": ["steady"], "max_budget": 2.9, "budget_duration": "1d",
 "metadata": {"agent": "ticket-agent", "version": "ticket-agent-2026.10.2"}}
```

Budgets need the proxy's database (PostgreSQL); rate limits answer HTTP 429. Per-session step limits stay in the harness and the gateway policy.

#### [day4#agent-runbook] A runbook says how to detect, who decides, how to roll back and how to stop

*Runbooks · recap from AE-205, now for three systems*

| System | Detect | Decide | Roll back | Stop |
| --- | --- | --- | --- | --- |
| Classifier | contract, drift and output alerts, regional AUC | Model owner | move the champion alias back | pause the retraining trigger |
| Crew assistant | canary, mix check, release spans | MLOps lead, with field operations | abort the rollout, redeploy the last digest | pin the previous release |
| Ticket agent | gateway stops, spend per resolved report | MLOps lead or duty engineer | release the previous bundle | kill switch for the version, then the handover |

> **Written before the incident.** Each cell names a signal or a command from this week's labs. The capstone's runbook has this shape.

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

#### [day4#day-4-recap] A bundle you can name, a run that survives a crash, an incident you can replay, an agent you can stop

*Day 4 recap*

- **Bundle.** four files, one version
- **Durable.** checkpoint and key
- **Replay.** guard and case
- **Stop.** limits, switch, handover

#### [day4#capstone-kickoff] A release week at the distributor: each event stopped, shipped or rolled back on evidence

*Capstone kickoff*

- **Monday and Tuesday.** The scheduled retrain meets the corrupt September batch, then the corrected re-delivery: valid, and does it pass the gate?
- **Wednesday.** The provider updates the crew assistant's model: gate, canary, ship or roll back.
- **Thursday.** A ticket-agent incident: replay, fix, add the case, keep the sessions.

The events, their data and a starter are in `labs/capstone/`. Submit a public repository with the pipeline logs, the release log, the runbook and timestamped traces.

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
- **Next Academy course:** AE-404 Harness Engineering for Long-Running and Multi-Agent Systems

#### [capstone#thanks] Thank you

*SDAIA Academy*

Operating Machine Learning and Language Model Systems

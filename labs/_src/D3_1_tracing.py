# %% [markdown]
# # Lab 3.1 · Traces that name the release
#
# Day 3 · Session 1 (Traces that name the release) · 25 min.
#
# The field crews say the crew assistant has become slow since September, and everyone blames the model. The crew assistant is a release unit:
# a prompt, a model, an index, tools and a runtime configuration. A trace that names each part of the release that
# served it lets you attribute a change in behaviour to the part that changed. You instrument the crew assistant with the GenAI
# semantic conventions, put the release unit on the root span, compare production's traces with the release record,
# and ship the fix as a configuration release.
#
# **Reference state.** `assistant.py` (the assistant, unchanged), the production release
# `data/assistant/releases/champion.json`, and the configuration production actually runs with. Spans go to an in-memory
# exporter, so nothing leaves the laptop.
#
# **Tasks**
# - [ ] 1 · A tracer with an in-memory exporter (3')
# - [ ] 2 · GenAI spans for retrieval, model and tool (6')
# - [ ] 3 · The release unit on the root span (5')
# - [ ] 4 · Production's traces against the release record (7')
# - [ ] 5 · Restore the configuration and log it as a release (4')
# - [ ] ✱ Stretch · Redact phone numbers and account numbers in span attributes

# %%
import os, sys, subprocess
from pathlib import Path

IN_COLAB = "google.colab" in sys.modules
if IN_COLAB:
    REPO_URL = "https://github.com/SDAIAAcademy/ae-305.git"
    if not Path("/content/ae-305").exists():
        subprocess.run(["git", "clone", "-q", REPO_URL, "/content/ae-305"], check=True)
    os.chdir("/content/ae-305/labs")
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-r", "requirements-colab.txt"], check=True)
else:
    while not Path("_tools").exists() and Path.cwd() != Path.cwd().parent:
        os.chdir("..")  # solutions/ notebooks run from labs/
sys.path.insert(0, os.getcwd())

import opskit as K
print("quick mode:", K.QUICK)

# %%
import json
import statistics

import pandas as pd
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
from opentelemetry.trace import Status, StatusCode

import assistant

OUT = K.lab_dir("D3_1")
RELEASE = assistant.load_release("champion")
PRODUCTION_CACHE_INDEX = False  # what production runs with today (set during an incident in September)
QUESTIONS = [json.loads(l)["question"] for l in (K.DATA / "eval" / "assistant_eval.jsonl").read_text(encoding="utf-8").splitlines()]
QUESTIONS = QUESTIONS[:8] + QUESTIONS[22:24]  # eight manual questions and the two tool questions
print(len(QUESTIONS), "crew questions, release", RELEASE["release"])

# %% [markdown]
# ## 1 · A tracer with an in-memory exporter (3')
#
# A **tracer provider** creates spans and hands each finished span to its span processors; an **exporter** sends
# them somewhere. In production the exporter sends them over OTLP to a collector (Jaeger, Tempo, Langfuse, Phoenix
# and others accept it). Here an in-memory exporter keeps them in a list.
#
# ✏️ **Exercise** · Create `exporter` (an `InMemorySpanExporter`), a `TracerProvider` with a `SimpleSpanProcessor`
# on that exporter, and `tracer = provider.get_tracer("ops.assistant")`.

# %%
try:
    # BEGIN SOLUTION
    exporter = InMemorySpanExporter()
    provider = TracerProvider()
    provider.add_span_processor(SimpleSpanProcessor(exporter))
    tracer = provider.get_tracer("ops.assistant")
    # END SOLUTION
except NotImplementedError:  # safety net
    exporter = InMemorySpanExporter()
    provider = TracerProvider()
    provider.add_span_processor(SimpleSpanProcessor(exporter))
    tracer = provider.get_tracer("ops.assistant")
with tracer.start_as_current_span("hello"):
    pass
print([s.name for s in exporter.get_finished_spans()])
exporter.clear()

# %% [markdown]
# ## 2 · GenAI spans for retrieval, model and tool (6')
#
# The OpenTelemetry GenAI semantic conventions (status: Development, so names can still change) name most spans
# `"{operation} {target}"`, a retrieval span just `retrieval`, and describe each with `gen_ai.*` attributes. The
# operations the crew assistant uses (`ops.*` attributes are the distributor's own):
#
# | Step | Span name | Attributes |
# |---|---|---|
# | the whole request | `invoke_agent crew-assistant` | `gen_ai.operation.name`, `gen_ai.agent.name`, and the release unit (step 3) |
# | retrieval | `retrieval` | `gen_ai.operation.name`, `gen_ai.retrieval.top_k`, `ops.index`, `ops.hits` |
# | each model call | `chat {model}` | `gen_ai.operation.name`, `gen_ai.request.model`, `gen_ai.response.model`, `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` |
# | each tool call | `execute_tool {name}` | `gen_ai.operation.name`, `gen_ai.tool.name`, and an error status when the tool returns an error |
#
# The question and the answer are **not** attributes: they can hold personal data (the stretch adds the question
# redacted).
#
# The chat span records both the model the release asked for and the model that answered: a provider that moves an
# alias to a new snapshot (Lab 1.1) shows up there first.
#
# ✏️ **Exercise** · Complete `TracedAssistant`, a subclass of `assistant.Assistant` whose four methods open the spans above
# around the parent's method (`super().retrieve(...)` and so on). The root span calls `release_attributes(self)`,
# which step 3 completes.

# %%
def release_attributes(bot) -> dict:  # step 3 replaces this
    return {"ops.release": bot.release["release"]}


class TracedAssistant(assistant.Assistant):
    def answer(self, question: str) -> dict:
        # BEGIN SOLUTION
        with tracer.start_as_current_span("invoke_agent crew-assistant") as span:
            span.set_attribute("gen_ai.operation.name", "invoke_agent")
            span.set_attribute("gen_ai.agent.name", "crew-assistant")
            span.set_attributes(release_attributes(self))
            return super().answer(question)
        # END SOLUTION

    def retrieve(self, question: str) -> list[dict]:
        # BEGIN SOLUTION
        with tracer.start_as_current_span("retrieval") as span:
            span.set_attribute("gen_ai.operation.name", "retrieval")
            span.set_attribute("gen_ai.retrieval.top_k", self.release["retrieval"]["k"])
            span.set_attribute("ops.index", self.release["index"])
            hits = super().retrieve(question)
            span.set_attribute("ops.hits", [h["ref"] for h in hits])
            return hits
        # END SOLUTION

    def call_model(self, messages: list[dict]) -> dict:
        # BEGIN SOLUTION
        with tracer.start_as_current_span(f"chat {self.release['model']}") as span:
            span.set_attribute("gen_ai.operation.name", "chat")
            span.set_attribute("gen_ai.request.model", self.release["model"])
            reply = super().call_model(messages)
            span.set_attribute("gen_ai.response.model", reply["model"])
            span.set_attribute("gen_ai.usage.input_tokens", reply["usage"]["input_tokens"])
            span.set_attribute("gen_ai.usage.output_tokens", reply["usage"]["output_tokens"])
            return reply
        # END SOLUTION

    def run_tool(self, name: str, args: dict) -> dict:
        # BEGIN SOLUTION
        with tracer.start_as_current_span(f"execute_tool {name}") as span:
            span.set_attribute("gen_ai.operation.name", "execute_tool")
            span.set_attribute("gen_ai.tool.name", name)
            result = super().run_tool(name, args)
            if "error" in result:
                span.set_status(Status(StatusCode.ERROR, result["error"]))
            return result
        # END SOLUTION


class ReferenceTracedAssistant(assistant.Assistant):  # safety net: the reference spans
    def _span(self, name, op, **attrs):
        span = tracer.start_as_current_span(name, attributes={"gen_ai.operation.name": op, **attrs})
        return span

    def answer(self, question):
        with self._span("invoke_agent crew-assistant", "invoke_agent", **{"gen_ai.agent.name": "crew-assistant", **release_attributes(self)}):
            return super().answer(question)

    def retrieve(self, question):
        with self._span("retrieval", "retrieval", **{"gen_ai.retrieval.top_k": self.release["retrieval"]["k"],
                                                     "ops.index": self.release["index"]}):
            return super().retrieve(question)

    def call_model(self, messages):
        with self._span(f"chat {self.release['model']}", "chat", **{"gen_ai.request.model": self.release["model"]}) as s:
            reply = super().call_model(messages)
            s.set_attribute("gen_ai.response.model", reply["model"])
            s.set_attribute("gen_ai.usage.input_tokens", reply["usage"]["input_tokens"])
            s.set_attribute("gen_ai.usage.output_tokens", reply["usage"]["output_tokens"])
            return reply

    def run_tool(self, name, args):
        with self._span(f"execute_tool {name}", "execute_tool", **{"gen_ai.tool.name": name}):
            return super().run_tool(name, args)


def make_bot(cache_index: bool):
    bot = TracedAssistant(RELEASE, cache_index=cache_index)
    try:
        bot.answer("probe")
    except NotImplementedError:
        bot = ReferenceTracedAssistant(RELEASE, cache_index=cache_index)
    exporter.clear()
    return bot


bot = make_bot(cache_index=PRODUCTION_CACHE_INDEX)  # the production configuration
bot.answer(QUESTIONS[-2])
for s in exporter.get_finished_spans():
    print(f"{s.name:28} parent={s.parent.span_id % 10000 if s.parent else '-':>5}  {(s.end_time - s.start_time) / 1e6:7.1f} ms  "
          + ", ".join(f"{k}={v}" for k, v in s.attributes.items() if k != "gen_ai.operation.name"))
names = {s.name for s in exporter.get_finished_spans()}
assert {"invoke_agent crew-assistant", "retrieval", "execute_tool get_feeder_status"} <= names, names
exporter.clear()

# %% [markdown]
# ## 3 · The release unit on the root span (5')
#
# A release id alone is not enough: an operator can change a setting under the same id. The root span records a
# hash of each part, computed from what the running process actually loaded:
#
# | Attribute | From |
# |---|---|
# | `ops.release` | the release id |
# | `ops.prompt_sha256` | the prompt text the process loaded |
# | `ops.index_fingerprint` | the index sections (`Index.fingerprint()`) |
# | `ops.model` | the model the release asks for |
# | `ops.config_sha256` | the runtime settings: retrieval `k`, `temperature`, `cache_index` |
#
# ✏️ **Exercise** · Write `runtime_config(bot)` (a dict of the three settings) and `release_attributes(bot)`
# returning the five attributes. Use `K.short(K.sha256_bytes(...))` and `K.short(K.sha256_json(...))`;
# `INDEX_FP[version]` holds the fingerprint of each index version.

# %%
INDEX_FP = {v: assistant.fetch_index(v).fingerprint() for v in ("v3",)}

try:
    # BEGIN SOLUTION
    def runtime_config(bot) -> dict:
        return {"k": bot.release["retrieval"]["k"], "temperature": bot.release.get("temperature", 0),
                "cache_index": bot.cache_index}

    def release_attributes(bot) -> dict:
        return {"ops.release": bot.release["release"],
                "ops.prompt_sha256": K.short(K.sha256_bytes(bot.prompt.encode("utf-8"))),
                "ops.index_fingerprint": INDEX_FP[bot.release["index"]],
                "ops.model": bot.release["model"],
                "ops.config_sha256": K.short(K.sha256_json(runtime_config(bot)))}
    # END SOLUTION
except NotImplementedError:  # safety net
    pass


def reference_release_attributes(bot):
    cfg = {"k": bot.release["retrieval"]["k"], "temperature": bot.release.get("temperature", 0), "cache_index": bot.cache_index}
    return {"ops.release": bot.release["release"], "ops.prompt_sha256": K.short(K.sha256_bytes(bot.prompt.encode("utf-8"))),
            "ops.index_fingerprint": INDEX_FP[bot.release["index"]], "ops.model": bot.release["model"],
            "ops.config_sha256": K.short(K.sha256_json(cfg))}


if "ops.config_sha256" not in release_attributes(bot):  # safety net
    release_attributes = reference_release_attributes
exporter.clear()
bot.answer(QUESTIONS[0])
root = next(s for s in exporter.get_finished_spans() if s.name == "invoke_agent crew-assistant")
print({k: v for k, v in root.attributes.items() if k.startswith("ops.")})
K.check(len([k for k in root.attributes if k.startswith("ops.")]) == 5, "the root span names every part of the release")

# %% [markdown]
# ## 4 · Production's traces against the release record (7')
#
# The release pipeline recorded what was approved on 1 October (Labs 2.1 and 2.2): the cell below rebuilds that
# record with the release's own settings, `cache_index=True` included. Production has served ten crew questions with
# its current configuration.
#
# ✏️ **Exercise** · Write `compare(spans, record)` returning, for the root spans, each `ops.*` attribute whose
# value differs from the record, with the values seen in the traces. Then read the time breakdown (a supplied helper
# that adds up the time of each kind of span) to see which step the change slowed.

# %%
approved = assistant.Assistant(RELEASE, cache_index=True)
RECORD = reference_release_attributes(approved)
print("release record:", RECORD)


def run_ten(bot) -> list:
    exporter.clear()
    for q in QUESTIONS:
        bot.answer(q)
    return list(exporter.get_finished_spans())


def breakdown(spans) -> pd.DataFrame:
    df = pd.DataFrame([{"operation": s.attributes.get("gen_ai.operation.name"), "ms": (s.end_time - s.start_time) / 1e6} for s in spans])
    out = df.groupby("operation").ms.agg(spans="count", total_ms="sum", median_ms="median")
    out["share_of_request"] = out.total_ms / out.loc["invoke_agent", "total_ms"]
    return out.round(3).sort_values("total_ms", ascending=False)


def compare(spans, record: dict) -> dict:
    # BEGIN SOLUTION
    seen = {}
    for s in spans:
        if s.name != "invoke_agent crew-assistant":
            continue
        for k, v in s.attributes.items():
            if k.startswith("ops.") and record.get(k) != v:
                seen.setdefault(k, set()).add(v)
    return {k: {"record": record[k], "traces": sorted(v)} for k, v in seen.items()}
    # END SOLUTION


def reference_compare(spans, record):
    seen = {}
    for s in spans:
        if s.name == "invoke_agent crew-assistant":
            for k, v in s.attributes.items():
                if k.startswith("ops.") and record.get(k) != v:
                    seen.setdefault(k, set()).add(v)
    return {k: {"record": record[k], "traces": sorted(v)} for k, v in seen.items()}


spans_before = run_ten(bot)
try:
    differs = compare(spans_before, RECORD)
except NotImplementedError:  # safety net
    compare = reference_compare
    differs = compare(spans_before, RECORD)
print("differs from the record:", differs)
before = breakdown(spans_before)
print(before.to_string())
print("production runtime settings:", runtime_config(bot) if "runtime_config" in dir() else {"cache_index": bot.cache_index})
assert list(differs) == ["ops.config_sha256"]
assert before.drop(index="invoke_agent").share_of_request.idxmax() == "retrieval"
K.check(True, "same release id, prompt, index and model; the configuration differs, and retrieval is the slow step")

# %% [markdown]
# 🔍 The model was blamed, but the model, the prompt and the index all match the record. Only the configuration
# hash differs: `cache_index=False` reloads the index from object storage on every request. A setting changed in
# production without a release is still a release, just an unrecorded one.

# %% [markdown]
# ## 5 · Restore the configuration and log it as a release (4')
#
# ✏️ **Exercise** · Build the bot with `cache_index=True`, run the ten questions again, check that the traces now
# match the record, and write `artifacts/D3_1/config_release.json`: the change, the configuration hash before and
# after, the median request time before and after, and who approves (the release owner).

# %%
try:
    # BEGIN SOLUTION
    fixed = make_bot(cache_index=True)
    spans_after = run_ten(fixed)
    after = breakdown(spans_after)
    entry = {"release": RELEASE["release"], "kind": "configuration release",
             "change": "cache_index False to True (the setting the release was approved with)",
             "config_sha256": {"before": differs["ops.config_sha256"]["traces"][0], "after": RECORD["ops.config_sha256"]},
             "median_request_ms": {"before": float(before.loc["invoke_agent", "median_ms"]),
                                   "after": float(after.loc["invoke_agent", "median_ms"])},
             "approved_by": "the release owner"}
    # END SOLUTION
except NotImplementedError:  # safety net
    fixed = make_bot(cache_index=True)
    spans_after = run_ten(fixed)
    after = breakdown(spans_after)
    entry = {"kind": "configuration release", "median_request_ms": {"before": float(before.loc["invoke_agent", "median_ms"]),
                                                                    "after": float(after.loc["invoke_agent", "median_ms"])}}
print(after.to_string())
K.write_json(OUT / "config_release.json", entry)
print(json.dumps(entry, indent=1))
assert compare(spans_after, RECORD) == {}
assert entry["median_request_ms"]["after"] < entry["median_request_ms"]["before"] / 2
K.check(True, f"traces match the record; median request {entry['median_request_ms']['before']:.0f} ms -> "
              f"{entry['median_request_ms']['after']:.0f} ms")

# %% [markdown]
# 🔍 With the stand-in model a call takes about 80 ms; a free hosted model takes seconds. The configuration hash
# would still point to the same part of the release: attribution does not depend on which step is slowest.

# %% [markdown]
# ## ✱ Stretch · Redact before recording
#
# Reviewers want the crew's question on the root span. Questions sometimes hold a customer's phone number, account
# number or national ID. Write `redact(text)` replacing Saudi mobile numbers (`05` and eight digits), account
# numbers (`ACC-` and eight digits) and ten-digit national IDs (starting with 1 or 2) with `[phone]`, `[account]`
# and `[national-id]`, and record `ops.question` redacted.

# %%
import re

try:
    # BEGIN SOLUTION
    PATTERNS = [(re.compile(r"\b05\d{8}\b"), "[phone]"), (re.compile(r"\bACC-\d{8}\b"), "[account]"),
                (re.compile(r"\b[12]\d{9}\b"), "[national-id]")]

    def redact(text: str) -> str:
        for rx, label in PATTERNS:
            text = rx.sub(label, text)
        return text

    q = "Outage on F-0213; customer called from 0551234567 about account ACC-40005754, ID 1098765432."
    exporter.clear()
    with tracer.start_as_current_span("invoke_agent crew-assistant") as span:
        span.set_attribute("ops.question", redact(q))
    print(exporter.get_finished_spans()[0].attributes["ops.question"])
    # END SOLUTION
except NotImplementedError:
    print("stretch not done")

# %% [markdown]
# ## Checkpoint
#
# 1. The traces carry the same release id as the record. Why was that not enough to clear the release?
#    <details><summary>Answer</summary>A setting changed in production under the same id. Only the hash of each
#    part, computed from what the process loaded, shows which part differs.</details>
# 2. Tomorrow the chat spans show `gen_ai.response.model` different from `gen_ai.request.model`, and everything else
#    matches the record. What changed, and who owns it?
#    <details><summary>Answer</summary>The provider moved the model alias to a new snapshot (Lab 1.1). The release
#    owner pins the snapshot or runs the change through the gate and a canary.</details>
# 3. Why put the question in a span attribute only after redaction, and never the full prompt by default?
#    <details><summary>Answer</summary>Traces are copied to a collector and kept for weeks by people outside the
#    team; personal data in them is collected and stored without a purpose, and the Personal Data
#    Protection Law (PDPL) requires one.</details>
#
# ## Carry forward
#
# `TracedAssistant` and `artifacts/D3_1/config_release.json` go into the capstone's runbook: the release unit on every
# trace, and a configuration change logged as a release. Day 4 reads the ticket agent's recorded trace in the same shape.

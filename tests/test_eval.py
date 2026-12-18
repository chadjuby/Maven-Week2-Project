import csv
from pathlib import Path

import pytest
import yaml

from eval import run_eval as ev
from rag import graph_store, prompts
from rag.llm import FlowError
from tests.fakes import FakeLLM

G = graph_store.load_graph()
ROOT = Path(__file__).resolve().parent.parent
META = {"llm_model": "chat-m", "embed_model": "embed-m"}


def q(**kw):
    base = {"id": "x1", "category": "graph", "question": "Q?", "expected_answer": "A",
            "key_facts": ["Kafka", "Maya Chen"], "expected_sources": ["a.md"], "expected_winner": "graph"}
    base.update(kw)
    return base


def vresult(answer="Kafka and Maya Chen [a.md#S].", refused=False, source="a.md", latency=1.0):
    return {"answer": answer, "refused": refused, "citations": [] if refused else ["a.md#S"],
            "unverified_citations": [], "latency": latency,
            "retrieved": {"passages": [{"citation": f"{source}#S", "text": "passage"}]}}


def gresult(answer="Kafka and Maya Chen [Kafka].", refused=False, ids=("tool_kafka", "maya_chen"), latency=2.0):
    sub = graph_store.expand(G, list(ids)) if ids else None
    return {"answer": answer, "refused": refused, "citations": [] if refused else ["Kafka"],
            "unverified_citations": [], "latency": latency,
            "retrieved": {"linked_ids": list(ids), "context": "A -R-> B", "subgraph": sub}}


# ---------- scoring ----------

def test_recall_is_case_insensitive_and_computed_correctly():
    assert ev.key_fact_recall("KAFKA and maya chen", ["Kafka", "Maya Chen"]) == 1.0
    assert ev.key_fact_recall("only kafka", ["Kafka", "Maya Chen"]) == 0.5
    assert ev.key_fact_recall("nothing", ["Kafka", "Maya Chen"]) == 0.0
    assert ev.key_fact_recall("anything", []) == 1.0


def test_correct_requires_full_recall():
    row = ev.score_row(q(), "vector", {"result": vresult("only Kafka")}, G, FakeLLM({}), META)
    assert row["recall"] == "0.50" and row["correct_auto"] == "no" and row["correct"] == "no"
    row = ev.score_row(q(), "vector", {"result": vresult()}, G, FakeLLM({prompts.JUDGE_SYSTEM: '{"faithful":"yes","reason":"ok"}'}), META)
    assert row["correct"] == "yes"


def test_manual_values_override_and_blank_is_ignored():
    assert ev.effective("no", "yes") == "yes"
    assert ev.effective("yes", "NO") == "no"
    assert ev.effective("yes", "") == "yes"
    assert ev.effective("yes", "maybe") == "yes"
    row = {"correct_auto": "no", "manual_correct": "yes", "faithful_auto": "yes", "manual_faithful": ""}
    ev.apply_manual(row)
    assert row["correct"] == "yes" and row["faithful"] == "yes"


# ---------- retrieval hit ----------

def test_vector_hit_checks_top_passages_against_expected_sources():
    assert ev.vector_hit(["a.md"], [{"citation": "a.md#S"}, {"citation": "b.md#T"}]) == "yes"
    assert ev.vector_hit(["z.md"], [{"citation": "a.md#S"}]) == "no"
    assert ev.vector_hit([], [{"citation": "a.md#S"}]) == "n/a"


def test_fact_nodes_resolve_names_aliases_and_adr_ids():
    assert ev.fact_nodes(G, "Kafka") == ["tool_kafka"]
    assert ev.fact_nodes(G, "postgres") == ["tool_postgres"]
    assert ev.fact_nodes(G, "ADR-012") == ["adr_012"]
    assert ev.fact_nodes(G, "transaction") == []


def test_graph_hit_needs_every_node_fact_and_ignores_non_node_facts():
    sub = graph_store.expand(G, ["inc_0314"], hops=2)
    assert ev.graph_hit(G, ["Kafka", "transaction"], sub) == "yes"
    assert ev.graph_hit(G, ["Kafka", "Vanta"], sub) == "no"
    assert ev.graph_hit(G, ["transaction", "SQL"], sub) == "n/a"
    assert ev.graph_hit(G, ["Kafka"], None) == "no"


# ---------- judge ----------

def test_judge_parsing():
    assert ev.parse_judge('{"faithful": "yes", "reason": "supported"}') == ("yes", "supported")
    assert ev.parse_judge('```json\n{"faithful": "No", "reason": "invented"}\n```') == ("no", "invented")
    assert ev.parse_judge("Looks fine to me")[0] == "no"
    assert ev.parse_judge('{"faithful": "maybe"}')[0] == "no"
    assert ev.parse_judge("")[0] == "no"


def test_refusals_are_not_judged():
    llm = FakeLLM({})  # any call fails the test
    row = ev.score_row(q(), "vector", {"result": vresult("I couldn't find this.", refused=True)}, G, llm, META)
    assert row["faithful"] == "n/a" and row["refused"] == "yes" and not llm.calls


def test_judge_sees_the_retrieved_context_and_answer():
    llm = FakeLLM({prompts.JUDGE_SYSTEM: '{"faithful":"yes","reason":"ok"}'})
    row = ev.score_row(q(), "graph", {"result": gresult()}, G, llm, META)
    human = llm.calls[0][1]
    assert "A -R-> B" in human and "Kafka and Maya Chen" in human
    assert row["faithful"] == "yes" and row["retrieval_hit"] == "yes"


def test_judge_failure_is_recorded_not_raised():
    class APITimeoutError(Exception):
        pass

    llm = FakeLLM({prompts.JUDGE_SYSTEM: APITimeoutError("slow")})
    row = ev.score_row(q(), "vector", {"result": vresult()}, G, llm, META)
    assert row["faithful"] == "n/a" and "timed out" in row["faithful_reason"]


# ---------- winners ----------

def w(correct, recall):
    return {"correct": correct, "recall": recall}


def test_winner_rule():
    assert ev.decide_winner(w("yes", "1.00"), w("no", "0.50")) == "vector"
    assert ev.decide_winner(w("no", "0.50"), w("yes", "1.00")) == "graph"
    assert ev.decide_winner(w("yes", "1.00"), w("yes", "1.00")) == "tie"
    assert ev.decide_winner(w("no", "0.67"), w("no", "0.33")) == "vector"
    assert ev.decide_winner(w("no", "0.00"), w("no", "0.50")) == "graph"
    assert ev.decide_winner(w("no", "0.00"), w("no", "0.00")) == "neither"


def test_manual_correct_changes_the_winner():
    qs = [q(expected_winner="tie")]
    llm = FakeLLM({prompts.JUDGE_SYSTEM: '{"faithful":"yes","reason":"ok"}'})
    rows = [ev.score_row(qs[0], "vector", {"result": vresult("only Kafka")}, G, llm, META),
            ev.score_row(qs[0], "graph", {"result": gresult()}, G, llm, META)]
    assert ev.winners(rows, qs)[0]["winner"] == "graph"
    rows[0]["manual_correct"] = "yes"
    ev.apply_manual(rows[0])
    assert ev.winners(rows, qs)[0]["winner"] == "tie" and ev.winners(rows, qs)[0]["match"]


# ---------- runner ----------

class Flow:
    def __init__(self, result=None, exc=None):
        self.result, self.exc = result, exc

    def run(self, question):
        if self.exc:
            raise self.exc
        return self.result


def test_a_flow_error_does_not_stop_the_run():
    qs = [q(id="a"), q(id="b")]
    flows = {"vector": Flow(exc=FlowError("The model timed out.")), "graph": Flow(gresult())}
    llm = FakeLLM({prompts.JUDGE_SYSTEM: '{"faithful":"yes","reason":"ok"}'})
    rows = ev.evaluate(qs, flows, G, llm, META, log=lambda *_: None)
    assert len(rows) == 4
    bad = [r for r in rows if r["system"] == "vector"]
    assert all(r["error"] == "The model timed out." and r["correct"] == "no" and r["faithful"] == "n/a" for r in bad)
    assert all(r["error"] == "" for r in rows if r["system"] == "graph")


def test_unexpected_flow_exception_is_readable_not_a_traceback():
    flows = {"vector": Flow(exc=KeyError("secret sk-1")), "graph": Flow(gresult())}
    llm = FakeLLM({prompts.JUDGE_SYSTEM: '{"faithful":"yes","reason":"ok"}'})
    rows = ev.evaluate([q()], flows, G, llm, META, log=lambda *_: None)
    err = rows[0]["error"]
    assert "KeyError" in err and "sk-1" not in err


# ---------- summary and report ----------

def sample_rows():
    qs = [q(id="g1", category="graph"), q(id="v1", category="vector", expected_winner="vector"),
          q(id="b1", category="both", expected_winner="tie")]
    llm = FakeLLM({prompts.JUDGE_SYSTEM: '{"faithful":"yes","reason":"ok"}'})
    flows = {"vector": Flow(vresult(latency=1.0)), "graph": Flow(gresult(latency=4.0))}
    return qs, ev.evaluate(qs, flows, G, llm, META, log=lambda *_: None)


def test_summary_statistics():
    qs, rows = sample_rows()
    rows[0]["latency"] = "2.00"  # vector g1
    rows[2]["latency"] = "6.00"  # vector v1
    s = ev.summarize(rows)
    v = s[("vector", "all")]
    assert v["n"] == 3 and v["accuracy"] == "100% (3/3)" and v["faithfulness"] == "100% (3/3)"
    assert v["median_latency"] == 2.0 and v["max_latency"] == 6.0
    assert s[("graph", "graph")]["n"] == 1


def test_summary_excludes_refusals_and_na_from_rates():
    qs = [q(id="a"), q(id="b")]
    llm = FakeLLM({prompts.JUDGE_SYSTEM: '{"faithful":"no","reason":"invented"}'})
    flows = {"vector": Flow(vresult()), "graph": Flow(gresult("I couldn't find this.", refused=True, ids=()))}
    rows = ev.evaluate(qs, flows, G, llm, META, log=lambda *_: None)
    s = ev.summarize(rows)
    assert s[("vector", "all")]["faithfulness"] == "0% (0/2)"
    assert s[("graph", "all")]["faithfulness"] == "n/a"
    assert s[("graph", "all")]["refusals"] == 2


def test_report_has_required_sections_and_marks_manual_values():
    qs, rows = sample_rows()
    rows[0]["manual_correct"] = "no"
    ev.apply_manual(rows[0])
    md = ev.render_md(rows, qs)
    for heading in ("## Summary", "## Targets", "## Winner per question", "## Per question"):
        assert heading in md
    assert "Accuracy" in md and "Faithfulness" in md and "Retrieval hit" in md and "Median s" in md
    assert "no (manual)" in md
    assert "same chat model" in md


def test_csv_round_trip_keeps_manual_edits(tmp_path):
    qs, rows = sample_rows()
    paths = ev.write_outputs(rows, qs, tmp_path, "v1")
    assert {p.name for p in paths} == {"results.csv", "results.md", "results_v1.csv", "results_v1.md"}
    # edit by hand, then rebuild the report without any model
    with open(tmp_path / "results.csv", newline="") as f:
        data = list(csv.DictReader(f))
    data[0]["manual_correct"] = "no"
    ev.write_csv(data, tmp_path / "results.csv")
    assert ev.main(["--report-only", "--out-dir", str(tmp_path)]) == 0
    assert "no (manual)" in (tmp_path / "results.md").read_text()


def test_report_only_without_a_results_file_is_a_readable_error(tmp_path, capsys):
    assert ev.main(["--report-only", "--out-dir", str(tmp_path)]) == 1
    assert "Run the evaluation first" in capsys.readouterr().err


# ---------- the questions file ----------

def test_questions_file_shape_and_sources_exist():
    qs = ev.load_questions()
    assert len(qs) == 10
    counts = {c: sum(1 for x in qs if x["category"] == c) for c in ("graph", "vector", "both")}
    assert counts == {"graph": 4, "vector": 3, "both": 3}
    for x in qs:
        assert x["key_facts"] and x["expected_winner"] in ("graph", "vector", "tie")
        assert x["expected_sources"]
        for name in x["expected_sources"]:
            assert (ROOT / "corpus" / "docs" / name).exists(), (x["id"], name)


def test_write_outputs_creates_a_missing_output_folder(tmp_path):
    qs, rows = sample_rows()
    out = tmp_path / "new" / "folder"
    paths = ev.write_outputs(rows, qs, out, None)
    assert all(p.exists() for p in paths)


def test_heldout_questions_parse_and_their_sources_exist():
    root = Path(__file__).resolve().parent.parent
    qs = yaml.safe_load((root / "eval" / "heldout.yaml").read_text())
    assert [q["id"] for q in qs] == ["h1", "h2", "h3", "h4"]
    for q in qs:
        assert q["key_facts"] and q["expected_winner"]
        for name in q["expected_sources"]:
            assert (root / "corpus" / "docs" / name).exists(), name

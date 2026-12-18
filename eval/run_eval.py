"""Send every question through both systems and score the answers.

Run: uv run python -m eval.run_eval [--label v1] [--report-only]
"""

import argparse
import csv
import json
import re
import statistics
import sys
from datetime import datetime
from pathlib import Path

import yaml

from rag import graph_store, prompts
from rag.config import ConfigError, load_settings
from rag.llm import FlowError, call_llm
from rag.retrieval import IndexProblem

EVAL_DIR = Path(__file__).resolve().parent
QUESTIONS_PATH = EVAL_DIR / "questions.yaml"
SYSTEMS = ("vector", "graph")
GROUPS = ("graph", "vector", "both")
NA = "n/a"
FAITHFUL_TARGET = 0.90
LATENCY_TARGET = 30.0

CSV_COLUMNS = [
    "id", "category", "system", "question", "answer", "citations", "unverified_citations",
    "refused", "recall", "correct_auto", "manual_correct", "correct",
    "faithful_auto", "faithful_reason", "manual_faithful", "faithful",
    "retrieval_hit", "latency", "error", "llm_model", "embed_model",
]


# ---------- scoring ----------

def load_questions(path: Path = QUESTIONS_PATH) -> list[dict]:
    return yaml.safe_load(Path(path).read_text())


def key_fact_recall(answer: str, key_facts: list[str]) -> float:
    """Share of key facts present in the answer, case-insensitive."""
    if not key_facts:
        return 1.0
    text = answer.lower()
    return sum(1 for f in key_facts if f.lower() in text) / len(key_facts)


def effective(auto: str, manual: str) -> str:
    """The hand-set value when there is one, otherwise the automatic one."""
    manual = (manual or "").strip().lower()
    return manual if manual in ("yes", "no") else auto


def yes_no(flag: bool) -> str:
    return "yes" if flag else "no"


def fact_nodes(graph, fact: str) -> list[str]:
    """Non-document nodes whose name, alias or decision id equals the key fact."""
    wanted = fact.strip().lower()
    found = []
    for node_id, attrs in graph.nodes(data=True):
        if attrs["type"] == graph_store.DOCUMENT:
            continue
        names = [attrs["name"], *attrs.get("aliases", [])]
        if attrs["type"] == "Decision":
            names.append(attrs["name"].split(":")[0])
        if any(wanted == n.lower() for n in names):
            found.append(node_id)
    return found


def graph_hit(graph, key_facts: list[str], subgraph) -> str:
    """yes if every key fact that is a node is in the subgraph; n/a if no key fact is a node."""
    needed = [ids for ids in (fact_nodes(graph, f) for f in key_facts) if ids]
    if not needed:
        return NA
    present = set(subgraph.nodes) if subgraph is not None else set()
    return yes_no(all(any(i in present for i in ids) for ids in needed))


def vector_hit(expected_sources: list[str], passages: list[dict]) -> str:
    if not expected_sources:
        return NA
    got = {p["citation"].split("#")[0] for p in passages}
    return yes_no(bool(got & set(expected_sources)))


def parse_judge(reply: str) -> tuple[str, str]:
    """(yes/no, reason) from the judge's JSON. Anything unparseable counts as no."""
    match = re.search(r"\{.*\}", reply, flags=re.DOTALL)
    try:
        data = json.loads(match.group(0)) if match else {}
        verdict = str(data.get("faithful", "")).strip().lower().rstrip(".")
        reason = str(data.get("reason", "")).strip()
    except (json.JSONDecodeError, AttributeError):
        verdict, reason = "", ""
    if verdict == "yes":
        return "yes", reason
    return "no", reason or "Judge reply could not be parsed, counted as unfaithful."


def judge_faithfulness(llm, answer: str, context: str) -> tuple[str, str]:
    reply = call_llm(llm, prompts.JUDGE_SYSTEM, prompts.JUDGE_HUMAN.format(context=context, answer=answer))
    return parse_judge(reply)


def decide_winner(vector_row: dict, graph_row: dict) -> str:
    """vector | graph | tie | neither. Correct beats incorrect; if both are incorrect, more recall wins."""
    vc, gc = vector_row["correct"] == "yes", graph_row["correct"] == "yes"
    if vc != gc:
        return "vector" if vc else "graph"
    if vc and gc:
        return "tie"
    vr, gr = float(vector_row["recall"]), float(graph_row["recall"])
    if vr != gr:
        return "vector" if vr > gr else "graph"
    return "neither"


# ---------- running ----------

def context_of(system: str, result: dict) -> str:
    if system == "vector":
        return "\n\n".join(f"[{p['citation']}]\n{p['text']}" for p in result["retrieved"]["passages"])
    return result["retrieved"]["context"]


def score_row(q: dict, system: str, out: dict, graph, llm, meta: dict) -> dict:
    row = {c: "" for c in CSV_COLUMNS}
    row.update(id=q["id"], category=q["category"], system=system, question=q["question"], **meta)
    if "error" in out:
        row.update(
            answer="", refused="no", recall="0.00", correct_auto="no", correct="no",
            faithful_auto=NA, faithful=NA, retrieval_hit=NA, error=out["error"],
        )
        return row
    r = out["result"]
    recall = key_fact_recall(r["answer"], q["key_facts"])
    row.update(
        answer=r["answer"],
        citations="; ".join(r["citations"]),
        unverified_citations="; ".join(r["unverified_citations"]),
        refused=yes_no(r["refused"]),
        recall=f"{recall:.2f}",
        correct_auto=yes_no(recall == 1.0),
        latency=f"{r['latency']:.2f}",
    )
    if system == "vector":
        row["retrieval_hit"] = vector_hit(q.get("expected_sources", []), r["retrieved"]["passages"])
    else:
        row["retrieval_hit"] = graph_hit(graph, q["key_facts"], r["retrieved"]["subgraph"])
    if r["refused"]:
        row.update(faithful_auto=NA, faithful_reason="Refused: no claims to check.")
    else:
        try:
            verdict, reason = judge_faithfulness(llm, r["answer"], context_of(system, r))
            row.update(faithful_auto=verdict, faithful_reason=reason)
        except FlowError as exc:
            row.update(faithful_auto=NA, faithful_reason=f"Judge failed: {exc}")
    apply_manual(row)
    return row


def apply_manual(row: dict) -> None:
    """Fill the effective `correct` and `faithful` columns from automatic and manual values."""
    row["correct"] = effective(row["correct_auto"], row.get("manual_correct", ""))
    row["faithful"] = effective(row["faithful_auto"], row.get("manual_faithful", ""))


def evaluate(questions, flows: dict, graph, llm, meta: dict, log=print) -> list[dict]:
    """Run every question through both flows, one at a time so latency is not distorted."""
    rows = []
    for q in questions:
        for system in SYSTEMS:
            try:
                out = {"result": flows[system].run(q["question"])}
            except Exception as exc:
                from rag.runtime import readable_error

                out = {"error": readable_error(exc)}
            row = score_row(q, system, out, graph, llm, meta)
            rows.append(row)
            log(f"{q['id']:>3} {system:<6} correct={row['correct']:<3} recall={row['recall']} "
                f"faithful={row['faithful']:<3} refused={row['refused']:<3} hit={row['retrieval_hit']:<3} "
                f"{row['latency'] or '-':>6}s {row['error']}")
    return rows


# ---------- summary ----------

def _rate(values: list[str]) -> str:
    counted = [v for v in values if v in ("yes", "no")]
    if not counted:
        return NA
    return f"{sum(v == 'yes' for v in counted) / len(counted):.0%} ({sum(v == 'yes' for v in counted)}/{len(counted)})"


def summarize(rows: list[dict]) -> dict:
    """Per system and group: accuracy, faithfulness, retrieval hit rate, refusals, latency."""
    out: dict = {}
    for system in SYSTEMS:
        for group in (*GROUPS, "all"):
            sel = [r for r in rows if r["system"] == system and (group == "all" or r["category"] == group)]
            if not sel:
                continue
            lat = [float(r["latency"]) for r in sel if r["latency"]]
            out[(system, group)] = {
                "n": len(sel),
                "accuracy": _rate([r["correct"] for r in sel]),
                "faithfulness": _rate([r["faithful"] for r in sel]),
                "answered": sum(r["refused"] == "no" and not r["error"] for r in sel),
                "retrieval_hit": _rate([r["retrieval_hit"] for r in sel]),
                "refusals": sum(r["refused"] == "yes" for r in sel),
                "errors": sum(bool(r["error"]) for r in sel),
                "median_latency": statistics.median(lat) if lat else None,
                "max_latency": max(lat) if lat else None,
            }
    return out


def winners(rows: list[dict], questions: list[dict]) -> list[dict]:
    by = {(r["id"], r["system"]): r for r in rows}
    result = []
    for q in questions:
        v, g = by.get((q["id"], "vector")), by.get((q["id"], "graph"))
        if not v or not g:
            continue
        won = decide_winner(v, g)
        result.append({"id": q["id"], "category": q["category"], "winner": won,
                       "expected": q["expected_winner"], "match": won == q["expected_winner"]})
    return result


# ---------- report ----------

def _fmt(x) -> str:
    return "-" if x is None else f"{x:.1f}"


def _mark(row: dict, col: str) -> str:
    manual = (row.get(f"manual_{col}") or "").strip().lower()
    return f"{row[col]} (manual)" if manual in ("yes", "no") and manual != row[f"{col}_auto"] else row[col]


def render_md(rows: list[dict], questions: list[dict]) -> str:
    stats, won = summarize(rows), winners(rows, questions)
    first = rows[0] if rows else {}
    lines = [
        "# Evaluation results", "",
        f"Chat model: `{first.get('llm_model', '?')}` · Embedding model: `{first.get('embed_model', '?')}` · "
        f"Generated {datetime.now():%Y-%m-%d %H:%M}", "",
        "Faithfulness is judged by the same chat model that wrote the answers, so it may be lenient "
        "about its own claims. Refusals are not judged and are left out of the faithfulness rate. "
        "`n/a` retrieval hits (no key fact is a graph node) are left out of the hit rate.", "",
        "## Summary", "",
        "| System | Group | Questions | Accuracy | Faithfulness | Retrieval hit | Refusals | Errors | Median s | Max s |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for (system, group), s in stats.items():
        lines.append(
            f"| {system} | {group} | {s['n']} | {s['accuracy']} | {s['faithfulness']} | {s['retrieval_hit']} | "
            f"{s['refusals']} | {s['errors']} | {_fmt(s['median_latency'])} | {_fmt(s['max_latency'])} |"
        )
    lines += ["", "## Targets", ""]
    for system in SYSTEMS:
        s = stats.get((system, "all"))
        if not s:
            continue
        faith = s["faithfulness"]
        lat = s["max_latency"]
        faith_ok = faith != NA and int(faith.split("%")[0]) / 100 >= FAITHFUL_TARGET
        lines.append(
            f"- **{system}**: faithfulness {faith} vs target {FAITHFUL_TARGET:.0%} "
            f"({'met' if faith_ok else 'not met'}); max latency {_fmt(lat)} s vs target {LATENCY_TARGET:.0f} s "
            f"({'met' if lat is not None and lat < LATENCY_TARGET else 'not met'})."
        )
    lines += ["", "## Winner per question", "",
              "| Question | Group | Winner | Expected | Match |", "|---|---|---|---|---|"]
    for w in won:
        lines.append(f"| {w['id']} | {w['category']} | {w['winner']} | {w['expected']} | {'yes' if w['match'] else 'no'} |")
    matched = sum(w["match"] for w in won)
    lines += ["", f"Expected winner matched on {matched} of {len(won)} questions.", "",
              "## Per question", ""]
    for q in questions:
        qrows = [r for r in rows if r["id"] == q["id"]]
        if not qrows:
            continue
        lines += [f"### {q['id']} ({q['category']}): {q['question']}", "",
                  f"Expected: {q['expected_answer']}", "",
                  "| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |",
                  "|---|---|---|---|---|---|---|"]
        for r in qrows:
            lines.append(f"| {r['system']} | {_mark(r, 'correct')} | {r['recall']} | {_mark(r, 'faithful')} | "
                         f"{r['refused']} | {r['retrieval_hit']} | {r['latency'] or '-'} |")
        for r in qrows:
            body = r["error"] and f"ERROR: {r['error']}" or r["answer"]
            lines += ["", f"**{r['system']}**: {body.strip()}"]
            if r["faithful_reason"]:
                lines.append(f"*Judge*: {r['faithful_reason']}")
        lines.append("")
    return "\n".join(lines)


def write_csv(rows: list[dict], path: Path) -> None:
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)


def read_csv(path: Path) -> list[dict]:
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        apply_manual(row)
    return rows


# ---------- CLI ----------

def write_outputs(rows, questions, out_dir: Path, label: str | None) -> list[Path]:
    md = render_md(rows, questions)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    stems = ["results"] + ([f"results_{label}"] if label else [])
    for stem in stems:
        write_csv(rows, out_dir / f"{stem}.csv")
        (out_dir / f"{stem}.md").write_text(md)
        paths += [out_dir / f"{stem}.csv", out_dir / f"{stem}.md"]
    return paths


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Evaluate vector RAG and GraphRAG on eval/questions.yaml.")
    ap.add_argument("--label", help="also save results_<label>.csv and .md (for example v1)")
    ap.add_argument("--report-only", action="store_true",
                    help="rebuild results.md from results.csv, including manual_* edits; no model calls")
    ap.add_argument("--questions", type=Path, default=QUESTIONS_PATH)
    ap.add_argument("--out-dir", type=Path, default=EVAL_DIR)
    args = ap.parse_args(argv)
    questions = load_questions(args.questions)

    if args.report_only:
        csv_path = args.out_dir / "results.csv"
        if not csv_path.exists():
            print(f"Error: {csv_path} not found. Run the evaluation first.", file=sys.stderr)
            return 1
        rows = read_csv(csv_path)
        paths = write_outputs(rows, questions, args.out_dir, args.label)
    else:
        from rag import runtime

        try:
            settings = load_settings()
            systems = runtime.build_systems(settings)
        except (ConfigError, IndexProblem) as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 1
        graph = graph_store.load_graph()
        from rag.llm import make_chat_model

        meta = {"llm_model": settings.llm_model, "embed_model": settings.embed_model}
        rows = evaluate(questions, {"vector": systems.vector, "graph": systems.graph}, graph,
                        make_chat_model(settings), meta)
        paths = write_outputs(rows, questions, args.out_dir, args.label)

    for p in paths:
        print(f"Wrote {p}")
    s = summarize(rows)
    for (system, group), v in s.items():
        if group == "all":
            print(f"{system}: accuracy {v['accuracy']}, faithfulness {v['faithfulness']}, "
                  f"retrieval hit {v['retrieval_hit']}, median {_fmt(v['median_latency'])} s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

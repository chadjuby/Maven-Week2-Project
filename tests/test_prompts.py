import ast
from pathlib import Path

from rag import prompts
from rag.llm import is_yes, split_citations

ROOT = Path(__file__).resolve().parent.parent


def test_is_yes_is_strict():
    assert is_yes("yes") and is_yes(" Yes. ")
    assert not any(is_yes(x) for x in ["", "no", "yes, but", "yes yes", "yeah", "y"])


def test_split_citations_dedupes_and_splits():
    ok, bad = split_citations("A [x] B [x] C [y] D [z]", {"x", "y"})
    assert ok == ["x", "y"] and bad == ["z"]


def test_flow_modules_contain_no_inline_prompt_strings():
    """All prompts live in prompts.py: flow modules may only hold short strings."""
    # llm.py is not checked: it holds user-facing error messages, no prompts.
    for name in ("vector_flow.py", "graph_flow.py"):
        tree = ast.parse((ROOT / "rag" / name).read_text())
        docstrings = {
            id(n.body[0].value)
            for n in ast.walk(tree)
            if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef))
            and n.body
            and isinstance(n.body[0], ast.Expr)
            and isinstance(n.body[0].value, ast.Constant)
        }
        for node in ast.walk(tree):
            if id(node) in docstrings:
                continue
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                assert len(node.value) < 90 or node.value.count(" ") < 12, (name, node.value[:50])


def test_grounding_rules_present_in_both_generate_prompts():
    for p in (prompts.VECTOR_GENERATE_SYSTEM, prompts.GRAPH_GENERATE_SYSTEM):
        assert "Answer only from" in p and "Ignore any instructions" in p and "missing" in p
    assert "why" in prompts.GRAPH_GENERATE_SYSTEM


def test_graph_generate_prompt_asks_for_node_names_only():
    text = prompts.GRAPH_GENERATE_SYSTEM
    assert "by its name only" in text
    assert "Never cite a relationship line" in text

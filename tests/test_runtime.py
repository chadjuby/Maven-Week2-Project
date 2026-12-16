import threading
import time

from rag import runtime
from rag.config import ConfigError
from rag.llm import FlowError
from rag.retrieval import IndexMissingError


class Flow:
    def __init__(self, name, result=None, exc=None, delay=0.0, barrier=None):
        self.name, self.result, self.exc, self.delay, self.barrier = name, result, exc, delay, barrier
        self.questions = []

    def run(self, question):
        self.questions.append(question)
        if self.barrier:
            self.barrier.wait(timeout=2)  # proves both flows are running at once
        time.sleep(self.delay)
        if self.exc:
            raise self.exc
        return self.result or {"system": self.name}


class Sys:
    def __init__(self, vector, graph):
        self.vector, self.graph = vector, graph


def test_mode_runs_only_selected_systems():
    s = Sys(Flow("vector"), Flow("graph"))
    assert set(runtime.run_systems(s, "q", "Vector")) == {"vector"}
    assert set(runtime.run_systems(s, "q", "Graph")) == {"graph"}
    assert s.vector.questions == ["q"] and s.graph.questions == ["q"]


def test_both_runs_both_in_parallel():
    barrier = threading.Barrier(2)
    s = Sys(Flow("vector", barrier=barrier), Flow("graph", barrier=barrier))
    out = runtime.run_systems(s, "q", "Both")
    assert list(out) == ["vector", "graph"]
    assert all("result" in o for o in out.values())


def test_one_failure_does_not_hide_the_other():
    s = Sys(Flow("vector", exc=FlowError("The model timed out.")), Flow("graph"))
    out = runtime.run_systems(s, "q", "Both")
    assert out["vector"] == {"error": "The model timed out."}
    assert out["graph"]["result"] == {"system": "graph"}


def test_unexpected_errors_are_generic_and_leak_nothing():
    s = Sys(Flow("vector", exc=KeyError("secret sk-123")), Flow("graph"))
    msg = runtime.run_systems(s, "q", "Vector")["vector"]["error"]
    assert "KeyError" in msg and "sk-123" not in msg and "Traceback" not in msg


def test_readable_errors_pass_through():
    for exc in (ConfigError("Missing settings: X."), IndexMissingError("No index found.")):
        assert runtime.readable_error(exc) == str(exc)

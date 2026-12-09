import importlib.util
import json

import pytest

from multiagent.agents import BaseAgent, PlannerAgent
from multiagent.orchestrator import MultiAgentSystem


class RecordingAgent(BaseAgent):
    def __init__(self, name, recorder, tag):
        super().__init__(name)
        self.recorder = recorder
        self.tag = tag

    def process(self, input_text):
        self.recorder.append((self.name, input_text))
        return f"{self.tag}({input_text})"


def test_pipeline_runs_agents_in_order():
    system = MultiAgentSystem()
    order = []
    for name in ("Planner", "Executor", "Reviewer"):
        system.orchestrator.register_agent(RecordingAgent(name, order, name.lower()))

    result = system.solve("原始任务")

    assert [step[0] for step in order] == ["Planner", "Executor", "Reviewer"]
    assert order[0][1] == "原始任务"
    assert order[1][1] == "planner(原始任务)"
    assert order[2][1] == "executor(planner(原始任务))"

    assert list(result["results"].keys()) == ["Planner", "Executor", "Reviewer"]
    assert len(system.orchestrator.get_task_history()) == 1
    assert result["final_result"] == "reviewer(executor(planner(原始任务)))"
    assert result["results"]["Reviewer"] == result["final_result"]


@pytest.mark.skipif(
    importlib.util.find_spec("langchain") is not None,
    reason="langchain 已安装时走不到 ImportError 兜底",
)
def test_planner_falls_back_without_langchain():
    plan = json.loads(PlannerAgent("Planner").process("写一份周报"))

    assert len(plan["steps"]) == 3
    assert plan["estimated_time"] == "10 minutes"
    assert plan["dependencies"] == {}

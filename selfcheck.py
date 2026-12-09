import json
import tempfile
from pathlib import Path


def check_import():
    import multiagent
    from multiagent import CodeExecutorTool, ReviewerAgent, create_multi_agent_system

    assert multiagent.__version__ == "0.1.0"
    assert callable(create_multi_agent_system)
    assert ReviewerAgent.__name__ == "ReviewerAgent"
    assert CodeExecutorTool().name() == "code_executor"


def check_memory():
    from multiagent import MemoryManager

    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "memory.json"
        manager = MemoryManager(short_term_max_size=2, long_term_storage=str(path))
        manager.add_short_term("first")
        manager.add_short_term("second")
        manager.add_short_term("third")

        assert [m["content"] for m in manager.short_term.get_all()] == ["second", "third"]

        manager.promote_to_long_term("third")
        assert manager.get_summary() == {"short_term_count": 2, "long_term_count": 1}
        assert json.loads(path.read_text(encoding="utf-8"))[0]["content"] == "third"


def check_tools():
    from multiagent import CalculatorTool, FileTool
    from multiagent.tools import ToolManager

    assert CalculatorTool().execute(expression="2 ** 10") == "Result: 1024"

    with tempfile.TemporaryDirectory() as tmp:
        target = Path(tmp) / "note.txt"
        file_tool = FileTool()
        file_tool.execute(operation="write", file_path=str(target), content="hello")
        assert file_tool.execute(operation="read", file_path=str(target)) == "hello"
        assert file_tool.execute(operation="list", file_path=tmp) == "note.txt"

    manager = ToolManager()
    manager.register_tool(CalculatorTool())
    assert manager.get_tool("calculator") is not None
    assert manager.execute_tool("calculator", expression="1 + 1") == "Result: 2"
    assert "calculator" in manager.get_tool_descriptions()


def check_orchestration():
    from multiagent import BaseAgent, MultiAgentSystem

    class EchoAgent(BaseAgent):
        def __init__(self, name):
            super().__init__(name)
            self.seen = []

        def process(self, input_text):
            self.seen.append(input_text)
            return f"{self.name}:{input_text}"

    system = MultiAgentSystem()
    agents = [EchoAgent(name) for name in ("Planner", "Executor", "Reviewer")]
    for agent in agents:
        system.orchestrator.register_agent(agent)

    result = system.solve("selfcheck task")

    assert agents[0].seen == ["selfcheck task"]
    assert agents[1].seen == ["Planner:selfcheck task"]
    assert agents[2].seen == ["Executor:Planner:selfcheck task"]
    assert list(result["results"].keys()) == ["Planner", "Executor", "Reviewer"]
    assert len(system.orchestrator.get_task_history()) == 1
    assert result["final_result"] == "Reviewer:Executor:Planner:selfcheck task"


def main():
    checks = [
        ("package import", check_import),
        ("memory", check_memory),
        ("tools", check_tools),
        ("orchestration", check_orchestration),
    ]
    failed = 0
    for name, func in checks:
        try:
            func()
        except Exception as exc:
            failed += 1
            print(f"FAIL {name}: {type(exc).__name__}: {exc}")
        else:
            print(f"PASS {name}")

    print(f"{len(checks) - failed}/{len(checks)} checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())

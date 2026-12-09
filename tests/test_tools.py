from multiagent.tools import CalculatorTool, FileTool, ToolManager


def test_calculator_power():
    assert CalculatorTool().execute(expression="2 ** 10") == "Result: 1024"


def test_file_tool_write_read_list(tmp_path):
    tool = FileTool()
    target = tmp_path / "note.txt"

    message = tool.execute(operation="write", file_path=str(target), content="hello")
    assert message == f"File written successfully: {target}"
    assert tool.execute(operation="read", file_path=str(target)) == "hello"

    listing = tool.execute(operation="list", file_path=str(tmp_path))
    assert listing.splitlines() == ["note.txt"]


def test_tool_manager_register_lookup_execute_and_describe():
    manager = ToolManager()
    calculator = CalculatorTool()
    manager.register_tool(calculator)

    assert manager.get_tool("calculator") is calculator
    assert manager.get_tool("missing") is None
    assert manager.execute_tool("calculator", expression="1 + 1") == "Result: 2"
    assert manager.execute_tool("missing") == "Tool not found: missing"
    assert manager.list_tools()[0]["name"] == "calculator"

    description = manager.get_tool_descriptions()
    assert description.startswith("- calculator: Perform mathematical calculations")
    assert "expression:" in description

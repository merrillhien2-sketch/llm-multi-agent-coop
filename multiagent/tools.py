from typing import List, Dict, Any, Optional
from abc import ABC, abstractmethod
import subprocess
import os


class BaseTool(ABC):
    @abstractmethod
    def name(self) -> str:
        pass

    @abstractmethod
    def description(self) -> str:
        pass

    @abstractmethod
    def execute(self, **kwargs) -> str:
        pass

    def get_schema(self) -> Dict[str, Any]:
        return {
            "name": self.name(),
            "description": self.description(),
            "parameters": {}
        }


class CalculatorTool(BaseTool):
    def name(self) -> str:
        return "calculator"

    def description(self) -> str:
        return "Perform mathematical calculations"

    def execute(self, expression: str) -> str:
        try:
            result = eval(expression)
            return f"Result: {result}"
        except Exception as e:
            return f"Error: {str(e)}"

    def get_schema(self) -> Dict[str, Any]:
        return {
            "name": self.name(),
            "description": self.description(),
            "parameters": {
                "expression": {"type": "string", "description": "Mathematical expression to evaluate"}
            }
        }


class SearchTool(BaseTool):
    def name(self) -> str:
        return "web_search"

    def description(self) -> str:
        return "Search the web for information"

    def execute(self, query: str) -> str:
        try:
            import requests
            headers = {"User-Agent": "Mozilla/5.0"}
            url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
            response = requests.get(url, headers=headers)
            if response.status_code == 200:
                return f"Search results for '{query}':\n{response.text[:500]}"
            else:
                return f"Search failed with status code: {response.status_code}"
        except ImportError:
            return "requests library not installed"
        except Exception as e:
            return f"Search error: {str(e)}"

    def get_schema(self) -> Dict[str, Any]:
        return {
            "name": self.name(),
            "description": self.description(),
            "parameters": {
                "query": {"type": "string", "description": "Search query"}
            }
        }


class FileTool(BaseTool):
    def name(self) -> str:
        return "file_operations"

    def description(self) -> str:
        return "Read, write, or list files"

    def execute(self, operation: str, file_path: str, content: Optional[str] = None) -> str:
        try:
            if operation == "read":
                with open(file_path, 'r', encoding='utf-8') as f:
                    return f.read()
            elif operation == "write":
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content or "")
                return f"File written successfully: {file_path}"
            elif operation == "list":
                files = os.listdir(file_path)
                return "\n".join(files)
            else:
                return f"Unknown operation: {operation}"
        except Exception as e:
            return f"Error: {str(e)}"

    def get_schema(self) -> Dict[str, Any]:
        return {
            "name": self.name(),
            "description": self.description(),
            "parameters": {
                "operation": {"type": "string", "description": "Operation: read, write, or list"},
                "file_path": {"type": "string", "description": "Path to file or directory"},
                "content": {"type": "string", "description": "Content to write (for write operation)"}
            }
        }


class CodeExecutorTool(BaseTool):
    def name(self) -> str:
        return "code_executor"

    def description(self) -> str:
        return "Execute Python code"

    def execute(self, code: str) -> str:
        try:
            result = subprocess.run(
                ["python", "-c", code],
                capture_output=True,
                text=True,
                timeout=30
            )
            if result.stdout:
                return f"Output:\n{result.stdout}"
            elif result.stderr:
                return f"Error:\n{result.stderr}"
            else:
                return "Code executed successfully with no output"
        except subprocess.TimeoutExpired:
            return "Code execution timed out"
        except Exception as e:
            return f"Error: {str(e)}"

    def get_schema(self) -> Dict[str, Any]:
        return {
            "name": self.name(),
            "description": self.description(),
            "parameters": {
                "code": {"type": "string", "description": "Python code to execute"}
            }
        }


class ToolManager:
    def __init__(self):
        self.tools: Dict[str, BaseTool] = {}

    def register_tool(self, tool: BaseTool):
        self.tools[tool.name()] = tool

    def get_tool(self, name: str) -> Optional[BaseTool]:
        return self.tools.get(name)

    def execute_tool(self, name: str, **kwargs) -> str:
        tool = self.get_tool(name)
        if tool:
            return tool.execute(**kwargs)
        else:
            return f"Tool not found: {name}"

    def list_tools(self) -> List[Dict[str, Any]]:
        return [tool.get_schema() for tool in self.tools.values()]

    def get_tool_descriptions(self) -> str:
        descriptions = []
        for tool in self.tools.values():
            schema = tool.get_schema()
            params = ", ".join([f"{k}: {v['description']}" for k, v in schema.get("parameters", {}).items()])
            descriptions.append(f"- {schema['name']}: {schema['description']} (params: {params})")
        return "\n".join(descriptions)


def create_default_tool_manager() -> ToolManager:
    manager = ToolManager()
    manager.register_tool(CalculatorTool())
    manager.register_tool(SearchTool())
    manager.register_tool(FileTool())
    manager.register_tool(CodeExecutorTool())
    return manager

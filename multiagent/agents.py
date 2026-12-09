from typing import List, Dict, Any, Optional, Callable
from abc import ABC, abstractmethod
import json
from .memory import MemoryManager
from .tools import ToolManager, BaseTool
from .rag import RAGManager


class BaseAgent(ABC):
    def __init__(self, name: str, memory_manager: Optional[MemoryManager] = None):
        self.name = name
        self.memory_manager = memory_manager
        self.message_history: List[Dict[str, str]] = []

    @abstractmethod
    def process(self, input_text: str) -> str:
        pass

    def add_message(self, role: str, content: str):
        self.message_history.append({"role": role, "content": content})

    def get_context(self) -> str:
        return "\n".join([f"{m['role']}: {m['content']}" for m in self.message_history])

    def clear_history(self):
        self.message_history = []


class ToolAgent(BaseAgent):
    def __init__(self, name: str, tool_manager: ToolManager, memory_manager: Optional[MemoryManager] = None):
        super().__init__(name, memory_manager)
        self.tool_manager = tool_manager

    def process(self, input_text: str) -> str:
        tool_call = self._parse_tool_call(input_text)
        if tool_call:
            tool_name = tool_call["name"]
            params = tool_call["parameters"]
            result = self.tool_manager.execute_tool(tool_name, **params)
            if self.memory_manager:
                self.memory_manager.add_short_term(f"Tool {tool_name} executed with result: {result[:100]}")
            return result
        return "No tool call detected in input"

    def _parse_tool_call(self, input_text: str) -> Optional[Dict[str, Any]]:
        try:
            import json
            start = input_text.find("{")
            end = input_text.rfind("}") + 1
            if start != -1 and end != -1:
                data = json.loads(input_text[start:end])
                if "name" in data and "parameters" in data:
                    return data
        except:
            pass
        return None


class PlannerAgent(BaseAgent):
    def __init__(self, name: str, memory_manager: Optional[MemoryManager] = None):
        super().__init__(name, memory_manager)

    def process(self, input_text: str) -> str:
        plan = self._generate_plan(input_text)
        if self.memory_manager:
            self.memory_manager.add_short_term(f"Generated plan: {plan[:100]}")
        return plan

    def _generate_plan(self, task: str) -> str:
        prompt = f"""
You are a planning agent. Break down the following task into actionable steps:

Task: {task}

Please provide a JSON response with:
- "steps": a list of steps to complete the task
- "estimated_time": estimated time to complete
- "dependencies": any dependencies between steps
"""
        return self._call_llm(prompt)

    def _call_llm(self, prompt: str) -> str:
        try:
            from langchain.llms import OpenAI
            llm = OpenAI(temperature=0.2)
            return llm(prompt)
        except ImportError:
            return json.dumps({
                "steps": ["Step 1: Analyze the task", "Step 2: Execute the task", "Step 3: Review the results"],
                "estimated_time": "10 minutes",
                "dependencies": {}
            })


class ExecutorAgent(BaseAgent):
    def __init__(self, name: str, tool_manager: ToolManager, rag_manager: Optional[RAGManager] = None, memory_manager: Optional[MemoryManager] = None):
        super().__init__(name, memory_manager)
        self.tool_manager = tool_manager
        self.rag_manager = rag_manager

    def process(self, input_text: str) -> str:
        context = ""
        if self.rag_manager:
            context = self.rag_manager.build_context(input_text)

        full_prompt = f"""
You are an executor agent. Complete the following task using available tools.

Task: {input_text}

Relevant Context:
{context}

Available Tools:
{self.tool_manager.get_tool_descriptions()}

Please output either:
1. A direct answer to the task
2. A tool call in JSON format: {{\"name\": \"tool_name\", \"parameters\": {{...}}}}
"""
        response = self._call_llm(full_prompt)
        tool_call = self._parse_tool_call(response)

        if tool_call:
            tool_name = tool_call["name"]
            params = tool_call["parameters"]
            result = self.tool_manager.execute_tool(tool_name, **params)
            if self.memory_manager:
                self.memory_manager.add_short_term(f"Executed {tool_name}: {result[:100]}")
            return f"Tool Result: {result}"
        return response

    def _call_llm(self, prompt: str) -> str:
        try:
            from langchain.llms import OpenAI
            llm = OpenAI(temperature=0.3)
            return llm(prompt)
        except ImportError:
            return f"Executing task: {prompt[:50]}..."

    def _parse_tool_call(self, input_text: str) -> Optional[Dict[str, Any]]:
        try:
            import json
            start = input_text.find("{")
            end = input_text.rfind("}") + 1
            if start != -1 and end != -1:
                data = json.loads(input_text[start:end])
                if "name" in data and "parameters" in data:
                    return data
        except:
            pass
        return None


class ReviewerAgent(BaseAgent):
    def __init__(self, name: str, memory_manager: Optional[MemoryManager] = None):
        super().__init__(name, memory_manager)

    def process(self, input_text: str) -> str:
        review = self._review_output(input_text)
        if self.memory_manager:
            self.memory_manager.add_short_term(f"Review: {review[:100]}")
        return review

    def _review_output(self, output: str) -> str:
        prompt = f"""
You are a reviewer agent. Evaluate the following output for correctness, completeness, and quality.

Output: {output}

Please provide a JSON response with:
- "score": 0-100
- "feedback": constructive feedback
- "suggestions": improvement suggestions
"""
        return self._call_llm(prompt)

    def _call_llm(self, prompt: str) -> str:
        try:
            from langchain.llms import OpenAI
            llm = OpenAI(temperature=0.2)
            return llm(prompt)
        except ImportError:
            return json.dumps({
                "score": 80,
                "feedback": "Output looks reasonable",
                "suggestions": ["Consider adding more details"]
            })


def create_tool_agent(name: str, tool_manager: ToolManager, memory_manager: Optional[MemoryManager] = None) -> ToolAgent:
    return ToolAgent(name, tool_manager, memory_manager)


def create_planner_agent(name: str, memory_manager: Optional[MemoryManager] = None) -> PlannerAgent:
    return PlannerAgent(name, memory_manager)


def create_executor_agent(name: str, tool_manager: ToolManager, rag_manager: Optional[RAGManager] = None, memory_manager: Optional[MemoryManager] = None) -> ExecutorAgent:
    return ExecutorAgent(name, tool_manager, rag_manager, memory_manager)


def create_reviewer_agent(name: str, memory_manager: Optional[MemoryManager] = None) -> ReviewerAgent:
    return ReviewerAgent(name, memory_manager)

from typing import List, Dict, Any, Optional
from .agents import BaseAgent, PlannerAgent, ExecutorAgent, ReviewerAgent
from .memory import MemoryManager
from .tools import ToolManager
from .rag import RAGManager


class Orchestrator:
    def __init__(self, memory_manager: Optional[MemoryManager] = None):
        self.agents: Dict[str, BaseAgent] = {}
        self.memory_manager = memory_manager
        self.task_history: List[Dict[str, Any]] = []

    def register_agent(self, agent: BaseAgent):
        self.agents[agent.name] = agent

    def get_agent(self, name: str) -> Optional[BaseAgent]:
        return self.agents.get(name)

    def run_task(self, task: str, agent_name: str) -> str:
        agent = self.get_agent(agent_name)
        if not agent:
            return f"Agent not found: {agent_name}"
        result = agent.process(task)
        if self.memory_manager:
            self.memory_manager.add_short_term(f"Task '{task[:50]}' executed by {agent_name}: {result[:100]}")
        return result

    def run_pipeline(self, task: str, pipeline: List[str]) -> Dict[str, Any]:
        results = {}
        current_input = task

        for agent_name in pipeline:
            agent = self.get_agent(agent_name)
            if not agent:
                results[agent_name] = f"Agent not found: {agent_name}"
                continue

            result = agent.process(current_input)
            results[agent_name] = result
            current_input = result

            if self.memory_manager:
                self.memory_manager.add_short_term(f"Step {agent_name}: {result[:100]}")

        self.task_history.append({
            "task": task,
            "pipeline": pipeline,
            "results": results,
            "timestamp": __import__('datetime').datetime.now().isoformat()
        })

        return results

    def get_task_history(self) -> List[Dict[str, Any]]:
        return self.task_history

    def list_agents(self) -> List[str]:
        return list(self.agents.keys())

    def get_agent_status(self) -> Dict[str, Any]:
        status = {}
        for name, agent in self.agents.items():
            status[name] = {
                "type": agent.__class__.__name__,
                "message_history_length": len(agent.message_history)
            }
        return status


class MultiAgentSystem:
    def __init__(self, memory_path: Optional[str] = None):
        self.memory_manager = MemoryManager(long_term_storage=memory_path)
        self.tool_manager = ToolManager()
        self.rag_manager = None
        self.orchestrator = Orchestrator(memory_manager=self.memory_manager)

    def initialize_default_agents(self):
        from .agents import PlannerAgent, ExecutorAgent, ReviewerAgent
        planner = PlannerAgent("Planner", memory_manager=self.memory_manager)
        executor = ExecutorAgent("Executor", self.tool_manager, self.rag_manager, self.memory_manager)
        reviewer = ReviewerAgent("Reviewer", memory_manager=self.memory_manager)

        self.orchestrator.register_agent(planner)
        self.orchestrator.register_agent(executor)
        self.orchestrator.register_agent(reviewer)

    def set_rag_manager(self, rag_manager: RAGManager):
        self.rag_manager = rag_manager
        executor = self.orchestrator.get_agent("Executor")
        if executor:
            executor.rag_manager = rag_manager

    def solve(self, task: str, pipeline: Optional[List[str]] = None) -> Dict[str, Any]:
        if not pipeline:
            pipeline = ["Planner", "Executor", "Reviewer"]

        print(f"Starting multi-agent pipeline for task: {task}")
        print(f"Pipeline: {' -> '.join(pipeline)}")

        results = self.orchestrator.run_pipeline(task, pipeline)

        final_result = results.get(pipeline[-1], "")
        print(f"\nPipeline completed. Final result from {pipeline[-1]}:")
        print(final_result)

        return {
            "task": task,
            "pipeline": pipeline,
            "results": results,
            "final_result": final_result
        }

    def add_tool(self, tool):
        self.tool_manager.register_tool(tool)

    def add_documents(self, documents: List[str]):
        if not self.rag_manager:
            self.rag_manager = RAGManager()
            self.set_rag_manager(self.rag_manager)
        self.rag_manager.add_documents(documents)

    def get_system_status(self) -> Dict[str, Any]:
        return {
            "agents": self.orchestrator.list_agents(),
            "tools": [t.name() for t in self.tool_manager.tools.values()],
            "memory": self.memory_manager.get_summary(),
            "rag_documents": self.rag_manager.get_document_count() if self.rag_manager else 0
        }


def create_multi_agent_system(memory_path: Optional[str] = None) -> MultiAgentSystem:
    system = MultiAgentSystem(memory_path)
    system.initialize_default_agents()
    return system

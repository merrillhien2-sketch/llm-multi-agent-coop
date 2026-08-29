# MultiAgentCoop - Multi-Agent Collaboration System

A flexible multi-agent collaboration system for solving complex tasks through agent coordination, tool usage, and RAG integration.

## Features

- **Multi-Agent Pipeline**: Planner, Executor, Reviewer agent architecture
- **Tool Integration**: Calculator, Web Search, File Operations, Code Execution
- **Memory Management**: Short-term and long-term memory systems
- **RAG Support**: Vector database integration for knowledge retrieval
- **Flexible Orchestration**: Custom agent pipelines and workflows
- **CLI Interface**: Command-line tool for quick task execution

## Installation

```bash
pip install git+https://github.com/yourusername/multiagentcoop.git
```

Or install from source:

```bash
git clone https://github.com/yourusername/multiagentcoop.git
cd multiagentcoop
pip install -e .
```

## Quick Start

```python
from multiagent import create_multi_agent_system

system = create_multi_agent_system()

system.add_documents([
    "Machine learning is a subset of AI...",
    "Deep learning uses neural networks..."
])

result = system.solve("Explain machine learning and deep learning")

print(result["final_result"])
```

## Usage

### Using CLI

```bash
multiagent --task "Calculate 2^10 and explain the result" --pipeline "Planner,Executor,Reviewer"
```

### Available Agents

- **Planner**: Breaks down complex tasks into actionable steps
- **Executor**: Executes tasks using available tools
- **Reviewer**: Evaluates output quality and provides feedback

### Available Tools

- `calculator`: Mathematical calculations
- `web_search`: Web information retrieval
- `file_operations`: File read/write/list operations
- `code_executor`: Python code execution

## Project Structure

```
multiagent/
├── __init__.py
├── agents.py           # Agent implementations
├── orchestrator.py     # Agent coordination and pipeline
├── memory.py           # Memory management
├── tools.py            # Tool implementations
├── rag.py              # RAG integration
└── cli.py              # Command-line interface
```

## License

MIT License

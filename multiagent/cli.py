import argparse
from .orchestrator import create_multi_agent_system


def main():
    parser = argparse.ArgumentParser(description="MultiAgentCoop - Multi-Agent Collaboration System")
    parser.add_argument("--task", type=str, required=True, help="Task to solve")
    parser.add_argument("--pipeline", type=str, default="Planner,Executor,Reviewer", help="Agent pipeline")
    parser.add_argument("--memory-path", type=str, help="Path to memory storage")
    parser.add_argument("--add-documents", type=str, help="Path to documents for RAG")
    parser.add_argument("--status", action="store_true", help="Show system status")

    args = parser.parse_args()

    system = create_multi_agent_system(memory_path=args.memory_path)

    if args.add_documents:
        try:
            with open(args.add_documents, 'r', encoding='utf-8') as f:
                documents = [line.strip() for line in f if line.strip()]
            system.add_documents(documents)
            print(f"Added {len(documents)} documents to RAG")
        except Exception as e:
            print(f"Error loading documents: {e}")

    if args.status:
        status = system.get_system_status()
        print("\nSystem Status:")
        print(f"  Agents: {status['agents']}")
        print(f"  Tools: {status['tools']}")
        print(f"  Memory: {status['memory']}")
        print(f"  RAG Documents: {status['rag_documents']}")
        return

    pipeline = [a.strip() for a in args.pipeline.split(",")]
    result = system.solve(args.task, pipeline)

    print("\n=== Results ===")
    for agent, output in result["results"].items():
        print(f"\n{agent}:")
        print(output[:500] if len(output) > 500 else output)


if __name__ == "__main__":
    main()

from multiagent import create_multi_agent_system


def main():
    system = create_multi_agent_system()

    documents = [
        "Machine learning is a subset of artificial intelligence that involves the use of algorithms and statistical models to enable computer systems to learn from and make predictions or decisions based on data.",
        "Deep learning is a subset of machine learning that uses neural networks with multiple layers to learn hierarchical representations of data.",
        "Transformers are a type of neural network architecture that uses self-attention mechanisms to process sequential data, introduced in the paper 'Attention is All You Need'."
    ]
    system.add_documents(documents)
    print(f"Added {len(documents)} documents to RAG system")

    task = "Explain the relationship between machine learning, deep learning, and transformers"

    print(f"\nSolving task: {task}")
    result = system.solve(task)

    print("\n=== Final Result ===")
    print(result["final_result"])

    status = system.get_system_status()
    print(f"\nSystem Status: {status}")


if __name__ == "__main__":
    main()

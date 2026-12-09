import json

from multiagent.memory import LongTermMemory, MemoryManager, ShortTermMemory


def test_short_term_memory_evicts_oldest():
    memory = ShortTermMemory(max_size=3)
    for i in range(5):
        memory.add(f"item {i}")

    contents = [m["content"] for m in memory.get_all()]
    assert contents == ["item 2", "item 3", "item 4"]


def test_short_term_memory_add_and_retrieve():
    memory = ShortTermMemory(max_size=10)
    memory.add("Python is a programming language", {"source": "note"})
    memory.add("Java is a programming language")
    memory.add("It is raining")

    results = memory.retrieve("PROGRAMMING")
    assert len(results) == 2
    assert results[0]["content"] == "Java is a programming language"
    assert results[1]["metadata"] == {"source": "note"}
    assert results[0]["type"] == "short_term"
    assert memory.retrieve("missing") == []
    assert len(memory.retrieve("programming", limit=1)) == 1


def test_long_term_memory_persists_to_json(tmp_path):
    path = tmp_path / "memory.json"
    memory = LongTermMemory(storage_path=str(path))
    memory.add("long term entry", {"tag": "persist"})

    assert path.exists()
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data[0]["content"] == "long term entry"
    assert data[0]["type"] == "long_term"

    reloaded = LongTermMemory(storage_path=str(path))
    assert len(reloaded.get_all()) == 1
    assert reloaded.retrieve("long")[0]["metadata"] == {"tag": "persist"}


def test_memory_manager_promote_and_summary(tmp_path):
    manager = MemoryManager(
        short_term_max_size=10,
        long_term_storage=str(tmp_path / "long.json"),
    )
    manager.add_short_term("Python fits scripting")
    manager.add_short_term("Rust fits systems programming")

    manager.promote_to_long_term("Python")

    assert manager.get_summary() == {"short_term_count": 2, "long_term_count": 1}
    assert manager.long_term.get_all()[0]["content"] == "Python fits scripting"
    assert len(manager.retrieve("Python")) == 2


import json
from pathlib import Path

MEMORY_FILE = Path(__file__).with_name("memory.json")


def load_memory():
    if not MEMORY_FILE.exists():
        return []

    with open(MEMORY_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def save_memory(memories):
    with open(MEMORY_FILE, "w", encoding="utf-8") as file:
        json.dump(memories, file, indent=4)


def remember(fact):
    memories = load_memory()

    if fact not in memories:
        memories.append(fact)
        save_memory(memories)

    return "Memory saved!"


def get_memories():
    return load_memory()

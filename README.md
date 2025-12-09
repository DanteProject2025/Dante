# Dante: Modular AI Assistant Architecture

**Dante** is a modular, evolving AI assistant framework designed to simulate memory, reflection, identity, learning, and human-like interaction patterns. It serves as a foundation for building cognitive agents that can develop over time, self-reflect, and adapt to diverse tasks.

---

## Features

- **Self-Reflection Engine** — contextual reasoning and self-updating logic
- **Identity System** — models values, goals, roles, and developmental history
- **Structured Memory** — embedded code and conversation memory using ChromaDB
- **Modular Design** — easily test, extend, and reorganize components
- **Robust Test Suite** — validates cross-domain flow, learning updates, and reflection stability
- **UI & Tools** — optional GUI interface, file tree visualizer, and project reorganizer

---

## Project Structure

```bash
Dante/
├── agent/              # Agent interface and query engine
├── core/               # Core control modules and LLM interactions
├── code_memory/        # Chunked embedding and code vector storage
├── code_review/        # Static analysis and refactoring tools
├── identity/           # Self-schema, roles, self-verification logic
├── learning/           # Cognitive development modules
├── memory/             # Memory ingestion, retrieval, and schema
├── psychology/         # Emotions, attitudes, development strategies
├── reflection/         # Reflection triggers, context parsing
├── tests/              # Unit + integration tests
├── tools/              # Reorganizer, tree view, patch review
├── ui/                 # GUI components (e.g., PyQt5)
├── main.py             # Main entry point
├── run_demo.py         # Demo runner for reflection or identity flows
└── integration_rules.py
```

# === FILE: core/agent.py ===

import logging
from typing import Optional, Dict, Any, List, Callable

from core.llm_engine import LLMEengine
from core.dialogue_manager import DialogueManager
from core.prompt import PromptBuilder

logger = logging.getLogger("dante.agent")


class DanteAgent:
    """
    Advanced conversational agent for Dante.
    - Orchestrates context, memory, LLM interaction, and tool/plugin calls.
    - Tracks conversation state, user and system turns, and function outputs.
    - Easily extended to handle new tool types, LLM backends, and memory logic.
    """

    def __init__(
        self,
        model_name: str = "mistral",
        engine: str = "ollama",
        use_tools: bool = False,
        memory_context: Optional[List[str]] = None,
        tool_registry: Optional[Dict[str, Callable]] = None,
        ollama_host: str = "http://localhost:11434"
    ):
        self.dialogue = DialogueManager()
        self.llm = LLMEengine(model_name=model_name, engine=engine, ollama_host=ollama_host)
        self.prompter = PromptBuilder(context_manager=self.dialogue.context)
        self.memory = memory_context or []
        self.use_tools = use_tools
        self.tool_registry = tool_registry or {}

    def respond(self, user_input: str) -> str:
        """
        Full-cycle conversational response.
        - Updates context/memory
        - Builds LLM prompt
        - Handles function/tool-calling if requested
        """
        logger.info(f"User input: {user_input}")
        self.memory.append(user_input)
        self.dialogue.context.append(user_input)
        prompt = self.prompter.build(user_input)

        # Core LLM query
        output = self.llm.query(prompt)

        # Tool/function call detection (simple pattern; extend as needed)
        if self.use_tools and output.startswith("TOOL:"):
            tool_cmd = output[len("TOOL:"):].strip()
            tool_name, *tool_args = tool_cmd.split()
            if tool_name in self.tool_registry:
                logger.info(f"Calling tool: {tool_name} with args: {tool_args}")
                result = self.tool_registry[tool_name](*tool_args)
                tool_output = f"[{tool_name} result]: {result}"
                self.memory.append(tool_output)
                return tool_output

        self.memory.append(output)
        self.dialogue.context.append(output)
        logger.info(f"AI response: {output}")
        return output

    def add_tool(self, name: str, func: Callable):
        """Register a new tool/plugin for invocation."""
        self.tool_registry[name] = func

    def get_conversation(self) -> List[str]:
        """Get all turns (memory) so far."""
        return self.memory

    def reset(self):
        """Reset memory/context for new conversation."""
        self.memory = []
        self.dialogue.context = []


# Example tool function for demonstration
def get_time_tool(*args):
    import datetime
    return datetime.datetime.now().isoformat()


# === Example usage ===
if __name__ == "__main__":
    agent = DanteAgent(model_name="mistral", engine="ollama", use_tools=True)
    agent.add_tool("get_time", get_time_tool)
    print(agent.respond("Hello Dante!"))
    print(agent.respond("TOOL: get_time"))
    print(agent.get_conversation())

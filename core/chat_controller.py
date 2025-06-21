from core.dialogue_manager import DialogueManager
from core.llm_engine import LLMEengine
from core.prompt import PromptBuilder


class ChatController:
    """
    Orchestrates user-chat interactions:
      - Maintains context via DialogueManager
      - Builds prompts via PromptBuilder
      - Generates or streams responses via LLMEengine
      - Detects and executes function calls
      - Logs messages in context
    """

    def __init__(self, model_name: str = 'gpt2', intent_config_path: str = 'modules/intent.json'):
        self.dialogue = DialogueManager(intent_config_path=intent_config_path)
        self.llm = LLMEengine(model_name=model_name)
        self.prompter = PromptBuilder(context_manager=self.dialogue.get_context())

    def respond(self, user_input: str) -> str:
        """Respond to user input based on current context and LLM."""
        # Process through dialogue engine (for context, slot filling, intent)
        d_response = self.dialogue.process_message(user_input)
        # Build prompt for LLM (add context, goals, instructions, etc.)
        prompt = self.prompter.build(d_response)
        # Query LLM for the response
        output = self.llm.query(prompt)
        # Optionally update context with output, log, etc.
        return output

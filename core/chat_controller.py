class ChatController:
    """
    Orchestrates user-chat interactions:
      - Maintains context via DialogueManager
      - Builds prompts via PromptBuilder
      - Generates or streams responses via LLMEengine
      - Detects and executes function calls
      - Logs messages in context
    """
    def __init__(
        self,
        model_name: str = 'gpt2',
        intent_config_path: str = 'modules/intent.json'
    ):
        # Initialize core components
        self._initialize(model_name, intent_config_path)

    def _initialize(self, model_name: str, intent_config_path: str):
        self.dialogue = DialogueManager(intent_config_path)
        self.context = self.dialogue.context
        self.llm = LLMEengine(model_name=model_name)
        self.prompt_builder = PromptBuilder(
            context_manager=self.context,
            function_schemas=self._extract_function_schemas()
        )

    # ... Rest of the code remains unchanged
# === FILE: core/llm_engine.py ===
import requests
from typing import Optional, Any

try:
    from transformers import AutoModelForCausalLM, AutoTokenizer
    import torch
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False


class LLMEengine:
    """
    Flexible LLM Engine supporting both Ollama API and HuggingFace transformers for local models.
    - Set `engine='ollama'` to use Ollama (default).
    - Set `engine='hf'` to use HuggingFace transformers.
    - Set `model_name` to model ("mistral", "llama3", or local HF path).
    """

    def __init__(
        self,
        model_name: str = 'mistral',
        engine: str = 'ollama',  # 'ollama' or 'hf'
        ollama_host: str = 'http://localhost:11434',
        device: Optional[str] = None,
        **gen_kwargs: Any
    ):
        self.model_name = model_name
        self.engine = engine
        self.ollama_host = ollama_host.rstrip('/')
        self.device = device or (
            'cuda' if TRANSFORMERS_AVAILABLE and torch.cuda.is_available() else 'cpu')
        self.gen_kwargs = {
            'max_new_tokens': 256,
            'temperature': 0.7,
            'top_p': 0.9,
            'do_sample': True,
            **gen_kwargs
        }
        self.model = None
        self.tokenizer = None
        if self.engine == 'hf':
            if not TRANSFORMERS_AVAILABLE:
                raise ImportError("transformers or torch not installed")
            self._load_hf_model()

    def _load_hf_model(self):
        print(f"Loading HF model: {self.model_name} ({self.device})")
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
        self.model = AutoModelForCausalLM.from_pretrained(
            self.model_name,
            torch_dtype=torch.float16 if self.device == 'cuda' else torch.float32
        ).to(self.device)

    def query(self, prompt: str) -> str:
        if self.engine == 'ollama':
            return self._query_ollama(prompt)
        elif self.engine == 'hf':
            return self._query_hf(prompt)
        else:
            raise ValueError(f"Unknown engine: {self.engine}")

    def _query_ollama(self, prompt: str) -> str:
        url = f"{self.ollama_host}/api/generate"
        data = {
            "model": self.model_name,
            "prompt": prompt,
            "stream": False
        }
        try:
            resp = requests.post(url, json=data, timeout=120)
            resp.raise_for_status()
            result = resp.json()
            return result.get("response", "[no response]")
        except Exception as e:
            return f"[Ollama API Error: {e}]"

    def _query_hf(self, prompt: str) -> str:
        if self.model is None or self.tokenizer is None:
            self._load_hf_model()
        inputs = self.tokenizer(prompt, return_tensors='pt').to(self.device)
        output_ids = self.model.generate(**inputs, **self.gen_kwargs)
        text = self.tokenizer.decode(output_ids[0], skip_special_tokens=True)
        return text[len(prompt):]

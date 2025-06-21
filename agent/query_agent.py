   import json, subprocess
   from .query_ai import query_ai

   def run_ollama(prompt):
       print("[AI] Querying Mistral via Ollama...")
       result = query_ai({"prompt": prompt})
       if result is None:
           raise RuntimeError("Ollama call failed")
       return result.strip()
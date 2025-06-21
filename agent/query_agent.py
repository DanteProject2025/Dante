   from .query_ai import query_ai

   def run_ollama(prompt):
       """Runs a prompt through Ollama and returns the result"""
       print("[AI] Querying Mistral via Ollama...")

       ollama = query_ai('ollama')  # Assuming you have a function that handles AI querying

       try:
           output = ollama(prompt=prompt)
       except Exception as e:
           raise RuntimeError(f"Ollama call failed with error: {e}")

       if not output or output == "":
           raise RuntimeError("Empty output from Ollama")

       return output.strip()
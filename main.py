import ollama
from memory.memory import ingest_from_folder, collection  # Adjust if import paths differ


model = 'mistral'

def chat_with_model(prompt):
    # Search ChromaDB for relevant context
    results = collection.query(query_texts=[prompt], n_results=5)
    documents = results['documents'][0] if results['documents'] else []
    context = "\n".join(documents)

    # Build the full prompt with memory context
    full_prompt = f"""Use the context below to answer the question as accurately as possible.\n\nContext:\n{context}\n\nQuestion: {prompt}"""

    # Send to the model
    response = ollama.chat(
        model=model,
        messages=[{"role": "user", "content": full_prompt}]
    )
    return response['message']['content']

if __name__ == "__main__":
    print("Your AI assistant is ready. Type 'exit' to quit.\n")
    
    # Load memory from docs (optional to call each time)
    ingest_from_folder('memory/docs')

    while True:
        user_input = input("You: ")
        if user_input.lower() in ["exit", "quit"]:
            break
        reply = chat_with_model(user_input)
        print(f"AI: {reply}\n")

# main.py

from agent.agent import Agent

def main():
    agent = Agent()
    print("Your AI assistant (Dante) is ready. Type 'exit' to quit.\n")
    while True:
        user_input = input("You: ").strip()
        if user_input.lower() in ["exit", "quit"]:
            break
        reply = agent.chat(user_input)
        print(f"AI: {reply}\n")

    # After exit, summarize session
    print("\nGenerating session summary...")
    summary = agent.reflect_and_save_summary()
    print(f"\nSession Summary:\n{summary}\n")

if __name__ == "__main__":
    main()

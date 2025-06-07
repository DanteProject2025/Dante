import ollama

# Load the model you want to use (e.g., 'mistral', 'llama3', 'codellama')
model = 'mistral'  # Make sure it's already pulled via `ollama run mistral`

def chat_with_model(prompt):
    response = ollama.chat(
        model=model,
        messages=[{"role": "user", "content": prompt}]
    )
    return response['message']['content']

if __name__ == "__main__":
    print("Your AI assistant is ready. Type 'exit' to quit.\n")
    while True:
        user_input = input("You: ")
        if user_input.lower() in ["exit", "quit"]:
            break
        reply = chat_with_model(user_input)
        print(f"AI: {reply}\n")
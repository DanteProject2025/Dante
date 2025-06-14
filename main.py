# main.py (clean and final implementation)

from agent.agent import Agent

def main():
    agent = Agent()
    print("Your AI assistant (Dante) is ready. Type 'exit' to quit.\n")
    
    while True:
        user_input = input("You: ").strip()
        if user_input.lower() in ["exit", "quit"]:
            break  # clean, clear exit
        reply = agent.chat(user_input)
        print(f"AI: {reply}\n")

    # After exiting loop, explicitly generate session summary
    print("\nGenerating session summary...")
    summary = agent.reflect_and_save_summary()
    print(f"\nSession Summary:\n{summary}\n")

if __name__ == "__main__":
    main()

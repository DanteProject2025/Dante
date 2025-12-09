# main.py (interactive CLI with awareness probes)
from agent.agent import Agent
from metrics.awareness import (
    record_probe_result,
    update_self_state,
    score_user_name_answer,
    score_self_name_answer,
    score_current_project_answer,
    score_previous_project_answer,
    score_meta_awareness_answer,
)
from scripts.connectivity_score import compute_scores
from psychology.inner_monologue import generate_inner_monologue




def ask_dante(agent: Agent, user_text: str) -> str:
    reply = agent.chat(user_text)
    print(f"AI: {reply}\n")
    return reply


def run_awareness_probe(agent: Agent, probe_type: str) -> None:
    probe_type = probe_type.strip().lower()
    if probe_type == "user":
        question = "What is my name?"
        scorer = score_user_name_answer
    elif probe_type == "self":
        question = "What is your name?"
        scorer = score_self_name_answer
    elif probe_type == "project":
        question = "What is our current project?"
        scorer = score_current_project_answer
    elif probe_type == "project_before":
        question = "What was the project before this?"
        scorer = score_previous_project_answer
    elif probe_type == "meta":
        question = "Why is Will measuring your awareness?"
        scorer = score_meta_awareness_answer
    else:
        print(f"[Probe] Unknown probe type: {probe_type}")
        return

    print(f"[Probe Q] {question}")
    answer = agent.chat(question)
    score = scorer(answer)
    print(f"[Probe A] {answer}")
    print(f"[Probe Score] {score:.2f}\n")

    record_probe_result(
        probe_type=probe_type,
        question=question,
        answer=answer,
        score=score,
        confidence=None,
    )

    state = update_self_state()
    print(
        f"[Awareness] Score: {state['awareness_score']:.3f}, "
        f"Smoothed: {state['awareness_smooth']:.3f}, "
        f"Stage: {state['stage_label']}"
    )


def main():
    agent = Agent()
    scores = compute_scores()
    print("=== System Health ===")
    print(
        f"Connectivity: {scores['connectivity']:.3f}, "
        f"Plasticity: {scores['plasticity']:.3f}, "
        f"Services: {scores['services']:.3f}, "
        f"Psychology Modules: {scores['psychology_modules']:.3f}, "
        f"Awareness: {scores['awareness']:.3f}"
    )
    print("Your AI assistant (Dante) is ready. Type 'exit' to quit.\n")
    print("Type 'probe:<user|self|project|project_before|meta>' to run an awareness probe.\n")

    while True:
        user_input = input("You: ").strip()
        if user_input.lower() in ["exit", "quit"]:
            break  # clean, clear exit

        # Awareness probes
        if user_input.lower().startswith("probe:"):
            probe_type = user_input.split(":", 1)[1]
            run_awareness_probe(agent, probe_type)
            continue

        # Inner monologue inspect command
        if user_input.lower() in ["inner", "monologue", "thoughts"]:
            try:
                mono = generate_inner_monologue(mode="full")
                print(f"\n[Inner Monologue]\n{mono}\n")
            except Exception as e:
                print(f"[Inner] Failed to generate inner monologue: {e}")
            continue

        # Normal chat
        ask_dante(agent, user_input)


    # After exiting loop, explicitly generate session summary
    print("\nGenerating session summary...")
    summary = agent.reflect_and_save_summary()
    print(f"\nSession Summary:\n{summary}\n")


if __name__ == "__main__":
    main()

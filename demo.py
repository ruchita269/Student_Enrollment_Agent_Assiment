"""Run the required 5-turn demonstration conversation."""

from agent.agent import EnrollmentAgent


DEMO_TURNS = [
    "Hi, what programs do you offer in computer science?",
    "What's the application deadline for that?",
    "I already applied. My ID is APP-1042. What's my status?",
    "Can I get a fee waiver?",
    "What documents do I still need to submit?",
]


def run_demo() -> None:
    agent = EnrollmentAgent()
    mode = "LLM (OpenAI)" if __import__("os").getenv("OPENAI_API_KEY") else "Rule-based (offline demo)"

    print("=" * 70)
    print("Student Enrollment Assistant — Demo Conversation")
    print(f"Mode: {mode}")
    print("=" * 70)

    for i, user_input in enumerate(DEMO_TURNS, start=1):
        print(f"\n--- Turn {i} ---")
        print(f"User: {user_input}")
        response = agent.chat(user_input)
        print(f"Agent: {response}")

    print("\n" + "=" * 70)
    print("Demo complete.")
    print("=" * 70)


if __name__ == "__main__":
    run_demo()

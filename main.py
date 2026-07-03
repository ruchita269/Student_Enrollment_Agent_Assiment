"""Interactive CLI for the Student Enrollment Assistant."""

from agent.agent import EnrollmentAgent


def main() -> None:
    agent = EnrollmentAgent()
    print("Student Enrollment Assistant")
    print("Type 'quit' or 'exit' to end the session.\n")

    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not user_input:
            continue
        if user_input.lower() in {"quit", "exit"}:
            print("Goodbye!")
            break

        response = agent.chat(user_input)
        print(f"Agent: {response}\n")


if __name__ == "__main__":
    main()

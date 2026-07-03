"""Session state for multi-turn conversations."""

from dataclasses import dataclass, field


@dataclass
class Session:
    """Tracks conversation history and remembered context within a session."""

    messages: list[dict] = field(default_factory=list)
    applicant_id: str | None = None
    program_name: str | None = None

    def add_user_message(self, content: str) -> None:
        self.messages.append({"role": "user", "content": content})
        self._extract_entities(content)

    def add_assistant_message(self, content: str) -> None:
        self.messages.append({"role": "assistant", "content": content})

    def add_tool_result(self, tool_call_id: str, name: str, result: str) -> None:
        self.messages.append(
            {
                "role": "tool",
                "tool_call_id": tool_call_id,
                "name": name,
                "content": result,
            }
        )

    def _extract_entities(self, content: str) -> None:
        import re

        id_match = re.search(r"\bAPP-\d{4}\b", content, re.IGNORECASE)
        if id_match:
            self.applicant_id = id_match.group(0).upper()

        lower = content.lower()
        program_keywords = [
            ("computer science", "BS Computer Science"),
            ("data science", "MS Data Science"),
            ("mba", "MBA Business Administration"),
            ("business administration", "MBA Business Administration"),
        ]
        for keyword, program in program_keywords:
            if keyword in lower:
                self.program_name = program
                break

    def context_hint(self) -> str:
        """Provide remembered session context to the agent."""
        hints = []
        if self.applicant_id:
            hints.append(f"Known applicant ID: {self.applicant_id}")
        if self.program_name:
            hints.append(f"Program discussed in this session: {self.program_name}")
        if not hints:
            return ""
        return "Session context: " + "; ".join(hints) + "."

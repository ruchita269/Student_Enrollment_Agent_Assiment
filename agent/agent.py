"""Student Enrollment Assistant agent loop with tool calling."""

from __future__ import annotations

import json
import os
import re
from typing import Any, Callable

from agent.session import Session
from tools.enrollment_tools import (
    check_application_status,
    get_deadlines,
    get_program_info,
)

ESCALATION_MESSAGE = (
    "I'd recommend speaking with an enrollment counselor for that. "
    "Would you like me to connect you?"
)

SYSTEM_PROMPT = """You are a helpful Student Enrollment Assistant for a university admissions office.

You help prospective students with:
- Program information (duration, tuition, prerequisites)
- Application deadlines
- Application status checks

Rules:
1. ALWAYS use the available tools to answer questions. Do not invent program details, deadlines, or application statuses.
2. Remember context from earlier in the conversation. If the student already shared their applicant ID or discussed a program, use that information instead of asking again.
3. If a question cannot be answered using your tools (e.g., fee waivers, housing, financial aid policies, scholarships), respond with exactly this escalation message:
   "{escalation}"
4. Be friendly, concise, and professional.
5. When listing programs, mention all relevant computer science offerings if the user asks broadly about computer science.
""".format(
    escalation=ESCALATION_MESSAGE
)

TOOL_SCHEMAS: list[dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "get_program_info",
            "description": "Get details about an academic program including duration, tuition, and prerequisites.",
            "parameters": {
                "type": "object",
                "properties": {
                    "program_name": {
                        "type": "string",
                        "description": "Name of the program, e.g. 'BS Computer Science'",
                    }
                },
                "required": ["program_name"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "check_application_status",
            "description": "Check the application status for a student using their applicant ID.",
            "parameters": {
                "type": "object",
                "properties": {
                    "applicant_id": {
                        "type": "string",
                        "description": "Applicant ID such as APP-1042",
                    }
                },
                "required": ["applicant_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_deadlines",
            "description": "Get application, document submission, and decision notification deadlines for a program.",
            "parameters": {
                "type": "object",
                "properties": {
                    "program_name": {
                        "type": "string",
                        "description": "Name of the program, e.g. 'BS Computer Science'",
                    }
                },
                "required": ["program_name"],
            },
        },
    },
]

TOOL_HANDLERS: dict[str, Callable[..., dict[str, Any]]] = {
    "get_program_info": get_program_info,
    "check_application_status": check_application_status,
    "get_deadlines": get_deadlines,
}


def execute_tool(name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    handler = TOOL_HANDLERS[name]
    return handler(**arguments)


class EnrollmentAgent:
    """Conversational agent that reasons about and executes enrollment tools."""

    def __init__(self, model: str = "gpt-4o-mini", max_tool_rounds: int = 5):
        self.model = model
        self.max_tool_rounds = max_tool_rounds
        self.session = Session()
        self._client = None

    @property
    def client(self):
        if self._client is None:
            try:
                from openai import OpenAI

                self._client = OpenAI()
            except ImportError as exc:
                raise RuntimeError(
                    "OpenAI package is required. Install with: pip install openai"
                ) from exc
        return self._client

    def chat(self, user_message: str) -> str:
        """Process a user message and return the agent's response."""
        self.session.add_user_message(user_message)

        if os.getenv("OPENAI_API_KEY"):
            response = self._chat_with_llm()
        else:
            response = self._chat_with_rules(user_message)

        self.session.add_assistant_message(response)
        return response

    def _chat_with_llm(self) -> str:
        messages: list[dict[str, Any]] = [
            {"role": "system", "content": SYSTEM_PROMPT}
        ]
        if hint := self.session.context_hint():
            messages.append({"role": "system", "content": hint})
        messages.extend(self._openai_compatible_history())

        for _ in range(self.max_tool_rounds):
            completion = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                tools=TOOL_SCHEMAS,
                tool_choice="auto",
            )
            message = completion.choices[0].message

            if not message.tool_calls:
                return message.content or ESCALATION_MESSAGE

            messages.append(
                {
                    "role": "assistant",
                    "content": message.content,
                    "tool_calls": [
                        {
                            "id": tc.id,
                            "type": "function",
                            "function": {
                                "name": tc.function.name,
                                "arguments": tc.function.arguments,
                            },
                        }
                        for tc in message.tool_calls
                    ],
                }
            )

            for tool_call in message.tool_calls:
                args = json.loads(tool_call.function.arguments)
                result = execute_tool(tool_call.function.name, args)
                result_json = json.dumps(result, indent=2)
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": result_json,
                    }
                )

        return ESCALATION_MESSAGE

    def _openai_compatible_history(self) -> list[dict[str, str]]:
        """Return user/assistant turns only (tool turns handled in-loop for LLM)."""
        return [
            {"role": m["role"], "content": m["content"]}
            for m in self.session.messages
            if m["role"] in ("user", "assistant")
        ]

    def _chat_with_rules(self, user_message: str) -> str:
        """
        Rule-based agent loop for demo/offline use.
        Mirrors the tool-calling pattern: reason -> execute tool(s) -> respond.
        """
        lower = user_message.lower()

        if self._should_escalate(lower):
            return ESCALATION_MESSAGE

        tool_results: list[tuple[str, dict[str, Any]]] = []

        if self._needs_program_info(lower):
            program = self.session.program_name or "computer science"
            tool_results.append(("get_program_info", execute_tool("get_program_info", {"program_name": program})))

        if self._needs_deadlines(lower):
            program = self.session.program_name or "BS Computer Science"
            tool_results.append(("get_deadlines", execute_tool("get_deadlines", {"program_name": program})))

        if self._needs_status(lower):
            applicant_id = self.session.applicant_id
            if applicant_id:
                tool_results.append(
                    (
                        "check_application_status",
                        execute_tool("check_application_status", {"applicant_id": applicant_id}),
                    )
                )

        if self._needs_documents(lower):
            applicant_id = self.session.applicant_id
            if applicant_id:
                tool_results.append(
                    (
                        "check_application_status",
                        execute_tool("check_application_status", {"applicant_id": applicant_id}),
                    )
                )

        if not tool_results:
            if "program" in lower or "offer" in lower:
                for name in ["BS Computer Science", "MS Data Science", "MBA Business Administration"]:
                    tool_results.append(
                        ("get_program_info", execute_tool("get_program_info", {"program_name": name}))
                    )
            else:
                return ESCALATION_MESSAGE

        return self._format_response(user_message, tool_results)

    def _should_escalate(self, lower: str) -> bool:
        escalate_topics = [
            "fee waiver",
            "waiver",
            "scholarship",
            "financial aid",
            "housing",
            "dorm",
            "tuition discount",
            "payment plan",
        ]
        return any(topic in lower for topic in escalate_topics)

    def _needs_program_info(self, lower: str) -> bool:
        return any(
            phrase in lower
            for phrase in [
                "program",
                "offer",
                "prerequisite",
                "tuition",
                "duration",
                "degree",
                "major",
            ]
        ) and "deadline" not in lower and "status" not in lower and "document" not in lower

    def _needs_deadlines(self, lower: str) -> bool:
        return "deadline" in lower or "when is the application due" in lower

    def _needs_status(self, lower: str) -> bool:
        return "status" in lower or "applied" in lower and "document" not in lower

    def _needs_documents(self, lower: str) -> bool:
        return "document" in lower or "submit" in lower and "deadline" not in lower

    def _format_response(
        self, user_message: str, tool_results: list[tuple[str, dict[str, Any]]]
    ) -> str:
        parts: list[str] = []

        for tool_name, data in tool_results:
            if "error" in data:
                parts.append(data["error"])
                continue

            if tool_name == "get_program_info":
                parts.append(
                    f"**{data['program_name']}**\n"
                    f"- Duration: {data['duration']}\n"
                    f"- Tuition: {data['tuition']}\n"
                    f"- Prerequisites: {', '.join(data['prerequisites'])}"
                )
            elif tool_name == "get_deadlines":
                parts.append(
                    f"Here are the key deadlines for **{data['program_name']}**:\n"
                    f"- Application deadline: {data['application_deadline']}\n"
                    f"- Document submission deadline: {data['document_submission_deadline']}\n"
                    f"- Decision notification date: {data['decision_notification_date']}"
                )
            elif tool_name == "check_application_status":
                msg = (
                    f"**Application Status for {data['applicant_name']}** (ID: {self.session.applicant_id})\n"
                    f"- Program: {data['program_applied']}\n"
                    f"- Status: {data['status']}\n"
                    f"- Next step: {data['next_step']}"
                )
                if data.get("documents_still_needed"):
                    docs = ", ".join(data["documents_still_needed"])
                    msg += f"\n- Documents still needed: {docs}"
                parts.append(msg)

        if len(parts) > 1 and self._needs_program_info(user_message.lower()):
            intro = (
                "We offer several programs. Here is our computer science offering "
                "(we also have graduate programs in related fields):\n\n"
            )
            return intro + "\n\n".join(parts)

        return "\n\n".join(parts)

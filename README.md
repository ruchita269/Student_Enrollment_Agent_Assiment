# Student Enrollment Assistant Agent

A conversational AI agent for a university admissions office. It answers questions about programs, deadlines, and application status by calling tools backed by mock data — not by relying on LLM knowledge alone.

## Project Structure

```
├── agent/
│   ├── agent.py       # Agent loop with tool calling and escalation
│   └── session.py     # Multi-turn session memory
├── tools/
│   ├── mock_data.py   # 3 programs, 3 applicants, deadlines
│   └── enrollment_tools.py
├── demo.py            # Required 5-turn test conversation
├── main.py            # Interactive CLI
└── requirements.txt
```

## Tools

| Tool | Input | Returns |
|------|-------|---------|
| `get_program_info` | `program_name: str` | Program name, duration, tuition, prerequisites |
| `check_application_status` | `applicant_id: str` | Applicant name, program, status, next step |
| `get_deadlines` | `program_name: str` | Application, document, and decision deadlines |

## Setup

```bash
pip install -r requirements.txt
```

Optional — enable LLM-powered reasoning with OpenAI:

```bash
set OPENAI_API_KEY=your-key-here   # Windows
export OPENAI_API_KEY=your-key-here # macOS/Linux
```

Without an API key, the agent runs in **offline demo mode** using the same tool-calling loop with rule-based intent detection (sufficient for the assignment demo).

## Run

**5-turn demo (assignment test conversation):**

```bash
python demo.py
```

**Interactive chat:**

```bash
python main.py
```

## Agent Behavior

1. Receives a user message and decides which tool(s) to call
2. Executes tools against mock data and formulates a natural language response
3. Remembers session context (applicant ID, program discussed) across turns
4. Escalates gracefully when a question is outside tool scope (e.g., fee waivers)

## Mock Data

**Programs:** BS Computer Science, MS Data Science, MBA Business Administration

**Applicants:** APP-1042, APP-2089, APP-3156

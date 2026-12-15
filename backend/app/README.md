# AI Travel Agent

The Planner organizes travel preferences, identifies missing details, and
proposes tasks such as searching for flights and hotels, researching the
destination, building an itinerary, and checking the budget. It does not yet
run searches or make bookings.

## Setup

Use Python 3.14 or later and `uv`. Run all commands from `backend/app`, the
directory containing [pyproject.toml](pyproject.toml).

```bash
uv sync --locked
```

The [unit tests](#run-tests-without-api-calls) run without credentials.
To use the playground, start the server, or run live integration tests, set
the following variables in your environment or in `backend/app/.env`.
Replace the placeholders and keep the file out of Git.

```dotenv
OPENAI_API_KEY=<your-api-key>
OPENAI_MODEL=<model-that-supports-structured-outputs>
```

## Planner Playground

Try travel requests in your terminal without starting the server.
**Each request calls the OpenAI API and may incur charges**, even when
integration tests are disabled.

```bash
uv run python -m scripts.playground
```

```text
AI Travel Agent — Planner Playground
Type 'exit' to quit.

You: Find flights to Rome for my girlfriend and me,
and we have a budget of 15,000 BRL for a seven-day trip.
```

End a line with a comma to continue typing on the next line. The playground
treats each request independently, so include the original details when
adding new information. Type `exit` to quit.

The terminal displays the JSON under `Planner response` and the elapsed time
under `Execution time`. In this example, the Planner asks for the departure
city and date. The Planner asks questions in the user's language.

```json
{
  "preferences": {
    "origin": null,
    "destination": "Rome",
    "departure_date": null,
    "return_date": null,
    "duration_days": 7,
    "budget": "15000",
    "budget_scope": null,
    "currency": "BRL",
    "travelers": 2,
    "interests": [],
    "accommodation": null,
    "travel_purpose": null,
    "travel_pace": null
  },
  "tasks": [
    {
      "task_type": "SEARCH_FLIGHTS",
      "description": "Find flights to Rome",
      "dependencies": []
    }
  ],
  "missing_information": ["origin", "departure_date"],
  "requires_clarification": true,
  "clarification_question": "Which city are you leaving from, and when do you plan to depart?"
}
```

The [playground](tests/scripts/playground.py) sends your text directly to the
model using the [Planner prompt](src/agents/planner/prompt.py) and validates
the output against [`PlannerResponse`](src/agents/planner/schemas.py).
The [semantic checks](src/agents/planner/validation.py) keep selected tasks
when details are missing or contradictory. A return before departure or a
duration that disagrees with the dates prompts a question. Duration counts
elapsed days, with one day for a same-day visit. Malformed structured output,
such as an impossible calendar date, fails parsing separately.

The model supplies localized questions. Python can repair missing or
off-topic questions in English and Portuguese without another model call.

Both the playground and the Planner Agent use the same
[dependency resolver](src/agents/planner/dependencies.py). It keeps the first
description for each selected task type and replaces all model-supplied
dependencies. Flight searches, hotel searches, and destination research can
run in parallel. The itinerary depends on whichever of those tasks are present.
Budget validation depends on the selected flight, hotel, and itinerary tasks.

The agent tests call [`plannerAgent`](src/agents/planner/agent.py) with a
`TravelPreferences` object.

## FastAPI server

```bash
uv run uvicorn src.main:app --env-file .env --reload
```

Open the [interactive API documentation](http://127.0.0.1:8000/docs).
The server does not yet expose an HTTP endpoint for the Planner.

## Run tests without API calls

The unit tests use mock models. Run the Planner tests alone or the full
suite with live integrations disabled.

```bash
# Run the Planner schema and agent unit tests
uv run pytest tests/unit/agents/planner

# Run the full suite and show why live tests were skipped
RUN_OPENAI_INTEGRATION=0 uv run pytest tests -rs
```

## OpenAI integration tests

**These commands make live API calls and may incur charges.**
Set `RUN_OPENAI_INTEGRATION=1` only for the command you want to run.

The [Planner tests](tests/integration/agents/planner/test_planner.py) cover
complete and incomplete requests, hotel-only and flight-only searches,
informal Portuguese, conflicting details, prompt injection, and requests
unrelated to travel.

```bash
RUN_OPENAI_INTEGRATION=1 uv run pytest tests/integration/agents/planner
```

The [model test](tests/integration/llm/test_openai.py) checks the response
and prints token usage metadata.

```bash
RUN_OPENAI_INTEGRATION=1 uv run pytest -s tests/integration/llm/test_openai.py
```

# AI Travel Agent — Backend 💻

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://shieldcn.dev/header/surface.svg?title=AI+Travel+Agent+—+Backend&subtitle=FastAPI+%2B+LangGraph+API+for+conversational+travel+planning&mode=dark" />
    <img alt="AI Travel Agent — Backend" src="https://shieldcn.dev/header/surface.svg?title=AI+Travel+Agent+—+Backend&subtitle=FastAPI+%2B+LangGraph+API+for+conversational+travel+planning&mode=light" />
  </picture>
</p>

<p align="center">
  <a href="#about">About</a> •
  <a href="#tech">Technologies</a> •
  <a href="#started">Getting Started</a> •
  <a href="#routes">API Endpoints</a> •
  <a href="#tests">Tests</a> •
  <a href="#colab">Collaborators</a> •
  <a href="#contribute">Contribute</a>
</p>

<p align="center"><b>The backend turns a conversation into a travel plan. Try it in the terminal or send a chat request.</b></p>

<p align="center">
  <a href="https://github.com/carlosEA28/AI-Travel-Agent/stargazers">
    <img src="https://shieldcn.dev/github/stars/carlosEA28/AI-Travel-Agent.svg?variant=secondary" alt="GitHub stars" />
  </a>
  <a href="https://github.com/carlosEA28/AI-Travel-Agent/network/members">
    <img src="https://shieldcn.dev/github/forks/carlosEA28/AI-Travel-Agent.svg?variant=secondary" alt="GitHub forks" />
  </a>
  <a href="https://github.com/carlosEA28/AI-Travel-Agent/blob/main/LICENSE">
    <img src="https://shieldcn.dev/github/license/carlosEA28/AI-Travel-Agent.svg?variant=secondary" alt="License" />
  </a>
  <a href="https://github.com/carlosEA28/AI-Travel-Agent/commits/main">
    <img src="https://shieldcn.dev/github/last-commit/carlosEA28/AI-Travel-Agent.svg?variant=secondary" alt="Last commit" />
  </a>
  <a href="https://www.python.org/">
    <img src="https://shieldcn.dev/badge/Python-3.14+-blue.svg?logo=python&variant=secondary" alt="Python 3.14+" />
  </a>
  <a href="https://fastapi.tiangolo.com/">
    <img src="https://shieldcn.dev/badge/FastAPI-0055F5.svg?logo=fastapi&variant=secondary" alt="FastAPI" />
  </a>
</p>

<details>
<summary>Table of Contents</summary>

- [📌 About](#about)
- [💻 Technologies](#tech)
- [🚀 Getting Started](#started)
  - [Prerequisites](#prerequisites)
  - [Cloning](#cloning)
  - [Environment Variables](#environment-variables)
  - [Starting](#starting)
- [📍 API Endpoints](#routes)
- [🧪 Tests](#tests)
- [🤝 Collaborators](#colab)
- [📫 Contribute](#contribute)

</details>

## 📌 About

The backend turns a conversation into a travel plan. Try it in the
[terminal](#conversational-playground) or send a [chat request](#chat-api).
The mobile app does not call this endpoint yet.

## 💻 Technologies

The following tools were used in the construction of the project:

- [Python](https://www.python.org/) — 3.14+
- [uv](https://docs.astral.sh/uv/) — Python package manager
- [FastAPI](https://fastapi.tiangolo.com/) — web framework
- [LangChain](https://python.langchain.com/) & [LangGraph](https://langchain-ai.github.io/langgraph/) — LLM orchestration and stateful workflows
- [Pydantic](https://docs.pydantic.dev/) — data validation and settings
- [OpenAI](https://openai.com/) — language model provider

## 🚀 Getting Started

Here you describe how to run the project locally.

### Prerequisites

Here you list all prerequisites necessary for running the project:

- [Python 3.14+](https://www.python.org/)
- [uv](https://docs.astral.sh/uv/)
- [Git](https://git-scm.com/)

### Cloning

How to clone the project:

```bash
git clone https://github.com/carlosEA28/AI-Travel-Agent.git
cd AI-Travel-Agent/backend/app
```

### Environment Variables

Use the `.env.example` as reference to create your configuration file `.env` with your credentials:

```dotenv
OPENAI_API_KEY=<your-api-key>
OPENAI_MODEL=<model-that-supports-structured-outputs>
```

### Starting

Run all commands from `backend/app/`, the directory containing `pyproject.toml`.

```bash
uv sync --locked
uv run uvicorn src.main:app --reload
```

Open [Swagger UI](http://127.0.0.1:8000/docs) or send a request from another terminal. **Chat requests and playground messages call OpenAI and may incur charges.**

## 📍 API Endpoints

Here you can list the main routes of the API, and what are their expected request bodies.

| Route | Description |
|-------|-------------|
| `POST /api/v1/chat` | Creates or resumes a travel planning conversation thread |

### POST /api/v1/chat

**REQUEST**
```json
{
  "message": "Find flights to Rome for two people.",
  "thread_id": "8e1250cc-d791-4730-b62c-916efe3fb1ba"
}
```

**RESPONSE**
```json
{
  "message": "...",
  "thread_id": "8e1250cc-d791-4730-b62c-916efe3fb1ba",
  "status": "awaiting_clarification",
  "preferences": {}
}
```

Statuses:
- `awaiting_clarification` — answer the question in `message` using the same thread ID.
- `plan_ready` — review the reply and preferences. Send changes in the same thread.

## 🧪 Tests

The unit tests use mock models. Run the API tests alone or the full suite with live integrations disabled.

```bash
# Run the route and chat service tests
uv run pytest tests/unit/api

# Run the full suite and show why live tests were skipped
RUN_OPENAI_INTEGRATION=0 uv run pytest tests -rs
```

## 🤝 Collaborators

Special thank you for all people that contributed to this project.

<table>
  <tr>
    <td align="center">
      <a href="#">
        <img src="https://avatars.githubusercontent.com/u/61896274?v=4" width="100px;" alt="Fernanda Kipper Profile Picture"/><br>
        <sub><b>Fernanda Kipper</b></sub>
      </a>
    </td>
  </tr>
</table>

## 📫 Contribute

Here you will explain how other developers can contribute to the project:

1. `git clone https://github.com/carlosEA28/AI-Travel-Agent.git`
2. `git checkout -b feature/NAME`
3. Follow commit patterns
4. Open a Pull Request explaining the problem solved or feature made; if it exists, append a screenshot of visual modifications and wait for the review!

### Documentations that might help

[📝 How to create a Pull Request](https://www.atlassian.com/br/git/tutorials/making-a-pull-request)

[💾 Commit pattern](https://gist.github.com/joshbuchea/6f47e86d2510bce28f8e7f42ae84c716)

## 📃 License

This project is under [MIT](./LICENSE) license.

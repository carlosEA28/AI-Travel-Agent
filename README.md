# AI Travel Agent 💻

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://shieldcn.dev/header/gradient.svg?title=AI+Travel+Agent&subtitle=An+AI-powered+travel+agent+that+turns+a+conversation+into+a+travel+plan&mode=dark" />
    <img alt="AI Travel Agent" src="https://shieldcn.dev/header/gradient.svg?title=AI+Travel+Agent&subtitle=An+AI-powered+travel+agent+that+turns+a+conversation+into+a+travel+plan&mode=light" />
  </picture>
</p>

<p align="center">
  <a href="#about">About</a> •
  <a href="#tech">Technologies</a> •
  <a href="#started">Getting Started</a> •
  <a href="#routes">API Endpoints</a> •
  <a href="#mobile">Mobile App</a> •
  <a href="#colab">Collaborators</a> •
  <a href="#contribute">Contribute</a>
</p>

<p align="center"><b>An AI-powered travel agent that turns a conversation into a travel plan.</b></p>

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
- [📱 Mobile App](#mobile)
- [🤝 Collaborators](#colab)
- [📫 Contribute](#contribute)

</details>

## 📌 About

AI Travel Agent is a project split into two parts:

- **Backend** (`backend/app/`): FastAPI + LangGraph API that manages conversation threads, extracts user preferences, consolidates travel planning tasks, and generates conversational responses about travel plans.
- **Mobile** (`mobile/`): Expo (React Native) app with the **Linha Viva** design system and an interactive travel planning prototype (Living Line).

## 💻 Technologies

The following tools were used in the construction of the project:

- [Python](https://www.python.org/) — 3.14+
- [uv](https://docs.astral.sh/uv/) — Python package manager
- [FastAPI](https://fastapi.tiangolo.com/) — web framework
- [LangChain](https://python.langchain.com/) & [LangGraph](https://langchain-ai.github.io/langgraph/) — LLM orchestration and stateful workflows
- [Pydantic](https://docs.pydantic.dev/) — data validation and settings
- [OpenAI](https://openai.com/) — language model provider
- [Expo](https://expo.dev/) & [React Native](https://reactnative.dev/) — mobile app
- [TypeScript](https://www.typescriptlang.org/) — mobile language

## 🚀 Getting Started

Here you describe how to run the project locally.

### Prerequisites

Here you list all prerequisites necessary for running the project:

- [Python 3.14+](https://www.python.org/)
- [uv](https://docs.astral.sh/uv/)
- [Node.js](https://nodejs.org/) and npm (for the mobile app)
- [Git](https://git-scm.com/)

### Cloning

How to clone the project:

```bash
git clone https://github.com/carlosEA28/AI-Travel-Agent.git
cd AI-Travel-Agent
```

### Environment Variables

Use the `.env.example` as reference to create your configuration file `.env` with your credentials:

```dotenv
OPENAI_API_KEY=<your-api-key>
OPENAI_MODEL=<model-that-supports-structured-outputs>
```

### Starting

**Backend** — run from `backend/app/`:

```bash
uv sync --locked
uv run uvicorn src.main:app --reload
```

**Mobile** — run from `mobile/`:

```bash
npm ci
npx expo start
```

**Interactive prototype** (no Expo, API keys, or backend required):

Open `mobile/design/prototype/index.html` directly in a browser, or serve it locally:

```sh
python3 -m http.server 4186 --bind 127.0.0.1 --directory mobile/design/prototype
```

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

## 📱 Mobile App

The mobile app lives in `mobile/` and includes:

- **Linha Viva design system** — design tokens, typography, and components (button, icon, themed text, bottom sheet, route line, voice wave, animated icon).
- **Interactive prototype** — travel planning and itinerary flow in English, eight screens (assistant, planning, summary, explore, itinerary, budget, review, trips), simulated voice input, BRL (Brazilian reais) budget, and reduced motion support.
- **Design documentation** — `design/README.md`, `design/PRODUCT.md`, visual directions, experience docs, market research, per-screen prototype plans, and polish report.

Run from `mobile/`:

```bash
npm ci
npx expo start
npx expo lint
npx tsc --noEmit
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

Here you will explain how other developers can contribute to the project. For example, explaining how to create branches, which patterns to follow, and how to open a pull request:

1. `git clone https://github.com/carlosEA28/AI-Travel-Agent.git`
2. `git checkout -b feature/NAME`
3. Follow commit patterns
4. Open a Pull Request explaining the problem solved or feature made; if it exists, append a screenshot of visual modifications and wait for the review!

### Documentations that might help

[📝 How to create a Pull Request](https://www.atlassian.com/br/git/tutorials/making-a-pull-request)

[💾 Commit pattern](https://gist.github.com/joshbuchea/6f47e86d2510bce28f8e7f42ae84c716)

## 📃 License

This project is under [MIT](./LICENSE) license.

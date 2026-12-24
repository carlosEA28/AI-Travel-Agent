# Route — AI Travel Agent 💻

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://shieldcn.dev/header/dots.svg?title=Route+—+AI+Travel+Agent&subtitle=Compare+destinations,+build+an+itinerary+and+see+how+a+change+affects+your+budget.&mode=dark" />
    <img alt="Route — AI Travel Agent" src="https://shieldcn.dev/header/dots.svg?title=Route+—+AI+Travel+Agent&subtitle=Compare+destinations,+build+an+itinerary+and+see+how+a+change+affects+your+budget.&mode=light" />
  </picture>
</p>

<p align="center">
  <a href="#about">About</a> •
  <a href="#tech">Technologies</a> •
  <a href="#started">Getting Started</a> •
  <a href="#layout">Layout</a> •
  <a href="#colab">Collaborators</a> •
  <a href="#contribute">Contribute</a>
</p>

<p align="center"><b>Route helps travelers compare destinations, build an itinerary and see how a change affects their budget.</b></p>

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
  <a href="https://expo.dev/">
    <img src="https://shieldcn.dev/badge/Expo-000.svg?logo=expo&variant=secondary" alt="Expo" />
  </a>
  <a href="https://reactnative.dev/">
    <img src="https://shieldcn.dev/badge/React_Native-20232A.svg?logo=react&variant=secondary" alt="React Native" />
  </a>
  <a href="https://www.typescriptlang.org/">
    <img src="https://shieldcn.dev/badge/TypeScript-3178C6.svg?logo=typescript&variant=secondary" alt="TypeScript" />
  </a>
</p>

<details>
<summary>Table of Contents</summary>

- [📌 About](#about)
- [💻 Technologies](#tech)
- [🚀 Getting Started](#started)
  - [Prerequisites](#prerequisites)
  - [Cloning](#cloning)
  - [Starting](#starting)
- [🎨 Layout](#layout)
- [🤝 Collaborators](#colab)
- [📫 Contribute](#contribute)

</details>

## 📌 About

Route helps travelers compare destinations, build an itinerary and see how a change affects their budget. This directory contains the interactive **Living Line** prototype, the [design documentation](design/README.md) and the Expo mobile project. Run the commands below from `mobile/`.

## 💻 Technologies

The following tools were used in the construction of the project:

- [Expo](https://expo.dev/) & [React Native](https://reactnative.dev/) — mobile app
- [TypeScript](https://www.typescriptlang.org/) — mobile language
- [Expo Router](https://docs.expo.dev/router/introduction.md) — navigation and routing
- [EAS](https://docs.expo.dev/eas/index.md) — build, sign, submit, and over-the-air updates

## 🚀 Getting Started

Here you describe how to run the project locally.

### Prerequisites

Here you list all prerequisites necessary for running the project:

- [Node.js](https://nodejs.org/) and npm
- [Git](https://git-scm.com/)

### Cloning

How to clone the project:

```bash
git clone https://github.com/carlosEA28/AI-Travel-Agent.git
cd AI-Travel-Agent/mobile
```

### Starting

Run all commands from `mobile/`.

```bash
npm ci
npx expo start
```

Use the Expo terminal menu to select a device or run `npm run android`, `npm run ios` (macOS with Xcode), or `npm run web`. The HTML design preview runs independently from Expo.

## 🎨 Layout

![Prototype preview](design/prototype/preview.png)

Run the interactive prototype (no Expo, API keys, or backend required):

Open [design/prototype/index.html](design/prototype/index.html) directly in a browser. Fonts, images and sample data are embedded for offline use. Voice input is simulated. The prototype runs without a microphone, API keys or a backend.

For a local preview, use Python 3:

```sh
python3 -m http.server 4186 --bind 127.0.0.1 --directory design/prototype
```

- [Open the prototype](http://127.0.0.1:4186/index.html)
- [Explore all eight screens](http://127.0.0.1:4186/index.html#gallery)
- [View the screenshots](design/prototype/preview.png)

The reference viewport is 390 × 844. The demo uses US English and Brazilian reais (BRL). Each gallery frame has its own state. Stay in one frame to follow a trip and reload to reset it.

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

See `mobile/LICENSE` for the mobile application.

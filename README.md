# sandee.dev — Portfolio

Personal developer portfolio for **Sandee**, built with plain HTML, CSS and JavaScript
(no frameworks, no build step) and deployed automatically to GitHub Pages via GitHub Actions.

🔗 Live site: https://sd789s.github.io

## Features

- Light/dark theme toggle (persisted in `localStorage`, respects OS preference on first visit)
- Animated hero (typing effect, floating avatar, drifting background blobs)
- Scroll-triggered reveal animations and animated stat counters
- Responsive layout with a mobile nav menu
- Project showcase for:
  - **Snake · Web Edition** — playable Canvas/JS snake game (`projects/snake-web/`)
  - **Neon Snake Arcade** — Pygame desktop snake game (`projects/snake_game_python.py`)
  - **Prestige Stay** — Tkinter hotel booking engine (`projects/acoda.py`)

## Project structure

```
index.html              # main page
css/style.css           # theme variables, layout, animations
js/script.js            # theme toggle, reveal-on-scroll, typing effect, nav
assets/                 # avatar + generated project cover art (SVG)
projects/                # source of the featured projects
.github/workflows/deploy.yml  # GitHub Actions → GitHub Pages deployment
```

## Deployment

Every push to `main` triggers `.github/workflows/deploy.yml`, which uploads the repository
as a Pages artifact and publishes it with `actions/deploy-pages`.

**One-time setup:** in the repo's *Settings → Pages*, set **Build and deployment → Source**
to **GitHub Actions** (instead of "Deploy from a branch").

## Local preview

No build tools needed — just serve the folder statically, e.g.:

```bash
python -m http.server 8080
```

Then open `http://localhost:8080`.

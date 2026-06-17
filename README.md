# Marble World Tour

**Generate explorable 3D worlds from a sentence, then fly a cinematic camera through them and export the tour to video.** Built on World Labs' **Marble** API (text → 3D Gaussian-splat scenes), rendered in the browser with Three.js + the Spark splat renderer. Built at a Soma Capital hackathon.

![World Labs Marble](https://img.shields.io/badge/World_Labs-Marble-7C3AED)
![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Three.js](https://img.shields.io/badge/Three.js-Spark_renderer-000000?logo=three.js&logoColor=white)
![Node.js](https://img.shields.io/badge/Node.js-Express-339933?logo=node.js&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

![Medieval Worlds — browser gallery tour](docs/demo.gif)

> Three of the generated worlds, each created from a single text prompt and rendered in the browser gallery. Drag to look around any world; **Record Tour** exports the full fly-through.

---

## What it does

A complete **text → 3D world → video** pipeline:

1. **Generate** — Python scripts send rich text prompts to the Marble API, which returns photorealistic 3D scenes as `.spz` (compressed Gaussian splats). Five medieval worlds are generated in parallel: a **village square**, a **farm**, a **tavern interior**, a **cottage at night**, and a **market street**.
2. **Explore** — an interactive web gallery (Three.js + [Spark](https://github.com/sparkjsdev/spark)) **auto-discovers every generated splat** and lets you switch between worlds and drag to look around each one.
3. **Record** — one click captures the canvas via the `MediaRecorder` API and exports a `.webm` cinematic tour.
4. **(Optional) Play** — `ClickToSwitchWorld.cs` is a reusable Unity component for dropping the same worlds into a game and teleporting between them.

## How it works

**Generation (`generate_all_worlds.py`)** — the interesting part is the async orchestration:
- Kicks off all 5 worlds in parallel via `POST /marble/v1/worlds:generate` (model `Marble 0.1-plus`).
- Polls each operation (`GET /marble/v1/operations/{id}`) until `done`.
- Streams the full-res `.spz` for each finished world to disk.

**Rendering (`video-app/`)** — a tiny Express server (`server.js`) exposes `GET /api/worlds` (it scans `spz-files/`, so any `.spz` you add shows up automatically) and serves the splats; `index.html` uses Three.js + Spark for GPU-accelerated rendering with a **world selector**, a **drag-to-look** camera, and a one-click **Record Tour** that exports a `.webm`.

**Game integration (`ClickToSwitchWorld.cs`)** — a Unity `MonoBehaviour` that toggles world GameObjects and teleports the player to per-world spawn points. (Reusable component; bring your own scene.)

## Tech Stack

**Generation** Python · `httpx` · World Labs Marble API
**Rendering** Three.js · Spark (`@sparkjsdev/spark`) · Canvas `MediaRecorder`
**Server** Node.js · Express
**Game** Unity (C#)

## Getting Started

> **Note on assets:** generated `.spz` worlds are ~25–30 MB each, so they're **not committed** (git-ignored). You generate your own (below) or drop existing `.spz` files into `spz-files/`.

**1 · Generate worlds** (needs a [World Labs API key](https://platform.worldlabs.ai)):
```bash
export WLT_API_KEY="your-api-key-here"
uv run --with httpx generate_all_worlds.py     # or: pip install httpx && python generate_all_worlds.py
```
Outputs `world1_village_square.spz` … `world5_market.spz`. Move them into `spz-files/`.

**2 · View + record the tour:**
```bash
cd video-app
npm install
npm start                 # → http://localhost:3200
```

## Project Structure

```
marble-world-tour/
├── generate_all_worlds.py     # parallel text→world generation + download
├── generate_splat.py          # single-world example
├── generate_tavern.py         # single-scene example
├── video-app/                 # Express + Three.js/Spark viewer & recorder
│   ├── server.js
│   └── index.html
├── ClickToSwitchWorld.cs      # reusable Unity world-switch component
├── marble-api-gaussian-splat-guide.md   # field guide to the Marble API
└── spz-files/                 # generated splats live here (git-ignored)
```

## Notes

- A practical **field guide to the Marble API + Gaussian splats** lives in [`marble-api-gaussian-splat-guide.md`](marble-api-gaussian-splat-guide.md).
- API keys are read from the `WLT_API_KEY` environment variable — never hardcode them.

## License

[MIT](LICENSE) © 2025 Ayush Sharma · *World Labs and Marble are trademarks of their respective owners; this project only calls the public API.*

## Author

**Ayush Sharma** — Principal Data Scientist / ML & AI Engineer
🌐 [asharma353.github.io](https://asharma353.github.io/) · 💻 [github.com/asharma353](https://github.com/asharma353) · 💼 [linkedin.com/in/ayushsharma1](https://www.linkedin.com/in/ayushsharma1)

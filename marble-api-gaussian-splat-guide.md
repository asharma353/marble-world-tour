# 🌍 Marble API — Complete Guide to Generating Gaussian Splats

> Based on the [World Labs Starter Kit](https://worldlabs.notion.site/Starter-Kit-30d8950a1bef806e90a5e030c6382297)

---

## Table of Contents

1. [What is Marble?](#what-is-marble)
2. [What is a Gaussian Splat?](#what-is-a-gaussian-splat)
3. [Account Setup & Credits](#account-setup--credits)
4. [Authentication](#authentication)
5. [API Quickstart — Generate a Gaussian Splat](#api-quickstart--generate-a-gaussian-splat)
   - [Step 1: Trigger World Generation](#step-1-trigger-world-generation)
   - [Step 2: Poll for Completion](#step-2-poll-for-completion)
   - [Step 3: Download the Splat](#step-3-download-the-splat)
6. [Input Types](#input-types)
   - [Text to World](#text-to-world)
   - [Image to World](#image-to-world)
   - [Multi-Image to World](#multi-image-to-world)
   - [Video to World](#video-to-world)
7. [Output Formats Explained](#output-formats-explained)
8. [Python Client (Recommended)](#python-client-recommended)
9. [JavaScript / Node.js CLI](#javascript--nodejs-cli)
10. [Rendering Splats in the Browser with Spark 2.0](#rendering-splats-in-the-browser-with-spark-20)
11. [Unity Integration](#unity-integration)
12. [WebXR Export](#webxr-export)
13. [File Conversion — SPZ → PLY](#file-conversion--spz--ply)
14. [Splat Toolbox & Viewers](#splat-toolbox--viewers)
15. [Example Repos & Projects](#example-repos--projects)
16. [Example Downloadable Worlds](#example-downloadable-worlds)
17. [Marble Product Feature Videos](#marble-product-feature-videos)
18. [Key Links & Resources](#key-links--resources)

---

## What is Marble?

**Marble** is World Labs' generative world model and API for building persistent, spatially consistent 3D worlds. It powers the full pipeline from creative input to 3D-ready output.

**Marble can:**
- Generate high-fidelity worlds from **text, images, multi-image, and video**
- Export as **Gaussian splats, collider meshes, and video**
- Integrate directly into your pipeline via **REST API**

**Key Links:**
- 🌎 Marble App: https://marble.worldlabs.ai
- 🔗 Docs: https://docs.worldlabs.ai
- 💻 API Platform: https://platform.worldlabs.ai
- 📖 API Docs: https://docs.worldlabs.ai/api
- 🎥 YouTube Tutorials: https://www.youtube.com/@WorldLabsAI
- 📚 Inspiration & Case Studies: https://www.worldlabs.ai/labs

**Video Introductions:**
- [World Labs Overview — YouTube](https://www.youtube.com/watch?v=MPUdY6WSapw)
- [Marble Demo — YouTube](https://www.youtube.com/watch?v=AS6YDRkhC2A)

---

## What is a Gaussian Splat?

A **Gaussian splat** is a point-based 3D representation composed of millions of tiny anisotropic (directionally-aware) blobs instead of traditional triangles. It enables photorealistic rendering in real time — especially well-suited for immersive 3D scenes, VR, game environments, and web rendering.

### File Types from Marble

| Extension | Description |
|-----------|-------------|
| `.spz` | Compressed splat format — smaller download, best for web development (default recommendation) |
| `.ply` | Raw point cloud format — large, unoptimized, mainly for tooling or conversion |
| `.rad` | Streaming-optimized splats with LOD (Level of Detail) — best for massive scenes with 1M+ splats |
| `.glb` | Mesh export (collider mesh, not a Gaussian splat) — use in game engines |

---

## Account Setup & Credits

### 1. Create an Account
Register at https://platform.worldlabs.ai

### 2. Apply a Coupon Code (if you have one)
- You **must create an account first** before applying any coupon codes
- Redeem in: **Manage Account → Promo Code** (for a free Max Subscription)
- API credits are redeemed via: **Platform Website → Billing tab → Apply Promo Code**
- Free credits: **35,000 API Credits**

> ⚠️ A **Pro account** is required to download splats and/or collider meshes.

### 3. Get Your API Key
1. Log in at https://platform.worldlabs.ai
2. Navigate to **API Keys**
3. Create and copy your key
4. Set it as an environment variable:

```bash
export WLT_API_KEY="your-api-key-here"
```

---

## Authentication

All API requests require the following header:

```
WLT-Api-Key: YOUR_API_KEY
```

**Base URL:** `https://api.worldlabs.ai`

---

## API Quickstart — Generate a Gaussian Splat

World generation is **asynchronous** and takes approximately **5 minutes**. The workflow is:

```
POST /worlds:generate  →  GET /operations/{id}  →  GET /worlds/{id}  →  Download .spz
```

---

### Step 1: Trigger World Generation

**Endpoint:** `POST /marble/v1/worlds:generate`

**Text prompt example (curl):**
```bash
curl -X POST https://api.worldlabs.ai/marble/v1/worlds:generate \
  -H "WLT-Api-Key: $WLT_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "display_name": "My First World",
    "world_prompt": {
      "type": "text",
      "text_prompt": "A cozy cabin in an autumn forest at golden hour"
    }
  }'
```

**Response:**
```json
{
  "operation_id": "op_abc123xyz"
}
```

Save the `operation_id` — you'll use it to poll for completion.

**Model options:**
- `"Marble 0.1-mini"` — faster, lower cost
- `"Marble 0.1-plus"` — default, higher quality

To specify a model, add `"model": "Marble 0.1-mini"` inside `world_prompt`.

---

### Step 2: Poll for Completion

**Endpoint:** `GET /marble/v1/operations/{operation_id}`

```bash
curl https://api.worldlabs.ai/marble/v1/operations/op_abc123xyz \
  -H "WLT-Api-Key: $WLT_API_KEY"
```

**Response when still processing:**
```json
{
  "done": false,
  "operation_id": "op_abc123xyz"
}
```

**Response when complete:**
```json
{
  "done": true,
  "response": {
    "world_id": "world_xyz789"
  }
}
```

Poll this endpoint every ~15–30 seconds until `done` is `true`.

---

### Step 3: Download the Splat

**Endpoint:** `GET /marble/v1/worlds/{world_id}`

```bash
curl https://api.worldlabs.ai/marble/v1/worlds/world_xyz789 \
  -H "WLT-Api-Key: $WLT_API_KEY"
```

**Response includes:**
```json
{
  "assets": {
    "splats": {
      "spz_urls": {
        "100k": "https://...",
        "500k": "https://...",
        "full_res": "https://..."
      }
    },
    "mesh": {
      "collider_mesh_url": "https://...world.glb"
    },
    "imagery": {
      "pano_url": "https://..."
    },
    "caption": "A cozy cabin...",
    "thumbnail_url": "https://..."
  }
}
```

Download the splat:
```bash
curl -o my_world.spz "$(the spz_url from the response)"
```

> **Tip:** Use `full_res` for the highest quality. Use `100k` or `500k` for lighter files during development.

---

## Input Types

### Text to World

```json
{
  "display_name": "Jazz Lounge",
  "world_prompt": {
    "type": "text",
    "text_prompt": "A cozy modern interior jazz lounge with warm lighting"
  }
}
```

---

### Image to World

First, prepare an upload slot:

```bash
curl -X POST https://api.worldlabs.ai/marble/v1/media-assets:prepare_upload \
  -H "WLT-Api-Key: $WLT_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "file_name": "my_photo.jpg",
    "kind": "image",
    "extension": "jpg"
  }'
```

This returns a `media_asset_id` and a signed upload URL. Upload your file to that URL, then generate:

```json
{
  "display_name": "World from Image",
  "world_prompt": {
    "type": "image",
    "image_prompt": {
      "source": "media_asset",
      "media_asset_id": "asset_abc"
    }
  }
}
```

You can also pass a public URL directly:
```json
"image_prompt": {
  "source": "uri",
  "uri": "https://example.com/my-photo.jpg"
}
```

**Supported image formats:** `jpg`, `jpeg`, `png`, `webp`

---

### Multi-Image to World

Provide multiple images at specific azimuths (0–360°) to control the spatial layout:

```json
{
  "display_name": "Multi-angle World",
  "world_prompt": {
    "type": "multi-image",
    "multi_image_prompt": [
      {
        "azimuth": 0,
        "content": {
          "source": "media_asset",
          "media_asset_id": "asset_front"
        }
      },
      {
        "azimuth": 180,
        "content": {
          "source": "media_asset",
          "media_asset_id": "asset_back"
        }
      }
    ]
  }
}
```

---

### Video to World

```json
{
  "display_name": "World from Video",
  "world_prompt": {
    "type": "video",
    "video_prompt": {
      "source": "media_asset",
      "media_asset_id": "asset_vid_abc"
    }
  }
}
```

**Supported video formats:** `mp4`, `mov`, `mkv`

> Note: Videos must be under **100MB**.

---

## Output Formats Explained

| Asset | Path in Response | Format | Use Case |
|-------|-----------------|--------|----------|
| Splat (100k) | `assets.splats.spz_urls.100k` | `.spz` | Preview, fast loading |
| Splat (500k) | `assets.splats.spz_urls.500k` | `.spz` | Mid-quality web |
| Splat (full) | `assets.splats.spz_urls.full_res` | `.spz` | Production quality |
| Collider Mesh | `assets.mesh.collider_mesh_url` | `.glb` | Game engine physics |
| Panorama | `assets.imagery.pano_url` | image | Preview, WebXR |
| Thumbnail | `assets.thumbnail_url` | image | UI previews |

---

## Python Client (Recommended)

### Installation

Requires **Python 3.12+**

```bash
git clone https://github.com/worldlabsai/worldlabs-api-python
cd worldlabs-api-python
uv sync
source .venv/bin/activate
export WORLDLABS_API_KEY="your-key-here"
```

### Sync Example

```python
from worldlabs_api.client import WorldLabsClient
from worldlabs_api.models import WorldTextPrompt, WorldsGenerateRequest

with WorldLabsClient(api_key="your-api-key") as client:
    request = WorldsGenerateRequest(
        display_name="Mystical Forest",
        world_prompt=WorldTextPrompt(text_prompt="A mystical forest"),
    )
    # Start generation
    op = client.generate_world(request)

    # Poll until complete (~5 minutes)
    done = client.poll_operation(op.operation_id)

    # Get world data
    world = done.response
    print(world)
```

### Async Example

```python
from worldlabs_api.client import AsyncWorldLabsClient
from worldlabs_api.models import WorldTextPrompt, WorldsGenerateRequest

async with AsyncWorldLabsClient(api_key="your-api-key") as client:
    request = WorldsGenerateRequest(
        display_name="Mystical Forest",
        world_prompt=WorldTextPrompt(text_prompt="A mystical forest"),
    )
    op = await client.generate_world(request)
    done = await client.poll_operation(op.operation_id)
    world = done.response
```

### Available CLI Commands

```bash
# Generate a world
python examples/generate_world.py

# List your worlds
python examples/list_worlds.py

# Load and inspect a splat
python examples/load_splat.py <world_id>

# Render a video from a world
python examples/render_video.py <world_id>

# Export to PLY format
python examples/export_ply.py <world_id>
```

> **Repo:** https://github.com/worldlabsai/worldlabs-api-python

---

## JavaScript / Node.js CLI

### Setup

```bash
git clone https://github.com/worldlabsai/worldlabs-api-examples
cd worldlabs-api-examples
export WLT_API_KEY=$(cat my-api-key.txt)
```

### Generate from Text

```bash
node generate-world-from-text.js "A cozy modern interior jazz lounge"
# or
python generate-world-from-text.py "A cozy modern interior jazz lounge"
```

### Generate from Image

```bash
node generate-world-from-image.js igloo.jpg
# or
python generate-world-from-image.py igloo.jpg
```

### Launch the Web App

```bash
cd web-generate-world
npm install
npm start
# Open http://localhost:3000/
```

> ⚠️ **Security:** Never embed your API key in client-side JavaScript. Keep it server-side.

> **Repo:** https://github.com/worldlabsai/worldlabs-api-examples

---

## Rendering Splats in the Browser with Spark 2.0

**Spark** is World Labs' high-performance Gaussian Splat renderer for the web, built on [Three.js](https://threejs.org).

- 🔗 Docs: https://sparkjs.dev/2.0.0-preview
- 🔗 Examples: https://sparkjs.dev/examples/#hello-world

### File Support

| Format | Best For |
|--------|----------|
| `.spz` | Optimized for web rendering — best default |
| `.ply` | Raw data, mainly for tooling or conversion |
| `.rad` | Streaming format for massive world-scale scenes (1M+ splats) |

### Minimal Hello World (Vanilla JS)

```html
<!-- Install via npm: npm install @sparkjs/core -->
<script type="module">
  import { SparkViewer } from 'https://cdn.sparkjs.dev/2.0.0-preview/spark.js';

  const viewer = new SparkViewer({
    canvas: document.getElementById('canvas'),
  });

  viewer.loadSplat('https://your-cdn.com/world.spz');
</script>

<canvas id="canvas" style="width:100%; height:100vh;"></canvas>
```

### React + React Three Fiber (Recommended)

See the React starter project linked from the Starter Kit for a full setup with:
- Camera controls
- Product UI interactions
- Mesh + splat combinations
- Physics via Rapier

**Spark handles splat rendering — everything else is normal Three.js development.**

---

## Unity Integration

### Requirements
- Unity Hub + [Unity 6000.3.6f1](https://unity.com/releases/editor/whats-new/6000.3.6f1#notes) (install this specific version)
- Prior Unity experience recommended

### Setup Steps

1. Download the [Unity Starter Project](https://drive.google.com/file/d/1CiyiBxOicJoub194Fe4-da7xQ1YHjUqe/view?usp=drive_link)
2. Install the [Unity Gaussian Splatting Plugin](https://github.com/winnie1994/UnityGaussianSplatting) (fork of [aras-p's plugin](https://github.com/aras-p/UnityGaussianSplatting) with 2 fixes merged in — included in starter project)
3. Follow the [video tutorial on Google Drive](https://drive.google.com/file/d/16qnzCqn1HThrPj1UfgYXRqE-d0pt5m6G/view?usp=drive_link) to swap splats and collider meshes

### Collider Mesh Conversion
Before importing a `.glb` collider mesh into Unity, convert it to `.obj` first:

🔗 Converter: https://glb-to-obj.netlify.app

---

## WebXR Export

Marble can export a **ZIP file for WebXR** directly from the app.

For building a full WebXR demo, start with Meta's **WebXR First Steps** project:

🔗 https://developers.meta.com/horizon/documentation/web/webxr-first-steps

**Tutorial video:** [WebXR with Marble — YouTube](https://www.youtube.com/watch?v=pHoYGP1bXrk)

---

## File Conversion — SPZ → PLY

Sometimes you need to convert `.spz` to `.ply` for use with external tooling.

### Python (Recommended)

Use the World Labs export script — simplest option:
```
https://github.com/worldlabsai/worldlabs-api-python/blob/main/examples/export_ply.py
```

```bash
python examples/export_ply.py <world_id>
```

### C++ (Official Implementation)

https://github.com/nianticlabs/spz

### JavaScript Wrapper

https://github.com/arrival-space/spz-js

### Non-Programmatic (No Code)

In the Marble app, go to export settings and change the download filetype to `.ply`.

---

## Splat Toolbox & Viewers

### Gsplat Viewer (RAD-enabled)

Drag and drop `.spz`, `.ply`, or `.rad` files to test/view them in the browser:

🔗 https://storage.googleapis.com/forge-dev-public/asundqui/editor/test.html

---

## Example Repos & Projects

### API Examples (Web + CLI)
- **Repo:** https://github.com/worldlabsai/worldlabs-api-examples
- Minimal scripts in NodeJS and Python for generating worlds

### Python Client & Splat Utilities
- **Repo:** https://github.com/worldlabsai/worldlabs-api-python
- Python client + helpers for saving/loading splats and rendering videos

### First Person Character Controller with Splats ⭐ RECOMMENDED
- **Repo:** https://github.com/icurtis1/gaussian-splat-character-controller
- Physics-based character controller navigating a Gaussian splat scene using SparkJS, Three.js, and Rapier

### Third Person Character Controller
- **Repo:** https://github.com/icurtis1/character-controller-sample-project
- 3D character controller with React Three Fiber + Rapier physics

### Interactive Marble Physics Demo
- **Repo:** https://github.com/bmild/spark-physics
- Demonstrates Spark (Gaussian Splats) + Rapier Physics + Three.js — splat rendering with collider mesh for physics

### Spark Example Library
- **Site:** https://sparkjs.dev/examples/#hello-world
- Collection of example demos and repos using SparkJS

### Rapier Physics Engine
- **Site:** https://rapier.rs/
- The physics engine used in most Marble + Three.js demos

---

## Example Downloadable Worlds

Pre-built worlds you can use immediately for prototyping:

| World | Live Demo | .rad | .spz | .ply |
|-------|-----------|------|------|------|
| Hobbiton (24M splats) | [View](https://storage.googleapis.com/forge-dev-public/asundqui/editor/load2.html?url=https://storage.googleapis.com/forge-dev-public/hackathon-260227/hobbiton-lod.rad&cv=true) | [616 MB](https://storage.googleapis.com/forge-dev-public/hackathon-260227/hobbiton-lod.rad) | [355 MB](https://storage.googleapis.com/forge-dev-public/hackathon-260227/hobbiton.spz) | [1.5 GB](https://storage.googleapis.com/forge-dev-public/hackathon-260227/hobbiton.ply) |
| Spaceship (6M splats) | [View](https://storage.googleapis.com/forge-dev-public/asundqui/editor/load2.html?url=https://storage.googleapis.com/forge-dev-public/hackathon-260227/cozy-spaceship_2-lod.rad&y=6.5) | [126 MB](https://storage.googleapis.com/forge-dev-public/hackathon-260227/cozy-spaceship_2-lod.rad) | [80 MB](https://storage.googleapis.com/forge-dev-public/hackathon-260227/cozy-spaceship_2.spz) | [377 MB](https://storage.googleapis.com/forge-dev-public/hackathon-260227/cozy-spaceship_2.ply) |
| Cozy Cottage (5M splats) | [View](https://storage.googleapis.com/forge-dev-public/asundqui/editor/load2.html?url=https://storage.googleapis.com/forge-dev-public/hackathon-260227/cozy_cottage-lod.rad&y=1) | [115 MB](https://storage.googleapis.com/forge-dev-public/hackathon-260227/cozy_cottage-lod.rad) | [71 MB](https://storage.googleapis.com/forge-dev-public/hackathon-260227/cozy_cottage.spz) | [321 MB](https://storage.googleapis.com/forge-dev-public/hackathon-260227/cozy_cottage.ply) |
| Haunted House (2.5M splats) | [View](https://storage.googleapis.com/forge-dev-public/asundqui/editor/load2.html?url=https://storage.googleapis.com/forge-dev-public/hackathon-260227/haunted-house-lod.rad&cv=true&y=1) | [54 MB](https://storage.googleapis.com/forge-dev-public/hackathon-260227/haunted-house-lod.rad) | [34 MB](https://storage.googleapis.com/forge-dev-public/hackathon-260227/haunted-house.spz) | [131 MB](https://storage.googleapis.com/forge-dev-public/hackathon-260227/haunted-house.ply) |
| Spaceship 2 (3M splats) | [View](https://storage.googleapis.com/forge-dev-public/asundqui/editor/load2.html?url=https://storage.googleapis.com/forge-dev-public/hackathon-260227/cozy_ship-lod.rad&y=7) | [66 MB](https://storage.googleapis.com/forge-dev-public/hackathon-260227/cozy_ship-lod.rad) | [37 MB](https://storage.googleapis.com/forge-dev-public/hackathon-260227/cozy_ship.spz) | [194 MB](https://storage.googleapis.com/forge-dev-public/hackathon-260227/cozy_ship.ply) |
| Sunken Pirate Ship (16M splats) | [View](https://storage.googleapis.com/forge-dev-public/asundqui/editor/load2.html?url=https://storage.googleapis.com/forge-dev-public/hackathon-260227/pirateship-lod.rad) | [351 MB](https://storage.googleapis.com/forge-dev-public/hackathon-260227/pirateship-lod.rad) | [229 MB](https://storage.googleapis.com/forge-dev-public/hackathon-260227/pirateship.spz) | [1.0 GB](https://storage.googleapis.com/forge-dev-public/hackathon-260227/pirateship.ply) |

> These worlds do not include collider meshes. For experimental collider mesh generation for large scenes, see: https://github.com/61cygni/protoverse/blob/main/tools/splat2mesh.html

---

## Marble Product Feature Videos

### Chisel — 3D Layout Control
Precisely control the 3D layout of generated worlds, including by importing existing 3D object assets.

- 📖 Docs: https://docs.worldlabs.ai/marble/create/chisel-tools/chisel-basics
- 🎥 Video: https://www.youtube.com/watch?v=7r_5FHpssa8&t=28s

### Compose — Reshape & Tweak Worlds
Tweak specific elements or reshape your entire 3D world with complete control.

- 📖 Docs: https://docs.worldlabs.ai/marble/create/studio-tools/compose
- 🎥 Video: https://www.youtube.com/watch?v=vp0x4jUWCHw&t=11s

### Advanced Editing
Granular control to tweak specific elements or reshape entire worlds.

- 📖 Docs: https://docs.worldlabs.ai/marble/create/prompt-guides/advanced-create
- 🎥 Video: https://www.youtube.com/watch?v=_vsECTfxEBc&t=28s

### Mesh Export
Export Marble worlds as 3D meshes for use in game engines, 3D software, and other applications.

- 📖 Docs: https://docs.worldlabs.ai/marble/export/mesh
- 🎥 Video: https://www.youtube.com/watch?v=I7rYwrgXRmg

---

## Key Links & Resources

| Resource | URL |
|----------|-----|
| Marble App | https://marble.worldlabs.ai |
| API Platform & Keys | https://platform.worldlabs.ai |
| Full Docs | https://docs.worldlabs.ai |
| API Reference | https://docs.worldlabs.ai/api |
| SparkJS Docs | https://sparkjs.dev/2.0.0-preview |
| SparkJS Examples | https://sparkjs.dev/examples/#hello-world |
| YouTube Channel | https://www.youtube.com/@WorldLabsAI |
| Python API Client | https://github.com/worldlabsai/worldlabs-api-python |
| API Examples Repo | https://github.com/worldlabsai/worldlabs-api-examples |
| SPZ Spec (Niantic) | https://github.com/nianticlabs/spz |
| SPZ JS Wrapper | https://github.com/arrival-space/spz-js |
| Splat Viewer | https://storage.googleapis.com/forge-dev-public/asundqui/editor/test.html |
| GLB → OBJ Converter | https://glb-to-obj.netlify.app |
| Case Studies / Labs | https://www.worldlabs.ai/labs |

---

## Generation Time Reference

| Operation | Approximate Time |
|-----------|-----------------|
| Panorama creation | ~30 seconds |
| Full world generation (splat) | ~5 minutes |
| High-quality mesh generation | ~1 hour |

---

*Guide compiled from the [World Labs Starter Kit](https://worldlabs.notion.site/Starter-Kit-30d8950a1bef806e90a5e030c6382297) and [Marble API Docs](https://docs.worldlabs.ai/api).*

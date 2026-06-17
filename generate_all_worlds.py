"""Generate all 5 Gaussian splat worlds for the medieval village game."""

import os
import sys
import time
import httpx

BASE_URL = "https://api.worldlabs.ai"

WORLDS = [
    {
        "display_name": "World 1 - Village Square",
        "output_file": "world1_village_square.spz",
        "prompt": (
            "A sprawling medieval fantasy village seen from above the central town square, "
            "stretching far in every direction. A wide cobblestone plaza with a large stone "
            "fountain at its center anchors the scene. To the north, a grand two-story "
            "timber-frame tavern with a hanging wooden sign and glowing lanterns flanks a "
            "wide dirt road. To the east, a row of thatched-roof stone cottages lines a long "
            "winding lane that recedes deep into the distance. To the south, expansive open "
            "farmland with fenced wheat fields, hay bales, a wooden barn, and a water well "
            "stretches toward rolling green hills on the far horizon. To the west, a busy "
            "market row with colorful canvas-topped stalls and crates of goods leads toward "
            "a tall stone watchtower at the village edge. Massive ancient oak trees are "
            "scattered throughout. Warm golden-hour sunlight casts long shadows across the "
            "entire vast village. High fantasy art style, richly detailed, wide expansive view."
        ),
    },
    {
        "display_name": "World 2 - The Farm",
        "output_file": "world2_farm.spz",
        "prompt": (
            "A first-person view of a medieval fantasy farmstead at golden hour. The player "
            "stands in a large fenced wheat field, golden stalks swaying gently in the breeze. "
            "Directly ahead is a rustic wooden barn with open doors revealing hay bales and "
            "farming tools — pitchforks, scythes, and wooden buckets. A stone water well with "
            "a rope and bucket sits to the left. Chickens peck at the ground near a small "
            "vegetable garden with cabbages and carrots. A dirt path leads back toward the "
            "distant village. Rolling green hills stretch across the horizon under a warm "
            "amber sky. High fantasy art style, richly detailed, immersive first-person perspective."
        ),
    },
    {
        "display_name": "World 3 - The Tavern",
        "output_file": "world3_tavern.spz",
        "prompt": (
            "Interior of a cozy medieval fantasy tavern seen from a first-person perspective. "
            "The player stands just inside the entrance. A long oak bar counter stretches "
            "across the back wall, lined with wooden mugs and ceramic bottles. A stout "
            "barkeeper polishes a tankard behind the counter. Heavy timber beams cross the "
            "low ceiling, with iron chandeliers holding dripping candles casting warm amber "
            "light. Rough wooden tables and benches fill the room. A roaring stone fireplace "
            "crackles on the right wall, animal pelts and mounted antlers hang above it. "
            "Barrels of ale are stacked in a corner. Leaded glass windows glow faintly from "
            "the evening light outside. High fantasy art style, warm atmosphere, richly detailed."
        ),
    },
    {
        "display_name": "World 4 - Home at Night",
        "output_file": "world4_home_night.spz",
        "prompt": (
            "Interior of a small medieval fantasy cottage at nighttime, first-person perspective. "
            "The player stands in the main room. A crackling fireplace provides the only warm "
            "light, casting dancing shadows on rough stone walls. A simple wooden bed with "
            "woolen blankets and fur throws sits against the far wall. A small round wooden "
            "table holds a flickering candle, a loaf of bread, and a ceramic bowl. Dried herbs "
            "and garlic hang from the low timber ceiling beams. A wooden chest sits at the "
            "foot of the bed. A single small window shows a deep blue moonlit night sky with "
            "stars. A worn woven rug covers the stone floor. Cozy, intimate atmosphere. "
            "High fantasy art style, nighttime lighting, richly detailed."
        ),
    },
    {
        "display_name": "World 5 - The Market",
        "output_file": "world5_market.spz",
        "prompt": (
            "A bustling medieval fantasy market street at midday, first-person perspective. "
            "The player stands at the entrance of a wide cobblestone lane lined with colorful "
            "market stalls on both sides. Canvas awnings in red, gold, and green shade wooden "
            "tables overflowing with goods — fresh fruits, wheels of cheese, loaves of bread, "
            "bolts of cloth, iron weapons, and ceramic pottery. Merchants gesture and call out "
            "from behind their stalls. Wooden crates and barrels are stacked everywhere. A "
            "tall stone watchtower rises at the far end of the street. Banners and pennants "
            "flutter from ropes strung between timber-frame buildings. Bright midday sunlight "
            "floods the scene. High fantasy art style, lively atmosphere, richly detailed."
        ),
    },
]


def generate_world(client, world_config):
    """Trigger generation for a single world and return its operation_id."""
    name = world_config["display_name"]
    print(f"\n{'='*60}")
    print(f"Starting: {name}")
    print(f"{'='*60}")

    resp = client.post(
        "/marble/v1/worlds:generate",
        json={
            "display_name": name,
            "world_prompt": {
                "type": "text",
                "text_prompt": world_config["prompt"],
            },
            "model": "Marble 0.1-plus",
        },
    )
    resp.raise_for_status()
    operation_id = resp.json()["operation_id"]
    print(f"  Operation: {operation_id}")
    return operation_id


def poll_until_done(client, operation_id):
    """Poll an operation until done, return the world_id."""
    while True:
        time.sleep(20)
        resp = client.get(f"/marble/v1/operations/{operation_id}")
        resp.raise_for_status()
        data = resp.json()
        if data.get("done"):
            world_id = data["response"]["world_id"]
            return world_id
        print(f"  Still generating ({operation_id[:12]}...)...")


def download_splat(client, world_id, output_file):
    """Fetch world data and download the full-res .spz file."""
    resp = client.get(f"/marble/v1/worlds/{world_id}")
    resp.raise_for_status()
    world = resp.json()

    spz_url = world["assets"]["splats"]["spz_urls"]["full_res"]
    print(f"  Downloading {output_file}...")

    with client.stream("GET", spz_url) as download:
        download.raise_for_status()
        with open(output_file, "wb") as f:
            for chunk in download.iter_bytes():
                f.write(chunk)

    print(f"  Saved: {output_file}")


def main():
    api_key = os.environ.get("WLT_API_KEY")
    if not api_key:
        print("Error: WLT_API_KEY environment variable is not set.")
        print("Get your key at https://platform.worldlabs.ai and run:")
        print('  export WLT_API_KEY="your-api-key-here"')
        sys.exit(1)

    headers = {
        "WLT-Api-Key": api_key,
        "Content-Type": "application/json",
    }

    with httpx.Client(base_url=BASE_URL, headers=headers, timeout=120) as client:
        # Kick off all 5 worlds in parallel
        jobs = []
        for world_config in WORLDS:
            operation_id = generate_world(client, world_config)
            jobs.append((world_config, operation_id))

        print(f"\nAll {len(jobs)} worlds queued. Polling for completion...\n")

        # Poll each until done, then download
        for world_config, operation_id in jobs:
            name = world_config["display_name"]
            print(f"Waiting on: {name}")
            world_id = poll_until_done(client, operation_id)
            print(f"  Ready: {world_id}")
            download_splat(client, world_id, world_config["output_file"])

    print(f"\n{'='*60}")
    print("All worlds generated!")
    for w in WORLDS:
        print(f"  {w['display_name']:30s} -> {w['output_file']}")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()

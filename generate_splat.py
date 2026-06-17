"""Generate a Gaussian splat of a medieval fantasy village using the Marble API."""

import os
import sys
import time
import httpx

BASE_URL = "https://api.worldlabs.ai"
TEXT_PROMPT = (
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
)
OUTPUT_FILE = "medieval_village_wide.spz"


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

    with httpx.Client(base_url=BASE_URL, headers=headers, timeout=60) as client:
        # Step 1: Trigger world generation
        print(f"Generating world with prompt: {TEXT_PROMPT[:80]}...")
        resp = client.post(
            "/marble/v1/worlds:generate",
            json={
                "display_name": "Medieval Fantasy Village - Wide",
                "world_prompt": {
                    "type": "text",
                    "text_prompt": TEXT_PROMPT,
                    "model": "Marble 0.1-plus",
                },
            },
        )
        resp.raise_for_status()
        operation_id = resp.json()["operation_id"]
        print(f"Operation started: {operation_id}")

        # Step 2: Poll for completion
        print("Waiting for world generation (~5 minutes)...")
        while True:
            time.sleep(20)
            resp = client.get(f"/marble/v1/operations/{operation_id}")
            resp.raise_for_status()
            data = resp.json()
            if data.get("done"):
                world_id = data["response"]["world_id"]
                print(f"World ready: {world_id}")
                break
            print("  Still generating...")

        # Step 3: Fetch world data
        resp = client.get(f"/marble/v1/worlds/{world_id}")
        resp.raise_for_status()
        world = resp.json()

        spz_url = world["assets"]["splats"]["spz_urls"]["full_res"]
        print(f"Downloading full-res splat...")

        # Step 4: Download the .spz file
        with client.stream("GET", spz_url) as download:
            download.raise_for_status()
            with open(OUTPUT_FILE, "wb") as f:
                for chunk in download.iter_bytes():
                    f.write(chunk)

        print(f"Saved to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()

"""Generate a Gaussian splat of a medieval tavern interior using the Marble API."""

import os
import sys
import time
import httpx

BASE_URL = "https://api.worldlabs.ai"
TEXT_PROMPT = (
    "Interior of a medieval fantasy tavern viewed from the entrance doorway. "
    "A long oak bar counter runs along the left wall with ale barrels stacked behind it "
    "and a grizzled barkeeper's station with tankards and bottles. "
    "A large stone fireplace dominates the back wall with a roaring fire casting warm orange light. "
    "Heavy wooden ceiling beams with iron chandeliers holding dripping candles. "
    "Scattered round tables and stools fill the floor, some with half-eaten bread and mugs. "
    "A narrow staircase in the far right corner leads to an upper floor. "
    "Stone and timber walls with mounted animal heads, a tattered banner, and a notice board. "
    "Warm, dim, atmospheric lighting with flickering shadows."
)
OUTPUT_FILE = "tavern_interior.spz"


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
        print(f"Generating world with prompt:\n{TEXT_PROMPT}\n")
        resp = client.post(
            "/marble/v1/worlds:generate",
            json={
                "display_name": "Medieval Tavern Interior",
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
        print("Downloading full-res splat...")

        # Step 4: Download the .spz file
        with client.stream("GET", spz_url) as download:
            download.raise_for_status()
            with open(OUTPUT_FILE, "wb") as f:
                for chunk in download.iter_bytes():
                    f.write(chunk)

        print(f"Saved to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()

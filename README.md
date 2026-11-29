# Nine Realms

Nine Realms is a local, persistent, browser-playable medieval world. Alderreach characters can start at the cider market in Alder Vale. Selecting another kingdom starts the character in its capital. All nine kingdoms share one continuous landscape.

## Start playing

1. Extract the entire ZIP to a writable directory.
2. On Windows with Python 3.10 or newer installed, open START_WINDOWS.bat. On macOS or Linux, run `python3 launch.py` inside the extracted game directory.
3. The launcher verifies the artwork and opens the game in your browser. If the browser stays closed, visit `http://127.0.0.1:8765/` while the launcher is running.
4. Select **Create account**, choose a kingdom, and enter a character name and a password of at least ten characters. Return through **Sign in**.

The shipped runtime uses the Python standard library. A current desktop browser with canvas, Web Crypto and JavaScript is required. The launcher binds to the local machine. Credentials, character positions, discoveries, journeys, dress and cleared timber persist in atlas.sqlite3 next to server.py. If moving an existing installation, stop the old server and back up its SQLite files before copying the database into the new directory.

## Controls

| Control | Action |
|---|---|
| WASD, arrow keys or touch arrows | Walk. The server resolves movement and collision. |
| Click the ground or a bridge | Walk to a nearby point or cross to the opposite bank. WASD takes over immediately. Hold Shift to sprint. |
| Set waypoint in the atlas | Follow its live distance and compass bearing. Click the waypoint label to clear it. |
| Enter March Deep | Use the prompt at the Ironmarch mine entrance. The same control returns from the gallery. |
| + and − in the HUD | Adjust the world camera. |
| M or the minimap | Open the atlas. Drag to pan. Zoom with the wheel or atlas buttons. |
| Atlas place selector | Inspect settlements and landmarks. Borders and Passages are independent layers. Dashed lines show scheduled connections between stops. |
| T or Passage | Board a coach or ferry near its departure point. Visiting a stop unlocks return passage. |
| Attire | Switch between the wayfarer and shield bearer. The outfit persists and is visible to nearby players. |
| Clear fallen timber | Appears beside eligible loose logs. The cleared object stays removed for everyone using that database. |

To inspect distant locations, first register a character. Stop the server, run START_INSPECTION_WINDOWS.bat or `python3 launch.py --inspect`, and enter that existing character name at the terminal. Select a walkable point in the atlas and choose **Inspect this location**. Permission expires when this server stops. An ordinary account can use the atlas and scheduled transport.

## Rebuild and test

The compiled files are included. Development tools require Python with NumPy, SciPy and Pillow. Install websockets and supply a disposable Chromium executable through NINE_REALMS_CHROME for browser tests. An existing disposable local CDP endpoint can be supplied through NINE_REALMS_TEST_CDP.

```sh
python tools/extract.py
python generate_world.py
python integrity.py
python tools/verify_proving.py
python test_proving.py
python test_atlas.py
python test_foundation.py
python tools/world_audit.py
python tools/rebuild_check.py
python proving_browser_test.py
python browser_test.py
python interaction_test.py
python world_browser_test.py
```

The source inventory can be reproduced from the four original project ZIPs. Extract them into numbered directories 01 through 04, preserving each archive's internal root, then run `python tools/inventory_sources.py /path/to/extractions`. The original Vault, the supplemental source sheets and the exact selected recovery derivatives needed to rebuild the game are included.

See TEST_LOG.md and PERFORMANCE.md for executed checks. records/intake.csv contains the pre-development inventory. records/asset_usage.json pairs each derivative with its source crop, checksum, use, scale, footprint and placement count. evidence/continent/captures.json records the actual position and captured player frame for each continental gameplay image. The complete map is in atlas.png and the working atlas is accessible in the game.

## Starting locations

Choose **Greyhaven** during registration for Admiralty Quay, its ferry service to Lantern Isle, and the coastal capital. Choose **Ironmarch** for the citadel and the mine entrance southeast of the arrival point. The remaining capitals, royal seats and workyards are listed in the atlas. The unmodified reference playground opens separately at playground/index.html.

## History and artwork

The development branch is world/greyhaven-playground-standard in PrimalLuxe/pixel-web. RELEASE.txt in the distribution records the local release revision. records/approved_archives.json, records/intake.csv, records/proving_intake.csv and records/asset_usage.json identify the source archives, registered graphics and runtime use. The full authored frames, original clip metadata, validated packed pages and reference scenery are included. The packaged build runs offline on loopback after extraction.

## Greyhaven sea passage

Choose Greyhaven at registration. Walk east across Fishmongers’ Steps to the timber packet berth and open Passage with T. Book Lantern Isle, walk to West Netmakers’ Cove, then return to the terminal for North Needle. The three coastal ferry routes show your skiff travelling through the actual sound. Reloading resumes your ticket. Follow Shipwright Road north from the market to walk to the mainland shipyard. See COASTAL_REVIEW.md in the source distribution for remaining audit gates.

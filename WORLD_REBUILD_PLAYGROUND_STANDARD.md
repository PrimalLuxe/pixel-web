> Historical directive. The independent quality audit supersedes all statements approving character motion below.

# Nine Realms — owner-approved playground world rebuild

Continue the existing Continental Overhaul game. The owner has personally approved the Greyhaven Proving Ground in Nine_Realms_Playground_Offline.zip. Its actual gameplay artwork, scale, movement, and animation are the visual benchmark. Run that playground first. Preserve it unchanged as a reference. Do not substitute a mockup or the rejected cropped-arm rig.

## Source access and version control
Use PrimalLuxe/pixel-web and a dedicated development branch. The committed playground/index.html is an entry point only; recover manifest.js, playground.js, frames/ and scenery/ from the complete offline playground ZIP. Do not assume GitHub currently contains those dependencies or the full game. Recover the actual game from the latest existing project checkpoint or the repository import bundle if necessary. Commit verified changes incrementally. Keep private databases, credentials and deployment secrets out of GitHub; check repository visibility before publishing assets.

Only use visual assets traceable to these seven approved archives:
- Nine_Realms_Mining_Artwork.zip
- Nine_Realms_Coastal_Artwork.zip
- Nine_Realms_Equipment_Artwork.zip
- Nine_Realms_Static_Asset_Recovery.zip
- Nine_Realms_Bridge_Designs.zip
- Nine_Realms_Visual_Vault.zip
- Nine_Realms_Custom_Animations.zip

The offline playground is a working reference built from these sources, not an eighth source of unrelated art. Retrieve and verify actual archives. Preserve originals, reuse validated crops and manifests, and reject broken assets. No substitute graphics, primitive characters, fake landmarks or external artwork. Procedural placement, functional UI lines, text and navigation overlays are allowed.

## 1. Rebuild the world
Preserve working accounts, persistence, multiplayer, travel, existing identities and coordinates where feasible. Back up and migrate any changed world data. Rework terrain, coastlines, elevation, forests, roads, towns and capitals to match the approved playground's actual in-game aesthetic. Use coherent scale, nearest-neighbor pixel rendering, true footprints, contact shadows, occlusion and layered ground transitions. Make all nine kingdoms visibly distinct through architecture, resources, landscape and infrastructure. Build real castles with surrounding districts, walls, gates, streets and accessible approaches; no map-only castle icons. Design natural mountain ranges, forests, farms and wilderness with substantial reserved player land. Avoid repetitive three-by-three geography and empty survey-mode landscapes.

Greyhaven: substantial ocean, natural beaches, coves, islands, lighthouse, coastal capital, fishing villages, docks, ports, shipyards, warehouses, boats, beach vegetation and props. Use coastal atlas and separate sprites, not the complete illustration as a playable background; exclude cannons and modern technology.
Ironmarch: real mines, quarries, mining villages, railways, carts, ore deposits, torches and forges; underground areas only where supported by validated scenery. Make meaningful physical destinations across the other seven kingdoms too. No quests, classes or forced story.

## 2. Character and NPC animation
Integrate the new authored animation library and use the exact approved neutral locomotion and idle sequences for players and human NPCs. Use genuine north, south, east and west views. Maintain the owner's approved movement speed, scale, anchoring, facing, clipping-free poses and frame timing. Preload textures, render with elapsed-time playback, and keep the camera responsive. Add WASD and click-to-move with collision-aware pathfinding and immediate manual override. Register the other validated action sequences for future systems, without implementing combat, weapons, damage systems or an unverified modular wardrobe in this phase.

NPCs must actually animate: choose short walkable routes within their village, wander, pause, face their travel direction, idle and resume. They should not slide, walk backward, clip through buildings, block roads or wander into water. Reuse validated full-character sprites, not crude body-part rotation; use suitable approved variants when available. Animate animals with genuine supported frames; do not fake missing directions. Keep population and active simulation performance bounded by loaded regions.

## 3. Navigation and water
Add clean, subtle atlas kingdom borders, road and transport lines, labeled landmarks and togglable overlays. Minimap and atlas must derive from the playable world data. A selected waypoint should show its name, direction, actual remaining distance and an in-world marker when visible. Show a route line only for a valid traversable route. Keep the water effects; make ordinary shallow water and rivers traversable slowly, using 15% land speed as a configurable starting value. Restrict deep ocean appropriately. Repair missing crossings; clicking a bridge must physically walk across its deck to a valid opposite bank, not teleport. Verify routes in gameplay, including locations where the owner previously became stuck.

## 4. Loading and interface
Replace the generic loading screen with a cohesive pixel-art presentation using approved coastal/world/character assets, a readable Nine Realms title, restrained medieval UI borders and a real progress indicator based on completed loading work. Show real loading phases, useful error and retry states, and transition directly into gameplay when ready. No fake progress, artificial delays, blurry stretched artwork or generic website panels. Apply the same visual language to the menu, map and HUD without cluttering the playable area. Preserve accessibility, readable contrast and mobile controls.

## 5. Accurate statistics and performance
The existing Continental Overhaul audit reports 3072 × 2304 tiles (7,077,888 total), 16-pixel logical tiles, 64-tile chunks, nine kingdoms, 36 provinces, 58 stops, 63 service links, 22 verified crossings, 1,061 nonoverlapping 50 × 50 reserved plots and 1,728 chunks. These are baseline figures, not proof of current or future capacity. Recompute all statistics from the rebuilt world and report changes and reasons. Verify actual connected land, water access, road routes, bridges, capital footprints, settlement counts, available land and collision. Never claim that geographical space proves concurrent-player capacity. Keep the future Level 0 town requirement of 1,000 lumber and 1,000 gold for a 50 × 50 claim in the design; do not implement town mechanics now.

Use streaming, culling, efficient depth sorting, shared textures, region-local NPC simulation and server-authoritative persistent state where appropriate. Measure actual rendering and simulation performance, startup, memory and network behavior; report test conditions.

## 6. Quality gates and delivery
First preserve a downloadable working checkpoint. Use the approved playground as a regression reference; verify a representative scene before applying the renderer across the continent. Finish all nine kingdoms, not just the benchmark scene. Test actual runtime movement in every direction, NPC behavior, water, bridges, waypoints, capital-marker correspondence, loading errors, persistence and two-player behavior. Capture gameplay screenshots at normal zoom across every kingdom and recordings of animations and navigation. Inspect them against the approved playground. Record source provenance and unresolved limitations. Run targeted tests during development and a complete regression before delivery. Commit and package the playable ZIP, source code, screenshots, recordings, truthful statistics, test log and startup instructions. Do not wait for routine intermediate approval or spend resources reauditing unchanged files. If blocked, preserve verified progress and identify the exact blocker. No fabricated results.

Execute the actual implementation, not another design document.
# NINE REALMS — INDEPENDENT QUALITY AUDIT & MANDATORY REBUILD DIRECTIVE

**Audited artifact:** Nine_Realms_Greyhaven_World(1).zip (208 MiB, 1,232 archive entries).  
**Disposition:** REJECTED for final world/animation release; preserve working engineering foundation.  
**Backlog:** 288 individually numbered acceptance items (80 P0 release blockers, 194 P1 high-priority quality/engineering work, 14 P2 follow-on work).

## How to use this document

Give the complete document and the actual uploaded game ZIP to the development agent. This is an execution directive, not a request for another conceptual design. The owner expects an actual polished game, not the mere presence of assets or large world counts. Preserve original source artwork, persistent accounts and working systems. Follow the existing visual-source whitelist, use free tools only, and do not add unrelated art. Do not regenerate hundreds of independent sprite sheets per equipment combination. No generic character model may replace our hero's identity. Do not claim AAA results until the actual rendered experience passes the visual gates.

**Classification:** V = directly visible in packaged screenshots (artistic critique); C = confirmed by code/data or locally executed checks; G = requirement/quality gap or proposed improvement (not proof of an existing runtime failure); R = risk requiring targeted testing. Priorities: P0 blocks relevant release/expansion; P1 must be addressed in the current polish milestone unless explicitly deferred; P2 later scope, do not distract from P0. No issue should be marked resolved just because code compiles. Some items intentionally overlap dependencies, not defects.

## Independent evidence and limits

- Extracted actual uploaded archive and inspected source, manifests, records, shipped screenshots and motion evidence metadata. Surveyed all 105 numbered scene captures and both atlas images through contact sheets, plus selected full-resolution screenshots (Greyhaven, original reference, loading screen, lower gallery, atlas). No fresh visual playthrough or full-speed animation playback was completed: Chromium navigation to the actual running localhost returned `net::ERR_BLOCKED_BY_ADMINISTRATOR`. The server itself returned HTTP 200. All visual findings refer to supplied scene captures or source-level behavior, not newly captured playtest footage.
- Fresh executed commands: `python integrity.py` (pass), `python tools/verify_proving.py` (pass: 512 frames, 51 scenery crops), `python test_proving.py` (6/6 pass), `python test_atlas.py` (HTTP suite passed), `python test_foundation.py` (all printed checks passed), `python tools/world_audit.py` (completed, agrees with supplied statistics). Seven original archive SHA-256 values independently match `records/approved_archives.json` using locally available source archives. These are engineering/provenance successes, not aesthetic approval.
- Current manifest: 3,072 × 2,304 tiles; 7,077,888 total; 1,728 chunks; 9 kingdoms; 36 provinces; 61 destinations (9 capitals, 9 cities, 9 towns, 18 villages, 9 border forts, 7 ferry landings); 37 landmarks, 5 piers, 57 road routes, 66 transport connections, 22 verified bridge crossings, 594 human patrols, 1,052 reserved 50×50 plots, 494,239 placed world-object instances. 19,066 deep-ocean tiles (0.2694%); 1,738 shallows. 5,606,718 traversable terrain tiles, 5,355,815 conservative connected land tiles. 35,806 conservative clear 8×8 squares, 210,186 clear 4×4 squares. Do not interpret these as concurrent player capacity. 1,052 reserved plots occupy 2,630,000 tiles before any future development constraints. Historical baseline plot counts differ; use current world audit.
- Live character renderer selects only unarmed idle/walk/run and shield idle/walk, each with four facings. All other action clips are registered source assets, not demonstrated integrated gameplay. Unarmed walk 8 frames/10 FPS; run 8/12; shield walk 7/9. The owner already rejected these exact full-body art families. Original source preservation is a win; presenting them as visually approved is not.
- Current technology: local Python HTTP server + SQLite, Canvas client, 100 ms movement polling, 64×64 streamed chunks. The included 2-account test and short software browser profiles are useful but not WAN, GPU, mobile-native or scale validation. No claim of actual browser visual retest is made in this audit.

## Highest-value screenshots to compare (paths inside the original ZIP)

| Evidence | What it proves / shows |
|---|---|
| `evidence/proving/owner-reference.jpg` | Original reference composition and character appearance; the owner later rejected its motion quality. |
| `evidence/continent/09-greyhaven.jpg` | Disconnected-looking small quay, scattered buildings, clone-like characters, flat repeated textures. |
| `evidence/continent/37-the-cider-court.jpg`, `38-reed-crown-hall.jpg`, `40-the-foresters--moot.jpg`, `44-linden-palace.jpg` | Royal seat scale and distinction inadequate in these views. |
| `evidence/continent/46–54` (individual files) | Border forts reuse nearly identical gatehouse motifs and plazas. |
| `evidence/continent/59-lantern-isle.jpg`, `60-north-needle.jpg`, `62-the-slipways.jpg` | Tiny island and maritime compositions; shipyard/port design lacks scale. |
| `evidence/continent/68-march-deep---lower-gallery.jpg` | Flat bright rectangular quarry-like room with repeated boulder perimeter, not convincing underground space. |
| `evidence/continent/69–89` (individual files) | Compare all crossing profiles and approaches, visually inspect rails and character feet. |
| `evidence/continent/90-whitehart-pines.jpg`, `93-greyback-pass.jpg`, `94-heron-mere.jpg`, `105-open-frontier.jpg` | Repeated dense vegetation, rocky texture fields and open land; landscape needs composition and variation. |
| `evidence/continent/continental-atlas.jpg`, `passage-atlas.jpg` | Inland 'sea', mountain enclosure, near grid of kingdoms, generic map symbols. |
| `evidence/proving/harbor-loading.jpg` | Attractive source concept with richer architecture than playable scene, generic serif title/progress. |

## Preserve these verified strengths

Working local startup server, account validation and password hashing, account/session persistence, chunked world data, deterministic terrain, contiguous kingdoms, ordinary and privileged travel permissions, route collision, 22 crossing tests, transport persistence, land reservation records, source verification, approved original environment assets, and the existing reference playground. Do not erase functioning infrastructure merely to begin a visual overhaul. Keep the nine kingdom names and no-quest/no-class sandbox philosophy. The actual owner-approved target is the environmental artwork style, not the rejected character motions.

## Acceptance backlog


### Release control, project integrity and scope

Evidence / source locations: README.md, RELEASE.txt, TEST_LOG.md, PROJECT_STATE.md; current owner instructions.

- [ ] **NR-001 [P0/C]** — Retire the claim that the old proving ground is owner-approved for character motion. Preserve it as a scenery reference only; owner subsequently rejected its character animations.
- [ ] **NR-002 [P0/C]** — Remove the rejected 512-frame library from production approval. Hash preservation is not artistic approval; mark individual clips rejected or unreviewed until playback passes.
- [ ] **NR-003 [P0/C]** — Keep a clean source checkout and immutable backup of the uploaded world before editing. Do not overwrite accounts or the original art archives.
- [ ] **NR-004 [P0/G]** — Make a small representative playable district the quality gate before replicating improvements continent-wide. Require actual gameplay and motion review, not a new concept image.
- [ ] **NR-005 [P0/C]** — Reconcile release revision 52cb08962df043304a66e4c6d2dc275bcc94f1a2 with the tested revision 476fe4f8f999a55423da6eed48f1936526f0f7e9. The two are different; prove the exact release revision passes, even if intervening changes are documentation-only.
- [ ] **NR-006 [P1/C]** — Correct stale WORLD_BIBLE.md counts: it says four ferry landings and 1,061 reserved plots; current audit reports seven landings and 1,052 plots.
- [ ] **NR-007 [P1/G]** — Keep only the actual playable entry point prominent. Distinguish historical prototypes, QA evidence and the current game in README and menu.
- [ ] **NR-008 [P1/G]** — Keep all seven original source archives, provenance and rejection records recoverable. Never label an entire archive visually approved just because its SHA matches.
- [ ] **NR-009 [P1/G]** — Use free tools only. Preserve the original artistic identity; external models, textures and artwork need specific approval. Free motion or rig technology is not authorization to replace our hero.
- [ ] **NR-010 [P1/G]** — Make small, tested Git commits on a development branch; record commit IDs, exact test commands and reproducible checkpoints. Do not claim remote synchronization without verifying it.
- [ ] **NR-011 [P1/G]** — Stop counting new ZIPs or image files as progress. Each completed task must have a tangible user-visible improvement or measured engineering result.
- [ ] **NR-012 [P1/G]** — Separate current world-foundation work from full economy, warfare and politics. Do not inflate scope to avoid fixing movement and world design.


### Character identity, proportions and appearance

Evidence / source locations: art.js pose(); render.js drawObj(); assets/proving/registry.json; evidence/proving/four-facing-walk.webp; previous owner rejection.

- [ ] **NR-013 [P0/C]** — Replace the inherited fixed full-body art with a genuinely coherent reusable character pipeline. Current world calls Vault.pose on the rejected library; no new rig is integrated.
- [ ] **NR-014 [P0/G]** — Preserve the established brown-haired hero's face, haircut, armor silhouette, scarf, complexion and style; no unrelated stock hero or low-poly replacement.
- [ ] **NR-015 [P0/G]** — Establish a canonical anatomical model with consistent head, torso, arms, legs and boots. Verify measurements between idle, walk, run and directional poses.
- [ ] **NR-016 [P0/G]** — Fix the head-width and face changes between animation states; use a single underlying model or consistently authored construction, not independently normalized images.
- [ ] **NR-017 [P0/G]** — Lock a world-scale character height and ground root. Weapons, cape, hair and extended limbs must never determine body scaling or shift the feet.
- [ ] **NR-018 [P0/G]** — Match the original environment's viewing angle and pixel density in all eight directions. Reject doubled faces, distorted front/back projections and inconsistent side silhouettes.
- [ ] **NR-019 [P0/G]** — Use stable hair geometry, texture, color and eye placement; do not redraw identity independently every frame.
- [ ] **NR-020 [P1/V]** — Reduce visually dominant oversized chibi NPC heads relative to nearby doors, towers and buildings; choose a consistent player-to-architecture scale from the approved art and prove it in screenshots.
- [ ] **NR-021 [P1/G]** — Ensure ground-contact shadows and occlusion follow the actual feet without baked rectangular backgrounds, halos or changing shadow size.
- [ ] **NR-022 [P1/G]** — Define consistent outline weight, palette, shading and silhouette quality at actual gameplay resolution and supported zooms.
- [ ] **NR-023 [P1/G]** — Support compatible body variants and male/female appearances without independently recreating every equipment combination; prove with at least two appearances before claiming scalability.
- [ ] **NR-024 [P1/G]** — Do not approve diagonal views based on direction names alone; inspect face visibility, shoulder order, silhouette, cape depth and foot contact.


### Locomotion, timing and transitions

Evidence / source locations: art.js pose(); server.py move(); render.js drawObj(); registry actions.

- [ ] **NR-025 [P0/C]** — Implement eight genuine facing directions. Server movement currently resolves only right/left/up/down and Vault.pose maps only four directions, although movement vectors are diagonal.
- [ ] **NR-026 [P0/C]** — Eliminate the old 8-frame 10 FPS walk and 8-frame 12 FPS run as quality defaults. Use smooth, deliberately authored or sampled motion; target 24–30 distinct samples/sec where useful and 60 FPS rendering, verified visually.
- [ ] **NR-027 [P0/C]** — Fix shield sprint: server can sprint in either outfit, renderer selects run only for unarmed, leaving the shield bearer walking at running speed.
- [ ] **NR-028 [P0/C]** — Do not derive animation phase from absolute wall time alone. Current pose uses floor(time*fps) modulo length; add actor-local clip state, gait phase and deterministic transition policy.
- [ ] **NR-029 [P0/G]** — Make actual contact, down, passing and up phases of both feet visible and anatomically coherent; never repeat a single leading foot for an entire walk cycle.
- [ ] **NR-030 [P0/G]** — Synchronize animation stride with world velocity; measure planted-foot drift during normal walk, sprint and slow wading.
- [ ] **NR-031 [P0/G]** — Create natural front/back walk and run, not merely sliding upper-body variants; inspect cape, feet and arm counter-swing.
- [ ] **NR-032 [P0/G]** — Create smooth directional changes while moving, including diagonals and immediate reverse input. No popping between idle and unrelated contact poses.
- [ ] **NR-033 [P0/G]** — Separate start/stop transitions, walking, running and idle rather than looping start/stop as part of sustained travel.
- [ ] **NR-034 [P1/G]** — Use delta-time motion sampling and interpolation appropriate for the model; do not duplicate image frames to claim smoother animation.
- [ ] **NR-035 [P1/G]** — Handle direction changes during actions and interruptions explicitly; lock direction during committed attacks when appropriate.
- [ ] **NR-036 [P1/G]** — Provide an internal frame-step, playback-rate, loop, side-by-side direction and source comparison inspector (not a permanent cluttered gameplay panel).
- [ ] **NR-037 [P1/R]** — Test frame pacing at 30/60/120 Hz, under dropped frames, and after tab suspension. Verify neither time jumps nor sudden action completion.
- [ ] **NR-038 [P1/G]** — Keep animation state when sprites are temporarily culled or chunks unload; no visible reset on reappearance.


### Reusable equipment and action animation pipeline

Evidence / source locations: assets/proving/registry.json; landscape_state.py dress(); index.html Attire; owner-approved free-tool direction.

- [ ] **NR-039 [P0/C]** — The current Attire toggle is only linen/cloak. Do not market it as real modular equipment or armor customization.
- [ ] **NR-040 [P0/G]** — Develop one deterministic, editable character source with compatible shared skeleton and modular armor geometry or equivalent genuinely authored layered animation data. The final visual must match our art; do not use a cropped-arm rig as substitute.
- [ ] **NR-041 [P0/G]** — Prove changing helmet, torso armor and weapon independently preserves the same character identity, animation, scale and ground root.
- [ ] **NR-042 [P0/G]** — Define grip sockets, hand dominance, sheathed positions, two-handed constraints, shield layering and equipment collision/occlusion for every supported family.
- [ ] **NR-043 [P0/G]** — Create proper one-handed sword, two-handed sword, axe, hammer, spear/polearm, shield, bow and crossbow motion families when these are implemented. Reuse family motion for compatible designs; do not generate full sheets for every variant.
- [ ] **NR-044 [P0/G]** — Replace incorrect east-pointing north/south bow shots and inconsistent west-facing mining poses. Inspect arrows, grip and intended target across all directions.
- [ ] **NR-045 [P0/G]** — Keep both hands attached to mining pickaxe and heavy hammer; ensure the strike meets an actual surface with weight transfer and recovery.
- [ ] **NR-046 [P0/G]** — Separate draw, release and reload for bows/crossbows; projectiles must originate at a correct socket and point along aim, not a baked sideways arc.
- [ ] **NR-047 [P0/G]** — Correct sword slash placement, arc, direction and timing independently of character body; shield must not duplicate, disappear or intersect the arm.
- [ ] **NR-048 [P0/G]** — Give each active loadout appropriate idle, walk and run or visibly designed stow/unstow transitions; no silent standing-pose cycling during motion.
- [ ] **NR-049 [P1/G]** — Provide separate tool actions for mining, hammering, chopping, digging, gathering, crafting and fishing as systems become available; implement representative motion tests without building the entire economy now.
- [ ] **NR-050 [P1/G]** — Define wading, swimming where permitted, climbing where permitted, sitting, carrying, boarding and riding animation interfaces for future expansion.
- [ ] **NR-051 [P1/G]** — Keep armor, materials, hairstyle, skin and weapon assets independent where possible. Reuse existing 125 weapon-family and 20 armor-set designs as references; verify completeness before claiming all are usable.
- [ ] **NR-052 [P1/G]** — Reject an action family unless all claimed supported directions and movement states are present and visually tested. Missing clips should be unavailable, not mislabeled or mirrored silently.
- [ ] **NR-053 [P1/G]** — Benchmark any live 3D or cached-sprite hybrid with representative simultaneous players/NPCs; do not choose an expensive runtime architecture solely because it is mathematically correct.
- [ ] **NR-054 [P1/G]** — Package editable model/rig/texture/clip sources, reproducible export scripts and a compatibility matrix. A rendered atlas alone is insufficient.


### Continental geography and believable scale

Evidence / source locations: records/world_statistics.json; evidence/continent/continental-atlas.jpg; WORLD_BIBLE.md; tools/geography.py and world_audit.py.

- [ ] **NR-055 [P0/V]** — Greyhaven is effectively an inland basin. The atlas shows mountains enclosing all nine kingdoms; redesign a meaningful coastline connected to actual sea while preserving intended impassable world boundaries by an appropriate revised geography.
- [ ] **NR-056 [P0/C]** — Deep ocean is only 19,066 tiles (0.27% of 7,077,888); shallows are 1,738 tiles. Set and justify a new maritime area target with an actual scale map; do not arbitrarily label a lake as an ocean.
- [ ] **NR-057 [P0/V]** — Break the near three-by-three kingdom arrangement and polygonal patchwork appearance. Preserve kingdom identities and migrate coordinates responsibly; aim for geography-led boundaries rather than nine colored blocks.
- [ ] **NR-058 [P1/V]** — Replace the repetitive continuous gray mountain border appearance with believable ridges, foothills, high passes and varied silhouettes. Preserve required impassability at world edges.
- [ ] **NR-059 [P1/V]** — Create stronger regional landforms, elevation cues, basins, ridgelines, valleys, marshes and agricultural plains. A different tree color is insufficient.
- [ ] **NR-060 [P1/G]** — Establish coherent hydrology: rivers originate, join and drain naturally; lakes and estuaries connect appropriately. Validate from the macro map and actual terrain.
- [ ] **NR-061 [P1/G]** — Design watershed-to-road-to-settlement relationships and credible reasons for each destination's placement.
- [ ] **NR-062 [P1/G]** — Provide scenic travel sequences with deliberate transitions, nearby discoveries, sightlines and recognizable landmarks rather than unending repeated forest/grass patches.
- [ ] **NR-063 [P1/G]** — Define geographical distance, logical tile scale, walking speed, building size and player parcel area consistently. Report real walking travel times between several stops.
- [ ] **NR-064 [P1/C]** — Differentiate clear small plots from reserved 50×50 parcels: 35,806 conservative 8×8 squares, 210,186 4×4 squares, and 1,052 reserved town plots are not one interchangeable capacity number.
- [ ] **NR-065 [P1/G]** — Demonstrate how over 50,000 geographical player slots could be accommodated with an explicit household/plot/road/resource model; do not infer it from total tile count or claim tested concurrency.
- [ ] **NR-066 [P1/G]** — Preserve stable place IDs, old accounts and world discoveries where practical. Supply a migration map for displaced coordinates and a rollback route.


### Kingdom differentiation — nine separate acceptance targets

Evidence / source locations: evidence/continent/01–36, 37–54; tools/districts.py, precincts.py; WORLD_BIBLE.md.

- [ ] **NR-067 [P0/V]** — Alderreach: replace generic crossroads and scattered cottages with distinctive woodland communities, orchard lanes, logging clearings and cohesive timber architecture. The cider market should have a recognizable identity.
- [ ] **NR-068 [P0/V]** — Vellmere: build connected wetlands, raised boardwalks, reed-lined channels, lakeside homes, working docks and distinctive waterside streets; willow trees around a generic crossroad are insufficient.
- [ ] **NR-069 [P0/V]** — Greyhaven: redesign the coast, harbor and navy/trade architecture around meaningful maritime geography, connected docks and actual urban waterfront. Blue roofs alone are not a kingdom.
- [ ] **NR-070 [P0/V]** — Westridge: restore the owner's agricultural identity with broad productive fields, hedgerows, irrigation, mills, barns and farm villages. Current Bible emphasizes coppice/timber; reconcile that drift explicitly.
- [ ] **NR-071 [P0/V]** — Hearthwick: make the commercial hub visibly denser, with a central exchange, market streets, warehouses, inns, plazas and transport yards. Do not make it another village with three stalls.
- [ ] **NR-072 [P0/V]** — Stoneward: create true mountainous settlements on terraces, cliff roads, stone buildings, quarries and defensive passes. The current flat grass/gravel streets do not sell a mountain capital.
- [ ] **NR-073 [P0/V]** — Ironmarch: define industrial districts, mining infrastructure, workers, forge lanes, quarries and large ore-processing compounds; integrate a convincing mine interior instead of scattered entrances.
- [ ] **NR-074 [P0/V]** — Crownwell: communicate political and administrative importance through a substantial palace/citadel, formal plazas, civic buildings, boulevards and gardens. Blossom trees and cottage clusters do not convey political power.
- [ ] **NR-075 [P0/V]** — Farbrook: make a sparsely settled frontier with coherent outposts, homesteads, remote resource routes, marshland and expedition infrastructure; avoid recycling the same central square.
- [ ] **NR-076 [P1/G]** — Author a reference board for each kingdom using only approved artwork; include distinct dominant materials, roof palette, vegetation, street plan, skyline, economic land use and landmarks.
- [ ] **NR-077 [P1/G]** — Test a blind identification exercise: show gameplay screenshots without HUD realm names. Distinctive capital and countryside identity should be recognizable from composition alone.
- [ ] **NR-078 [P1/G]** — Keep cultural descriptions and world geometry aligned with intended kingdom specialization. Update descriptions only after the environment actually demonstrates them.


### Capitals, royal seats, cities, towns and villages

Evidence / source locations: evidence/continent/01,05,09,13,17,21,25,29,33,37–54; world.json place/building data.

- [ ] **NR-079 [P0/V]** — Replace the current royal-seat compositions with convincing architectural ensembles. Several royal seats are hall/house sprites plus towers, not a substantial political center.
- [ ] **NR-080 [P0/V]** — Give castle complexes continuous visually connected walls, gate approaches, courtyards, towers, corner transitions and clearly believable footprint boundaries. Do not scatter wall fragments or isolated towers.
- [ ] **NR-081 [P0/V]** — Make the main castle visually dominant from approaches and at normal camera zoom; stop relying on a single front facade, clipped by the viewport, to convey capital scale.
- [ ] **NR-082 [P0/G]** — Provide physically navigable castle approaches and accessible exterior courtyards, with actual authoritative collision and entry states. Full interiors beyond scope unless deliberately approved.
- [ ] **NR-083 [P1/C]** — Capital buildings currently range from 43 to 57 per capital in world.json, with several outlying district centers. Improve urban continuity, density and district connections rather than just inflating that number.
- [ ] **NR-084 [P1/V]** — Eliminate repeated generic plaza/crossroad composition. Distinct streets should turn, widen, narrow and terminate around actual landmarks and frontages.
- [ ] **NR-085 [P1/V]** — Place houses in credible streets, groups, lanes, fenced yards and neighborhoods. Avoid isolated houses facing empty grass and buildings with no walkable front approach.
- [ ] **NR-086 [P1/V]** — Make markets visually and spatially coherent: stalls facing customers, shared circulation, storage, arrival paths and appropriate goods.
- [ ] **NR-087 [P1/V]** — Remove unused or incongruous architecture from the main districts; e.g. identical towers in places without a convincing defensive wall system.
- [ ] **NR-088 [P1/G]** — Distinguish size and function: hamlets, villages, market towns, regional cities and capitals should have materially different footprints, street density, services and visual hierarchy.
- [ ] **NR-089 [P1/G]** — Design recognizable entrances, signs, wells, gardens, alleys, plazas, gates and working yards, with approved art and clear interactions where implemented.
- [ ] **NR-090 [P1/V]** — Reduce cloned facades. world.json has 137 store, 130 gable, 114 shed and 100 thatch building records; use variants, orientation where artistically valid and coherent grouping, not uniform repetition.
- [ ] **NR-091 [P1/G]** — Use deliberate parcel spacing, fences and attached infrastructure to prevent buildings/trees obscuring entrances or blocking intended streets.
- [ ] **NR-092 [P1/G]** — Audit every district of each capital, not just the central arrival camera; screenshot approach, outer ward, main plaza, royal compound and departure.
- [ ] **NR-093 [P1/G]** — Make each border fort control an actual pass, road or crossing with defensive context; a reused gatehouse sprite and three bystanders is insufficient.
- [ ] **NR-094 [P2/G]** — Provide a documented future-interior interface and credible door placement now; do not advertise every door as enterable before corresponding interiors exist.


### Terrain rendering, pixel-art cohesion and ecological placement

Evidence / source locations: render.js seamless(), prepare(), patch(), drawObj(); ecology.py; evidence/continent/90–105.

- [ ] **NR-095 [P0/V]** — Reduce the grainy and repetitive grass/cobblestone/soil appearance; retain source pixels and intentional tile variation rather than smearing them into homogeneous noise.
- [ ] **NR-096 [P0/V]** — Fix the visual mismatch between richly detailed individual sprites and flat repetitive ground. Every scene needs coherent composition and depth, not an asset gallery pasted on a texture.
- [ ] **NR-097 [P1/C]** — Current renderer resamples and blends terrain materials with a 256-pixel repeating pattern; inspect periodicity, soft edges and loss of pixel contrast at actual zoom. Replace with appropriate source-derived transition tiles or controlled variations where necessary.
- [ ] **NR-098 [P1/V]** — Improve paths: transitions into grass, shoulders, verges, crossroads, gates, ramps and surface wear. Avoid broad mud ribbons cutting aimlessly through open ground.
- [ ] **NR-099 [P1/V]** — Reduce dense forest carpet repetition; use varied canopy groups, understory, gaps, tree sizes, deadfall and paths with environmental logic.
- [ ] **NR-100 [P1/V]** — Avoid huge identical open grass/gravel scenes. Retain intentional construction land and spacious landscapes but add natural perimeter detail and focal features.
- [ ] **NR-101 [P1/V]** — Improve mountain scenes: visible slopes, cliff edges, shadowing, outcrops, talus and foot-of-mountain transitions. Repeated isolated peak sprites on a flat gravel field are insufficient.
- [ ] **NR-102 [P1/G]** — Use consistent approved asset scale across buildings, props, trees, characters, ships, mine equipment and wildlife. Set actual scale reference images with ratios.
- [ ] **NR-103 [P1/G]** — Inspect every placed asset for halo, clipped edge, baked background, source labels and incompatible perspective at 1x and supported zooms.
- [ ] **NR-104 [P1/G]** — Ground buildings and props with proper contact, terrain edges and source-derived shadows; do not make them float above flat surfaces.
- [ ] **NR-105 [P1/G]** — Make tree trunks and footprints align visually, preserve canopy occlusion and allow clear paths through planned groves.
- [ ] **NR-106 [P1/G]** — Replace coarse uniform alpha fading of trees with well-tested occlusion treatment that retains depth and readability without hiding the player for long periods.
- [ ] **NR-107 [P1/G]** — Improve farmland from isolated repeated rectangles to continuous fields with connected paths, field boundaries, crop-stage variants and appropriate working props.
- [ ] **NR-108 [P1/G]** — Design shoreline vegetation, rocks, shrubs, reeds and other natural props by habitat. Avoid beach vegetation in deep ocean and tropical-looking species in inappropriate biomes.
- [ ] **NR-109 [P1/R]** — Test chunks at boundaries, rapid traversal and zoom changes; verify texture seams, missing terrain, object pop-in and stale overlays do not appear.
- [ ] **NR-110 [P2/G]** — Establish seasonal/weather material variations only where approved artwork supports them; never introduce off-style procedural replacement art.


### Greyhaven coastline, islands and harbor engineering

Evidence / source locations: evidence/continent/09,39,59–63; tools/harbors.py; records/world_statistics.json; approved coastal archive.

- [ ] **NR-111 [P0/V]** — Design a substantial mainland coastline with open water beyond the harbor. Do not keep the current tiny enclosed waterbody and call it a sea.
- [ ] **NR-112 [P0/V]** — Replace the disconnected T-shaped dock and nearby decorative boats with a coherent harbor: continuous waterfront, seawall/quay, boarding access, gangways and ship berths.
- [ ] **NR-113 [P0/V]** — Give the capital meaningful harbor scale and urban relationship: warehouses, fish markets, yards and coastal streets connect to the port rather than sitting on scattered grass patches.
- [ ] **NR-114 [P1/V]** — Improve beaches from thin diagonal sand strips into varied stretches, dunes, rocky headlands, cliffs, tide margins and protected coves.
- [ ] **NR-115 [P1/V]** — Lantern Isle and North Needle appear as small sand-ringed terrain islands with a few props. Design distinctive island silhouettes, vegetation, routes and lighthouse compounds.
- [ ] **NR-116 [P1/G]** — Use multiple approved coastal building families and variants in consistent visual language; preserve the approved blue-roof architecture but avoid repetition.
- [ ] **NR-117 [P1/G]** — Give coastal landmarks identifiable names and real physical destinations: lighthouse, shipyard, fishing quarter, harbor gate, market and warehouses.
- [ ] **NR-118 [P1/G]** — Create actual walkable docks at consistent deck height, with appropriate water/land collision and occlusion. Verify all boarding points and deck exits at gameplay scale.
- [ ] **NR-119 [P1/G]** — Place boats with correct mooring, hull contact, scale, waterline and clearance. No overlap with docks or dry sand unless intentionally beached.
- [ ] **NR-120 [P1/C]** — Current ferries are timed server trips; no animated vehicle travel. Implement a convincing boarding/travel/arrival presentation before claiming animated maritime transport; keep transport mechanics working meanwhile.
- [ ] **NR-121 [P1/G]** — Animate sails, boats and water effects only from supported artwork or approved reconstruction, with stable hull geometry and no visual distortion.
- [ ] **NR-122 [P1/G]** — Define shallow, deep, beach, pier and open-sea boundaries and future sailing requirements. Prevent walking onto inaccessible ocean.
- [ ] **NR-123 [P2/G]** — Plan future fishing, ship ownership, shipbuilding and trade interfaces without faking interactive systems before they exist.


### Ironmarch mining, quarrying and underground design

Evidence / source locations: evidence/continent/25,43,64–68; render.js interior(); world.json galleries; approved mining archive.

- [ ] **NR-124 [P0/V]** — March Deep lower gallery looks like a flat gravel rectangle enclosed by repeated rock piles, surrounded by visible brown exterior ground. Replace it with a believable underground scene.
- [ ] **NR-125 [P0/V]** — Make mine darkness, wall thickness, ceiling/void boundaries and local torch pools visually convincing using approved art and appropriate lighting effects.
- [ ] **NR-126 [P0/C]** — There is exactly one gallery, represented by a distant rectangle in the same world coordinate grid. Explicitly model interior level identity and transitions so the surface is not treated as the underground scene.
- [ ] **NR-127 [P1/V]** — Design connected mine passages, excavation chambers, shafts and haul routes instead of one open rectangular demonstration room.
- [ ] **NR-128 [P1/V]** — Rail tracks are largely straight decorative segments; connect them logically to mine entrances, ore carts, sorting/loading points and storage. Use validated turns and joins where available.
- [ ] **NR-129 [P1/V]** — Make the quarry read as an excavated landform with faces, rubble, ledges and work areas, rather than another patch of bare gravel.
- [ ] **NR-130 [P1/V]** — Make ore deposits sit in veins/rock faces or believable stockpiles. Avoid isolated identical resource icons scattered randomly over grass.
- [ ] **NR-131 [P1/G]** — Create a coherent processing chain at visible destinations: extraction, cart routes, sorting, storage, forge/smelter and dispatch.
- [ ] **NR-132 [P1/G]** — Integrate real animated forge flames, embers, smoke and torchlight. Static source flames alone are not an animated environment.
- [ ] **NR-133 [P1/G]** — Add appropriate miner and smith NPC activity with correct authored tool handling when available. Do not pretend ordinary walking NPCs are performing labor.
- [ ] **NR-134 [P1/G]** — Give mine entrances obvious accessible thresholds and consistent collision; demonstrate entry/exit, nearby markers and position persistence.
- [ ] **NR-135 [P1/G]** — Ensure interior minimap, local names and waypoint behavior use actual interior geography rather than misleading surface map positions.
- [ ] **NR-136 [P2/G]** — Retain resources as world objects with future interaction IDs; do not claim mining/crafting gameplay has been implemented until authoritative item and action systems exist.


### Water, bridges, borders and physical movement

Evidence / source locations: render.js drawObj()/water ripples; navigation.py; server.py walkable()/water(); evidence/continent/69–89.

- [ ] **NR-137 [P0/V]** — Some bridge scenes show short deck sprites on a broad river with awkward dirt approaches or decorative foliage near the crossing. Align bank-to-bank artwork with authoritative walkable deck and road geometry.
- [ ] **NR-138 [P0/G]** — Inspect every crossing from both directions, not only at midpoint. Player feet must follow deck height, rails must occlude appropriately, and the deck must visibly meet dry banks.
- [ ] **NR-139 [P1/C]** — Current bridge rendering uses special-case geometry and a sinusoidal lift for ordinary spans; replace/validate per-bridge profiles and rail masks against actual artwork, including orientation and different widths.
- [ ] **NR-140 [P1/G]** — Do not flatten all crossing types into similar east-west arch sprites; use appropriate approved designs for river width, traffic and terrain, and support other orientations only with suitable art.
- [ ] **NR-141 [P1/G]** — Check collision at both rail edges, under approaches, alongside banks and for other players/NPCs. Current elevation adjustment is player-specific, not a general bridge actor system.
- [ ] **NR-142 [P1/C]** — Water speed is 0.15 of land pace, which passed the server test. Make wading visually apparent through correct animation, foot submersion and water-contact effects, not a walking sprite sliding on top of water.
- [ ] **NR-143 [P1/G]** — Preserve slow shallow crossing and deep-ocean exclusion while resolving invalid shore/river edge traps. Test water entry/exit and all river crossings across the map.
- [ ] **NR-144 [P1/V]** — Replace uniform repeating water patterns and tiny isolated ripple effects with credible source-derived shore motion, variable current, lake/river distinctions and wave transitions.
- [ ] **NR-145 [P1/G]** — Avoid obvious rectangular water crops or tiled foam borders; validate natural shore blends and deck water edges.
- [ ] **NR-146 [P1/G]** — Separate political borders on atlas from physical terrain boundaries; use border signs, gates or jurisdiction cues on major routes without unnecessary invisible barriers.
- [ ] **NR-147 [P1/G]** — Keep all 22 verified crossings functional after migration and add only geography-justified new crossings; audit road network and dry bank connections again.
- [ ] **NR-148 [P2/G]** — Plan future boats and swimming as real movement modes with separate permissions, velocity and collision, not shortcuts to ordinary movement.


### NPCs, wildlife and living settlements

Evidence / source locations: render.js patrol()/drawObj(); ecology.py; patrols.json; KNOWN_ISSUES.md; all settlement captures.

- [ ] **NR-149 [P0/V]** — Remove crowds of identical hero clones. Existing screenshots show nearly identical brown-haired scarf characters and occasional duplicate silhouettes; introduce approved appearance and role diversity.
- [ ] **NR-150 [P0/C]** — NPC patrols are deterministic back-and-forth routes with pauses, 1.55 tile/s speed and cardinal direction selection. Replace mechanical pacing with a believable bounded behavior system and varied route intent.
- [ ] **NR-151 [P0/G]** — Make NPC movement use the same verified animation controller as players, including correct gait speed and eight-direction facing. Do not propagate rejected locomotion to all residents.
- [ ] **NR-152 [P1/C]** — Nearby moving actors are not considered by current patrol planning (documented limitation). Prevent NPC stacking, body overlap, passing through each other or crowding the arrival spawn.
- [ ] **NR-153 [P1/G]** — Use distinct resident silhouettes appropriate for farmers, guards, miners, smiths, sailors, merchants and travelers, not armor-clad adventurer clones everywhere.
- [ ] **NR-154 [P1/G]** — Give NPCs credible work, rest and travel locations with appropriate schedules, idle variation and destinations. Avoid repetitive synchronous marching.
- [ ] **NR-155 [P1/G]** — Place guards at gates or posts, workers at actual work areas, merchants near stalls, sailors near docks and farmers around fields; random wandering should remain context-appropriate.
- [ ] **NR-156 [P1/G]** — Provide light NPC awareness and local avoidance around players and temporary obstacles without blocking narrow roads permanently.
- [ ] **NR-157 [P1/C]** — Several wildlife types are static poses, while other animals reuse short directional/mirrored patterns. Inventory true animation coverage, replace visibly static or wrong-facing movement where needed and mark gaps.
- [ ] **NR-158 [P1/G]** — Give livestock believable enclosures, pasture, grazing and species-specific locomotion; wildlife should appear in suitable habitat, not scatter arbitrarily through settlements.
- [ ] **NR-159 [P1/G]** — Implement natural wildlife idle/forage/walk/run where approved art supports it. Keep missing motions disabled instead of inventing transforms presented as animation.
- [ ] **NR-160 [P1/G]** — Use a bounded population budget per active area and deterministic seeds or authoritative state as appropriate; avoid simulating 594 detailed NPCs on every client.
- [ ] **NR-161 [P1/G]** — Separate decorative ambient agents from gameplay-important NPCs; define persistence, interaction and multiplayer consistency for the latter.
- [ ] **NR-162 [P1/G]** — Record continuous NPC footage in a populated capital, market, village, dock and mine, including collisions, idling and direction changes.


### Ambient effects, lighting, weather and atmosphere

Evidence / source locations: render.js ambient loops; evidence/proving/harbor-loading.jpg and continent screenshots; original VFX atlas.

- [ ] **NR-163 [P0/C]** — Live render.js ambient pass implements water ripples, leaf drift and rain, not the independent chimney/forge cycles requested by owner. Add real approved-frame fire and smoke cycles.
- [ ] **NR-164 [P1/G]** — Anchor smoke to each actual chimney top, with appropriate depth and drift. Avoid detached, oversized, opaque or uniformly synchronized puffs.
- [ ] **NR-165 [P1/G]** — Animate flames with genuinely distinct phases rather than stretching a single image; light should flicker subtly around fire and nearby objects.
- [ ] **NR-166 [P1/G]** — Animate lanterns and torches where source art allows; underground lighting must be visually different from outdoor daytime lighting.
- [ ] **NR-167 [P1/V]** — Rain is a thin overlay on otherwise identical daytime scenes. Improve wet atmosphere, local contrast and context-specific effects without obscuring gameplay.
- [ ] **NR-168 [P1/C]** — Weather is currently global time-slot logic (every fourth 56-second block). Design coherent region/time state and transition policy appropriate to the scope.
- [ ] **NR-169 [P1/G]** — Create readable daylight, evening and night treatment when approved art permits. Do not promise a day/night system from one darkened overlay.
- [ ] **NR-170 [P1/G]** — Use consistent light direction and contact shadows on all scenery and characters; avoid mixing asset shading with contradictory directional lighting.
- [ ] **NR-171 [P1/G]** — Add source-derived leaf, dust, splash and ambient particles at meaningful places and times, with restrained density and gameplay visibility.
- [ ] **NR-172 [P1/G]** — Make motion subtle and continuous in towns/harbors; avoid every visible object moving or flashing in sync.
- [ ] **NR-173 [P2/G]** — Provide reduced-motion and effect-quality settings, plus a measured particle budget; keep essential interaction feedback visible.
- [ ] **NR-174 [P2/G]** — Add sound ambience and feedback only from original or specifically authorized free resources, with volume/mute controls; current game has no audio integration shown in the shipped client.


### Road networks, travel and practical navigation

Evidence / source locations: navigation.py, transit.py, game.js updatePassage(), drawWaypoint(), drawMap(); current README.

- [ ] **NR-175 [P0/C]** — Click-to-move is limited to 85 tiles and a bounded A* search; implement a clear local/long-distance navigation distinction, feedback and route hierarchy instead of treating distant clicks as failures.
- [ ] **NR-176 [P0/C]** — No active path line is drawn for click-to-move; atlas service lines are straight links between stops, not walking routes. Add a real route preview and route-progress display based on authoritative path geometry.
- [ ] **NR-177 [P0/C]** — Map selection enables Set waypoint before terrain validation and does not disable it for impassable terrain. Correct the pending/invalid destination state or explicitly distinguish non-walkable survey bookmarks from navigable waypoints.
- [ ] **NR-178 [P1/C]** — Waypoint distance is direct Euclidean distance with compass text; distinguish direct bearing from actual remaining route distance. Provide accurate offscreen direction, route length and reachable status.
- [ ] **NR-179 [P1/G]** — Add clear waypoint marker, optional path line, cancellation hotkey, arrival feedback and accessible destination selection.
- [ ] **NR-180 [P1/G]** — Smooth local routes through valid corridors instead of forcing every grid-center corner; retain swept collision and test fractional endpoints, corner cutting and moving obstacles.
- [ ] **NR-181 [P1/G]** — Add signposts and readable road hierarchy: local trails, settlement streets, royal roads, mountain passes and transport paths.
- [ ] **NR-182 [P1/G]** — Make major roads connect towns and physical entrances coherently, with scenery and points of interest along travel, not arbitrary line segments across terrain.
- [ ] **NR-183 [P1/C]** — Scheduled service durations are 3–25 seconds and discovery-based return is 12 seconds regardless of distance. Decide a coherent time model and distinguish intentionally abstract fast travel from ordinary transport; don't silently rebalance without recording the design decision.
- [ ] **NR-184 [P1/G]** — Show departure point, boarding eligibility, estimated duration, mode and arrival status; avoid relying on coordinate text to find a station.
- [ ] **NR-185 [P1/G]** — Make coaches/ferries visibly board and travel or use an explicit, polished travel transition if vehicle artwork is missing. No fake animation presented as a real trip.
- [ ] **NR-186 [P1/G]** — Persist pending trips and prevent movement/interaction abuse during transit; preserve existing tested behavior and verify reconnects, duplicate requests and delayed arrival.
- [ ] **NR-187 [P1/G]** — Test long journeys with ordinary accounts, not inspection teleport. Demonstrate a multi-leg travel route and recovery after reload.
- [ ] **NR-188 [P2/G]** — Plan player ships, mounts and road logistics as later systems; preserve real world layout that can support them.


### Atlas, minimap and geographical information design

Evidence / source locations: evidence/continent/continental-atlas.jpg, passage-atlas.jpg; game.js drawMap(), drawMini(), selectDest().

- [ ] **NR-189 [P0/V]** — Improve the atlas composition: repetitive mountain frame, muddy low-contrast kingdom fills and labels that obscure geography. Retain a real data-driven map, not a replacement static concept illustration.
- [ ] **NR-190 [P0/C]** — Capital indicators are generic colored circles, other settlements generic squares, and landmark labels have a separate scale threshold. Use approved distinct symbols for royal seats, capitals, towns, forts, mines, harbors and bridges.
- [ ] **NR-191 [P1/G]** — Ensure map markers match exact physical structures and accessible approaches, not just a name or district center. Clicking a castle should identify the actual castle position.
- [ ] **NR-192 [P1/G]** — Make kingdom/province borders independently togglable and visually distinct; communicate ownership, terrain and water without flattening everything into colored polygons.
- [ ] **NR-193 [P1/C]** — Passage overlays draw straight segments from stop to stop. Label them as schematic service links; add separate traced road/route lines that follow real geometry.
- [ ] **NR-194 [P1/G]** — Add useful legend, selectable layer groups, readable labels and decluttering across zoom levels. Avoid all landmark labels appearing at once over one another.
- [ ] **NR-195 [P1/G]** — Replace long unsorted location dropdown with searchable/filterable destinations by kingdom and category, plus recent selections and clear empty states.
- [ ] **NR-196 [P1/G]** — Allow user to center on current location, jump to kingdom, inspect named landmarks, and distinguish discovered vs undiscovered locations if discovery remains a mechanic.
- [ ] **NR-197 [P1/G]** — Make minimap show nearby roads, waypoint direction, local landmark icons and meaningful scale; current display is a crop of static atlas plus player dot.
- [ ] **NR-198 [P1/G]** — Allow minimap enlargement, zoom, and mobile-friendly interaction without blocking the play view.
- [ ] **NR-199 [P1/G]** — Support pan constraints, zoom-to-cursor, touch pinch, keyboard navigation and stable map state across resize/reopen.
- [ ] **NR-200 [P1/G]** — Ensure map, region HUD and world coordinates remain accurate after chunk stream, travel, entering mine and migration; regenerate map from compiled data.
- [ ] **NR-201 [P1/G]** — Separate admin inspection tooling from ordinary-player map UX; preserve explicit authorization and server-side verification.


### Interface, loading screen, onboarding and QoL

Evidence / source locations: index.html, style.css, interface.css, game.js; evidence/proving/harbor-loading.jpg; gameplay HUD screenshots.

- [ ] **NR-202 [P0/V]** — The loading screen uses a detailed approved coastal illustration, but the large Georgia serif title, plain progress text and rectangular strip are still generic UI rather than a cohesive designed pixel-art game identity.
- [ ] **NR-203 [P0/V]** — The concept illustration depicts waterfalls, terraces and monumental harbor architecture far richer than playable Greyhaven. Bring the playable world closer to it or choose a loading image that does not misrepresent the experience.
- [ ] **NR-204 [P0/C]** — Startup has a six-phase counter and nine-chunk arrival counter; fetches lack explicit abort deadlines. Make real progress, phase-specific failure diagnostics, bounded retries, cancel/reconnect and a reliable recovery screen.
- [ ] **NR-205 [P1/G]** — Use an approved crisp pixel-style title/logo treatment, compatible typography and source-derived medieval frame assets. Keep text legible; do not use an unapproved font without authorization.
- [ ] **NR-206 [P1/V]** — HUD appears as detached pale rectangle panels with generic buttons and tiny keyboard labels. Create a unified visual system with spacing, scale, states and coherent medieval framing.
- [ ] **NR-207 [P1/G]** — Keep gameplay unobstructed while making core controls easy to find. Define default HUD, expanded map, menu, action prompt, travel, settings and error states.
- [ ] **NR-208 [P1/G]** — Provide a proper settings menu: key bindings, zoom, UI scale, audio when available, reduced motion, graphics/effects and fullscreen.
- [ ] **NR-209 [P1/G]** — Add clear player identity and appearance preview on creation when a validated character pipeline exists; no mandatory class selection or story assignment.
- [ ] **NR-210 [P1/G]** — Explain kingdom choice with concise real environmental distinctions, spawn location and a preview from actual gameplay, not only a text description.
- [ ] **NR-211 [P1/G]** — Provide an optional short control guide for WASD, sprint, click, map, travel and interaction. No mandatory quest tutorial.
- [ ] **NR-212 [P1/G]** — Add hover/focus/pressed/disabled/pending states and informative tooltips for all interactive elements; avoid unexplained controls.
- [ ] **NR-213 [P1/G]** — Handle registration, wrong passwords, duplicate usernames, sign-out, session replacement, connection loss and failed terrain with specific recoverable states.
- [ ] **NR-214 [P1/G]** — Add accessible keyboard focus and screen-reader labels, predictable tab order, contrast and readable sizes. Verify actual behavior with assistive technology, not just ARIA attributes.
- [ ] **NR-215 [P1/C]** — Touch controls are directional buttons with small neighboring HUD elements; test mobile layout at actual phone dimensions, landscape and portrait, and ensure usable diagonal controls and tap targets.
- [ ] **NR-216 [P1/G]** — Make pointer interaction clear: walkable hover/target, invalid click feedback, object affordance, bridge target and highlighted selected destination.
- [ ] **NR-217 [P1/G]** — Avoid repeated toast spam on chunk failures, excessive coordinates, internal jargon and generic error messages in normal gameplay.
- [ ] **NR-218 [P1/G]** — Make launch reliable on Windows: validate Python version/dependencies, handle occupied port or provide safe alternate port, write diagnostics, preserve saves and give a clear exit/restart path.
- [ ] **NR-219 [P2/G]** — Add a compact optional developer overlay (FPS, network, coordinates, chunk and animation diagnostics) hidden by default, not a permanent user-facing panel.


### Sandbox usefulness and environmental interaction

Evidence / source locations: README.md; landscape_state.py; server API endpoints; project philosophy.

- [ ] **NR-220 [P0/C]** — Outside travel, appearance switching, the mine doorway and fallen-timber clearing, the current world has little actual interaction. Do not present decorative workyards or houses as functioning occupations.
- [ ] **NR-221 [P1/G]** — Make environmental objects discoverable and provide clear interaction affordances only for implemented actions. Avoid dead buttons or silent decorative clicks.
- [ ] **NR-222 [P1/G]** — Preserve shared timber clearing and add correct action feedback, tool/motion integration once approved, and clear persistence behavior. Do not claim full resource economy exists.
- [ ] **NR-223 [P1/G]** — Create a tiny real gather/inspect interaction vertical slice after the core world quality gate, if permitted by current scope; demonstrate server-authoritative state rather than fake counters.
- [ ] **NR-224 [P1/G]** — Make exploration rewarding through meaningful visible destinations and environmental discoveries, not forced quests or scripted story progression.
- [ ] **NR-225 [P1/G]** — Keep exploration freedom: no permanent classes, mandatory story, guns or magic in current grounded medieval release.
- [ ] **NR-226 [P1/G]** — Reserve useful player land adjacent to resources, roads and towns with plausible future access. Provide an internal plot overlay and verified footprints.
- [ ] **NR-227 [P1/G]** — Preserve town design: Level 0 hall costs 1,000 lumber + 1,000 gold for 50×50 tiles; player construction and governance are later features, not reasons to delay visual fixes.
- [ ] **NR-228 [P2/G]** — Define future tool efficiency, resource ownership, economy, crafting and occupation interfaces without shipping fake placeholders. The owner can authorize implementation after world/animation acceptance.
- [ ] **NR-229 [P2/G]** — Keep player progression, economic balance, settlement politics, diplomacy and warfare in an explicit later milestone; no inflated claims or premature menus.


### Movement responsiveness, multiplayer and persistence

Evidence / source locations: game.js scene(), setInterval tick, accept(); server.py ACTIVE, move(), snapshot(), save(); current local tests.

- [ ] **NR-230 [P0/C]** — Client sends movement at 100 ms intervals and interpolates only the local position/camera toward received coordinates. Implement or carefully evaluate responsive local prediction/reconciliation without compromising server authority.
- [ ] **NR-231 [P0/C]** — Remote players are drawn from the latest snapshots without a per-peer interpolation buffer. Add interpolation and test movement under realistic latency, jitter and packet loss.
- [ ] **NR-232 [P1/G]** — Preserve normalized diagonal speed and collision sliding. Verify direction, camera and animation remain synchronized when touching walls or switching from route to manual movement.
- [ ] **NR-233 [P1/G]** — Stop movement immediately on blur, focus loss, modal open, disconnect and released keys; test backgrounding and multi-touch cancellation with in-flight requests.
- [ ] **NR-234 [P1/G]** — Handle timeouts, reconnects and stale snapshots with explicit UI and deterministic sequence/revision policy; no indefinite busy state.
- [ ] **NR-235 [P1/G]** — Improve click-to-move reliability on server/network interruptions, repeated pointer input and rapid manual overrides.
- [ ] **NR-236 [P1/R]** — Exercise pathfinding load from multiple players. Current A* is executed under a shared lock; measure how navigation requests affect other players' tick latency.
- [ ] **NR-237 [P1/C]** — snapshot scans ACTIVE players for nearby peers and online count. Replace with spatial interest management and expiry/cleanup before substantial concurrency claims.
- [ ] **NR-238 [P1/C]** — Position saves occur periodically and on graceful logout/shutdown; test abrupt process termination and define the maximum acceptable recovery loss.
- [ ] **NR-239 [P1/G]** — Preserve accounts, discoveries, attire, timber and journeys through upgrades; provide versioned schema migration, backups, rollback and corruption recovery.
- [ ] **NR-240 [P1/G]** — Test multiple simultaneous player actions against shared resource state and collision; prevent duplicate grants and stale state.
- [ ] **NR-241 [P1/G]** — Separate visual NPC simulation from server-authoritative gameplay-important actors. Test consistent positions/time across clients where behavior matters.
- [ ] **NR-242 [P1/R]** — Run real multi-account latency and sustained load tests at modest measured targets first. The existing two-account local test establishes functionality, not production multiplayer scale.
- [ ] **NR-243 [P2/G]** — Plan scalable server tick, networking protocol, region boundaries and data model before public launch, without unnecessarily rewriting the currently useful offline prototype.


### Performance, startup, streaming and packaging

Evidence / source locations: PERFORMANCE.md, evidence/continent/performance.json, runtime-profile.json; game.js; render.js; art.js; server.py.

- [ ] **NR-244 [P0/C]** — Existing packaged performance measurements show Alderreach p95 draw 23.19 ms and Hearthwick p95 draw 26.81 ms, above a 16.67 ms 60 FPS frame budget. Fix dense-scene render cost before increasing detail blindly.
- [ ] **NR-245 [P0/R]** — Profile actual player hardware at normal viewport and zoom; supplied data is software-rendered Chromium, not the user's PC. Do not claim a 60 FPS production result from these captures.
- [ ] **NR-246 [P1/C]** — Ground patches are constructed by CPU per-pixel blending and putImageData inside the render path on cache misses. Profile chunk entry hitches and move expensive composition off critical frames or precompute appropriate tiles.
- [ ] **NR-247 [P1/C]** — Ground cache eviction is insertion-order rather than refreshing usage; test visible-patch churn at low zoom and long travel; choose measured cache strategy.
- [ ] **NR-248 [P1/C]** — The initial page transfer reported 18,958,225 encoded bytes before sign-in. Improve staged loading and split active artwork pages by need, keeping source verification and actual loading status.
- [ ] **NR-249 [P1/G]** — Avoid eagerly loading rejected/inactive clips in the game. Keep source archives offline in the developer package and ship only necessary runtime derivatives.
- [ ] **NR-250 [P1/G]** — Optimize texture atlas dimensions, decoded memory, bitmap lifecycle, cache keys and dynamic texture uploads. Measure graphics memory as well as JS heap.
- [ ] **NR-251 [P1/G]** — Measure frame-time distribution, p50/p95/p99, stutter counts and cold/warm traversal, not just average FPS or 45 warm intervals.
- [ ] **NR-252 [P1/G]** — Test worst chunks (audit maximum 744 instances), dense settlements, NPC crowds, forest, weather, bridge and underground scenes at multiple zooms.
- [ ] **NR-253 [P1/G]** — Prioritize culling and chunk fetch scheduling around visible camera; bound request concurrency, avoid blank terrain and protect nearby movement from stream spikes.
- [ ] **NR-254 [P1/C]** — Static terrain/chunk JSON is fetched with no-store, base64 encodes two 4096-byte layers and includes object records. Measure bandwidth and use versioned caching/compression/binary data where warranted.
- [ ] **NR-255 [P1/C]** — A cleared timber change invalidates chunk caches broadly and client clears all cached chunks on a revision change. Replace with targeted change notifications and affected chunk invalidation.
- [ ] **NR-256 [P1/G]** — Avoid unnecessary DOM/HUD/map redraw on every tick; update changed fields and schedule expensive rendering separately.
- [ ] **NR-257 [P1/G]** — Ship clear minimal playable distribution and separate development/evidence/source bundles; the 208 MB ZIP includes 119 JPEGs and original/reference assets. Preserve recoverability without bloating ordinary startup.
- [ ] **NR-258 [P1/G]** — Make installation reproducible, no hidden paid dependencies or external runtime downloads; validate ZIP integrity, clean extraction and startup from paths with spaces.
- [ ] **NR-259 [P1/R]** — Test sustained 30-minute traversal, cache pressure, memory growth, rapid travel and device sleep/resume. The packaged short profiles do not establish long-run stability.
- [ ] **NR-260 [P2/G]** — Establish a performance budget for additional NPC animations, smoke/fire and larger cities; visually improve and profile incrementally rather than trading every improvement for latency.


### Security, permissions and deployment readiness

Evidence / source locations: server.py, launch.py, landscape_state.py, transit.py; local HTTP regressions.

- [ ] **NR-261 [P1/C]** — Current server intentionally binds only to loopback, uses Python ThreadingHTTPServer and SQLite. Do not expose this unchanged to the public internet; production hosting is a separate engineering milestone.
- [ ] **NR-262 [P1/G]** — Preserve existing password hashing (PBKDF2 600,000 iterations), credential validation, session replacement and authorization tests. Review parameters and storage again before deployment.
- [ ] **NR-263 [P1/C]** — Cookie is HttpOnly and SameSite=Strict but not Secure on loopback HTTP. For public HTTPS deployment set appropriate secure cookies, HTTPS, domain and session lifecycle policies.
- [ ] **NR-264 [P1/C]** — Authentication attempts are limited by IP, but a general rate limit for authenticated ticks/navigation and public data endpoints is not shown. Add bounded request sizes, rate controls and resource budgets before public access.
- [ ] **NR-265 [P1/R]** — Test concurrent auth load, invalid JSON, extreme input, session expiry, malformed cookies, stalled requests and repeated movement/travel/interaction requests.
- [ ] **NR-266 [P1/C]** — Inspection privilege is a runtime username allowlist. Keep it explicitly local/admin-only or implement a robust role-based production equivalent; do not expose casual client-side teleport access.
- [ ] **NR-267 [P1/G]** — Test permissions server-side, including hidden UI bypass, unauthorized inspection, cross-account state changes, duplicate resource interactions and stale sessions.
- [ ] **NR-268 [P1/G]** — Separate public world information from sensitive server state; avoid exposing future player-owned inventories, land rights or private data in chunk payloads.
- [ ] **NR-269 [P1/G]** — Add audit logs and diagnostics for important state changes without storing plaintext passwords, session tokens or sensitive user data.
- [ ] **NR-270 [P1/G]** — Use versioned database backups and restore tests; verify schema migration and transactional consistency under failures.
- [ ] **NR-271 [P1/R]** — Exercise production-relevant networking and security in an isolated authorized test environment before release. Local regression tests do not establish public deployment security.
- [ ] **NR-272 [P2/G]** — Add practical moderation/admin tooling and abuse handling only when multiplayer scope requires it; never add unprotected debug endpoints.


### Evidence, visual acceptance and QA release gates

Evidence / source locations: test_proving.py, test_foundation.py, browser_test.py, interaction_test.py, evidence/runs, captures.json; independent audit.

- [ ] **NR-273 [P0/C]** — Change the approval definition: test_proving and pose-pixels verify pixel provenance, clip metadata and selected navigation behavior, not aesthetic quality. Maintain both technical and visual acceptance gates.
- [ ] **NR-274 [P0/G]** — Require visual inspection of full animation loops, not contact sheets alone. Record at real playback speed and slow inspection speed, with actual player movement and equipment.
- [ ] **NR-275 [P0/G]** — Reject any wrong direction, resizing, face deformation, missing weapon, extra shield, clipping, foot sliding, visible idle-pose reuse or abrupt transition before approving a clip.
- [ ] **NR-276 [P0/G]** — Do not claim every direction is supported until each distinct directional clip is verified, including four diagonals; record exact motion, facing and equipment in the test log.
- [ ] **NR-277 [P0/G]** — Inspect representative scenery at normal gameplay zoom and multiple camera positions, not only centered hero screenshots. Require independent visual critique and fix defects discovered.
- [ ] **NR-278 [P0/G]** — Require owner acceptance of one polished benchmark district and original-character movement before mass production of new scenes. This is an aesthetic gate, not an excuse to stop independent work.
- [ ] **NR-279 [P1/G]** — For each kingdom, capture entry, main street, royal compound, economic district, outskirts, a village and wild landscape; compare for distinct identity and coherent scale.
- [ ] **NR-280 [P1/G]** — Capture coastal journeys, island landing, dock walk, mine entry/interior, forge smoke, dense forest, all bridge profiles and water traversal; show actual input and continuous motion.
- [ ] **NR-281 [P1/G]** — Test all visible UI flows: startup success, damaged asset, blocked network, sign-in/create, map, invalid waypoint, travel, interaction, logout, reconnect and mobile layout.
- [ ] **NR-282 [P1/G]** — Retain automated foundational regressions for asset hashes, chunk connectivity, collision, bridge navigation, sessions, migration and shared persistent state; do not weaken them to pass.
- [ ] **NR-283 [P1/G]** — Add screenshot/visual regression checks at fixed camera coordinates and manual visual review against the actual original source crops. Hash equality alone must not approve bad artwork.
- [ ] **NR-284 [P1/G]** — Report exact build commit, source archive SHA, test commands, test hardware, screen resolution, timestamps and raw logs. Distinguish current test evidence from historical bundled evidence.
- [ ] **NR-285 [P1/G]** — Recompute world statistics after every geography/layout change and test actual route graph, reserved parcels, map markers and collision. No stale counts or capacity claims.
- [ ] **NR-286 [P1/G]** — Report PASS, FAIL, NOT RUN or BLOCKED for each acceptance gate. A blocked test remains blocked; never treat generated labels or visual intentions as executed results.
- [ ] **NR-287 [P1/G]** — Deliver a complete tested runnable ZIP and reproducible code checkpoint only when the applicable gate is satisfied. If blocked, preserve useful work and describe the missing dependency or visual defect precisely.
- [ ] **NR-288 [P1/G]** — Review the final user-facing experience without debug teleport: create a normal account, explore, travel, use an actual waypoint and interact with the available world. Test as a player, not just a developer.

## Execution sequence and definition of done

1. **Recover:** backup the exact ZIP and working account data. Reproduce fresh launch and baseline tests; reconcile release commit. Make a separate development branch. Preserve source archives and all working functionality. Do not spend days re-auditing unchanged PNGs.
2. **Prove:** create a tightly scoped benchmark district from existing Greyhaven data, not a disconnected toy project. Fix original character identity, motion, movement and active environment design. Evaluate a reusable free-tool animation pipeline with actual fitted equipment. If art reconstruction is blocked, continue environment work independently and keep rejected animation clips out of production claims. No new external artwork without approval.
3. **World:** execute coastal geography, actual harbor, coherent capitals, individually designed districts, distinct kingdoms, believable mine, vegetation, water and crossings. Use the benchmark to judge every gameplay view. Preserve old IDs and migrate saves carefully. Regenerate maps/statistics and test travel throughout.
4. **Living world and UI:** correct NPC/wildlife behavior, environmental effects, loading, map, navigation, QoL and controls. Make actual interactions clear; keep future economy and combat systems scoped. Test normal account gameplay, not just inspection mode.
5. **Engineering:** measure frame times, CPU/GPU, decoded memory, request sizes, latency and streaming at realistic load, then optimize identified bottlenecks. Verify persistence, permissions and deployment limitations. Re-run baseline and new tests on exact release commit.
6. **Release review:** capture real normal-zoom screenshots and continuous motion recordings; personally inspect every required scene and facing. Record remaining defects and blockers by NR ID. Use `PASS` only for executed checks; `BLOCKED` and `NOT RUN` are not passes. Deliver working game, source, art provenance, reproducible build/test steps, accurate current statistics and raw evidence. Provide a checkpoint at each substantial verified milestone rather than waiting until the end.

### Mandatory final report format

- Project manager: scope, status per issue ID and changed priorities.
- Architect: actual design decisions, preserved components, remaining constraints.
- UX director: before/after gameplay screenshots; rejected designs and reasons.
- Engineer: verified commits, implementation files and changes.
- QA: exact tests, actual failures, fixes/retests, untested conditions and test environment.
- Reviewer: explicit pass/fail for each release gate, independent visual assessment, limitations and next steps.

**Final rule:** No more approved-looking charts, fake test results, static illustrations passed off as gameplay, asset-count vanity metrics, wrong-direction frame labels, generic replacement characters or promises of untested AAA quality. The player experience is the standard. Fix the identified issues in the existing game and prove it with actual gameplay.

# Nine Realms local release verification

Tested game revision 476fe4f8f999a55423da6eed48f1936526f0f7e9. The baseline is the Continental Overhaul. The evidence directory contains the raw logs, capture coordinates, actual frame keys and timings.

| Result | Executed test | Evidence |
|---|---|---|
| PASS | Original ten-sheet registry, individual base crops, supplemental originals, packed pages and compiled world digests | evidence/runs/integrity.log |
| PASS | All 512 full-body frame hashes and packed pixels match the recovered reference. Four facings per clip retain the registered anchor and timing. 51 supplemental scenery crops were exported and checked. | evidence/runs/pose-pixels.log |
| PASS | All 22 bridges accepted both click-route directions. The first step remained within the walking speed limit. The measured shallow-water and ordinary-river pace was 0.15 of land pace. Five pier footprints, deep-ocean exclusion, manual override, invalid requests, nine seats and two gallery thresholds also passed. | evidence/runs/navigation.log |
| PASS | Ordinary and authorized accounts, session replacement, saved coordinates, legacy accounts, travel, discovery, chunk eviction, collision and continental bounds | evidence/runs/http-regression.log and foundation.log |
| PASS | All mainland terminals share a road and walking component. Both islands have ferry service. Checked rooms, footprints, reservations, deck approaches and resident patrol segments against the compiled world. | evidence/world-audit.json and records/world_statistics.json |
| PASS | Browser registration, reload, atlas, zoom, ordinary and privileged controls, mobile-sized touch input, real wet-weather frames, timed coach service and recovery from intentionally damaged artwork | evidence/runs/interface-browser.log |
| PASS | Two signed-in accounts, both fixed outfits, depth sorting on either side of the inn, wall collision, an open citadel arch, shared timber clearance and SQLite restart | evidence/runs/interactions.log |
| PASS | Four-direction player locomotion, nearby NPCs, idle transitions, named waypoint, a real pointer click across Candle Beck, and entering and leaving March Deep through its door | evidence/runs/playground-browser.log and evidence/proving |
| PASS | 105 normal-zoom scenes, including all nine capitals and nine royal seats. Interactive atlas, passages overlay and six frame-time samples were captured in the running browser. | evidence/continent |
| PASS | Isolated byte-for-byte rebuild of terrain, ownership, world data, maps, patrols, registry and baseline sprite page | evidence/runs/rebuild.log |
| PASS | Fresh-page loading, local tick response bytes and browser heap sampled with HTTP cache disabled | evidence/proving/runtime-profile.json |

## Visual review

The original offline playground ran before changes. Its reference screenshot is evidence/proving/owner-reference.jpg. Subsequent live captures exposed an overlapping guard post at Greyhaven's inn, a repeated dark shore edge, an exterior-looking mine, disconnected shipyard staging and similar inland arrival streets. Corrections included replacing the overlap, cropping the shallow-water sample, enclosing the lower gallery, separating ship berths, and authoring region-specific workyards and main streets. The reviewer checked the nine capitals, castle approaches, island and industrial stops, watersheds, bridge scenes and undeveloped land. Individual local characters and the weather effects were also checked during recorded playback.

## Remaining limits

The tests use a local software-rendered desktop browser. The mobile pass emulates the viewport and input. Wide-area networking, native phone browsers, hardware GPU profiling and concurrent-player capacity remain untested. Beyond the hand-built precincts, multiple settlements and forest stands share regional composition rules. Player building, advanced occupations and combat are outside this build.

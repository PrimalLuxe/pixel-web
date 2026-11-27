# Nine Realms continental release verification

The tests ran against the recovered development branch and its shipped 3,072 × 2,304 world. Live browser suites used a disposable local SQLite database, the actual HTTP server, registered image bytes and the normal game renderer. Inspection travel required a server grant to a registered account. No concept images were used as evidence.

| Status | Check | Observed result |
|---|---|---|
| PASS | Intake and provenance | Enumerated 3,518 files across the project archives. Verified ten locked Vault sheets, both Bridge Designs sheets and the equipment originals backing recovery. Verified all 1,718 recovered source cells against original RGBA and exports against recorded hashes. Preserved unselected review statuses. |
| PASS | Runtime art | Verified the original Vault hashes, twelve integrated-source sheet hashes and the packed image. All 171 registered PNG derivatives matched their atlas rectangles. Actual scene draw submissions are recorded in evidence/continent/drawn-assets.json. |
| PASS | World traversal | Audited 1,728 chunks, 496,288 placements and 292,885 solid footprints. All 58 stop centers share one four-neighbor road network with collision applied. All nine territories are contiguous and all perimeter tiles block passage. |
| PASS | Water crossings | All 22 crossing components have two dry banks and a walkable deck. Timed HTTP movement crossed Candle Beck both ways. A live browser showed the near rail occluding the crossing character. |
| PASS | Actors and geometry | Checked 1,070 settlement and wild-site actor paths or standing positions against server collision at intervals of at most 0.10 tile. Eighteen actors were repositioned during compilation. The local avatar can pass through the opening at Ironmarch and stops against its pier. |
| PASS | Land reservation | Verified 1,061 disjoint 50 × 50 plots away from existing built areas and hard terrain. Each lies within one kingdom. The conservative full-world grid contains 200,298 clear 4 × 4 squares and 33,578 clear 8 × 8 squares. These are spatial measurements. |
| PASS | HTTP regression and foundation | Verified registration, password minimum, duplicate usernames, old account migration, session replacement, nearby peer presence, ordinary-user teleport denial, movement, route validation, ferry and coach arrival, persistence and bounded chunk caching. The foundation suite passed 37 checks. |
| PASS | Live browser interface | Passed 24 assertions covering startup, registration, keyboard and touch movement, camera zoom, atlas, transport, verified image loading, failed login and reload recovery. Playback sampled genuine animal, water and weather frames. |
| PASS | Player and shared state | Verified two users together, a visible outfit change, real walking frames, occlusion behind the inn and in front, collision against the inn and open gate, distance and repeat checks for clearing timber, second-user visibility and database reopen. |
| PASS | Continental screenshots | Captured 86 normal-zoom scenes, including all nine capitals, a city, market town and village in every kingdom, the nine forts, four ferry terminals, all 21 supplemental bridge sites, wilderness and additional landmarks. Captured the normal and transport atlas states separately. |
| PASS | Deterministic build | A clean temporary build reproduced all eight registered outputs byte-for-byte, including the packed art, both terrain fields, world JSON, physical atlas and borders. |
| PASS | Performance sample | Recorded six scenes with 45 frame intervals each. See PERFORMANCE.md and evidence/continent/performance.json. |

## Visual review and corrections

Reviewed the playable Alder Vale benchmark before continental rollout. Revised oversized ground detail, created occupied market yards, replaced repetitive capital arrival squares, removed straight source-panel edges from ridge silhouettes, and repaired disconnected road approaches. Viewport culling now includes tall canopies and moving actors only while their painted bounds intersect the camera. The prior animation check had counted sheep outside the river viewport. Its replacement observes the actual animals on-screen in their pasture, with the existing multiple-frame assertion retained.

The preserved role findings are in PROJECT_STATE.md. Source-level checks and HTTP tests are distinct from actual browser captures. The site list and camera coordinates are in evidence/continent/captures.json. The raw test output is in evidence/runs. The historical settlement-only collision check in foundation.log is partial. The continental figures above come from the full collision audit.

## Remaining limits

North and south movement reuse side-facing walking art. Individual wearable layers await compatible approved animation poses. Secondary settlements use recurring regional frontage rules. Transport uses timed journeys. Real mobile devices, physical Windows launch, production hosting and high-concurrency multiplayer remain untested. No concurrent-player capacity claim is made.

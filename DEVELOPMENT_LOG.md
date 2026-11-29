# Development checkpoint

The owner-approved playground, the tagged source archives and the existing continental codebase were recovered. The first downloadable checkpoint added the full-body framework to the running game. Later revisions added the regional street designs, royal seats, charter ferries and islands, industrial mountain districts, and usable mine gallery. The standing art policy and original source sheets are preserved.

| Work | Status | Record |
|---|---|---|
| Source identity, approved crops and frame matching | Passed | records/approved_archives.json, both inventory files, assets/proving/registry.json |
| Geography, shipping and settlement streets | Implemented and audited | world.json, terrain.bin, records/world_statistics.json |
| Movement, collision, atmosphere, NPCs, atlas and persistence | Runtime checks passed | evidence/runs and evidence/proving |
| Visual review at gameplay scale | Captured and reviewed | evidence/continent/captures.json and REVIEW.md |
| Compiled world reproduction | Passed | evidence/runs/rebuild.log |

## Resume

Start from the release ZIP or branch world/greyhaven-playground-standard. Run python3 launch.py and choose Greyhaven or Ironmarch. Check TEST_LOG.md and KNOWN_ISSUES.md before changing a subsystem. Rebuild with python3 generate_world.py only after a geographical source edit. Run tools/verify_proving.py for frame or scenery changes. For the next visual pass, compare the actual gameplay against playground/index.html and the corresponding release captures. Native mobile, hardware GPU and population testing remain open.

Greyhaven coastal checkpoint. Built the market-to-shipyard road, two island walks, expanded eastern sound and three charted skiff services. An ordinary account walked to the wharf and both island destinations and retained its arrival deadline through a browser reload. Updated audit totals are 10 verified, 18 partial, 260 open. Resume from COASTAL_REVIEW.md and records/audit_status.json. The next character gate requires genuine eight-way original motion.

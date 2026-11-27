# Nine Realms — Coastal world and authored animation integration
Continue from the existing Continental Overhaul implementation; preserve accounts, world data, transport, persistence and functioning gameplay. Use a dedicated development branch and commit tested checkpoints. Do not restart or substitute procedural artwork.

## Mandatory source whitelist
Only use artwork traceable to:
- Nine_Realms_Mining_Artwork.zip
- Nine_Realms_Coastal_Artwork.zip
- Nine_Realms_Equipment_Artwork.zip
- Nine_Realms_Static_Asset_Recovery.zip
- Nine_Realms_Bridge_Designs.zip
- Nine_Realms_Visual_Vault.zip
- Nine_Realms_Custom_Animations.zip

Actually open the archives in project Sources or sources/. Preserve original PNGs, reuse verified manifests, inspect candidate crops and reject review-required assets until individually corrected. Never use rejected sprite packs, the cropped-arm rig, outside graphics, generated substitute artwork or primitive player markers. Procedural placement of approved artwork is allowed.

## Animation
Inspect the new playground and actual frame sequences. Integrate full-character authored poses only after visual gameplay review. Correct N/E/S/W facing, stable ground contact, scale, depth sorting, equipment retention, preloaded textures and elapsed-time playback. WASD and click-to-move share the same movement state; manual input cancels routes. Verify shield block, sword swing, two-handed mining and hammer motions, bow draw/release and crossbow reload/fire. Do not claim universal armor compatibility: the new sheets are fixed-outfit candidates. Reject clipping or inconsistent frames; document unavailable artwork.

## World
Make Greyhaven a physical maritime kingdom: ocean, natural shoreline transitions, beaches, coves, islands, lighthouse, ports, docks, fishing villages, shipyards, boats and a developed capital. Use the coastal reference only for composition, not as a playable background. Exclude cannon-bearing artwork. Use the mining source for Ironmarch's mines, quarries, ores, carts, railways, torches, forges and industrial districts. Give all nine kingdoms distinctive architecture and landmarks. Every atlas landmark must represent an actual reachable location. Ensure shallow water is traversable slowly, deep water is restricted, bridge clicking physically walks across, and map waypoints indicate direction and distance. Ground trees and buildings using consistent footprints, contact shadows, scale and occlusion. Preserve frontier land for future towns. No quests or mandatory classes.

## Acceptance
Test actual running gameplay, not merely PNG integrity or graph connectivity. Verify facing, equipment continuity, action playback, water speed, bridge and path navigation, collisions, persistence and real marker correspondence. Capture screenshots and motion recordings. Record source archive, PNG, crop and checksum provenance. Deliver playable ZIP, evidence, tests and unresolved blockers. Save a playable checkpoint early, avoid redundant audits, commit tested changes and do not request ordinary intermediate approvals. No fake results or capacity claims. Do not commit secrets, runtime databases or private deployment configuration. Verify repository visibility before publishing sensitive material.

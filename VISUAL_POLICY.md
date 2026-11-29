# Nine Realms — mandatory visual source of truth

The ten original PNG sheets in `assets/originals/` are the canonical visual references for Nine Realms. They must be consulted before any visual implementation. This policy applies to ChatGPT, Claude Code, and all future contributors.

## Nonnegotiable rules
- Use only the artwork in this locked collection or derivatives extracted from it. Do not introduce new artwork or use external packs without explicit owner approval.
- Never draw replacement art using CSS, SVG, canvas primitives, emojis, procedural pixel art, or new image generation. Functional controls, text, hitboxes, map coordinates, and layout code are allowed; they must not be used as substitute art.
- Preserve source PNGs byte-for-byte. Never revise the manifest or these instructions merely to make a failing test pass.
- Every extracted image must record its source sheet ID, crop rectangle, transformation, output hash, intended use and visual approval status. New art requires explicit owner authorization.
- Preserve perspective, proportions, pixel density, palette and lighting. Use nearest-neighbor scaling where appropriate. Reject inconsistent or unusable sprites rather than substituting another design.
- Animation must use inspected real frame sequences from these sheets, not movement of a static image masquerading as a walk cycle. Validate alignment, transparency, timing, loops and contact points. Generated strips may not be coherent; do not claim they work until tested.
- Login, loading, map and HUD must follow the approved parchment/ivory pixel-art design. Build functional accessible text and inputs separately from decorative artwork; do not treat text baked into an illustration as working controls.
- Before any world build, verify the source hashes, review actual renderings, and report missing art or blocked extraction. No substitute graphics. Do not claim that a generated reference sheet is a finished game-ready sprite atlas.
- Keep these files in the project repository and consult them at the start of every visual task. If the files are unavailable, retrieve them from the user's Library under Nine Realms - Visual Vault, or ask for the archive instead of guessing.

## Current state
Ten original source sheets preserved. No individual crops, approved sprite animation timings, collision shapes, or seamless tile sets are certified yet. Source integrity checks do not guarantee game rendering compliance. The owner must approve extracted assets and actual rendered scenes before world construction. The previous game builds are not approved visual references.

## Continental overhaul authorization

The owner explicitly designated the project-supplied Bridge Designs and Static Asset Recovery archives alongside the Visual Vault. The source copy inside Nine_Realms_Visual_Vault remains immutable. The six selected supplemental assets are recorded in assets/supplemental/selected.json. Each was individually inspected, checked against its original source pixels and registered with both its source and recovery hashes. Other recovery exports retain their source review status. The owner directed an internal visual gate followed by continental deployment. No personal owner sign-off on the delivered scenes has been recorded.

## Greyhaven Proving Ground authorization

The owner retained the offline playground as a scenery reference only and rejected the character motion and named seven allowed archives in WORLD_REBUILD_PLAYGROUND_STANDARD.md. records/approved_archives.json identifies the archives by digest. The existing ten-sheet Vault registry and review exclusions continue to apply. assets/proving/registry.json adds source-linked animation and scenery pages. Body poses retain the original fixed outfit, frame timing, alignment and proportions. Inactive action sequences retain their candidate status. The loading screen uses a capture of the actual Admiralty Quay canvas. Individual inherited animation clip dispositions are in records/animation_disposition.json. The playable audit build retains these clips for comparison pending replacement. The world uses individual scenery and terrain crops.

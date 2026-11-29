# Greyhaven coastal checkpoint

**Disposition.** Playable local checkpoint. The complete world remains below the independent audit standard. The current status of each requirement is in records/audit_status.json.

**Scope.** Reworked the existing Greyhaven harbor frontage, two islands, the eastern inlet and charted sea services. Existing character art, kingdom identities, source archives, account model and reserved town sites remain in use.

**Design and engineering.** The customs plaza and packet berth meet on dry traversable ground. Shipwright Road runs inland of the shore from Fishmongers’ Steps through Chandlers’ Court to the Slipways. Lantern Isle has a fishing cottage, net yard and winding trail on a western spit. North Needle has a longer stony headland with a beacon at its tip. Three coastal ferry services follow compiled water courses with hull clearance. Travel time scales with route length at up to six tiles per second. A persistent server ticket provides position and arrival time. A preexisting ticket without an origin uses its original arrival behavior. Coaches retain their existing timed presentation.

**Visual review.** Compare evidence/quay/baseline.jpg with arrival.jpg and berth.jpg. The raised pier now touches the quay and sits alongside a vessel. The netmakers’ cottage and Needle light give the two walks different destinations. Crosshatching from the source water swatch is still visible in open water. The skiff moves with a fixed sail pose. Other coastal city wards and the character still need substantial artistic work.

**Test log.** Run python test_quay.py for sound connectivity, six route directions, dock service restrictions and legacy save checks. Run python test_atlas.py, python test_foundation.py, python test_proving.py, python integrity.py, python tools/world_audit.py and python tools/rebuild_check.py for the baseline. quay_browser.py runs against an isolated local server and Chromium. The browser registered an ordinary player, walked the quay, booked passage, reloaded aboard, took the second ferry and reached both island landmarks. Captures and logs live in evidence/quay. One test initially sampled a preserved rock ridge when checking navigable water. The corrected test checks the ridge and the channel beyond it. An interrupted DevTools connection in a long capture required a rerun.

**Next visual gate.** Inspect a consistent eight-direction original hero, with stable contact and proportions, on this quay. Full character acceptance, all-capital visual review, native mobile coverage, impaired networks and concurrency remain open.

At Chandlers’ Court, the first run showed automatic forest placement over the store and its loading yard. The final composition protects the named district. Compare evidence/quay/court-obstructed.jpg with evidence/quay/chandlers-court.jpg. The market-to-shipyard walk uses an ordinary account in evidence/quay/district-walk.log.

Current checklist totals are 10 verified, 18 partial and 260 open. The 288-item audit remains active. None of the new coastal scenery changes the disposition of the inherited character motions.

The fresh continent run captured 105 gameplay locations, both atlas modes and six scene timing samples. The separate runtime-evidence ZIP contains these captures. Older captures under evidence/continent in source control describe the previous checkpoint. At 1280 × 800 in desktop software-rendered Chromium, the six 45-interval samples each measured 16.67 ms at the 95th percentile. The cold visible startup test measured 805 ms on loopback. Neither test measures real-device GPU or multiplayer capacity.

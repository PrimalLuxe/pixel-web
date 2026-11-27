# Measured rendering performance

The measurements below come from the shipped canvas renderer in a local Qt WebEngine 5.15.2 browser with software rendering. The viewport was 1,280 × 800 at normal gameplay zoom. Each scene contributed 45 warm frame intervals while signed in. Draw time measures Scene.render on the browser main thread. It excludes later compositing and initial streaming.

| Scene | Visible objects and characters | Median draw, ms | 95th percentile draw, ms | 95th percentile frame interval, ms |
|---|---:|---:|---:|---:|
| Alderreach | 58 | 4.9 | 5.9 | 16.7 |
| Hearthwick | 60 | 5.0 | 5.8 | 16.7 |
| Whitehart pines | 175 | 12.2 | 14.2 | 16.7 |
| Greyback pass | 48 | 4.4 | 11.8 | 16.7 |
| Hearthwick grain yards | 74 | 6.4 | 9.2 | 16.7 |
| Open frontier | 64 | 5.6 | 9.5 | 16.7 |

Before sprite-bound culling, the Whitehart pines sample submitted 557 objects and took 32.5 ms median to draw. The final sample submitted 175. Both runs used the same normal-zoom location. Weather phase and host scheduling can differ.

The client retained at most 128 terrain chunks and 190 ground patches in the recorded trip. The continental compiler uses 1,728 chunks. Chunk data is generated or loaded nearby and cached. The largest generated chunk in the audited base world contained 744 placements.

The raw recording is in evidence/continent/performance.json. Frame pacing in this host, long-distance cold loads, GPU driver behavior and concurrent server throughput require separate measurements on target hardware.

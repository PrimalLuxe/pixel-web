# Runtime measurements

The final desktop run used the local Qt WebEngine Chromium browser with software rendering, a 1,280 × 800 viewport, default gameplay zoom and one signed-in user. Each scene contributed 45 warm frame intervals. Draw time measures the canvas render function on the main thread. Display intervals include work elsewhere in the frame.

| Scene | Visible objects | Median draw ms | 95th-percentile draw ms | 95th-percentile frame interval ms |
|---|---:|---:|---:|---:|
| Alderreach | 67 | 16.13 | 23.19 | 33.33 |
| Hearthwick | 70 | 20.24 | 26.81 | 33.33 |
| Whitehart pines | 175 | 10.90 | 13.13 | 16.67 |
| Greyback pass | 51 | 3.49 | 7.67 | 33.33 |
| Hearthwick grain yards | 74 | 5.99 | 8.50 | 16.67 |
| Open frontier | 107 | 7.86 | 16.43 | 16.67 |

A separate cache-disabled launch reached the visible sign-in screen in 681 ms. The browser recorded 33 resource requests and 18,958,225 encoded body bytes by then. Over 4.05 seconds of local play, 37 tick responses returned 15,079 encoded body bytes. The browser reported 5.8 MiB of used JavaScript heap. These measurements exclude transport framing and the operating system's graphics memory. The server and Python test harness shared a process during profiling.

Raw samples and engine identification are in evidence/continent/performance.json and evidence/proving/runtime-profile.json. Timing samples cover the visible local client. Two-account functional testing is recorded separately.

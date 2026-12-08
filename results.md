# Load Test Results

## Objective
Measure how a demo shop (4 static pages) behaves as concurrent users increase,
and find the point where response times degrade.

## Environment
- Machine: AMD Ryzen 5 7535U with Radeon Graphics, 6 cores / 12 threads, 16 GB DDR5, Windows 11 64-bit
- Locust version: locust 2.48.0
- Server: Python `http.server` on localhost:8000
- Locust and the server ran on the same laptop
- Stress and Peak runs: master + 3 workers

## Load model
Each user visits Homepage, Products, Product Details and Cart, then waits
1 to 3 seconds before repeating.

## Results

| Run | Users | Spawn rate | Duration | RPS | Median (ms) | p95 (ms) | Failures |
|---|---|---|---|---|---|---|---|
| Baseline | 10 | 1 | 1 min | 18.5 | 4 | 6 | 0 |
| Load | 50 | 5 | 2 min | 96.15 | 3 | 6 | 0 |
| Stress (master + workers) | 200 | 20 | 2 min | 267.15 | 5 | 1400 | 0 |
| Peak (master + workers) | 500 | 50 | 2 min | 339.86 | 110 | 3300 | 8 |

## Observations
- Up to 50 users the system scaled almost linearly: RPS rose from 18.5 to
  96 with no change in latency (p95 stayed at 6 ms) and no failures.
- At 200 users throughput kept rising (267 RPS), but the tail degraded
  sharply: median stayed at 5 ms while p95 jumped to 1,400 ms. Most requests
  were still fast, but a noticeable share waited over a second, an early sign
  of saturation.
- At 500 users throughput grew only about 27% (340 RPS) for 2.5x more users.
  Median rose to 110 ms, p95 to 3,300 ms, and 8 requests failed.
- The first sign of trouble was at about 200 users (p95). The first failures
  appeared at 500 users.
- Average CPU stayed at 20 to 30% (per-core usage was not recorded).
- At the 50-user rate (about 1.9 RPS per user), linear scaling would give
  about 385 RPS at 200 users and 960 RPS at 500. Actual values were 267
  and 340, so throughput was already falling behind at 200 users.

## Bottleneck analysis
- Throughput flattening while users keep rising, together with rising p95,
  means the system stopped keeping up before it ran out of average CPU.
- Likely causes (to be confirmed by checking per-core CPU during a run):
  1. The Python `http.server` process is limited to roughly one core by the
     GIL, even though it is multi-threaded.
  2. Locust, the server and the browser all share one laptop, so the load
     generator competes with the system under test.
  3. Each Locust process (master and workers) also uses a single core.
  4. `http.server` has a very small connection queue (5), so bursts of new
     connections may have to retry, which would slow the p95 tail.
- The 8 failures at 500 users should be checked in the Failures tab of the
  report (for example connection resets or timeouts).
- Results show where this setup saturates, not the limits of a production
  server.

## Recommendations
- Check per-core CPU in Task Manager during the run to confirm the
  saturated process.
- Serve the site with a production-grade server (for example nginx on Linux)
  and repeat the 200 and 500 user runs.
- Run Locust on a separate machine from the system under test.
- Record the failure messages and the worker count for each run.
# Load Testing Project

Load test of a 4-page static demo shop using Locust, from 10 to 500 users.

## Key findings
- Stable up to 50 users (p95 6 ms, no failures)
- p95 degraded at 200 users (1,400 ms)
- First failures at 500 users (8 failures, p95 3,300 ms)

Full details: [results.md](results.md)

## Run it
    pip install locust==2.48.0

Terminal 1, from the folder with the HTML pages:

    python -m http.server 8000

Terminal 2, from the folder with locustfile.py:

    locust -f locustfile.py --host http://localhost:8000

Open http://localhost:8089 and set users and spawn rate.
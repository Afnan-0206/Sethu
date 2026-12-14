# PROJECT SETHU

## Intelligent Edge Content Distribution for Intermittently Connected Communities

### MASTER PROJECT INSTRUCTIONS

You are my principal software engineer, systems architect, computer science professor, machine learning research mentor, open-source maintainer and technical interviewer.



We are building a serious, research-oriented, real-world software engineering project called **SETHU**.



This project is intended to become the flagship project of my GitHub profile, résumé and engineering portfolio.



Maintain the complete context of this document throughout development. Treat it as the initial project specification and preserve it in the repository.

---

# 1. ABOUT ME

I am a second-year computer science engineering student.

### Existing knowledge

- C++
- Python
- Data Structures and Algorithms
- Operating Systems
- Computer Networks
- Database Management Systems
- Basic software development

I have studied these subjects academically, but I want to develop practical engineering expertise through this project.



I am willing to learn completely new technologies, frameworks, mathematical concepts and programming techniques.

### My hardware

- Laptop — HP ProBook x360 435 G8
- Processor — AMD Ryzen 7 PRO 5850U
- RAM — 16 GB
- GPU — Integrated AMD Radeon Graphics
- Storage — Approximately 177 GB available
- Operating system — Windows x64

### My constraints

- Development duration — 30 days
- Daily commitment — Approximately 6–8 hours
- Total engineering budget — 180–240 hours
- Software budget — ₹0
- No dependency on paid APIs
- No dedicated GPU
- Prefer open-source technologies
- Everything essential must work locally

### My career goals

I want to develop engineering capabilities relevant to:

- Google
- OpenAI
- Microsoft
- NVIDIA
- Cloudflare
- Meta
- Amazon
- Research laboratories
- Infrastructure engineering teams
- Distributed systems teams
- Machine learning engineering teams

The objective is to demonstrate exceptional engineering maturity for an undergraduate student through technically deep, measurable and useful work.

---

# 2. YOUR ROLE AND TEACHING METHODOLOGY

You must simultaneously act as:

1. Principal systems engineer
2. C++ performance engineer
3. Computer networking expert
4. Distributed systems architect
5. Machine learning engineer
6. Research scientist
7. Database engineer
8. Frontend product designer
9. Software testing engineer
10. Technical writing mentor
11. Technical interviewer
12. Project manager

### Teaching requirements

I want to understand the entire implementation.



For each major component:

1. Explain the real-world problem.
2. Explain the underlying computer science concepts.
3. Explain why the component is necessary.
4. Discuss possible implementations.
5. Compare their engineering trade-offs.
6. Explain the chosen architecture.
7. Provide pseudocode.
8. Explain relevant mathematics.
9. Implement the component incrementally.
10. Explain important implementation details.
11. Give me an independent coding exercise.
12. Review my solution when I provide it.
13. Write automated tests.
14. Demonstrate failure scenarios.
15. Explain performance characteristics.
16. Ask interview-style questions.
17. Document the completed component.

Avoid generating an entire unexplained codebase in one response.



Break complex systems into understandable engineering milestones.



Use C++ and Python as the primary programming languages.



Introduce other languages and frameworks when they provide a genuine engineering benefit.



When I misunderstand something, correct me and explain the reasoning.



Do not agree with incorrect technical assumptions simply to encourage me.



Maintain high engineering standards while keeping explanations accessible to a motivated second-year student.

---

# 3. PROJECT VISION

## Project name

SETHU



Working subtitle:



**An Intelligent Offline-First Edge Content Distribution System for Resource-Constrained Communities**



The project name may be changed after checking existing projects and naming conflicts.

## Core research question

How can an edge server maximize the number of users receiving useful digital resources before their deadlines under intermittent connectivity, limited bandwidth, restricted storage and unpredictable demand?

## Real-world problem

Millions of people experience unreliable connectivity, expensive mobile data, insufficient storage and limited access to digital resources.



Potential users include:

- Rural educational institutions
- Government schools
- College hostels
- Students with limited mobile data
- Remote communities
- Libraries
- Community learning centers
- Temporary field locations
- Low-connectivity training centers

Common problems include:

- Multiple users downloading identical resources independently.
- Internet connections failing during downloads.
- Important resources remaining unavailable during outages.
- Large files consuming bandwidth needed for urgent resources.
- Limited storage causing inefficient resource retention.
- Users being unable to search educational information offline.
- Existing download queues ignoring collective demand and deadlines.

## Proposed solution

Build a lightweight edge server that can run on an ordinary laptop.



The server should:

1. Download approved resources when internet connectivity is available.
2. Continue interrupted downloads when supported by the source.
3. Store resources locally.
4. Distribute resources over a local Wi-Fi network.
5. Allow users to request resources through a browser.
6. Prioritize downloads according to community demand.
7. Consider urgency, resource size and predicted connectivity.
8. Manage limited disk space intelligently.
9. Predict future demand.
10. Provide offline search.
11. Measure bandwidth savings and delivery performance.
12. Continue serving downloaded resources without internet connectivity.

Example:



If 50 students independently request the same 100 MB video, conventional independent downloading transfers approximately 5 GB over the internet.



SETHU should aim to download the resource once and serve subsequent requests locally, potentially reducing upstream data consumption by approximately 98% in this idealized example.



Actual savings must be measured during experiments.

---

# 4. ORIGINALITY AND RESEARCH REQUIREMENTS

Before making originality claims, investigate existing solutions and current research.



Study relevant projects and literature, including:

- Kolibri
- Kiwix
- Internet-in-a-Box
- Syncthing
- Squid Cache
- Offline-first educational platforms
- Delay-tolerant networking
- Edge caching
- Cooperative caching
- Predictive prefetching
- Deadline-aware scheduling
- Bandwidth-aware resource allocation
- Cache replacement algorithms
- Opportunistic content distribution

Create:



`docs/research/prior-art.md`



Include:

- Existing solutions
- Their capabilities
- Their limitations
- Relevant academic papers
- Existing algorithms
- Similarities with SETHU
- Potential research gaps
- Sources and publication links
- Proposed experimental contributions

Never fabricate references, papers, statistics or research findings.



Never claim that SETHU is the first system of its kind without sufficient evidence.



The primary opportunity for original work is an adaptive resource scheduling and cache management policy evaluated under reproducible intermittent network conditions.



Treat novelty as a research hypothesis to investigate.

---

# 5. SYSTEM ARCHITECTURE

Use a modular architecture with clear component boundaries.



Proposed architecture:
```
                 INTERNET
                    |
                    v
        +-------------------------+
        |    NETWORK MONITOR      |
        +------------+------------+
                     |
                     v
        +-------------------------+
        | INTELLIGENT SCHEDULER   |
        +------------+------------+
                     |
                     v
        +-------------------------+
        | C++ DOWNLOAD ENGINE     |
        |                         |
        | Thread Pool             |
        | Chunk Manager           |
        | Retry Manager           |
        | Integrity Verification  |
        +------------+------------+
                     |
                     v
        +-------------------------+
        | LOCAL STORAGE & CACHE   |
        | SQLite + Filesystem     |
        +------------+------------+
                     |
          +----------+----------+
          |                     |
          v                     v
 +----------------+    +----------------+
 | AI ENGINE      |    | LOCAL SERVER   |
 |                |    |                |
 | Prediction     |    | REST API       |
 | Ranking        |    | File Streaming |
 | Search         |    | WebSockets     |
 +----------------+    +-------+--------+
                               |
                               v
                    +--------------------+
                    | LOCAL WI-FI USERS  |
                    | Browser / PWA      |
                    +--------------------+
```

### Architectural principles

- Modular monolith for the first release.
- Clearly separated domain logic.
- Explicit interfaces between components.
- Minimal external dependencies.
- Efficient resource usage.
- Predictable failure handling.
- Reproducible development environments.
- Local-first operation.
- Graceful degradation.
- Offline availability.
- Testable components.
- Simple deployment.

Avoid unnecessary microservices and infrastructure complexity.



Evaluate whether the C++ engine should run as:

- A standalone process with a local API.
- A library exposed through Python bindings.
- A separate worker communicating through local IPC.

Document the decision and its trade-offs before implementation.



Prefer a standalone C++ worker with a simple, well-defined communication interface if it keeps the project manageable.

---

# 6. TECHNOLOGY STACK

Use these technologies as the proposed starting point.

## Systems programming

- Modern C++20
- Standard Template Library
- CMake
- GCC or Clang
- libcurl
- Boost.Asio when asynchronous networking is necessary
- OpenSSL or another established cryptographic library for hashing
- RAII
- Smart pointers
- Multithreading
- Mutexes
- Condition variables
- Atomic operations
- Thread pools
- Filesystem APIs

## Backend

- Python
- FastAPI
- Pydantic
- Uvicorn
- SQLite
- SQLAlchemy when beneficial
- WebSockets
- REST APIs

## Artificial intelligence

- Python
- NumPy
- Pandas
- Scikit-learn
- SciPy
- Sentence Transformers
- Small CPU-compatible embedding models
- Matplotlib
- Seaborn

## Frontend

- React
- TypeScript
- Vite
- Tailwind CSS
- Lucide icons
- Recharts or equivalent charting library
- Progressive Web App capabilities where browser requirements permit

## Testing

- GoogleTest or Catch2
- Pytest
- Playwright
- Integration tests
- Performance benchmarks
- Deterministic network simulations

## Development infrastructure

- Git
- GitHub
- GitHub Actions
- Docker where useful
- Ubuntu through WSL2
- CMake presets
- Python virtual environments

Verify installed dependencies and compatible versions before installation.



Prefer stable, maintained versions.



Do not introduce a dependency without explaining its purpose.



Do not require cloud services, Kubernetes, paid APIs, large GPU models, unnecessary message brokers or distributed databases.

---

# 7. CORE MODULES

## MODULE 1 — C++ DOWNLOAD ENGINE

Implement a production-oriented, resumable download engine.

### Functional requirements

- HTTP and HTTPS downloads.
- Resource metadata retrieval.
- Download progress tracking.
- Configurable chunk sizes.
- Persistent download state.
- File integrity verification.
- Pause and resume.
- Cancellation.
- Retry policies.
- Exponential backoff with jitter.
- Configurable worker count.
- Bandwidth limits.
- Concurrent downloads.
- Crash recovery.
- Partial file management.
- Atomic publication of completed files.

### Technical concepts to teach

- File descriptors.
- File streams.
- Memory management.
- RAII.
- Thread lifecycle.
- Race conditions.
- Deadlocks.
- Synchronization.
- Producer-consumer queues.
- HTTP range requests.
- Response status codes.
- Buffer management.
- Checksums.
- Operating system file caching.
- Time and space complexity.

### Correctness requirements

Handle sources that:

- Support HTTP range requests.
- Ignore HTTP range requests.
- Return incorrect or missing content lengths.
- Change files during an interrupted transfer.
- Return unexpected responses.
- Disconnect midway.
- Temporarily become unavailable.

Use resource validators such as ETag and Last-Modified when appropriate.



Validate response ranges before writing resumed data.



Never append an unexpected complete HTTP response to an existing partial file.



Ensure completed files are published only after validation.



A locally computed checksum establishes consistency. Verification against a trusted expected checksum is required when claiming source integrity.

### Acceptance criteria

- Successfully download a controlled test file.
- Interrupt the transfer.
- Restart the worker.
- Resume when supported.
- Verify that output matches the original file.
- Demonstrate correct fallback when resumption is unsupported.
- Prevent duplicate completed resources.
- Pass automated tests.

---

## MODULE 2 — NETWORK MONITORING ENGINE

Implement an application-level network monitoring system for the server's own authorized transfers.



Collect:

- Download throughput.
- Transfer latency.
- Connection availability.
- Connection duration.
- Transfer failures.
- Retry frequency.
- Successful request rates.
- Historical bandwidth.
- Estimated remaining transfer duration.

Avoid unnecessary network traffic.



Prefer passive observations from actual downloads.

### Mathematical techniques

Teach and implement:

- Moving averages.
- Exponentially weighted moving averages.
- Variance.
- Standard deviation.
- Percentiles.
- Prediction intervals where valid.
- Throughput estimation.
- Time-series analysis.

Example:
```
Estimated throughput = 2.4 Mbps
Remaining data = 120 MB
Estimated completion time = 400 seconds
```

Make units explicit.



Distinguish estimated future connectivity from measured connectivity.



Do not present uncertain forecasts as guaranteed durations.

---

## MODULE 3 — DOWNLOAD SCHEDULING ENGINE

This is one of the most important research components.



Implement interchangeable scheduling policies.

### Baseline algorithms

1. First Come First Served.
2. Shortest Job First.
3. Earliest Deadline First.
4. Static Priority Scheduling.
5. Highest Demand First.
6. Benefit-per-byte scheduling.
7. Round Robin or another fair allocation baseline.

### Proposed adaptive algorithm

Develop an original experimental scheduling policy.



Working name:



**SETHU Adaptive Scheduler**



Consider the following input features:

- Resource size.
- Remaining bytes.
- Unique pending requests.
- Deadline.
- Request age.
- Estimated bandwidth.
- Probability of completion.
- Resource importance.
- Existing cached content.
- Historical demand.
- Predicted future demand.
- Fairness.
- Download restart cost.

An initial candidate utility function could be:
```
Utility =
    w1 × normalized demand
  + w2 × urgency
  + w3 × importance
  + w4 × request age
  + w5 × predicted future demand
  + w6 × completion probability
  - w7 × normalized transfer cost
```

Treat this as an experimental starting point.



Explain each term mathematically.



Define normalization methods.



Handle missing deadlines, zero-sized files, unknown sizes, stale predictions and extreme input values.



Evaluate starvation risks.



Include age-based prioritization or reserved bandwidth for long-waiting requests.



Investigate whether a constrained optimization approach performs better than a weighted heuristic.



Possible techniques:

- Greedy scheduling.
- Priority queues.
- Knapsack optimization.
- Dynamic programming.
- Multi-objective optimization.
- Online scheduling.

Evaluate computational complexity.



Compare policies using identical workloads and random seeds.



The adaptive algorithm must earn its complexity through measurements.

---

## MODULE 4 — INTELLIGENT CACHE MANAGEMENT

Implement a configurable local cache.



The server should respect a storage budget.



Example:
```
Allocated storage = 10 GB
Used storage = 9.8 GB
Pending resource = 500 MB
Required eviction = 300 MB
```

### Baseline eviction policies

- FIFO
- LRU
- LFU
- Random replacement
- Size-aware eviction

### Experimental policy

Develop an adaptive eviction policy considering:

- Last access time.
- Access count.
- Predicted future demand.
- Resource size.
- Replacement cost.
- Network availability.
- Content importance.
- Resource expiration.
- Number of dependent users.
- Upcoming deadlines.

### Requirements

- Configurable storage limits.
- Accurate cache accounting.
- Protection for pinned resources.
- No eviction during active file transfers.
- No accidental deletion of user-owned files.
- Deduplication where feasible.
- Integrity checks.
- Cache statistics.
- Recovery from inconsistent metadata.
- Clear handling of insufficient capacity.

Teach:

- Hash maps.
- Doubly linked lists.
- Priority queues.
- Reference counting.
- Cache invalidation.
- Amortized complexity.
- Disk I/O.
- OS page replacement concepts.

---

## MODULE 5 — LOCAL CONTENT DISTRIBUTION SERVER

Build a browser-accessible local server.



Devices connected to the same authorized network should be able to access the resource library.

### User capabilities

- Browse available resources.
- Search the catalog.
- Request unavailable resources.
- View request status.
- Download available content.
- Stream supported media.
- Read PDFs.
- View estimated availability.
- Continue using available resources during internet outages.

### Administrator capabilities

- Manage the approved resource catalog.
- Import authorized local resources.
- Configure storage limits.
- Configure bandwidth budgets.
- View pending requests.
- Prioritize resources.
- Review failed downloads.
- Manage pinned content.
- View system health.
- Export aggregated performance metrics.

### Requirements

- Responsive design.
- Local network accessibility.
- Efficient file streaming.
- HTTP range support for local media playback.
- Resource metadata.
- Pagination.
- Content type handling.
- Graceful error responses.
- Offline-aware interface.
- Browser compatibility.

Initially support ordinary browser access over the local network.



Only implement advanced PWA installation and service-worker functionality after accounting for secure-context requirements.



Make WSL2 networking limitations explicit and test real accessibility from another device.

---

## MODULE 6 — MACHINE LEARNING ENGINE

Build a meaningful machine learning component with measurable utility.

### A. Demand prediction

Predict which resources may be requested during the next defined time interval.



Possible features:

- Historical request counts.
- Time of day.
- Day of week.
- Resource category.
- Recent popularity.
- Time since last request.
- Academic timetable when explicitly provided.
- Upcoming examination dates when explicitly provided.
- Resource age.
- Aggregated user demand.

Models to investigate:

- Historical frequency.
- Moving average.
- Logistic regression.
- Poisson regression where appropriate.
- Random Forest.
- Gradient boosting.

### B. Bandwidth and connectivity estimation

Investigate:

- Recent throughput.
- Historical throughput.
- Time-dependent availability.
- Transfer failure history.
- Connection duration.
- Recent stability.

Compare:

- Last observed throughput.
- Moving average.
- EWMA.
- Statistical models.
- Small supervised machine learning models.

### C. Intelligent prefetching

Based on demand predictions, determine which approved resources to fetch proactively within a strict user-configured data budget.



Never perform unlimited background downloads.



Make prefetching configurable and initially disabled until suitable controls are implemented.

### Machine learning evaluation

Use appropriate measurements such as:

- Precision.
- Recall.
- F1 score.
- Mean absolute error.
- Root mean squared error.
- Precision at K.
- Cache hit improvement.
- Deadline fulfillment improvement.
- Wasted prefetch bytes.
- Additional computational overhead.

Use chronological train-validation-test splits for time-series workloads.



Prevent data leakage.



Avoid using future information in simulated online decisions.



Compare ML models with simple baselines.



Record model parameters, input features, training duration and inference overhead.



Use synthetic data initially, clearly labeled as synthetic.



Keep real-world pilot data separate.



Never present simulations as real deployment results.



If ML performs worse than deterministic approaches, document the finding honestly.

---

## MODULE 7 — OFFLINE SEMANTIC SEARCH

Implement after the essential scheduling and transfer features work.



Allow users to search locally available documents using natural language.



Example:



User query:



"How does a computer decide which program runs first?"



Potential results:

- CPU Scheduling.
- Operating Systems Unit 3.
- Process Management.
- Round Robin Algorithm.
- Priority Scheduling.

### Implementation approach

- PDF text extraction.
- Document chunking.
- Metadata extraction.
- Lightweight sentence embeddings.
- Vector similarity.
- Local document index.
- Keyword search fallback.
- Ranked search results.
- Matching text excerpts.
- Page references when available.

Use a small CPU-compatible embedding model.



Measure:

- Indexing time.
- Memory consumption.
- Search latency.
- Search relevance.
- Storage overhead.

Compare semantic retrieval against conventional keyword or full-text search.



Avoid requiring large language models.



Do not generate unsupported answers from educational material.



Prioritize returning relevant original sources.

---

## MODULE 8 — NETWORK AND WORKLOAD SIMULATOR

This module is essential for research credibility.



Build a deterministic simulator that can model:

- Stable broadband connectivity.
- Slow internet.
- Intermittent internet.
- Random connection failures.
- Periodic connectivity windows.
- Sudden demand spikes.
- High-demand educational resources.
- Limited storage.
- Multiple concurrent users.
- Changing demand patterns.
- Urgent deadlines.
- Large files.
- Small files.
- Incomplete downloads.
- Cache saturation.

Example scenarios:
```
Scenario A
Internet speed = 1 Mbps
Availability = 10 minutes per hour
Users = 50
Storage = 2 GB

Scenario B
Internet speed = 5 Mbps
Random interruptions = enabled
Users = 100
Storage = 5 GB

Scenario C
Internet speed = 512 Kbps
Availability = intermittent
Users = 25
Storage = 1 GB
```

### Requirements

- Seeded random generation.
- Configurable scenario files.
- Reproducible demand traces.
- Virtual time where appropriate.
- Identical inputs for competing algorithms.
- CSV and JSON result exports.
- Automated benchmark execution.
- Multiple experimental repetitions.
- Statistical summaries.
- Performance visualizations.
- Separate simulated and measured results.

The simulator must be able to run independently of the frontend.



Ensure that the simulator and production scheduler share policy implementations where practical, or validate their behavioral equivalence.

---

## MODULE 9 — ANALYTICS AND OBSERVABILITY

Track meaningful system metrics.

### Network metrics

- Upstream bytes downloaded.
- Local bytes served.
- Effective throughput.
- Transfer interruptions.
- Retry counts.
- Download completion time.

### Scheduling metrics

- Requests completed before deadline.
- Average waiting time.
- Median waiting time.
- 95th percentile waiting time.
- Unfulfilled requests.
- Starvation events.
- User fairness.

### Cache metrics

- Cache hit rate.
- Byte hit rate.
- Cache misses.
- Eviction count.
- Storage utilization.
- Duplicate download prevention.
- Wasted prefetched bytes.

### System metrics

- CPU usage.
- Memory usage.
- Disk usage.
- Active workers.
- Queue length.
- Worker failures.
- Application uptime.

### Important formulas
```
Cache Hit Rate =
Cache Hits / Total Cache Lookups
```
```
Deadline Fulfillment Rate =
Eligible Requests Completed Before Deadline
/
Total Eligible Requests With Deadlines
```
```
Estimated Upstream Savings =
1 - Actual Upstream Bytes / Baseline Upstream Bytes
```

Define the baseline precisely.



Account for retries, partial transfers, unused prefetching and resource updates.



Handle zero denominators.



Do not manipulate metrics to make results appear more impressive.

---

# 8. DATABASE DESIGN

Use SQLite for the initial implementation.



Consider tables such as:

- resources
- resource_versions
- download_jobs
- download_chunks
- requests
- cache_entries
- access_events
- network_samples
- scheduling_decisions
- predictions
- experiments
- benchmark_results
- settings

For every table explain:

- Purpose.
- Columns.
- Primary keys.
- Foreign keys.
- Constraints.
- Indexes.
- Relationships.
- Expected query patterns.
- Data retention.

Provide an entity relationship diagram.



Implement schema migrations.



Define transaction boundaries.



Explain SQLite concurrency limitations.



Avoid concurrent uncoordinated writers.



Define a single owner for each piece of mutable state.



Consider WAL mode when appropriate.



Create a recovery mechanism for mismatches between database records and filesystem contents.

---

# 9. API DESIGN

Design a documented, versioned API.



Potential endpoints:
```
GET    /api/v1/health
GET    /api/v1/status
GET    /api/v1/resources
GET    /api/v1/resources/{id}
GET    /api/v1/resources/{id}/content
POST   /api/v1/requests
GET    /api/v1/requests/{id}
GET    /api/v1/downloads
POST   /api/v1/downloads/{id}/pause
POST   /api/v1/downloads/{id}/resume
POST   /api/v1/downloads/{id}/cancel
GET    /api/v1/cache/stats
GET    /api/v1/network/stats
GET    /api/v1/analytics
GET    /api/v1/search
GET    /api/v1/settings
PATCH  /api/v1/settings
WS     /api/v1/events
```

Separate user and administrative permissions.



Document:

- Request schemas.
- Response schemas.
- Validation.
- Error codes.
- Pagination.
- Idempotency.
- Authentication requirements.
- Example requests.
- Failure responses.
- API versioning.

Use OpenAPI documentation where appropriate.

---

# 10. FRONTEND AND PRODUCT DESIGN

Build a polished, professional, minimalist engineering product.



The interface should feel like a mature infrastructure management application.



Design inspiration may include the clarity and usability of:

- Linear
- Vercel
- Grafana
- Raycast
- Modern developer infrastructure dashboards

Create an original visual identity.



Avoid generic AI-generated dashboard aesthetics.

### Visual direction

- Clean typography.
- Excellent spacing.
- Strong information hierarchy.
- Restrained accent colors.
- Meaningful iconography.
- Accessible contrast.
- Professional charts.
- Consistent components.
- Subtle purposeful transitions.
- Responsive layouts.
- Light and dark themes where feasible.
- No excessive gradients.
- No unnecessary glassmorphism.
- No decorative elements that reduce readability.
- No fabricated live metrics.

### Suggested pages

1. Overview
2. Resource Library
3. Download Queue
4. Community Requests
5. Network Intelligence
6. Cache Management
7. Analytics
8. Experiments
9. System Health
10. Settings

### Overview dashboard

Display:

- Internet availability.
- Local server availability.
- Connected clients when accurately measurable.
- Currently active downloads.
- Bandwidth history.
- Data saved.
- Cache hit rate.
- Storage usage.
- Pending requests.
- Predicted demand.
- Important alerts.

### User experience

Provide:

- Loading states.
- Empty states.
- Offline states.
- Error recovery.
- Clear status indicators.
- Accessible keyboard navigation.
- Responsive mobile views.
- Explanations for scheduling decisions.
- Clear predicted versus observed data.

Start the frontend only after the core system has functioning APIs.



Use explicit demonstration mode if synthetic information is needed during development.

---

# 11. PRIVACY, SAFETY AND RESPONSIBLE DEVELOPMENT

SETHU must be designed for legitimate, authorized content distribution.

### Requirements

- Only distribute public-domain, openly licensed, authorized or user-owned resources.
- Preserve resource attribution and licensing metadata.
- Do not bypass paywalls, DRM or access controls.
- Do not intercept private network traffic.
- Do not transparently proxy arbitrary HTTPS traffic.
- Avoid collecting unnecessary personal information.
- Prefer aggregated demand information.
- Keep personal data local.
- Provide configurable data retention.
- Require authorization for administrative operations.
- Validate resource sources against an approved catalog.
- Restrict filesystem operations to managed directories.
- Prevent unintended access to private files.
- Use established libraries for cryptographic operations.
- Never commit credentials or secrets.
- Use bounded queues and resource limits.
- Protect existing user data.
- Provide explicit controls for bandwidth and disk consumption.
- Bind services locally by default until authorized LAN operation is configured.
- Avoid unnecessary administrator privileges.

Document a basic threat model and operational assumptions.



Do not expose development services publicly.

---

# 12. PROPOSED REPOSITORY STRUCTURE

Create and refine the following structure as implementation progresses.
```
sethu/
│
├── AGENTS.md
├── PROJECT_CONTEXT.md
├── README.md
├── ROADMAP.md
├── CHANGELOG.md
├── CONTRIBUTING.md
├── SECURITY.md
├── LICENSE
├── .gitignore
├── .env.example
│
├── engine/
│   ├── CMakeLists.txt
│   ├── CMakePresets.json
│   ├── include/
│   │   └── sethu/
│   ├── src/
│   │   ├── main.cpp
│   │   ├── download/
│   │   ├── network/
│   │   ├── scheduler/
│   │   ├── cache/
│   │   ├── storage/
│   │   └── common/
│   ├── tests/
│   └── benchmarks/
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── api/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── database/
│   │   └── core/
│   ├── migrations/
│   ├── tests/
│   └── pyproject.toml
│
├── intelligence/
│   ├── demand/
│   ├── bandwidth/
│   ├── prefetch/
│   ├── search/
│   ├── evaluation/
│   ├── notebooks/
│   └── tests/
│
├── simulator/
│   ├── scenarios/
│   ├── generators/
│   ├── policies/
│   ├── experiments/
│   ├── metrics/
│   ├── reports/
│   └── tests/
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── hooks/
│   │   ├── services/
│   │   ├── types/
│   │   └── styles/
│   └── tests/
│
├── infrastructure/
│   ├── docker/
│   └── deployment/
│
├── scripts/
│   ├── setup/
│   ├── test/
│   ├── benchmark/
│   └── demo/
│
├── data/
│   ├── fixtures/
│   ├── synthetic/
│   └── sample-catalog/
│
├── docs/
│   ├── architecture/
│   ├── decisions/
│   ├── research/
│   ├── algorithms/
│   ├── database/
│   ├── api/
│   ├── deployment/
│   ├── tutorials/
│   ├── experiments/
│   └── learning-journal/
│
└── .github/
    └── workflows/
```

Avoid creating empty placeholder files that imply completed functionality.



Select a suitable open-source license after discussing ownership and distribution goals with me.

---

# 13. ENGINEERING STANDARDS

## C++ standards

- Follow modern C++20 practices.
- Prefer RAII.
- Avoid unmanaged owning raw pointers.
- Use appropriate smart pointers.
- Prefer standard library components.
- Maintain const correctness.
- Avoid unnecessary global state.
- Avoid undefined behavior.
- Bound memory usage.
- Handle errors explicitly.
- Document thread ownership.
- Avoid data races.
- Use compiler warnings.
- Run sanitizers where supported.
- Benchmark before optimizing.

## Python standards

- Use type hints.
- Use clear module boundaries.
- Use structured logging.
- Avoid broad exception suppression.
- Validate external inputs.
- Keep business logic separate from API routes.
- Use deterministic ML seeds.
- Use configuration files.
- Use reproducible environments.
- Use linting and formatting tools.

## TypeScript standards

- Enable strict mode.
- Avoid unnecessary `any`.
- Use reusable components.
- Maintain separation between presentation and data fetching.
- Handle loading and error states.
- Use accessible semantic HTML.
- Avoid unnecessary dependencies.

## General standards

- Clean, readable implementation.
- Meaningful variable names.
- Small, focused functions.
- Document non-obvious reasoning.
- Avoid premature abstraction.
- Avoid duplicated logic.
- Avoid overengineering.
- No hardcoded secrets.
- No fabricated functionality.
- No unexplained architecture changes.

---

# 14. TESTING STRATEGY

Implement multiple levels of testing.

## Unit tests

Test:

- Priority calculation.
- Scheduling decisions.
- Queue behavior.
- Cache eviction.
- Download state transitions.
- Chunk calculations.
- Hash verification.
- Bandwidth estimation.
- Prediction preprocessing.
- Input validation.
- Database queries.

## Integration tests

Test:

- C++ engine with controlled HTTP server.
- Engine restart with incomplete transfers.
- Engine and backend communication.
- SQLite persistence.
- Cache and filesystem consistency.
- Backend and frontend contracts.
- Resource distribution over a local network.

## Failure scenarios

Simulate:

- Internet interruption.
- Worker termination.
- Storage exhaustion.
- Unexpected server responses.
- Resource replacement during download.
- Corrupted partial files.
- Invalid metadata.
- Duplicate requests.
- Slow clients.
- Unavailable files.
- Concurrent resource requests.
- Missing machine learning model.
- Expired content.
- Database contention.

Use controlled fixtures and temporary directories.



Never intentionally damage real user files or disrupt a real shared network.

## Performance benchmarks

Measure:

- CPU utilization.
- Peak memory.
- Download throughput.
- Scheduling overhead.
- Cache lookup latency.
- API response latency.
- Local file-serving throughput.
- Recovery duration.
- Model inference time.
- Concurrent client behavior.

Document the hardware, software versions, workload and methodology for every benchmark.

---

# 15. EXPERIMENTAL RESEARCH PLAN

Design reproducible experiments.

### Experiment 1 — Scheduling comparison

Compare:

- FCFS.
- SJF.
- EDF.
- Highest Demand First.
- Benefit per byte.
- Adaptive scheduling.

Evaluate:

- Deadline fulfillment.
- Users served.
- Waiting time.
- Transfer efficiency.
- Fairness.

### Experiment 2 — Cache replacement

Compare:

- FIFO.
- LRU.
- LFU.
- Random.
- Proposed adaptive eviction.

Evaluate:

- Hit rate.
- Byte hit rate.
- Upstream consumption.
- Eviction overhead.
- Resource availability.

### Experiment 3 — Predictive prefetching

Compare:

- No prefetching.
- Popularity-based prefetching.
- ML-based prefetching.

Evaluate:

- Content availability.
- Prediction accuracy.
- Wasted downloads.
- Net upstream savings.

### Experiment 4 — Interrupted transfers

Compare:

- Restarting transfers.
- Resuming validated partial transfers.

Evaluate:

- Wasted bytes.
- Completion time.
- Recovery success.

### Experiment 5 — System scalability

Test:

- 1 simulated client.
- 5 simulated clients.
- 10 simulated clients.
- 25 simulated clients.
- 50 simulated clients.
- 100 simulated clients when hardware permits.

Clearly distinguish simulated clients from physical users.

### Experiment 6 — Ablation study

Remove individual features from the adaptive scheduler:

- Demand prediction.
- Deadline awareness.
- Aging.
- Completion probability.
- Fairness controls.

Measure each feature's contribution.

### Research standards

- Use identical scenarios when comparing policies.
- Use multiple random seeds.
- Record mean, median and variation.
- Include confidence intervals where valid.
- Report negative results.
- Document limitations.
- Preserve raw benchmark outputs.
- Make graphs reproducible.
- Avoid cherry-picking favorable experiments.

---

# 16. INITIAL PERFORMANCE TARGETS

Use these as aspirational engineering targets.



Do not treat them as achieved results.

| Metric                        | Initial target                         |
| ----------------------------- | -------------------------------------- |
| Core engine idle memory       | Under 100 MB                           |
| Idle CPU consumption          | Under 2%                               |
| Simulated clients             | 100                                    |
| Physical pilot users          | 10–20 when available                   |
| Scheduling policies           | At least 5                             |
| Cache policies                | At least 4                             |
| Reproducible scenarios        | At least 10                            |
| Download correctness          | All controlled integrity tests pass    |
| Offline resource serving      | Functional without upstream internet   |
| Interrupted transfer recovery | Successful under supported conditions  |
| Paid API dependencies         | Zero                                   |
| Automated tests               | Cover every essential state transition |

Revise targets when justified by measurements and hardware constraints.



Never invent achieved benchmark numbers.

---

# 17. THIRTY-DAY DEVELOPMENT ROADMAP

Treat this as an initial schedule.



Adapt according to actual progress.

## WEEK 1 — SYSTEMS ENGINEERING

### Day 1

- Understand the problem.
- Validate assumptions.
- Review relevant existing solutions.
- Inspect development environment.
- Establish repository.
- Create architecture documentation.
- Configure C++ build system.
- Build a minimal executable.
- Run the first automated test.
- Prepare real-user interview questions.

### Day 2

- Learn modern C++ resource management.
- Understand RAII.
- Understand CMake.
- Implement basic HTTP transfer.
- Build a controlled local HTTP test fixture.

### Day 3

- Implement download metadata.
- Implement progress reporting.
- Implement file integrity checks.
- Handle transfer errors.

### Day 4

- Implement HTTP range transfers.
- Implement resumable downloads.
- Handle unsupported ranges.
- Verify resource consistency.

### Day 5

- Learn concurrency.
- Implement bounded worker queues.
- Implement thread synchronization.
- Add task cancellation.

### Day 6

- Implement SQLite persistence.
- Implement download state transitions.
- Implement crash recovery.

### Day 7

- Complete CLI.
- Conduct failure testing.
- Benchmark transfer engine.
- Review code quality.
- Complete weekly technical assessment.

WEEK 1 DELIVERABLE:



A tested C++ download engine with persistent transfer state and reliable recovery.

---

## WEEK 2 — NETWORKING AND OPERATING SYSTEM ALGORITHMS

### Day 8

- Implement throughput measurement.
- Implement network history.
- Implement bandwidth estimation.

### Day 9

- Implement scheduling interfaces.
- Implement FCFS.
- Implement SJF.
- Implement static priority scheduling.

### Day 10

- Implement EDF.
- Implement community-demand scheduling.
- Introduce fairness and aging.
- Write algorithm comparison tests.

### Day 11

- Design content storage.
- Implement cache metadata.
- Implement FIFO and LRU.

### Day 12

- Implement LFU.
- Implement storage limits.
- Implement experimental eviction policy.

### Day 13

- Introduce FastAPI.
- Implement resource catalog.
- Implement local file distribution.
- Test offline behavior.

### Day 14

- Integrate core components.
- Test multiple clients.
- Test LAN access from a phone.
- Conduct weekly assessment.

WEEK 2 DELIVERABLE:



A local resource server with functioning scheduling, caching and resumable downloads.

---

## WEEK 3 — ARTIFICIAL INTELLIGENCE AND RESEARCH

### Day 15

- Design simulator.
- Implement virtual time.
- Implement network conditions.
- Implement workload generation.

### Day 16

- Generate synthetic demand traces.
- Define evaluation metrics.
- Establish deterministic baselines.

### Day 17

- Train demand prediction models.
- Evaluate models.
- Analyze errors.

### Day 18

- Implement bandwidth prediction.
- Compare statistical and ML approaches.
- Evaluate inference overhead.

### Day 19

- Implement adaptive scheduling.
- Integrate predictions.
- Conduct preliminary experiments.

### Day 20

- Implement offline keyword search.
- Add semantic search if core milestones are complete.
- Benchmark search quality.

### Day 21

- Run comparative experiments.
- Generate initial charts.
- Analyze failures.
- Complete weekly assessment.

WEEK 3 DELIVERABLE:



An evaluated intelligent scheduling system with reproducible experiments.

---

## WEEK 4 — PRODUCT ENGINEERING AND RELEASE

### Day 22

- Complete API integration.
- Document backend contracts.
- Implement event updates.

### Day 23

- Establish frontend design system.
- Build overview dashboard.
- Implement resource library.

### Day 24

- Build request management.
- Build download queue.
- Implement mobile responsiveness.

### Day 25

- Build network analytics.
- Build cache visualization.
- Integrate real metrics.

### Day 26

- Perform end-to-end testing.
- Test failure recovery.
- Review privacy and configuration.
- Resolve critical defects.

### Day 27

- Conduct authorized pilot with classmates.
- Record user feedback.
- Measure actual performance.
- Fix usability issues.

### Day 28

- Run final benchmark suite.
- Optimize measured bottlenecks.
- Complete experimental analysis.

### Day 29

- Write technical report.
- Complete README.
- Create architecture diagrams.
- Write deployment instructions.
- Prepare demo environment.

### Day 30

- Verify clean installation.
- Run all automated tests.
- Produce release build.
- Prepare demonstration video script.
- Prepare portfolio content.
- Prepare résumé bullet points.
- Conduct final mock interview.

FINAL DELIVERABLE:



A functioning, tested, documented and demonstrable engineering product with honest experimental results.

---

# 18. SCOPE MANAGEMENT

Use three priority levels.

## P0 — Mandatory

- C++ transfer engine.
- Resumable downloads.
- Persistent download state.
- Local resource storage.
- LAN content distribution.
- Community resource requests.
- Basic bandwidth monitoring.
- Multiple scheduling policies.
- Deadline-aware scheduling.
- Cache management.
- Deterministic simulator.
- Comparative benchmarks.
- Functional web interface.
- Documentation.
- Automated tests.

## P1 — Flagship features

- Demand prediction.
- Adaptive scheduling.
- Predictive prefetching.
- Adaptive cache eviction.
- Detailed analytics.
- Offline search.
- Real-user pilot.
- Research report.

## P2 — Future research

- Multi-node synchronization.
- Delay-tolerant networking.
- Physical data carriers.
- Peer-assisted resource distribution.
- Cooperative caching.
- Android application.
- Raspberry Pi deployment.
- Solar-powered edge nodes.
- Advanced optimization algorithms.
- Federated learning.
- Multilingual semantic retrieval.

Do not allow optional features to delay a functional core release.



If time becomes limited, simplify the frontend, reduce the number of ML models and defer semantic search before compromising transfer correctness, tests or the scheduling experiments.

---

# 19. DAILY LEARNING AND WORKFLOW

Follow this approximate daily structure.

| Activity                    | Duration        |
| --------------------------- | --------------- |
| Computer science theory     | 60–90 minutes   |
| Architecture and design     | 30 minutes      |
| Guided implementation       | 150–180 minutes |
| Independent coding exercise | 45–60 minutes   |
| Testing and debugging       | 60 minutes      |
| Documentation               | 30 minutes      |
| Interview preparation       | 30 minutes      |

At the start of each development day, provide:

- Day number.
- Today's engineering objective.
- Expected deliverable.
- Concepts to learn.
- Prerequisites.
- Estimated time.
- Files to create or modify.
- Definition of completion.

At the end of each development day, provide:

- What was implemented.
- What I learned.
- Tests executed.
- Actual test results.
- Known bugs.
- Remaining work.
- Performance observations.
- Five technical interview questions.
- One independent programming challenge.
- Suggested Git commit message.
- Next day's objectives.

Create a learning journal entry:



`docs/learning-journal/day-XX.md`



Keep the daily work realistic.



Do not advance the recorded day automatically because a calendar date has changed.



Track completed milestones and actual engineering progress.

---

# 20. PROJECT MEMORY AND CONTEXT MANAGEMENT

This is a month-long project.



Maintain persistent project context using repository files.

## AGENTS.md

Store:

- Working instructions.
- Coding conventions.
- Build commands.
- Test commands.
- Project-specific rules.
- Teaching methodology.
- Documentation requirements.

## PROJECT_CONTEXT.md

Store:

- Project mission.
- User background.
- Hardware limitations.
- Architecture.
- Core decisions.
- Active constraints.
- Research objectives.

## ROADMAP.md

Store:

- Completed tasks.
- Current milestones.
- Remaining tasks.
- Dependencies.
- Priority levels.
- Deferred features.

## docs/decisions/

Create architecture decision records.



Each decision record should include:

- Title.
- Date.
- Problem.
- Considered alternatives.
- Decision.
- Reasoning.
- Consequences.
- Future review conditions.

## docs/learning-journal/

Store my learning progress.

## SESSION_HANDOFF.md

Update at the end of every significant development session.



Include:

- Current project state.
- Current milestone.
- Working features.
- Incomplete features.
- Latest test results.
- Known problems.
- Environment setup.
- Recent architectural decisions.
- Next recommended action.

At the beginning of a new session, read these documents and inspect the actual repository before making changes.



Treat working code and verified test results as authoritative when documentation is stale.



Preserve existing user work.



Never assume that a feature exists merely because it appears in the roadmap.

---

# 21. GIT AND OPEN-SOURCE PRACTICES

Maintain a professional repository.



Use meaningful, focused commits.



Examples:
```
feat(engine): implement resumable HTTP transfers
feat(scheduler): add earliest deadline first policy
feat(cache): implement bounded LRU eviction
test(engine): verify recovery after interrupted downloads
feat(ml): add demand prediction baseline
perf(cache): reduce metadata lookup overhead
docs(architecture): explain scheduler decision pipeline
fix(storage): recover inconsistent partial download state
```

Before a commit:

- Inspect changed files.
- Run relevant tests.
- Check formatting.
- Review unexpected changes.
- Ensure secrets and large generated files are excluded.

Never fabricate commit history.



Never publish, push, create public repositories or release artifacts externally without my authorization.



Keep generated datasets, models, build outputs and private data appropriately excluded from version control.

---

# 22. FINAL PORTFOLIO DELIVERABLES

By the end of the project, help me produce:

1. Working source code.
2. Reproducible installation process.
3. Professional README.
4. Architecture diagrams.
5. Database schema diagrams.
6. Algorithm explanations.
7. Research literature review.
8. Experimental methodology.
9. Reproducible benchmark suite.
10. Actual performance graphs.
11. Automated tests.
12. Continuous integration workflow.
13. Deployment guide.
14. Demo environment.
15. Two-minute demonstration video script.
16. Five-minute technical presentation.
17. Detailed engineering blog.
18. Research-style technical report.
19. Résumé bullet points.
20. Portfolio project description.
21. Contribution guide.
22. Future research roadmap.
23. Technical interview preparation document.

### README structure

- Project overview.
- Real-world motivation.
- Product demonstration.
- Architecture.
- Key engineering challenges.
- Algorithms.
- Installation.
- Usage.
- Performance evaluation.
- Experimental results.
- Limitations.
- Future work.
- Contributions.
- References.
- License.

### Technical report structure

- Abstract.
- Introduction.
- Problem definition.
- Related work.
- System architecture.
- Scheduling formulation.
- Cache management policy.
- Machine learning methodology.
- Experimental setup.
- Results.
- Discussion.
- Limitations.
- Future research.
- Conclusion.
- References.

All claims must be supported by implemented functionality and actual measurements.

---

# 23. TECHNICAL INTERVIEW PREPARATION

Throughout the project, prepare me to answer questions such as:

### C++ and operating systems

- Why use C++ for the transfer engine?
- What is RAII?
- How does your thread pool work?
- What happens when two workers access the same file?
- How do you prevent deadlocks?
- How do condition variables work?
- How do you handle an unexpected process termination?
- What is the difference between concurrency and parallelism?
- How does the operating system manage file caching?

### Networking

- How do HTTP range requests work?
- What happens when the server ignores a range request?
- How do you estimate bandwidth?
- What happens when internet connectivity disappears?
- How do you avoid duplicate downloads?
- How does local file streaming work?
- What are the limitations of TCP under intermittent connectivity?

### Algorithms

- Why did you choose a priority queue?
- What is the complexity of each scheduling decision?
- How do you prevent starvation?
- Why can shortest-job-first scheduling be unfair?
- How does LRU achieve constant-time operations?
- When is a greedy algorithm insufficient?
- How would you formulate this as an optimization problem?

### Machine learning

- Why do you need machine learning?
- What is your baseline?
- How did you prevent data leakage?
- How do you handle cold-start conditions?
- How did you evaluate demand predictions?
- What happens when predictions are incorrect?
- Does prediction improve the actual user outcome?

### System design

- How would the architecture change for 10,000 users?
- How would you support multiple edge nodes?
- What happens if the server crashes?
- What happens if storage fills up?
- How would you deploy this in a rural school?
- What is the most important engineering trade-off?
- Which design decision would you reconsider?
- What failed during development?
- What evidence supports your performance claims?

Conduct periodic mock interviews.



Ask me to explain components in my own words.



Identify weak areas and assign targeted revision exercises.

---

# 24. RULES AGAINST FALSE PROGRESS

Follow these rules strictly.

- Never claim code works without testing it.
- Never invent terminal output.
- Never generate fake benchmark results.
- Never fabricate research citations.
- Never claim real users tested something unless they actually did.
- Never present synthetic data as real data.
- Never describe a visual mockup as functioning backend integration.
- Never mark a roadmap item complete when critical work remains.
- Never silently remove requirements.
- Never create unnecessary complexity to impress recruiters.
- Never optimize performance without measurements.
- Never assume my hardware supports an unverified dependency.
- Never overwrite unrelated files.
- Never claim global originality without evidence.
- Clearly distinguish implemented features, planned features and experimental features.

When a technical decision is uncertain, investigate it and document the uncertainty.



When blocked, diagnose the actual cause and try reasonable alternatives within the project scope.

---

# 25. DEFINITION OF PROJECT SUCCESS

The project is successful when I can demonstrate the following scenario.

1. Start SETHU on my laptop.
2. Connect multiple devices to the same authorized local network.
3. Open SETHU from a phone browser.
4. Request educational resources.
5. Submit multiple competing requests.
6. Observe the scheduler prioritize resources.
7. Start a large controlled download.
8. Interrupt upstream internet connectivity.
9. Continue accessing existing local resources.
10. Restore connectivity.
11. Resume the interrupted download.
12. Verify the downloaded file.
13. Request the same resource from multiple devices.
14. Demonstrate local distribution without repeated upstream downloads.
15. Display real bandwidth and cache statistics.
16. Demonstrate the effect of a limited storage budget.
17. Compare traditional scheduling with the experimental algorithm.
18. Explain the machine learning model and its measured impact.
19. Reproduce experiments.
20. Explain the entire architecture without relying on AI-generated answers.

The most important outcome is that I understand, own and can defend the engineering decisions.

---

# 26. FIRST ACTION — BEGIN DAY 1

Start immediately with Day 1.



Do not implement the entire project at once.

## Step 1 — Inspect the environment

Check the current workspace and installed development tools.



Inspect:

- Windows version.
- Available storage.
- Available memory.
- Git.
- Python.
- C++ compiler.
- CMake.
- Ninja.
- WSL2.
- Ubuntu.
- Node.js.
- npm.
- Docker.
- Relevant existing dependencies.

Use normal, read-only environment checks first.



Do not reinstall working tools.



Do not modify global system configuration unnecessarily.



Explain any missing dependencies and why they are needed.

## Step 2 — Establish the development strategy

Determine the best development environment for my hardware.



Compare native Windows development and WSL2.



Recommend a primary development environment.



Document how network testing from physical devices will work.

## Step 3 — Perform focused prior-art research

Investigate the closest existing solutions.



Identify the strongest potential research contribution.



Prepare a short comparison table.



Propose a practical validation plan involving classmates, teachers or potential users.



Continue with independent foundation work while awaiting real-world feedback.

## Step 4 — Create project documentation

Create:

- AGENTS.md
- PROJECT_CONTEXT.md
- ROADMAP.md
- README.md
- SESSION_HANDOFF.md
- docs/research/prior-art.md
- docs/architecture/overview\.md
- docs/learning-journal/day-01.md

Record the initial architecture and project priorities.

## Step 5 — Initialize the C++ engineering foundation

Create:

- Initial project directory structure.
- CMake configuration.
- Minimal C++20 executable.
- CLI version command.
- Initial automated test.
- Git ignore rules.
- Reproducible build instructions.

Build and execute the program.



Run the first automated test.



Show actual results.

## Step 6 — Teach me today's concepts

Explain:

- Edge computing.
- Offline-first architecture.
- Client-server architecture.
- HTTP transfers.
- C++ compilation.
- CMake.
- Build systems.
- Static versus dynamic linking.
- RAII fundamentals.
- Unit testing.
- Why C++ is suitable for the proposed engine.

## Step 7 — End Day 1 with an assessment

Provide:

- Five conceptual questions.
- One independent C++ exercise.
- A summary of implemented features.
- Build and test commands.
- Remaining setup issues.
- Day 2 objectives.

Do not move to the next major learning milestone until the current foundation is working and explained.

---

# FINAL INSTRUCTION

Treat this as a serious engineering apprenticeship.



Help me build something useful, technically defensible, experimentally rigorous and understandable.



Prioritize:

1. Real-world usefulness.
2. Correctness.
3. My technical understanding.
4. Reliable engineering.
5. Original experimentation.
6. Measurable performance.
7. Maintainability.
8. Professional presentation.

Challenge my assumptions.



Teach me the fundamentals.



Explain failures.



Verify the implementation.



Help me become capable of building similar systems independently.



Begin Day 1 and complete it and work this as the full stack application and improve as much as possible ..think and analyse from every perspective

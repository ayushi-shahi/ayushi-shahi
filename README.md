<div align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&height=230&color=0:05080f,40:0b1320,75:0f3d2e,100:39ff14&text=AYUSHI%20SHAHI&fontColor=ffffff&fontSize=44&fontAlignY=37&desc=Backend%20Engineer%20%7C%20Distributed%20Systems%20%7C%20Cloud-Native%20Architecture&descAlignY=58" alt="Header banner" />
</div>

<div align="center">
  <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&size=18&duration=2600&pause=900&color=39FF14&center=true&vCenter=true&width=980&lines=SYSTEM+BOOT%3A+ONLINE;I+build+backend+systems+that+hold+up+under+real+load.;Request+-%3E+auth+middleware+-%3E+business+logic+-%3E+async+worker+-%3E+response.;Schema+-%3E+migration+-%3E+index+-%3E+query+plan+-%3E+ship.;Production-grade+execution%2C+research-level+curiosity." alt="Typing intro" />
</div>

<div align="center">
  <a href="https://github.com/ayushi-shahi">
    <img src="https://img.shields.io/badge/GitHub-ayushi--shahi-0d1117?style=for-the-badge&logo=github&logoColor=39FF14" alt="GitHub" />
  </a>
  <a href="https://linkedin.com/in/ayushi-shahi">
    <img src="https://img.shields.io/badge/LinkedIn-Ayushi%20Shahi-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white" alt="LinkedIn" />
  </a>
  <a href="mailto:ayushishahi14072004@gmail.com">
    <img src="https://img.shields.io/badge/Email-Contact-EA4335?style=for-the-badge&logo=gmail&logoColor=white" alt="Email" />
  </a>
</div>

<div align="center">
  <img src="https://komarev.com/ghpvc/?username=ayushi-shahi&style=flat-square&color=39ff14&label=PROFILE+VIEWS" alt="Profile views" />
  <img src="https://img.shields.io/github/followers/ayushi-shahi?style=flat-square&color=39ff14&labelColor=0d1117&label=FOLLOWERS" alt="GitHub followers" />
  <img src="https://img.shields.io/badge/MODE-Backend%20Engineer-0d1117?style=flat-square&logo=buffer&logoColor=39FF14" alt="Backend Engineer mode" />
  <img src="https://img.shields.io/badge/FOCUS-Scalable%20Backend%20Systems-0d1117?style=flat-square&logo=dependabot&logoColor=39FF14" alt="Focus area" />
</div>

```text
[SYS] STATUS      :: ONLINE
[ROLE] MODE       :: BACKEND ENGINEER / SYSTEMS BUILDER
[PRIMARY SIGNAL]  :: Multi-tenant SaaS, async pipelines, cloud-native infra
[WORK STYLE]      :: Design for scale, instrument with care, ship production-ready systems
```

## Engineer Brief

I build backend systems where correctness has to survive concurrency, not just a happy-path demo.

That means I care about:

- data model design before API design
- transaction safety under concurrent load
- idempotency in scheduled and async jobs
- query performance and indexing
- clean separation between billing/business logic and infrastructure
- systems that scale horizontally and fail predictably

> A credit deduction that works once in a test is not the same as a credit deduction that works under 200 concurrent requests.

## Build Grid

<table>
  <tr>
    <td width="33%">
      <h3>Multi-Tenant SaaS Architecture</h3>
      <p>15+ table normalized schema, 60+ endpoint REST API, RBAC, JWT rotation.</p>
      <p>Cross-tenant isolation verified by a 30/30 passing test suite.</p>
    </td>
    <td width="33%">
      <h3>Real-Time Analytics Pipeline</h3>
      <p>Async ingestion -> Redis queue -> scheduled aggregation -> live dashboard.</p>
      <p>Sub-second updates via Redis Pub/Sub and persistent WebSockets.</p>
    </td>
    <td width="33%">
      <h3>Serverless Data Automation</h3>
      <p>Fault-tolerant ETL on AWS Lambda and Glue across multi-terabyte S3 datasets.</p>
      <p>Infrastructure-as-Code with AWS CDK for reproducible environments.</p>
    </td>
  </tr>
</table>

## Pinned Project

<div align="center">
  <a href="https://github.com/ayushi-shahi/workscribe">
    <img src="https://github-readme-stats.vercel.app/api/pin/?username=ayushi-shahi&repo=workscribe&hide_border=true&bg_color=0d1117&title_color=39ff14&text_color=c9d1d9&icon_color=00ff9c" alt="Pinned repo: WorkScribe" />
  </a>
</div>

<!-- TODO: swap "workscribe" above for your actual repo name if it differs -->

**WorkScribe** is a multi-tenant project management and wiki SaaS platform built to behave like a real product, not a portfolio toy:

- normalized PostgreSQL schema across 15+ tables, managed through 18 Alembic migrations
- JWT auth with access/refresh rotation, Google OAuth 2.0, bcrypt hashing, and Redis-backed token blacklisting
- a Redis layer doing four jobs at once — rate limiting, TTL caching, JWT blacklisting, and WebSocket notifications
- zero SQL injection surface, paginated responses, soft deletes, and strict tenant isolation enforced end-to-end

## Engineering Case Study

### Consolidating a dual-version billing system (Storyvord)

```mermaid
flowchart LR
    A[Payment Event] --> B[Stripe / Razorpay Adapter]
    B --> C[Webhook Handler]
    C --> D[Credit Ledger - select_for_update]
    D --> E[Atomic Transaction]
    E --> F[Tier Gate: Free / Indie / Studio / Enterprise]
    F -. monthly replenishment .-> G[Celery Beat - idempotent]
    G -.-> D
```

The real work wasn't writing a new billing system — it was untangling two billing systems that had quietly drifted apart underneath production traffic.

### Failures that forced a redesign

| Failure | What happened | Fix |
| --- | --- | --- |
| Concurrent credit deduction | Simultaneous requests could over-spend the same credit balance | `select_for_update` inside atomic transactions to serialize access |
| Silent replenishment failures | Celery beat tasks occasionally skipped or double-fired monthly credit grants | Idempotent beat tasks keyed to a billing cycle, not a timestamp |
| Gateway coupling | Credit logic was wired directly to Stripe, blocking a clean Razorpay rollout | A payment-gateway-agnostic abstraction layer decoupling billing from credit logic |
| Dual V1/V3 system drift | A silent gap in the older system was blocking paid subscribers from AI access | Audited 14 backend files, surfaced 40+ bugs, resolved 35+ tracked issues |

### What I learned

- Concurrency bugs hide in plain sight until traffic actually collides.
- Idempotency in scheduled jobs isn't a nice-to-have, it's a correctness requirement.
- An abstraction layer earns its complexity the moment a second provider shows up.
- Auditing dead and legacy code paths surfaces bugs that tests never will.
- Observability investment pays for itself the first time billing breaks in production.

## Engineering Principles

- I think in data models first, then APIs, then UI.
- I care about correctness under concurrency, not just correctness on the happy path.
- I prefer systems that scale horizontally and degrade gracefully under load.
- I optimize for code a second engineer can read and trust six months later.

## Deep Dives

<details>
  <summary><strong>EventPulse — real-time event analytics platform</strong></summary>
  <br />
  <p>A Mixpanel/Segment-inspired analytics platform built around an async-first pipeline:</p>
  <ul>
    <li>JWT auth with SHA-256 hashed API keys and atomic Redis rate limiting via a Lua script</li>
    <li>batch ingestion of 1,000 events per request, decoupled from the request path</li>
    <li>APScheduler workers computing minute/hourly aggregates and evaluating expression-based alerts</li>
    <li>UPSERT-based aggregate writes on a composite-indexed PostgreSQL schema</li>
    <li>two published SDKs — <code>eventpulse-analytics</code> on npm and <code>eventpulse-python</code> on PyPI — with batching, retry logic, and auto page-view tracking</li>
  </ul>
  <p>Shipping this also meant debugging it for real: working through OOM crashes on a free-tier host and Redis command-rate limits on a free-tier cache, then documenting both for future-me.</p>
</details>

<details>
  <summary><strong>UTA — automated use-tax analytics at Amazon</strong></summary>
  <br />
  <p>An end-to-end automated use-tax calculation system that eliminated manual processing for 40% of tax workflows:</p>
  <ul>
    <li>fault-tolerant serverless ETL pipelines on AWS Lambda and Glue</li>
    <li>DynamoDB metadata integrated with multi-terabyte S3 datasets</li>
    <li>API performance tuning that cut average query response times by 25%</li>
    <li>AWS CDK infrastructure-as-code, cutting environment setup time by roughly 70%</li>
  </ul>
</details>

## Stack

### Languages

<p>
  <img src="https://img.shields.io/badge/Python-0d1117?style=for-the-badge&logo=python&logoColor=39FF14" alt="Python" />
  <img src="https://img.shields.io/badge/TypeScript-0d1117?style=for-the-badge&logo=typescript&logoColor=39FF14" alt="TypeScript" />
  <img src="https://img.shields.io/badge/SQL-0d1117?style=for-the-badge&logo=postgresql&logoColor=39FF14" alt="SQL" />
</p>

### Backend

<p>
  <img src="https://img.shields.io/badge/FastAPI-0d1117?style=for-the-badge&logo=fastapi&logoColor=39FF14" alt="FastAPI" />
  <img src="https://img.shields.io/badge/Django-0d1117?style=for-the-badge&logo=django&logoColor=39FF14" alt="Django" />
  <img src="https://img.shields.io/badge/Celery-0d1117?style=for-the-badge&logo=celery&logoColor=39FF14" alt="Celery" />
  <img src="https://img.shields.io/badge/WebSockets-0d1117?style=for-the-badge&logo=socketdotio&logoColor=39FF14" alt="WebSockets" />
  <img src="https://img.shields.io/badge/JWT-0d1117?style=for-the-badge&logo=jsonwebtokens&logoColor=39FF14" alt="JWT" />
</p>

### Databases & Cloud

<p>
  <img src="https://img.shields.io/badge/PostgreSQL-0d1117?style=for-the-badge&logo=postgresql&logoColor=39FF14" alt="PostgreSQL" />
  <img src="https://img.shields.io/badge/Redis-0d1117?style=for-the-badge&logo=redis&logoColor=39FF14" alt="Redis" />
  <img src="https://img.shields.io/badge/DynamoDB-0d1117?style=for-the-badge&logo=amazondynamodb&logoColor=39FF14" alt="DynamoDB" />
  <img src="https://img.shields.io/badge/MongoDB-0d1117?style=for-the-badge&logo=mongodb&logoColor=39FF14" alt="MongoDB" />
  <img src="https://img.shields.io/badge/AWS_Lambda-0d1117?style=for-the-badge&logo=awslambda&logoColor=39FF14" alt="AWS Lambda" />
  <img src="https://img.shields.io/badge/AWS_CDK-0d1117?style=for-the-badge&logo=amazonaws&logoColor=39FF14" alt="AWS CDK" />
</p>

### Frontend & Tools

<p>
  <img src="https://img.shields.io/badge/React-0d1117?style=for-the-badge&logo=react&logoColor=39FF14" alt="React" />
  <img src="https://img.shields.io/badge/Docker-0d1117?style=for-the-badge&logo=docker&logoColor=39FF14" alt="Docker" />
  <img src="https://img.shields.io/badge/Git-0d1117?style=for-the-badge&logo=git&logoColor=39FF14" alt="Git" />
  <img src="https://img.shields.io/badge/Linear-0d1117?style=for-the-badge&logo=linear&logoColor=39FF14" alt="Linear" />
</p>

### ML / AI

<p>
  <img src="https://img.shields.io/badge/Scikit--learn-0d1117?style=for-the-badge&logo=scikitlearn&logoColor=39FF14" alt="Scikit-learn" />
  <img src="https://img.shields.io/badge/TensorFlow-0d1117?style=for-the-badge&logo=tensorflow&logoColor=39FF14" alt="TensorFlow" />
</p>

## GitHub Telemetry

<div align="center">
  <img height="170" src="https://github-readme-stats.vercel.app/api?username=ayushi-shahi&show_icons=true&hide_border=true&bg_color=0d1117&title_color=39ff14&text_color=c9d1d9&icon_color=00ff9c" alt="GitHub stats" />
  <img height="170" src="https://github-readme-stats.vercel.app/api/top-langs/?username=ayushi-shahi&layout=compact&hide_border=true&bg_color=0d1117&title_color=39ff14&text_color=c9d1d9" alt="Top languages" />
</div>

<div align="center">
  <img height="170" src="https://streak-stats.demolab.com?user=ayushi-shahi&hide_border=true&background=0D1117&ring=39FF14&fire=39FF14&currStreakLabel=39FF14&sideLabels=C9D1D9&dates=8B949E" alt="GitHub streak" />
</div>

<div align="center">
  <img src="https://github-profile-summary-cards.vercel.app/api/cards/profile-details?username=ayushi-shahi&theme=github_dark" alt="Profile summary details" />
</div>

<div align="center">
  <img src="https://github-profile-trophy.vercel.app/?username=ayushi-shahi&theme=matrix&no-frame=true&no-bg=true&row=1&column=6" alt="GitHub trophies" />
</div>

<div align="center">
  <img src="https://github-readme-activity-graph.vercel.app/graph?username=ayushi-shahi&bg_color=0d1117&color=c9d1d9&line=39ff14&point=00ff9c&area=true&hide_border=true" alt="Activity graph" />
</div>

## Current Focus

- scaling multi-tenant billing infrastructure across Free, Indie, Studio, and Enterprise tiers
- shipping concurrency-safe credit systems for AI-consuming products
- building deeper observability into async and scheduled job pipelines
- exploring system design patterns for high-traffic SaaS backends

## Build Philosophy

```text
API design matters.
Data model design matters more.
```

## Connect

<div align="center">
  <a href="mailto:ayushishahi14072004@gmail.com">ayushishahi14072004@gmail.com</a>
  <br />
  <a href="https://linkedin.com/in/ayushi-shahi">linkedin.com/in/ayushi-shahi</a>
  <br />
  <a href="https://github.com/ayushi-shahi">github.com/ayushi-shahi</a>
</div>

# YouTube-like Watch Event Aggregation with Kafka

A production-style event streaming system that simulates hundreds of users watching
videos, aggregates the data in real time, and exposes a REST API for querying results.

---
## first Update with abbas
## Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                          Docker Network                              │
│                                                                      │
│  ┌────────────┐   watch_events   ┌──────────────────────────────┐  │
│  │  Producer  │ ─────────────── ▶│           Kafka              │  │
│  │            │   (4 partitions) │  (confluentinc/cp-kafka)     │  │
│  │ 500 users  │                  └──────────┬───────────────────┘  │
│  │ simulated  │                             │                        │
│  └────────────┘                             │ consumer group         │
│                                             ▼                        │
│                                  ┌──────────────────────┐           │
│                                  │  Aggregator Consumer │           │
│                                  │                      │           │
│                                  │  • video views       │           │
│                                  │  • watch time        │           │
│                                  │  • user totals       │  ──────▶ Redis │
│                                  │  • channel rollups   │           │
│                                  │  • country stats     │           │
│                                  │  • leaderboards      │           │
│                                  │  • HLL active users  │           │
│                                  └──────────────────────┘           │
│                                                                      │
│  ┌─────────────┐                            ┌────────┐              │
│  │  Stats API  │ ◀───────────────────────── │ Redis  │              │
│  │  (FastAPI)  │    reads aggregations      └────────┘              │
│  │  port 8000  │                                                     │
│  └─────────────┘                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

### Data Flow

1. **Producer** — spawns 500 user threads, each generating `WatchEvent` messages
   and publishing them to the `watch_events` Kafka topic. The partition key is
   `user_id`, so all events from one user land on the same partition.

2. **Kafka** — durable, ordered, partitioned log. 4 partitions allow 4 parallel
   consumer instances.

3. **Aggregator Consumer** — reads from the topic, applies 10 different Redis
   aggregations per message via a pipeline (single round-trip), commits offsets
   every 100 messages.

4. **Redis** — stores live counters, sorted-set leaderboards, and HyperLogLog
   structures for unique user counts.

5. **Stats API** — FastAPI service that reads from Redis and serves the data via
   REST endpoints.

---

## Quick Start

```bash
# Clone / enter the project directory
cd youtube-kafka

# Build and start everything
docker compose up --build

# Tail logs from all services
docker compose logs -f
```

Wait ~30 seconds for Kafka to initialize, then the producer and consumer will start.

---

## API Reference

Base URL: `http://localhost:8000`

Interactive docs: `http://localhost:8000/docs`

### Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/health` | Liveness probe |
| `GET` | `/stats/summary` | Full dashboard overview |
| `GET` | `/stats/videos/{video_id}` | Metrics for one video |
| `GET` | `/stats/users/{user_id}` | Watch time for one user |
| `GET` | `/leaderboard/videos?limit=10` | Top videos by views |
| `GET` | `/leaderboard/channels?limit=10` | Top channels by views |
| `GET` | `/stats/categories` | Views broken down by category |
| `GET` | `/stats/countries` | Views broken down by country |
| `GET` | `/stats/active-users` | Approx. unique viewers last 5 min |

### Example curl calls

```bash
# System summary
curl -s http://localhost:8000/stats/summary | python3 -m json.tool

# Top 5 videos
curl -s "http://localhost:8000/leaderboard/videos?limit=5" | python3 -m json.tool

# Specific video
curl -s http://localhost:8000/stats/videos/v_abc007 | python3 -m json.tool

# Category breakdown
curl -s http://localhost:8000/stats/categories | python3 -m json.tool

# Country breakdown
curl -s http://localhost:8000/stats/countries | python3 -m json.tool

# Active unique viewers (HyperLogLog)
curl -s http://localhost:8000/stats/active-users | python3 -m json.tool
```

---

## Redis Key Schema

| Key | Type | Description |
|-----|------|-------------|
| `video_views` | Hash | `{video_id: count}` |
| `video_watch_time` | Hash | `{video_id: seconds}` |
| `user_watch_time` | Hash | `{user_id: seconds}` |
| `channel_views` | Hash | `{channel_id: count}` |
| `category_views` | Hash | `{category: count}` |
| `country_views` | Hash | `{country_code: count}` |
| `leaderboard:videos` | Sorted Set | score = view count |
| `leaderboard:channels` | Sorted Set | score = view count |
| `active_users:{window}` | HyperLogLog | rolling 5-min unique viewers |
| `video_last_seen` | Hash | `{video_id: unix_ts}` |

---

## Scaling

```bash
# Run 3 parallel aggregator consumers (same group.id)
docker compose up --scale consumer=3
```

Kafka will rebalance partitions across the 3 instances. With 4 partitions you get
up to 4× parallel throughput.

---

## Why This Architecture is Correct for This Problem

| Requirement | Solution | Reason |
|-------------|----------|--------|
| High write throughput | Kafka | Append-only log, millions of msg/sec |
| Fault tolerance | Kafka offset commits | Consumer replays from last commit |
| Ordered per-user events | Partition by `user_id` | Same partition = FIFO order |
| Horizontal consumer scale | Consumer groups | Partitions re-balance automatically |
| Fast aggregation reads | Redis pipelines | Single round-trip per message |
| Real-time leaderboards | Redis Sorted Sets | O(log N) insert, O(1) range query |
| Unique viewer counting | HyperLogLog | O(1) space, ~0.81% error |
| Decoupled services | Kafka as buffer | Producer/consumer evolve independently |

---

## Project Structure

```
youtube-kafka/
├── docker-compose.yml
├── shared/
│   └── models.py          # WatchEvent dataclass + fixture videos
├── producer/
│   ├── Dockerfile
│   └── producer.py        # Multi-threaded user simulator
├── consumer/
│   ├── Dockerfile
│   └── consumer.py        # Kafka consumer + Redis aggregator
├── api/
│   ├── Dockerfile
│   └── api.py             # FastAPI REST service
└── README.md
```

# Performance Test Report

Measured wall-clock response times against live local `FastAPI + MySQL 8.x + Neo4j + Redis + Gmail SMTP` (`127.0.0.1:8001`).

## 1. Core Platform Latencies
| Operation | Latency (ms) | Notes |
| --- | --- | --- |
| `GET /api/v1/health` (MySQL + Neo4j + Redis) | `9.48 ms` | Live multi-DB ping |
| `POST /api/v1/auth/login` (Argon2 + MySQL session) | `78.55 ms` | Includes Argon2id verification + JWT/session write |
| `POST /api/v1/auth/register` (with live Gmail SMTP) | `4821.51 ms` | Dominated by synchronous STARTTLS handshake to `smtp.gmail.com:587` |

## 2. Ingestion, Graph Explorer & Impact Analysis Latencies (Per Project)
| Project | Upload (`ms`) | Publish to Neo4j (`ms`) | Overview (`ms`) | Search (`ms`) | Expand (`ms`) | Impact Analysis (`ms`) |
| --- | --- | --- | --- | --- | --- | --- |
| Retail Commerce (`26` nodes, `30` edges) | `24.63` (JSON) / `25.24` (SQL) / `28.45` (CSV) | `110.01` / `90.78` / `50.34` | `218.55` | `36.42` | `49.43` | `63.91` (`22` affected) |
| Banking & Financial (`19` nodes, `18` edges) | `23.09` (JSON) / `18.58` (SQL) | `83.90` / `60.97` | `65.18` | `38.59` | `39.24` | `36.83` (`7` affected) |
| Hospital HMS (`19` nodes, `19` edges) | `16.57` (JSON) / `26.33` (SQL) | `89.22` / `61.59` | `59.58` | `31.51` | `39.66` | `38.26` (`7` affected) |
| Logistics Chain (`9` nodes, `8` edges) | `26.95` (JSON) | `61.93` | `51.99` | `35.95` | `39.14` | `42.53` (`4` affected) |
| University UMS (`18` nodes, `18` edges) | `22.60` (JSON) / `17.56` (SQL) | `79.99` / `80.86` | `52.34` | `26.49` | `30.95` | `42.83` (`9` affected) |

## Observations
- Graph search (`26–39 ms`), node expansion (`31–49 ms`), and read-only impact analysis (`36–64 ms`) are fast and sub-100ms against live Neo4j.
- `register` with synchronous `smtplib.SMTP` takes ~4.8s due to external Gmail TLS handshake; moving SMTP dispatch to a background queue (e.g. Redis worker) is a recommended future optimization.

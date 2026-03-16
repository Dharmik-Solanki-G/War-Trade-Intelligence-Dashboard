# ⚔ War Trade Intelligence Dashboard 🌍📉

A production-grade, real-time global conflict risk trading platform. This system ingests geopolitical data, calculates risk indices using **NVIDIA NIM (Llama 3.1 405B)**, and maps impacts directly to financial assets.

> **Transforming Global Conflict Risk into Real-Time Portfolio Signals.**

---

## 📸 Dashboard Overview

![War Trade Intelligence Dashboard](Screenshot%202026-03-16%20170421.png)

*Real-time visualization of global hotspots and their correlated market impact.*

---

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- NVIDIA API Key (for risk scoring)
- NewsAPI / ACLED Keys (optional for extended data)

### Setup & Run
1. **Clone & Configure**:
   ```bash
   cp .env.example .env
   # Edit .env and add your NVIDIA_API_KEY
   ```

2. **Launch Services**:
   ```bash
   docker compose up -d --build
   ```

3. **Initialize Database**:
   ```bash
   docker compose run --rm backend alembic upgrade head
   docker compose run --rm backend python scripts/seed_country_data.py
   docker compose run --rm backend python scripts/seed_asset_correlations.py
   ```

4. **Access Dashboard**:
   - Frontend: [http://localhost:3000](http://localhost:3000)
   - Backend API: [http://localhost:8000/docs](http://localhost:8000/docs)
   - n8n Workflow: [http://localhost:5678](http://localhost:5678)

---

## ✨ Features

- **3D Interactive Globe**: High-fidelity visualization of conflict zones with pulsing hotspot markers.
- **AI-Powered Risk Scoring**: Real-time analysis using **NVIDIA NIM (meta/llama-3.1-405b-instruct)** to quantify geopolitical tension.
- **Asset Correlation Engine**: Automatically maps conflict events to commodities (Gold, Oil), currencies, and equities.
- **Live Intel Reports**: Premium UI overlays providing deep-dive analysis on specific events.
- **Automated Workflows**: Multi-source ingestion (GDELT, ACLED, NewsAPI) orchestrated via n8n.
- **Portfolio Impact Tracking**: Real-time sentiment (Bullish/Bearish) based on live war signals.

---

## 🏗️ Architecture

The system is built on a modular, high-performance stack designed for low-latency signal processing.

```mermaid
graph TD
    subgraph "Data Sources"
        GDELT[GDELT GKG]
        ACLED[ACLED API]
        NewsAPI[NewsAPI]
        OCHA[UN OCHA RSS]
    end

    subgraph "Ingestion & Processing"
        n8n[n8n Orchestration]
        FastAPI[FastAPI Backend]
        NVIDIA[NVIDIA NIM Llama 3.1 405B]
    end

    subgraph "Storage"
        PG[(PostgreSQL)]
        Redis[(Redis Cache)]
    end

    subgraph "Frontend"
        React[React + Vite]
        Globe[Globe.gl 3D]
        Charts[Chart.js]
    end

    GDELT --> n8n
    ACLED --> n8n
    NewsAPI --> n8n
    OCHA --> n8n
    n8n --> FastAPI
    FastAPI --> NVIDIA
    FastAPI --> PG
    FastAPI --> Redis
    Redis --> React
    FastAPI -- WebSocket --> React
    React --> Globe
    React --> Charts
```

---

## 🛠️ Tech Stack

- **Backend**: FastAPI (Python), SQLAlchemy (Async), PostgreSQL, Redis.
- **Frontend**: React, Vite, Globe.gl, Chart.js, Tailwind CSS.
- **AI/LLM**: NVIDIA NIM API (Llama 3.1 405B).
- **Automation**: n8n.
- **Infrastructure**: Docker, Docker Compose.

---

## ✅ Verified Capabilities

- [x] Regional conflict clustering and heatmapping.
- [x] AI-driven causal link analysis for market assets.
- [x] Automated WebSocket updates for live data feeds.
- [x] Transactional safety for high-volume ingestion.
- [x] High-fidelity Intel Report UI with micro-animations.

---

*Built with Antigravity by Google DeepMind.*

# War Trade Intelligence Dashboard 🌍📉

A production-grade, real-time global conflict risk trading platform. This system ingests geopolitical data, calculates risk indices using **NVIDIA NIM (Llama 3.1 405B)**, and maps impacts directly to financial assets.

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

## 🏗️ Architecture

### Data Ingestion Layer
- **GDELT**: Monitors global knowledge graph for conflict markers.
- **ACLED**: Specialized armed conflict event tracking.
- **NewsAPI/UNOCHA**: Humanitarian and news-based escalation signals.

### Intelligence Layer
- **NVIDIA NIM Scorer**: Contextual analysis using `meta/llama-3.1-405b-instruct`.
- **Regional Risk Engine**: Multi-factor weighting (Severity, Escalation Velocity, Tone, Nuclear/Troop Signals).
- **Asset Correlator**: Maps events to tickers like Gold (GLD), VIX, Oil, and S&P 500.

### Visualization Layer
- **3D Globe**: Real-time hotspot markers and impact arcs.
- **Risk Trends**: Dynamic time-series of global tension.
- **Portfolio Impact**: Direct trade sentiment (Bullish/Bearish) based on war events.

---

## 🛠️ Tech Stack
- **Backend**: FastAPI, SQLAlchemy (Async), PostgreSQL, Redis.
- **Frontend**: React, Vite, Globe.gl, Chart.js.
- **AI**: NVIDIA NIM API.
- **Automation**: n8n.
- **Deployment**: Docker Compose.

---

## 📸 Screenshots

![Dashboard Overview](file:///C:/Users/DHARMIK/.gemini/antigravity/brain/7773efc1-9493-4c6f-93df-164f747cecbf/dashboard_full_view_1773656697705.png)

---

## ✅ Verified Features
- [x] Regional conflict clustering and heatmapping.
- [x] AI-driven causal link analysis for market assets.
- [x] Automated WebSocket updates for live data feeds.
- [x] Transactional safety for high-volume ingestion.

---
*Built with Antigravity by Google DeepMind.*

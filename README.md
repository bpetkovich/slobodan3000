# Slobodan3000

Neural-inspired knowledge graph system. Uses weighted graph structures to represent relationships between concepts — like neurons with synapse strengths, where stronger connections mean higher relevance.

## Architecture

- **Backend**: Python/FastAPI (port 8020) + Telegram bot
- **Frontend**: React + TypeScript + D3.js force-directed graph
- **Database**: PostgreSQL with nodes and weighted edges

## Setup

### Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL

### Database

```bash
createdb slobodan3000
psql slobodan3000 < database/schema.sql
```

### Environment

```bash
cp .env.example .env
# Edit .env with your database URL and Telegram bot token
```

### Backend

```bash
cd backend
pip install -r requirements.txt
python main.py
```

The API runs at `http://localhost:8020`.

### Telegram Bot

```bash
cd backend
python bot.py
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

The UI runs at `http://localhost:3000` and proxies API requests to the backend.

## Bot Commands

| Command | Description |
|---------|-------------|
| `/learn <text>` | Add a concept node |
| `/connect <node1> \| <node2>` | Connect two concepts |
| `/query <text>` | Find related concepts |
| `/status` | Graph stats |

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/nodes` | Create a node |
| `GET` | `/nodes` | List all nodes |
| `POST` | `/edges` | Create or strengthen an edge |
| `GET` | `/graph` | Full graph for visualization |
| `GET` | `/nodes/{id}/related` | Related nodes by edge weight |

## Concept

Nodes represent concepts (text, images, audio). Edges carry a weight from 0.0 to 1.0 — repeated connections strengthen the weight, mimicking synaptic reinforcement. The D3 force-directed graph pulls strongly-connected nodes closer together visually.

<div align="center">

# 🤖 Agentic AI Workflow Orchestration Platform

**Autonomous multi-agent system powered by LangGraph, LangChain & React Flow**

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-19-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://react.dev)
[![LangChain](https://img.shields.io/badge/LangChain-0.3+-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white)](https://langchain.com)
[![LangGraph](https://img.shields.io/badge/LangGraph-0.2+-FF6F00?style=for-the-badge)](https://langchain-ai.github.io/langgraph/)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://docker.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](LICENSE)

[Features](#-features) •
[Architecture](#-architecture) •
[Quick Start](#-quick-start) •
[API Reference](#-api-reference) •
[Contributing](#-contributing)

---

</div>

## 📋 Overview

A production-grade **autonomous agentic platform** that decomposes complex user goals into subtasks, intelligently routes them to specialized AI agents, and orchestrates execution through a stateful LangGraph pipeline — all with built-in guardrails, memory, retry logic, and execution tracing.

> **Two execution modes:** Drag-and-drop manual pipelines via React Flow, or fully autonomous orchestration where an AI planner breaks down your goal and delegates to specialized agents.

---

## ✨ Features

### 🧠 Autonomous Orchestration
- **AI Planner** — Decomposes high-level goals into 2–6 ordered subtasks with automatic agent assignment
- **LangGraph StateGraph** — Stateful directed graph with conditional routing, retry logic, and graceful degradation
- **Smart Router** — Dynamically routes tasks to the most appropriate agent based on the plan

### 🤖 Specialized Agents
| Agent | Capability |
|-------|-----------|
| 🔍 **Researcher** | Web search, information gathering, structured insights |
| 📊 **Analysis** | Deep reasoning, comparisons, data interpretation |
| 💻 **Code Writer** | Code generation, debugging, optimization, explanation |
| 📝 **Summarizer** | Concise summaries from large text bodies |

### 🛡️ Production Hardening
- **Output Guardrails** — Length limits, content safety checks, PII detection
- **Retry Logic** — Automatic retries (up to 3 attempts) with exponential backoff
- **Execution Tracing** — Per-node timing, trace summaries, structured observability
- **Execution Budget** — Prevents infinite orchestration loops

### 🧠 Persistent Memory
- **ChromaDB Vector Store** — Long-term memory with semantic search
- **Session Memory** — Context carried across agent executions
- **Memory Recall** — Relevant past knowledge injected into agent context

### 🔌 Multi-Provider LLM Support
- **Groq** (free, recommended for dev) — Llama 3.3 70B
- **OpenAI** — GPT-4o, GPT-4o-mini
- **Ollama** — Local/offline with any supported model

### 🎨 Interactive Frontend
- **React Flow Canvas** — Visual drag-and-drop agent pipeline builder
- **Autonomous Mode UI** — Real-time plan visualization with task status tracking
- **Execution Trace View** — Per-node timing and status display
- **Dark Theme** — Modern glassmorphism design

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    React Frontend                        │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐   │
│  │  Flow Canvas  │  │  Plan View   │  │   Sidebar    │   │
│  │ (React Flow)  │  │ (Agentic UI) │  │  (Controls)  │   │
│  └──────────────┘  └──────────────┘  └──────────────┘   │
└───────────────────────┬─────────────────────────────────┘
                        │ REST API
┌───────────────────────▼─────────────────────────────────┐
│                  FastAPI Backend                         │
│  ┌──────────────────────────────────────────────────┐   │
│  │              LangGraph Orchestrator               │   │
│  │                                                    │   │
│  │  User Input → Planner → Memory → Router ──┐       │   │
│  │                                    ▲       │       │   │
│  │                                    │       ▼       │   │
│  │                              ┌─────┴─────────┐    │   │
│  │                              │   Agent Pool   │    │   │
│  │                              │  ┌──────────┐  │    │   │
│  │                              │  │Researcher│  │    │   │
│  │                              │  │ Analysis │  │    │   │
│  │                              │  │CodeWriter│  │    │   │
│  │                              │  │Summarizer│  │    │   │
│  │                              │  └──────────┘  │    │   │
│  │                              └────────────────┘    │   │
│  └──────────────────────────────────────────────────┘   │
│  ┌──────────┐  ┌──────────┐  ┌───────────┐             │
│  │ ChromaDB │  │Guardrails│  │  Tracing  │             │
│  │ (Memory) │  │ (Safety) │  │(Observ.)  │             │
│  └──────────┘  └──────────┘  └───────────┘             │
└─────────────────────────────────────────────────────────┘
```

---

## 🚀 Quick Start

### Prerequisites

- **Python 3.11+**
- **Node.js 20+**
- A free [Groq API key](https://console.groq.com/) (or OpenAI key, or local Ollama)

### 1. Clone the Repository

```bash
git clone https://github.com/ErAkashRajpoot/Agentic-AI-Workflow-Orchestration-Platform.git
cd Agentic-AI-Workflow-Orchestration-Platform
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate        # Linux/Mac
# venv\Scripts\activate         # Windows

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and add your API key(s)

# Start the server
python app.py
```

> The API will be available at `http://localhost:8000/docs` (Swagger UI)

### 3. Frontend Setup

```bash
cd Frontend

# Install dependencies
npm install

# Start dev server
npm run dev
```

> The UI will be available at `http://localhost:5173`

### 4. Docker (Full Stack)

```bash
# From the project root
docker-compose up --build
```

| Service  | URL                        |
|----------|----------------------------|
| Frontend | http://localhost:3000       |
| Backend  | http://localhost:8000       |
| API Docs | http://localhost:8000/docs  |

---

## 📡 API Reference

### `POST /api/run_agentic` — Autonomous Flow

The AI planner decomposes your goal and orchestrates specialized agents.

```json
{
  "prompt": "Research the latest trends in quantum computing and write a Python simulation"
}
```

**Response:**
```json
{
  "ok": true,
  "plan": [
    {"id": "task_1", "agent": "researcher", "description": "...", "status": "done"},
    {"id": "task_2", "agent": "code_writer", "description": "...", "status": "done"},
    {"id": "task_3", "agent": "summarizer", "description": "...", "status": "done"}
  ],
  "results": { "researcher": "...", "code_writer": "...", "summarizer": "..." },
  "final_output": "## ✅ Researcher — ...\n...",
  "trace": { "entries": [...], "total_ms": 12450 }
}
```

### `POST /api/run_flow` — Manual Pipeline

Run a user-defined sequence of agents.

```json
{
  "prompt": "Explain merge sort",
  "agents": ["researcher", "code_writer", "summarizer"],
  "mode": "sequential"
}
```

### `GET /api/status` — Health Check

```json
{
  "status": "running",
  "llm": { "provider": "groq", "model": "llama-3.3-70b-versatile" },
  "memory": { "session_entries": 5, "long_term_docs": 12 },
  "tools": ["web_search", "calculator", "code_executor"]
}
```

### `GET /api/memory/status` — Memory Stats

### `POST /api/memory/clear` — Clear All Memory

---

## 📁 Project Structure

```
.
├── backend/
│   ├── agents/                # Specialized agent implementations
│   │   ├── base_agent.py      # Base class with LangChain integration
│   │   ├── planner_agent.py   # Goal → subtask decomposition
│   │   ├── researcher_agent.py
│   │   ├── analysis_agent.py
│   │   ├── code_writer_agent.py
│   │   └── summarizer_agent.py
│   ├── engine/                # Orchestration engine
│   │   ├── orchestrator.py    # LangGraph StateGraph builder
│   │   ├── nodes.py           # Graph node wrappers (retry, tracing)
│   │   ├── state.py           # Shared agent state schema
│   │   ├── flow_executor.py   # Manual pipeline executor
│   │   └── pipeline_builder.py
│   ├── memory/                # Persistent memory layer
│   │   ├── memory_manager.py  # Session + long-term memory
│   │   └── vector_store.py    # ChromaDB wrapper
│   ├── tools/                 # Agent tools
│   │   ├── web_search.py      # DuckDuckGo search
│   │   ├── calculator.py      # SymPy math engine
│   │   └── code_executor.py   # Sandboxed code execution
│   ├── config/                # Configuration
│   │   └── llm_config.py      # Multi-provider LLM setup
│   ├── utils/                 # Utilities
│   │   ├── guardrails.py      # Output safety & validation
│   │   ├── logger.py          # Structured logging + tracing
│   │   └── validation.py      # Input validation
│   ├── app.py                 # FastAPI application entry
│   ├── Dockerfile
│   └── requirements.txt
├── Frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── FlowCanvas.jsx # React Flow drag-and-drop canvas
│   │   │   ├── PlanView.jsx   # Autonomous execution visualizer
│   │   │   ├── Sidebar.jsx    # Mode switch, controls, agent list
│   │   │   └── ...
│   │   ├── App.jsx            # Root application component
│   │   └── api.js             # Backend API client
│   ├── Dockerfile
│   └── package.json
├── docker-compose.yml         # Full-stack container orchestration
├── LICENSE
└── README.md
```

---

## 🔧 Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `LLM_PROVIDER` | `groq` | LLM provider: `groq`, `openai`, or `ollama` |
| `GROQ_API_KEY` | — | Groq API key ([get one free](https://console.groq.com/)) |
| `GROQ_MODEL` | `llama-3.3-70b-versatile` | Groq model name |
| `OPENAI_API_KEY` | — | OpenAI API key |
| `OPENAI_MODEL` | `gpt-4o-mini` | OpenAI model name |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama server URL |
| `OLLAMA_MODEL` | `llama3:8b` | Ollama model name |
| `APP_HOST` | `0.0.0.0` | Server host |
| `APP_PORT` | `8000` | Server port |
| `CORS_ORIGINS` | `http://localhost:5173,...` | Allowed CORS origins |

---

## 🛡️ Safety & Guardrails

The platform includes production-grade safety mechanisms:

- **Output Length Limits** — Prevents token explosion (15,000 char max per agent)
- **Content Filtering** — Blocks prompt injection attempts and dangerous content
- **PII Detection** — Warns on potential SSN, credit card, and email leaks
- **Execution Budget** — Caps total iterations to prevent infinite loops
- **Retry with Backoff** — Graceful degradation on LLM failures
- **Input Validation** — Pydantic schema validation on all API inputs

---

## 🤝 Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgements

- [LangChain](https://langchain.com/) — LLM application framework
- [LangGraph](https://langchain-ai.github.io/langgraph/) — Stateful agent orchestration
- [FastAPI](https://fastapi.tiangolo.com/) — Modern async web framework
- [React Flow](https://reactflow.dev/) — Visual node-based editor
- [ChromaDB](https://www.trychroma.com/) — Vector database for memory
- [Groq](https://groq.com/) — Ultra-fast LLM inference

---

<div align="center">

**Built with ❤️ by [Akash Rajpoot](https://github.com/ErAkashRajpoot)**

⭐ Star this repo if you find it useful!

</div>

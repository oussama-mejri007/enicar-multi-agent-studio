<p align="center">
  <img src="assets/banner.svg" alt="ENICar Multi-Agent Studio Banner" width="100%" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.11+"/>
  <img src="https://img.shields.io/badge/LangGraph-Multi--Agent-0F172A?style=for-the-badge&logo=langchain&logoColor=white" alt="LangGraph"/>
  <img src="https://img.shields.io/badge/Streamlit-UI-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Streamlit"/>
  <img src="https://img.shields.io/badge/Local--First-Ollama%20%2B%20OpenAI-22C55E?style=for-the-badge" alt="Local-First"/>
  <img src="https://img.shields.io/badge/License-MIT-38BDF8?style=for-the-badge" alt="MIT License"/>
  <img src="https://img.shields.io/badge/Author-Oussama%20Mejri%20(ENICarthage)-0EA5E9?style=for-the-badge" alt="ENICarthage"/>
</p>

# ENICar Multi-Agent Studio

A **LangGraph multi-agent research platform** that decomposes complex topics into sub-questions, gathers and summarizes evidence in parallel from web search, arXiv, and uploaded PDFs, scores source credibility deterministically, and produces structured, cited reports through a custom **Streamlit** interface.

Developed and maintained by **Oussama Mejri**, engineering student at **ENICarthage** (*École Nationale d'Ingénieurs de Carthage*).

---

## Contents

- [Architecture & Visual Workflow](#architecture--visual-workflow)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Installation & Setup](#installation--setup)
- [Environment Variables](#environment-variables)
- [Usage](#usage)
- [Configuration Options](#configuration-options)
- [Documentation](#documentation)
- [License](#license)
- [Author](#author)

---

## Architecture & Visual Workflow

```mermaid
flowchart LR
    UI["Streamlit Studio\n(app.py)"] --> Start((START))
    Start --> Planner["1. Planner\nSub-questions + Limits"]
    Planner -->|"Send() parallel fan-out"| Researcher["2. Researcher (xN)\nDuckDuckGo + arXiv + Ollama"]
    Researcher -->|"operator.add reducer"| Critic["3. Critic\nCredibility Score + Off-topic Filter"]
    Critic --> Reflector{"4. Reflector\nBounded Loop Gate"}
    Reflector -->|"pending_gaps & within limits"| Researcher
    Reflector -->|"sufficient or limit hit"| Writer["5. Writer\nReport + Code-built References"]
    Writer --> End((END))
    UI <-->|"Save / Load"| Memory[("data/history.json")]
```

### How It Works

1. **Planner (`agents/planner.py`)**: Uses the configured reasoning model (OpenAI GPT or Agnes 2.5 Flash) to split the user query into 2 to 6 focused sub-questions based on the chosen depth (`Quick`, `Standard`, or `Deep`) and sets `max_revisions` / `max_steps`.
2. **Researcher (`agents/researcher.py`)**: Dispatched in parallel per sub-question via LangGraph's `Send` API. Each branch searches DuckDuckGo (`tools/search.py`) and arXiv (`tools/arxiv.py`), summarizes findings using a local Ollama model (`llama3.1:8b` or `qwen2.5:7b`), and merges results back into `ResearchState` via `operator.add`.
3. **Critic (`agents/critic.py`)**: Deduplicates retrieved sources and computes deterministic **Authority / Relevance / Recency / Trust** scores in `tools/credibility.py`, then evaluates sufficiency, conflicting claims, and off-topic sources.
4. **Reflector (`agents/reflector.py`)**: Pure Python decision gate (no LLM call) that compares critic gaps against `max_revisions` and `max_steps` to guarantee loop termination.
5. **Writer (`agents/writer.py`)**: Synthesizes the structured report (*Executive Summary → Key Findings → Detailed Analysis → Limitations → Conclusion*) with inline `[n]` citations, while appending a code-assembled **References** section directly from retrieved sources.

---

## Features

- **5-Agent LangGraph Orchestration**: `Planner → Researcher (parallel) → Critic → Reflector → Writer` with bounded self-correction loops.
- **Hybrid Model Routing**: Local Ollama models handle high-volume per-source summarization; hosted reasoning models (OpenAI GPT or Agnes 2.5 Flash) handle planning, critique, and final synthesis.
- **Multi-Source Ingestion**: Combines DuckDuckGo web search, arXiv academic papers, and optional reference PDF uploads (`tools/pdf_loader.py`).
- **Deterministic Credibility Scoring**: Transparent heuristic scoring (`authority * 0.4 + relevance * 0.35 + recency * 0.25`) with a visual breakdown chart in the UI.
- **Hallucination-Resistant Citations**: Every reference link in the final report is assembled from verified retrieved sources rather than free-form LLM generation.
- **Custom Dark Studio UI**: Styled Streamlit dashboard with live agent status updates, source credibility bar charts, KPI metrics, follow-up research mode, session history (`data/history.json`), and Markdown / PDF export.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Agent Orchestration | [LangGraph](https://github.com/langchain-ai/langgraph) (`StateGraph`, parallel `Send` fan-out) |
| Reasoning Models | OpenAI-compatible API (OpenAI GPT or Agnes 2.5 Flash) via `langchain-openai` |
| Local Models | [Ollama](https://ollama.com) (`llama3.1:8b`, `qwen2.5:7b`) via `langchain-ollama` |
| Web & Academic Search | [`ddgs`](https://pypi.org/project/ddgs/) + [`arxiv`](https://pypi.org/project/arxiv/) |
| PDF Parsing & Export | [`pypdf`](https://pypi.org/project/pypdf/) + [`fpdf2`](https://pypi.org/project/fpdf2/) |
| Frontend & Charts | [Streamlit](https://streamlit.io) (custom dark theme & credibility breakdown charts) |
| Package Manager | [uv](https://docs.astral.sh/uv/) |

---

## Project Structure

```text
enicar-multi-agent-studio/
├── .streamlit/
│   └── config.toml           # Custom dark theme & server port (8521)
├── agents/
│   ├── planner.py            # Query decomposition (reasoning model)
│   ├── researcher.py         # Parallel search + Ollama summarization
│   ├── critic.py             # Deduplication, scoring & sufficiency review
│   ├── reflector.py          # Deterministic loop/stop controller
│   └── writer.py             # Structured report & code-built references
├── assets/
│   └── banner.svg            # Project header banner
├── tools/
│   ├── search.py             # DuckDuckGo web search
│   ├── arxiv.py              # arXiv paper search
│   ├── pdf_loader.py         # PDF text extraction
│   └── credibility.py        # Authority / relevance / recency / trust heuristics
├── app.py                    # Streamlit Studio UI & visualizations
├── graph.py                  # LangGraph StateGraph wiring
├── state.py                  # ResearchState TypedDict & reducers
├── config.py                 # Environment-driven configuration & presets
├── llm.py                    # Reasoning & local LLM factories
├── memory.py                 # Local JSON session persistence
├── launch.cmd                # Windows one-click setup & launch script
├── .env.example              # Environment variables template
├── pyproject.toml            # Dependencies & project metadata
└── LICENSE                   # MIT License (Oussama Mejri)
```

---

## Installation & Setup

### Option 1 — One-Click Launch (Windows)

Double-click `launch.cmd` (installs `uv` if missing, runs `uv sync`, copies `.env.example` to `.env` if absent, and starts Streamlit on port `8521`).

### Option 2 — Manual Setup (Any OS)

```bash
git clone https://github.com/oussama-mejri007/enicar-multi-agent-studio.git
cd enicar-multi-agent-studio

uv sync
cp .env.example .env    # Add OPENAI_API_KEY and/or AGNES_API_KEY
uv run streamlit run app.py
```

Make sure [Ollama](https://ollama.com) is running locally with at least one model pulled:

```bash
ollama pull llama3.1:8b     # or qwen2.5:7b
```

---

## Environment Variables

| Variable | Required | Default | Purpose |
|---|---|---|---|
| `GROQ_API_KEY` | One reasoning key required | — | Groq API key for planner/critic/writer (recommended default) |
| `GROQ_BASE_URL` | No | `https://api.groq.com/openai/v1` | Groq OpenAI-compatible endpoint |
| `GROQ_MODEL` | No | `llama-3.3-70b-versatile` | Groq reasoning model |
| `OPENAI_API_KEY` | Optional alternative | — | OpenAI-compatible API key |
| `OPENAI_BASE_URL` | No | `https://api.openai.com/v1` | OpenAI-compatible endpoint |
| `OPENAI_MODEL` | No | `gpt-4o-mini` | OpenAI reasoning model |
| `AGNES_API_KEY` | Optional alternative | — | API key for Agnes 2.5 Flash backend |
| `AGNES_BASE_URL` | No | `https://apihub.agnes-ai.com/v1` | Agnes AI endpoint |
| `AGNES_MODEL` | No | `agnes-2.5-flash` | Agnes model name |
| `OLLAMA_BASE_URL` | No | `http://localhost:11434` | Local Ollama server URL |

---

## Usage

1. Launch the app (`uv run streamlit run app.py` or `launch.cmd`) and open `http://localhost:8521`.
2. Enter your research question and select a **Depth** (`Quick`, `Standard`, or `Deep`), a **Local Ollama Model**, and a **Reasoning Model**.
3. Optionally upload a reference PDF document.
4. Click **Start Research** and follow the live LangGraph agent execution feed.
5. Inspect the **Plan**, **Sources** (with credibility KPIs & breakdown chart), **Critic Feedback**, and **Final Report** tabs, export as **Markdown** or **PDF**, or ask follow-up questions.

---

## Configuration Options

Editable in `config.py` or via environment variables:

- `AVAILABLE_LOCAL_MODELS`: Ollama models exposed in the UI (`llama3.1:8b`, `qwen2.5:7b`)
- `DEPTH_PRESETS`: Sub-question count, sources per sub-question, `max_revisions`, and `max_steps` per preset
- `MIN_TRUST_SCORE`: Minimum score threshold (`3.0` default) to include a source in the final report
- `REASONING_TIMEOUT_SECONDS` (`60`) / `OLLAMA_TIMEOUT_SECONDS` (`90`)

---

## Documentation

| Document | Purpose |
|---|---|
| [ARCHITECTURE.md](ARCHITECTURE.md) | Technical deep-dive into LangGraph wiring, reducers, and design decisions |
| [USAGE.md](USAGE.md) | Step-by-step usage guide & troubleshooting table |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Development setup and contribution guidelines |
| [SECURITY.md](SECURITY.md) | Security scope and vulnerability reporting |
| [SUPPORT.md](SUPPORT.md) | Support expectations and issue guidelines |
| [DISCLAIMER.md](DISCLAIMER.md) | Data responsibility and no-warranty terms |

---

## License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

Copyright (c) 2026 **Oussama Mejri (ENICarthage)**

---

## Author

**Oussama Mejri**  
Engineering Student at **ENICarthage** (*École Nationale d'Ingénieurs de Carthage*)  
- GitHub: [@oussama-mejri007](https://github.com/oussama-mejri007)  
- Email: [mejri3954@gmail.com](mailto:mejri3954@gmail.com)

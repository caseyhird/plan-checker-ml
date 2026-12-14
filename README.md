# plan-checker-ml

ML and API backend for **Stream**, an MVP that used LLMs to review building-plan PDFs against zoning and planning requirements (San Francisco Planning Code and related experiments). Built late 2024.

A longer write-up of the technical lessons is here: [Lessons from using AI to analyze building plans](https://www.caseyhird.com/blog/ai-analyze-building-plans). A product demo site is still at [try-stream.com](https://www.try-stream.com/). A separate SvelteKit web app (`plan-checker-web`) talked to this API for projects, checklists, and PDF review.

## Status

This did not become a launched product. The interesting engineering was (1) extracting facts from plan PDFs and (2) navigating large zoning codes. The **API that shipped** uses checklist templates stored in Supabase plus plan extraction. **Zoning-code retrieval** (tree navigation, RAG, graph embeddings) lived as experiments in this repo and was not wired into the production endpoint.

## System

Given a project (address, description, plan PDF) and a checklist template, the service writes a compliance answer for each checklist item: applicability, status, reasoning, and recommendation.

The live path does **not** look up the municipal code itself. Requirement text already lives on each template item in Supabase. The code-navigation work from the blog is the experimental half of this repository.

```mermaid
sequenceDiagram
    participant Client as Web_or_API_client
    participant API as server.py
    participant DB as Supabase
    participant Decide as DecisionAgent
    participant Extract as ExtractionAgent

    Client->>API: POST /analyze-project
    API->>DB: project, template, items
    loop each checklist item
        API->>Decide: applicable to this project?
        alt applicable
            API->>Extract: text_review of the plan PDF
            API->>Decide: final status, reasoning, recommendation
        end
        API->>DB: update answer row
    end
```

**Supabase tables** this service uses:

| Table | Role |
|-------|------|
| `projects` | Address, description, plan file URLs |
| `plan_analysis_templates` | Named checklists |
| `plan_analysis_template_items` | Per-item requirement (`content`) and plan question (`question`) |
| `plan_analysis_template_item_answers` | Written results per project + item |

### Production path

| Path | Role |
|------|------|
| [`server.py`](server.py) | FastAPI: `POST /analyze-project`, stub `POST /stream-chat` |
| [`server_tasks.py`](server_tasks.py) | Background loop over template items |
| [`decision_agent.py`](decision_agent.py) | Claude: applicability, then final compliance decision |
| [`extraction_agent/`](extraction_agent/) | PDF page walk; API uses `text_review` only |
| [`extraction_agent/vision_agent.py`](extraction_agent/vision_agent.py) | Multimodal page review used by `full_review` in evals |
| [`db/supabase_client.py`](db/supabase_client.py) | Models + CRUD |
| [`models/chat_model.py`](models/chat_model.py) | Anthropic (and other) chat wrappers |

## Repository map

### Experiments (not called by the server)

These match the approaches in the [blog post](https://www.caseyhird.com/blog/ai-analyze-building-plans). Treat them as a research trail, not dead product code.

| Path | What it explores |
|------|------------------|
| [`agent_approach/`](agent_approach/) | Strongest code-side approach: SF Planning Code as a section tree (GraphML), Chroma embeddings for search, graph traversal, optional GeoJSON zoning lookup. Aligns with tree navigation + RAG in the write-up. |
| [`knowledge_graph/`](knowledge_graph/) | Earlier graph index of the code and embedding-guided walk over nodes. Related to neighborhood / graph embedding ideas in the write-up. |
| [`hardcode_approach/`](hardcode_approach/) | Hand-written evaluators for a few residential districts, with geo + plan field retrieval. |
| [`experimental/code_script.py`](experimental/code_script.py) | Attempt to turn Redwood City zoning into an explicit decision tree (the approach the blog notes did not work well). |
| [`codes/`](codes/) | SF Planning Code exports (HTML/TXT/JSON/GraphML) and related artifacts used to build trees and indexes. |
| [`plans/`](plans/) | Sample plan PDFs for tests and evals. |

### How this maps to the blog

- **Zoning code too large for one prompt** → tree + tools in `agent_approach/`, graph work in `knowledge_graph/`.
- **RAG over sections** → Chroma vector store build under `agent_approach/preprocess/`.
- **PDF text first** → `extraction_agent/` text path (what the API runs).
- **OCR / page images / one page at a time, then aggregate** → vision path and `full_review` in `extraction_agent/` (evals; not on the API path).

## Run it

Python 3.12 recommended. Install and run from the **repo root** (imports are flat: `from db...`, `from decision_agent...`).

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# .env with the variables below
uvicorn server:app --host 0.0.0.0 --port 8000
# or: python server.py   # binds 0.0.0.0:80; reload when MODE=development
```

**Environment variables (production path):**

| Variable | Purpose |
|----------|---------|
| `SUPABASE_URL` | Supabase project URL |
| `SUPABASE_SECRET_KEY` | Server-side Supabase key |
| `ANTHROPIC_API_KEY` | Claude for decision + extraction |
| `MODE` | Set to `development` for uvicorn reload when using `python server.py` |

`POST /analyze-project` expects `{ "project_id": "...", "template_id": "..." }`. Omitting `template_id` raises `NotImplementedError` (no default-template lookup).

**Also used by experiments** (not required to start the API): `OPENAI_API_KEY`, `GOOGLE_MAPS_API_KEY`, `GOOGLE_API_KEY`, `GOOGLE_SEARCH_ENGINE_ID`.

## What is unfinished (on purpose)

This is an MVP snapshot, not a polished library:

- `POST /stream-chat` is a stub (timed fake chunks), not a real model stream.
- The API calls `text_review` only; vision / `full_review` is for evals.
- Composite template items are not handled.
- Several experiment/test scripts have stale imports and are not a green CI suite.
- CORS and background-task wiring still have local-demo TODOs in `server.py`.

## Data in the repo

- **`plans/`** — sample plan PDFs (~159MB). Evaluation fixtures, not application source.
- **`codes/`** — SF Planning Code exports and a GraphML tree used by experiments. Large embedder GraphML outputs under `codes/` are gitignored.
- **`chroma_db/`** — gitignored; rebuild via `agent_approach/preprocess/` if you need the agent experiments.

Clone size is large mainly because plan PDFs and code corpora are in git history. That is intentional evaluation data for the experiments above.

# Topic Tracking Agent

An AI agent built with [Google ADK](https://google.github.io/adk-docs/) and Gemini that researches any topic you provide, searches the web for recent news and developments, and returns a structured summary report.

## Architecture

The agent is a multi-agent pipeline composed of four components:

```mermaid
flowchart TD
  UI([User Input: topic]) --> G

  subgraph G["greeter agent"]
    G1[Welcome user]
    G2[save_topic_to_state]
    G1 --> G2
  end

  G --> TT

  subgraph TT["topic_tracker"]
    subgraph R["researcher agent"]
      R1["google_search: query 1"]
      R2["google_search: query 2"]
      R3["google_search: query 3"]
      R1 --> R2 --> R3
    end

    subgraph S["summarizer agent"]
      S1[Read researcher output]
      S2[Produce structured report]
      S1 --> S2
    end

    R --> S
  end

  S2 --> OUT

  OUT["📄 Markdown Report<br/>─────────────────<br/>• Key Developments<br/>• Recent Activity<br/>• Summary<br/>• Sources"]

  LLM["⚡ Gemini 2.5 Flash<br/>Powers all agents"]
  CLOUD["☁️ Google Cloud Run<br/>Deployment target"]

  LLM -.->|LLM backend| G
  LLM -.->|LLM backend| TT
  CLOUD -.->|hosts| TT

  style G fill:#e8f4fd,stroke:#4285f4
  style TT fill:#fef9e7,stroke:#fbbc04
  style R fill:#fff3e0,stroke:#ff9800
  style S fill:#f3e5f5,stroke:#9c27b0
  style OUT fill:#e8f5e9,stroke:#34a853
  style LLM fill:#fce8e6,stroke:#ea4335
  style CLOUD fill:#e8f0fe,stroke:#4285f4
```

| Agent | Role |
|---|---|
| **greeter** | Entry point. Welcomes the user, collects the topic, saves it to shared state, then hands off to `topic_tracker`. |
| **topic_tracker** | `SequentialAgent` that runs `researcher` then `summarizer` in order. |
| **researcher** | Runs 2–3 `google_search` calls with varied phrasings to find recent news, events, and developments. |
| **summarizer** | Reads the researcher's findings and produces a structured Markdown report. |

All agents use **Gemini 2.5 Flash** (`gemini-2.5-flash`).

## Output Format

The summarizer produces a report in this structure:

```
## Topic: <topic>

### Key Developments
- ...

### Recent Activity
- ...

### Summary
2–3 sentence overview.

### Sources
- ...
```

## Prerequisites

- Python 3.9+
- A Google API key with access to the **Gemini API** and **Google Search** (via ADK)
- [Google ADK](https://google.github.io/adk-docs/) (`google-adk >= 0.3.0`)

## Setup

**1. Clone the repo**

```bash
git clone <repo-url>
cd topic_tracking
```

**2. Create and activate a virtual environment**

```bash
python -m venv .venv
source .venv/bin/activate      # macOS/Linux
# .venv\Scripts\activate       # Windows
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Configure your API key**

Create a `.env` file in the project root:

```bash
echo "GOOGLE_API_KEY=your-key-here" > .env
```

You can obtain a key from [Google AI Studio](https://aistudio.google.com/app/apikey).

## Running Locally

**Interactive CLI (recommended for development)**

```bash
adk run topic_tracking
```

The agent will greet you and prompt for a topic. Type any topic to begin.

**HTTP API server**

```bash
adk api_server topic_tracking
```

Then send a POST request:

```bash
curl -X POST http://localhost:8000/run \
  -H "Content-Type: application/json" \
  -d '{"message": "AI agents"}'
```

**Web UI (ADK Dev UI)**

```bash
adk web
```

Open `http://localhost:8000` in your browser and select `topic_tracking`.

## Example Session

```
Agent: Welcome to Topic Tracker! Enter any topic and I'll search the web for
       the latest news and produce a structured summary. What topic would you
       like to track?

You:   SpaceX

Agent: ## Topic: SpaceX

       ### Key Developments
       - Starship Flight 9 targeting launch in April 2026 ...
       ...
```

## Project Structure

```
topic_tracking/
├── topic_tracking/
│   ├── __init__.py       # Package entry point (imports agent module)
│   └── agent.py          # All agent definitions; root_agent is the ADK entry point
├── requirements.txt
├── .env                  # Not committed — holds GOOGLE_API_KEY
└── README.md
```

## Deploying to Cloud Run

```bash
adk deploy cloud_run \
  --project=<PROJECT_ID> \
  --region=us-central1 \
  --app_name=topic_tracking \
  --env_vars GOOGLE_API_KEY=<YOUR_KEY>
```

The service is deployed at:

**https://topic-tracker-467390564182.europe-west1.run.app**

Call it the same way as the local API server:

```bash
curl -X POST https://topic-tracker-467390564182.europe-west1.run.app/run \
  -H "Content-Type: application/json" \
  -d '{"message": "AI agents"}'
```

## Updating the Agent

| What to change | Where |
|---|---|
| Switch Gemini model | Change `MODEL` constant in `agent.py` |
| Adjust search behavior | Edit `researcher` instruction in `agent.py` |
| Change report format | Edit `summarizer` instruction in `agent.py` |
| Add tools or new agents | Add to `agent.py`, wire into the pipeline via `sub_agents` or `tools` |
| Add dependencies | `pip install <pkg>` then `pip freeze > requirements.txt` (or add manually) |

## Troubleshooting

| Error | Fix |
|---|---|
| `GOOGLE_API_KEY not set` | Ensure `.env` exists in the project root with a valid key |
| `google_search` returns no results | Check that your API key has Google Search enabled in ADK |
| `Module not found: google.adk` | Run `pip install -r requirements.txt` inside the active venv |
| ADK version mismatch | `pip install --upgrade google-adk` |



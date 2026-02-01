# Research Assistant ADK

A multi-agent research assistant built with **Google ADK** (Agent Development Kit) and **Opik** observability.

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    ROOT AGENT (Coordinator)                  │
│                    research_coordinator                      │
└─────────────────────────────┬───────────────────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        │                     │                     │
        ▼                     ▼                     ▼
┌───────────────┐   ┌─────────────────┐   ┌───────────────┐
│Research Agent │   │  Analyst Agent  │   │  Writer Agent │
│ google_search │   │ analyze_text    │   │create_outline │
│ save_notes    │   │                 │   │format_markdown│
└───────────────┘   └─────────────────┘   └───────────────┘
        │                     │                     │
        └─────────────────────┼─────────────────────┘
                              │
                              ▼
                    ┌─────────────────┐
                    │Fact Checker     │
                    │ google_search   │
                    └─────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    CONTENT PIPELINE                          │
│     (Sequential: Research → Analysis → Writing → Verify)     │
└─────────────────────────────────────────────────────────────┘
```

## 🚀 Quick Start

### 1. Prerequisites

- Python 3.10+
- Google AI API key ([Get one here](https://aistudio.google.com/apikey))
- Opik API key ([Sign up at Comet](https://www.comet.com/signup))

### 2. Installation

```bash
# Navigate to the project
cd /Users/praveen/Projects/learning/comet-opik-learning

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -e .
```

### 3. Configuration

Copy the example environment file and add your API keys:

```bash
cp .env.example .env
```

Edit `.env` with your credentials:

```env
# Google AI API Key
GOOGLE_API_KEY=your-google-api-key-here

# Opik Configuration
OPIK_API_KEY=your-opik-api-key-here
OPIK_WORKSPACE=your-workspace-name
OPIK_PROJECT_NAME=research-assistant-adk

# Model Configuration
MODEL_NAME=gemini-2.0-flash
```

### 4. Run Examples

**Simple Agent (Recommended Start):**
```bash
python examples/simple_agent.py
```
This demonstrates basic Gemini integration with Opik tracing.

**ADK Agent:**
```bash
python examples/adk_agent.py
```
This shows Google ADK's LlmAgent with Opik observability.

**Multi-Agent Research (Requires Paid API):**
```bash
python examples/run_agent.py
```
Note: The multi-agent examples with tool calling require a paid Google AI API tier.

**Interactive Chat:**
```bash
python examples/interactive_chat.py
```

**Content Pipeline:**
```bash
python examples/content_pipeline.py
```

## 📊 Viewing Traces in Opik

After running any example, view your traces at:
```
https://www.comet.com/opik/<your-workspace>/<your-project>
```

You'll see:
- Complete trace hierarchy
- Agent interactions and delegations
- Tool calls and responses
- Token usage and latency metrics

## 🤖 Agent Types Demonstrated

| Agent | Type | Purpose |
|-------|------|---------|
| `research_coordinator` | LlmAgent | Orchestrates all sub-agents |
| `research_agent` | LlmAgent | Web search and information gathering |
| `analyst_agent` | LlmAgent | Data analysis and insights |
| `writer_agent` | LlmAgent | Content creation |
| `fact_checker_agent` | LlmAgent | Verification |
| `content_pipeline` | SequentialAgent | End-to-end content workflow |

## 🔧 Tools Available

- `google_search` - Web search capability
- `save_research_notes` - Save research findings
- `create_outline` - Create content outlines
- `analyze_text_sentiment` - Text analysis
- `format_as_markdown` - Markdown formatting

## 📁 Project Structure

```
comet-opik-learning/
├── research_assistant/
│   ├── __init__.py
│   ├── agent.py          # Root agent definition
│   ├── config.py         # Configuration
│   ├── prompts.py        # Agent prompts
│   ├── sub_agents.py     # Sub-agent definitions
│   ├── tools.py          # Custom tools
│   └── tracing.py        # Opik integration
├── examples/
│   ├── run_agent.py      # Basic example
│   ├── interactive_chat.py # Interactive mode
│   └── content_pipeline.py # Pipeline demo
├── .env.example
├── .gitignore
├── pyproject.toml
└── README.md
```

## 📚 Learn More

- [Google ADK Documentation](https://google.github.io/adk-docs/)
- [Opik Documentation](https://www.comet.com/docs/opik/)
- [ADK Samples Repository](https://github.com/google/adk-samples)

## 📝 License

Apache 2.0

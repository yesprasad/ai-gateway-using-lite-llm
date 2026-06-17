# Simple LiteLLM Proxy — AI Gateway

A FastAPI application that sits in front of a LiteLLM proxy to demonstrate the AI Gateway pattern: your application talks to one stable interface, while the actual model underneath can be swapped without touching application code.

---

## Why do you need an AI Gateway?

When you build applications on top of LLMs, you are making a direct dependency on a specific provider — OpenAI, Anthropic, Ollama, etc. That creates real problems:

- **Vendor lock-in**: Switching from GPT-4 to Claude means rewriting API calls, authentication, payload shapes, and error handling across your codebase.
- **No central control**: Without a gateway, every service that calls an LLM has its own credentials, its own retry logic, and its own idea of which model to use. There is no single place to enforce rate limits, log usage, or rotate keys.
- **Compliance and auditability**: In regulated domains (healthcare, finance, legal), every prompt and response may need to be logged and audited. That is hard to retrofit if each service calls a provider directly.

An AI Gateway solves this by giving your application one stable endpoint. The gateway handles routing, model selection, credentials, and observability. Your app just asks a question and gets an answer.

---

## Why LiteLLM?

[LiteLLM](https://docs.litellm.ai) is an open-source proxy that translates any LLM provider's API into the OpenAI-compatible format. You configure it once with a `config.yaml` and it handles:

- **100+ model providers** (OpenAI, Anthropic, Gemini, Ollama, Azure, Bedrock, and more) through a single `/v1/chat/completions` endpoint
- **Model aliasing**: your app calls `regulated-model`, LiteLLM decides what that actually maps to — today Ollama locally, tomorrow Claude in production
- **Built-in load balancing, retries, and fallbacks** across multiple models
- **Usage tracking and spend limits** per API key

The key insight: your application never hardcodes `gpt-4o` or `claude-sonnet`. It calls an alias. Swapping the real model is a one-line config change with zero application code changes.

---

## How this project works

```
curl /ask
    │
    ▼
FastAPI App (port 7000)
app/api/ask_api.py
    │  validates request, calls gateway layer
    ▼
gateway/llm_client.py
    │  builds OpenAI-compatible payload, sends to LiteLLM
    ▼
LiteLLM Proxy (port 4000)
litellm/config.yaml
    │  resolves alias "regulated-model" → ollama_chat/qwen2.5:7b
    ▼
Ollama (port 11434)
    │  runs the model locally
    ▼
answer flows back up the chain
```

### Key design decisions

- **The app never knows what model it's talking to.** `MODEL_ALIAS` in `.env` is just a name. LiteLLM owns the mapping to the real model. Changing the model requires no app code change.
- **The gateway layer (`llm_client.py`) is the only place that knows about LiteLLM.** If you ever replace LiteLLM with another proxy, you change one file.
- **Config is environment-driven.** `app/core/config.py` uses Pydantic Settings to load from `.env`, making the app portable across local, staging, and production with no code changes.

---

## Project structure

```
simple-litellm-proxy/
├── app/
│   ├── main.py              # FastAPI app, router registration
│   ├── core/config.py       # Environment config (Pydantic Settings)
│   └── api/
│       ├── ask_api.py       # POST /ask endpoint
│       └── health_api.py    # GET /health endpoint
├── gateway/
│   └── llm_client.py        # Calls LiteLLM proxy, returns answer
├── litellm/
│   └── config.yaml          # LiteLLM model aliases and routing
├── env.example              # Required environment variables
└── pyproject.toml
```

---

## Running locally

**Prerequisites**: Python 3.12+, [uv](https://docs.astral.sh/uv/), [Ollama](https://ollama.com)

**1. Pull the model**
```bash
ollama pull qwen2.5:7b
```

**2. Start LiteLLM proxy**
```bash
litellm --config litellm/config.yaml
```

**3. Set up environment**
```bash
cp env.example .env
# Fill in MODEL_ALIAS, LITELLM_PROXY_BASE, APP_NAME
```

**4. Start the FastAPI app**
```bash
uv run uvicorn app.main:app --host 0.0.0.0 --port 7000 --reload
```

**5. Ask a question**
```bash
curl -X POST http://localhost:7000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "What is a deductible in health insurance?"}'
```

**Response**
```json
{
  "success": true,
  "answer": "A deductible is the amount you pay out-of-pocket before your insurance begins to cover costs...",
  "model_alias": "regulated-model",
  "domain": null
}
```

---

## Swapping the model

To point the app at a different model — say Claude instead of Ollama — you only change `litellm/config.yaml`:

```yaml
model_list:
  - model_name: "regulated-model"
    litellm_params:
      model: "claude-sonnet-4-6"
      api_key: "your-anthropic-key"
```

No application code changes. This is the value of the gateway pattern.

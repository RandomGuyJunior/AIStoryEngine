# AI Story Engine

Python/JSON observer-only narrative engine. Version 0.2.0 development preview. No OpenAI inference API or API key needed.

## Private local test

Install Python 3.11+, clone this repository, then run:

```sh
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install .
python -m unittest discover -s tests -v
python -m story_engine.server
```

Local MCP endpoint: http://127.0.0.1:8787/mcp. Use OpenAI's Secure MCP Tunnel to connect the local server privately, following https://developers.openai.com/plugins/deploy/connect-chatgpt . In ChatGPT Plugins choose Add custom MCP server, connect, create and install the personal plugin. Do not expose this unauthenticated single-user server publicly.

Test prompt: "Start a demo campaign, observe the scene, and let me attack the creature. Resolve through the engine before narrating." Save the campaign identifier to resume after restarting the server.

## What works in this preview

SQLite campaign persistence, atomic event transactions, version checks, replay protection, hidden threshold triggers, observer-only projections and MCP tools for a synthetic demo. No canonical system is playable yet. The JavaScript prototype is superseded by Python.

## Remaining work

Canonical system adapters, independent NPC/encounter logic, perception and knowledge ledgers, user-only player panel and campaign selection, authorization, official conversation-panel extension, end-to-end ChatGPT testing and distribution. The upstream Torben and Mad Science engines require author/narrator confirmation for certain outcomes. Never fill these gaps by silently inventing mechanics. Original project packages remain private and are not committed here.

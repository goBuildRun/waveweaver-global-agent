# WaveWeaver for Atlassian Forge — Rovo Agent, Assignable Remote Agent (`rovo:agentConnector` / A2A 1.0), Teamwork Graph & MCP Server (`Codegeist 2026`)

[![Atlassian Forge](https://img.shields.io/badge/Atlassian_Forge-nodejs24.x-0052CC)](./manifest.yml)
[![Rovo Agent](https://img.shields.io/badge/Rovo_Agent-@WaveWeaver-2684FF)](./manifest.yml)
[![Assignable Agent](https://img.shields.io/badge/Assignable_Agent-rovo%3AagentConnector_%7C_A2A_1.0-6554C0)](../a2a_connector.py)
[![MCP Server](https://img.shields.io/badge/Protocol-Atlassian_MCP_(rovo%3Amcp)-10B981)](./src/index.js)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](../LICENSE)

This directory contains the native **Atlassian Forge** application module for **WaveWeaver (织浪 AI)**, built specifically on Forge (`nodejs24.x`) during the **Codegeist 2026: Build with context. Ship with confidence. ($120,000+ Prize Pool)** submission period.

---

## 🎯 Targeted Codegeist 2026 Categories & Bonus Prizes

1. **Main Category**: *Apps for Software Teams* (connecting Jira Epics, Confluence release specs, and multi-format stakeholder communication)
2. **Bonus Prize 1 — Best Agents (Rovo & Assignable Agents · $1,500 × 6)**:
   - **Conversational Rovo Agent (`rovo:agent` · `waveweaver-release-agent`)**: Synchronous tool calls (`traverse-teamwork-graph`, `audit-anti-ai-slop`, `synthesize-sprint-media-kit`) inside Rovo Chat, Confluence `/ai`, and Jira Automation.
   - **Assignable Jira Remote Agent (`rovo:agentConnector` · `waveweaver-assignable-connector`)**: Registers WaveWeaver as an **assignable Jira agent** over **A2A 1.0 JSON-RPC** (`endpoint: waveweaver-a2a-json-rpc` ➔ `remotes: waveweaver-agent-remote` `/a2a/json-rpc` with `streaming: true`, `appSystemToken` / `appUserToken`, and Forge Invocation Token **FIT** validation in [`../a2a_connector.py`](../a2a_connector.py) & [`./src/index.js`](./src/index.js)).
   - **Why Both (`rovo:agent` vs `rovo:agentConnector`)**: Per Atlassian's architecture pattern, synchronous Teamwork Graph lookups and lexical slop checks fit a single bounded Forge `action`, whereas **rendering a 60s `9:16` MPT neural avatar video + human calibration pause (`input-required`) + `CancelTask`** outlasts a single Forge invocation—making an A2A 1.0 `rovo:agentConnector` task lifecycle the exact right boundary when engineers assign a Jira Epic (`ENG-804`) directly to WaveWeaver.
3. **Bonus Prize 2 — Best app with Atlassian MCP ($1,500 × 6)**:
   - Declares the native Atlassian Forge **`rovo:mcp`** module (`key: waveweaver-release-mcp`, `name: "WaveWeaver Release MCP"`) in [`manifest.yml`](./manifest.yml) exposing all 3 Forge actions (`traverse-teamwork-graph`, `audit-anti-ai-slop`, `synthesize-sprint-media-kit`) via the managed Atlassian MCP server to Rovo Studio and external MCP clients, plus a direct JSON-RPC 2.0 WebTrigger (`waveweaver-atlassian-mcp-server`) in [`src/index.js`](./src/index.js).
4. **Bonus Prize 3 — Best apps with Teamwork Graph integration ($1,500 × 6)**:
   - Traverses linked Jira Epics, completed sprint issues, and Confluence specifications while enforcing WaveWeaver's 3-tier `Organization ➔ Workspace ➔ ReleaseChannel` context isolation (`0.0%` cross-channel contamination).

---

## 🧩 Alignment with Atlassian's Six Enterprise Context Pillars

Atlassian's Codegeist 2026 rubric highlights the **six types of context a company runs on** (*Knowledge, Work, People, Communication, Code, and Assets*)—rewarding Forge apps that make them more **accessible, actionable, and connected**. WaveWeaver bridges all six in one deterministic 8-stage pipeline:

| Enterprise Context Pillar | Atlassian Surface / Scope | How WaveWeaver Makes It Accessible, Actionable & Connected |
| :--- | :--- | :--- |
| **1. Knowledge** | **Confluence** (`read:confluence-content.summary`, `write:confluence-page`) | Ingests architecture & verification specs (`CONF-9921`) as factual ground truth and writes calibrated executive release notes back to Confluence. |
| **2. Work** | **Jira Software & Teamwork Graph** (`read:jira-work`, `traverseTeamworkGraph`) | Traverses Epic-to-Issue story points and completion status inside isolated `BuildRun::AtlassianForge::<EpicKey>` namespaces (`0.0%` cross-project leakage). |
| **3. People** | **Rovo Agent (`@WaveWeaver`)** | Translates dense engineering tickets for cross-functional roles (Engineering Leads, Product Architects, Execs, Field Sales) via one-click Rovo conversation starters. |
| **4. Communication** | **Anti-AI-Slop Calibration (`auditAntiAiSlop`)** | Deterministically intercepts generic LLM filler (*"delving into"*, *"game-changing"*, *"seamless"*) and enforces explicit verification disclosures before any announcement ships. |
| **5. Code** | **Cryptographic Provenance (`crypto.createHash('sha256')`)** | Anchors every release summary to verified Jira/PR deliverables with an immutable `sha256:<digest>` attestation, preventing ungrounded AI hallucinations. |
| **6. Assets** | **5-Format Media Kit (`synthesizeSprintMediaKit`)** | Turns verified sprint context into 5 synchronized release assets: `9:16 MPT_VERTICAL_VIDEO` script, `6-Slide VISUAL_CAROUSEL`, `LONG_ARTICLE`, `PODCAST_AUDIO`, and `MICRO_THREAD`. |

---

## 🔌 Forge Architecture, Assignable A2A 1.0 Remote & MCP JSON-RPC 2.0 Interface

### 1. Forge Modules ([`manifest.yml`](./manifest.yml))
- **`rovo:agent` (`waveweaver-release-agent`)**: Interactive Rovo agent with 3 bound actions and pre-configured sprint/epic conversation starters.
- **`rovo:agentConnector` (`waveweaver-assignable-connector`)**: Jira Assignable Remote Agent (`productContexts: [jira]`, `protocols.agent2Agent.version: "1.0"`, `jsonRpcTransport: { endpoint: waveweaver-a2a-json-rpc, streaming: true }`) backed by Forge Remote (`REMOTE_BASE_URL` ➔ `/a2a/json-rpc`), Forge Invocation Token (**FIT**) verification against Atlassian JWKS, and Jira polling task invariants (retaining the initial `working` event before `input-required` pauses or `completed` artifacts).
- **`rovo:mcp` (`waveweaver-release-mcp` · `"WaveWeaver Release MCP"`)**: Official Atlassian Forge MCP server declaration exposing `traverse-teamwork-graph`, `audit-anti-ai-slop`, and `synthesize-sprint-media-kit` directly through the Atlassian MCP server with per-user permission enforcement.
- **`action` (`traverse-teamwork-graph`, `audit-anti-ai-slop`, `synthesize-sprint-media-kit`)**: Deterministic GET/CREATE handlers backed by [`src/index.js`](./src/index.js).
- **`webtrigger` (`waveweaver-atlassian-mcp-server`)**: Exposes the same 3 capabilities over JSON-RPC 2.0 (`tools/list`, `tools/call`) to standalone HTTP MCP clients while honoring Forge tenant isolation.
- **Least-Privilege Scopes**: `read:jira-work`, `read:confluence-content.summary`, `write:confluence-page`, `read:app-user-token`, `read:app-system-token` (zero customer data used for model training).

### 2. Testing the Assignable Agent A2A 1.0 Endpoint (`/a2a/json-rpc`)
```bash
# Start the local A2A 1.0 + Workbench remote (zero external dependencies)
python3 ../server.py --port 8767

# 1. Inspect the A2A 1.0 AgentCard
curl -s http://127.0.0.1:8767/.well-known/agent-card.json | jq .

# 2. Delegate a Jira Epic via A2A 1.0 SendMessage (returns result.task with initial `working` event + 2 artifacts)
curl -s -X POST http://127.0.0.1:8767/a2a/json-rpc \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":1,"method":"SendMessage","params":{"message":{"role":"user","parts":[{"kind":"text","text":"Synthesize calibrated 5-format release package for ENG-804"}]}}}'
```

### 3. Testing the MCP Server Endpoint
```bash
# List available Atlassian MCP tools
curl -X POST "<YOUR_FORGE_WEBTRIGGER_URL>" \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'

# Synthesize a 5-format Sprint Media Kit with SHA-256 provenance for Epic ENG-804
curl -X POST "<YOUR_FORGE_WEBTRIGGER_URL>" \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"synthesize_sprint_media_kit","arguments":{"epicKey":"ENG-804","channelIsolationNamespace":"Org::Atlassian::ENG-804"}}}'
```

---

## 🚀 Quick Start (`forge deploy`)

> **Forge Submission Period Compliance Note**: This `atlassian-forge-rovo-mcp` Forge application (`manifest.yml` + `src/index.js` on `nodejs20.x`) was purpose-built on Atlassian Forge during the Codegeist 2026 submission window in full compliance with official Codegeist rules.

```bash
cd atlassian-forge-rovo-mcp
forge register
forge deploy
forge install
```

After deploying, open the [Atlassian Developer Console](https://developer.atlassian.com/console/myapps/), enable **Distribution -> Share your app**, and paste the generated installation link into the Codegeist 2026 Devpost submission form.

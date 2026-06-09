# Model Context Protocol: Advanced Topics

## Description

This project demonstrates the advanced features of the **Model Context Protocol (MCP)**, covering the technical implementation of MCP servers and clients. It explores how language models interact with external tools and data sources through standardized protocols, transports, and message formats.

The project implements:
- **Sampling** — Server-initiated LLM requests where the server asks the client to call Azure OpenAI on its behalf
- **Notifications & Progress** — Real-time logging (debug, info, warning, error) and progress reporting during tool execution
- **Roots** — File system access permissions using the roots model

## Features

### Add Function (with Notifications & Progress)
The `add` tool demonstrates MCP notifications by reporting step-by-step progress and log messages while performing a computation.

![Add Function](add_function.png)

### Summarize Function (with Sampling)
The `summarize` tool demonstrates MCP sampling — the server requests the client to call an LLM (Azure OpenAI) to generate a summary, without having direct access to the model itself.

![Summarize](summarize.png)

## Learning Objectives

- Implement MCP servers with tool functions, logging, and progress notifications
- Handle bidirectional communication between MCP clients and servers
- Configure file system access using the roots permission model
- Implement sampling callbacks to enable server-initiated LLM requests
- Work with both stdio and HTTP transports for local and remote deployments

## Prerequisites

- Python 3.13+
- Azure OpenAI resource with a deployed model
- Basic understanding of MCP servers and clients
- Familiarity with async programming patterns

## Setup

1. Install dependencies:
```bash
uv sync
```

2. Create a `.env` file with your Azure OpenAI credentials:
```
AZURE_OPENAI_API_KEY=your-api-key
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_DEPLOYMENT=gpt-4o
AZURE_OPENAI_API_VERSION=2024-12-01-preview
```

## Running the Project

```bash
uv run --python 3.13 client.py
```

### Available Commands

| Command | Description |
|---------|-------------|
| `add <a> <b>` | Add two numbers (with progress notifications) |
| `summarize <text>` | Summarize text via Azure OpenAI (sampling) |
| `quit` | Exit the application |

### Example Output

```
=== MCP Demo (Add + Summarize) ===
Available tools: ['add', 'summarize']

You> add 5 3
  [LOG] Received inputs: a=5, b=3
  [LOG] Preparing to add...
  [PROGRESS] 0.0/100.0 (0.0%)
  [LOG] Validating inputs...
  [PROGRESS] 25.0/100.0 (25.0%)
  [LOG] Performing addition...
  [PROGRESS] 50.0/100.0 (50.0%)
  [LOG] Computation complete: 5 + 3 = 8
  [PROGRESS] 75.0/100.0 (75.0%)
  [LOG] Returning result: 8
  [PROGRESS] 100.0/100.0 (100.0%)
  Result: 5 + 3 = 8
```

## Project Structure

```
├── client.py          # MCP client with Azure OpenAI integration
├── server.py          # MCP server with add and summarize tools
├── pyproject.toml     # Project dependencies and configuration
├── .env               # Azure OpenAI credentials (not committed)
└── README.md          # This file
```

## How It Works

```
Client                          Server                      Azure OpenAI
  │                               │                              │
  │── call_tool("summarize") ───► │                              │
  │                               │                              │
  │◄── create_message(text) ──────│  (sampling request)          │
  │                               │                              │
  │──────────────── chat completions request ──────────────────► │
  │◄─────────────── summary response ──────────────────────────  │
  │                               │                              │
  │── returns LLM response ─────► │                              │
  │                               │                              │
  │◄── final tool result ────────│                              │
```

## Contact

- **Email:** mariusc0023@gmail.com
- **GitHub:** [marius2347](https://github.com/marius2347)

# Open WebUI Agent Harness

A production-ready agent harness for [Open WebUI](https://github.com/open-webui/open-webui) that gives your models **isolated task workspaces**, **sandboxed command execution**, **semantic task search**, and a rich multi-language runtime.

## Architecture

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────────────┐
│  Open WebUI     │────▶│  agentToolset.py │────▶│  agent-executor (Flask) │
│  (Workspace     │     │  (Workspace Tool)│     │  + Docker socket        │
│   Tool)         │     └──────────────────┘     └───────────┬─────────────┘
└────────┬────────┘                                          │
         │                                                   ▼
         │                                          ephemeral containers
         │                                          (ephemeral-full:latest)
         ▼
┌─────────────────┐
│  Postgres +     │
│  pgvector       │
│  (task metadata │
│   + embeddings) │
└─────────────────┘
```

## Features

- **Isolated tasks** – each project gets its own folder (`task_<uuid>`)
- **Sandboxed execution** – commands run in ephemeral Docker containers (no network by default)
- **Multi-language runtime** – Python, Node, Go, Rust, Java, Ruby, PHP pre-installed
- **Semantic search** – find tasks by meaning using `all-MiniLM-L6-v2` + pgvector
- **Docker-in-Docker** – build and run custom images from inside a task
- **Fully configurable** via environment variables and Open WebUI Valves

## Quick Start

### 1. Clone & configure

```bash
git clone https://github.com/YOUR_USERNAME/open-webui-agent-harness.git
cd open-webui-agent-harness

cp .env.example .env
```

Edit the `.env` file and set `WORKSPACE_HOST_PATH` to an **absolute path** on your machine.

> **Important**: `WORKSPACE_HOST_PATH` must be an absolute path on the host. Relative paths will not work correctly with Docker volume mounts.

### 2. Build & start

```bash
# Build the fat ephemeral image (only needed once)
docker build -t ephemeral-full:latest -f executor/Dockerfile.ephemeral executor/

# Start everything
docker compose up -d --build
```

### 3. Install the Workspace Tool

1. Open Open WebUI → **Workspace → Tools**
2. Click **+** → Import the file `tools/agentToolset.py` (or paste its contents)
3. Save the tool
4. Assign it to the model(s) you want to use

### 4. (Optional) Load the Agent Knowledge Base

Import the markdown files from `docs/AgentKB/` into a Knowledge collection and attach it to your agent system prompt.

## Configuration

### Environment variables (`.env`)

| Variable              | Description                                      | Default     |
|-----------------------|--------------------------------------------------|-------------|
| `WORKSPACE_HOST_PATH` | Absolute path on the host for the shared workspace | *required* |
| `GITCONFIG_HOST_PATH` | Optional path to a `.gitconfig` to mount         | empty       |
| `POSTGRES_USER`       | Postgres user                                    | `agent`     |
| `POSTGRES_PASSWORD`   | Postgres password                                | `agentpass` |
| `POSTGRES_DB`         | Database name                                    | `agentdb`   |

### Open WebUI Tool Valves

After importing the tool you can override these in the UI:

- `db_url`
- `workspace_root` (usually `/workspace`)
- `executor_url` (usually `http://localhost:5000`)
- `default_image` (usually `ephemeral-full:latest`)

## Available Tools

| Tool                        | Description                                      |
|-----------------------------|--------------------------------------------------|
| `create_task`               | Create a new isolated task                       |
| `clone_task`                | Clone an existing task                           |
| `delete_task` / `bulk_delete_tasks` | Delete one or multiple tasks              |
| `write_file` / `read_file` / `list_files` | File operations inside a task         |
| `run_command`               | Run command in isolated container (no network)   |
| `run_with_network`          | Same but with network access                     |
| `build_docker_image`        | Build a Docker image from a task's Dockerfile    |
| `run_docker_container`      | Run a previously built image                     |
| `lookup_task`               | Find task by UUID, name or semantic similarity   |
| `search_files`              | Search across all tasks                          |
| `list_all_tasks`            | List every task                                  |
| `update_task_summary`       | Update summary + regenerate embedding            |
| `check_executor`            | Health check                                     |

## Security Notes

- The executor has access to the Docker socket. Treat the host as trusted.
- Ephemeral containers run as root inside the container (by design for convenience).
- Network is disabled by default (`run_command`). Use `run_with_network` only when needed.
- Never expose the executor port publicly.

## Development

```bash
# Rebuild just the executor
docker compose build executor && docker compose up -d executor

# View logs
docker compose logs -f executor
```

## License

MIT

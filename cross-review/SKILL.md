---
name: cross-review
description: Cross-review code changes with multiple AI agents. Select from Claude Code, Codex, Gemini CLI, or OpenCode to get diverse perspectives and cross-agent analysis.
version: 1.0.0
---

# Cross Review

Cross-review code changes by routing diffs through multiple AI agents, producing structured reports with cross-agent analysis.

## Supported Tools

- **Claude Code** — Anthropic's CLI agent (`claude -p`)
- **Codex** — OpenAI's CLI agent (`codex -q`)
- **Gemini CLI** — Google's Gemini CLI
- **OpenCode** — Terminal-based AI coding assistant

## Usage

### Detect available tools

```bash
python3 cross-review/scripts/detect_tools.py
python3 cross-review/scripts/detect_tools.py --json
```

### Run a review

```bash
# Single tool
python3 cross-review/scripts/run_review.py --tool claude --diff <patch-file>

# All available tools (combined report)
python3 cross-review/scripts/run_review.py --all --diff <patch-file> --output review.md
```

### Options

| Flag | Description | Default |
|------|-------------|---------|
| `--tool` | AI tool to use (`claude`, `codex`, `gemini`, `opencode`) | — |
| `--all` | Run with all available tools | `false` |
| `--diff` | Path to diff/patch file (required) | — |
| `--focus` | Comma-separated focus areas | `security,performance,logic,style` |
| `--output` | Output file path | stdout |
| `--context` | Path to a context file (README, architecture doc) | — |
| `--timeout` | Timeout per tool in seconds | `120` |
| `--json` | Output raw results as JSON | `false` |

### Focus Areas

`security`, `performance`, `logic`, `style`, `architecture`, `testing`, `accessibility`

## Output

Each review includes per-issue entries with severity (`critical` / `warning` / `suggestion`), file and line references, description, and suggested fix. Combined reports from `--all` include a cross-tool analysis section highlighting consensus and disagreements.

## Requirements

- Python 3 (stdlib only, no external dependencies)
- At least one supported AI CLI tool installed and on PATH

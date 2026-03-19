# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a collection of reusable AI agent skills. Each skill lives in its own top-level directory and follows a standard structure with `SKILL.md`, `scripts/`, and `references/`.

## Architecture

### ai-code-review

Runs automated code reviews using external AI CLI tools (Claude Code, Codex, Gemini CLI, OpenCode).

- **`scripts/detect_tools.py`** — Detects which AI CLI tools are installed. Run with `--json` for machine-readable output.
- **`scripts/run_review.py`** — Main entry point. Takes a diff file, builds a review prompt with configurable focus areas, invokes one or more AI tools, and produces a Markdown or JSON report.
- **`references/`** — Per-tool usage guides (claude.md, codex.md, gemini.md, opencode.md) with CLI flags and patterns.

The review pipeline: diff file → `build_review_prompt()` → tool-specific invocation via `run_tool()` → formatted output via `format_single_review()` or `format_combined_report()`.

Tools are invoked differently: Claude uses `-p` flag with stdin for diff; Codex uses `-q` with diff inlined in prompt; Gemini and OpenCode pipe the full prompt via stdin.

## Commands

```bash
# Detect available AI CLI tools
python3 ai-code-review/scripts/detect_tools.py
python3 ai-code-review/scripts/detect_tools.py --json

# Run review with a single tool
python3 ai-code-review/scripts/run_review.py --tool claude --diff <patch-file>

# Run review with all available tools
python3 ai-code-review/scripts/run_review.py --all --diff <patch-file> --output <output-file>

# Specify focus areas (default: security,performance,logic,style)
python3 ai-code-review/scripts/run_review.py --tool claude --diff <patch-file> --focus security,architecture

# Include project context
python3 ai-code-review/scripts/run_review.py --tool claude --diff <patch-file> --context README.md

# JSON output
python3 ai-code-review/scripts/run_review.py --tool claude --diff <patch-file> --json
```

## Conventions

- Scripts are Python 3 with no external dependencies (stdlib only).
- Each skill's `SKILL.md` serves as the skill manifest/description.
- Large diffs are truncated at 50,000 characters; context files at 10,000 characters.

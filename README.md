# Skills

A collection of reusable AI agent skills.

## Available Skills

### ai-code-review

Run automated code reviews using one or more AI CLI tools — Claude Code, OpenAI Codex, Gemini CLI, and OpenCode.

**Features:**

- Auto-detect which AI CLI tools are installed on your system
- Run reviews with a single tool or all available tools at once
- Configurable focus areas: security, performance, logic, style, architecture, testing, accessibility
- Combined multi-tool reports that surface high-confidence issues
- Structured output (Markdown or JSON) for CI integration

**Quick start:**

```bash
# Detect available tools
python3 ai-code-review/scripts/detect_tools.py

# Review a diff with Claude Code
git diff > /tmp/review.patch
python3 ai-code-review/scripts/run_review.py --tool claude --diff /tmp/review.patch

# Review with all available tools
python3 ai-code-review/scripts/run_review.py --all --diff /tmp/review.patch --output /tmp/review.md

# Focus on specific areas
python3 ai-code-review/scripts/run_review.py --tool claude --diff /tmp/review.patch --focus security,performance
```

See `ai-code-review/references/` for tool-specific usage guides.

## License

Apache License 2.0 — see [LICENSE](LICENSE) for details.

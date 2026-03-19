# OpenCode Review Reference

## Overview

OpenCode is a terminal-based AI coding assistant. It's primarily interactive, but can be used for review workflows.

## Review workflow

OpenCode works best when launched in the project directory:

```bash
cd /path/to/project

# Start opencode and ask for review
opencode

# Then in the interactive session:
# > Review the recent git changes. Focus on security and performance issues.
```

## Non-interactive usage

For scripted review, pipe input:

```bash
echo "Review this diff for issues:\n$(cat /tmp/review.patch)" | opencode
```

Or use the prompt flag if available:

```bash
opencode -p "Review the staged git changes for bugs and security issues"
```

## Using with the review script

```bash
python3 scripts/run_review.py --tool opencode --diff /tmp/review.patch --output /tmp/review.md
```

## Tips for OpenCode reviews

- OpenCode reads your project structure, so it has good context for understanding changes.
- It supports multiple LLM backends — configure it to use whichever model you prefer for review tasks.
- For best results, launch it in the project root so it can index the codebase.
- Check OpenCode's config for setting a default model suitable for review (larger models produce more thorough reviews).

## Useful patterns

**Review in project context:**
```bash
cd /path/to/project
opencode
# > What are the last 5 commits doing? Review them for any issues.
```

**Focused review:**
```bash
opencode
# > Review src/components/Auth.tsx. Is the permission check correct? Can it be bypassed?
```
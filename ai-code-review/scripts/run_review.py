#!/usr/bin/env python3
"""
Run AI code review using one or more external AI CLI tools.

Usage:
    python3 run_review.py --tool claude --diff /tmp/review.patch --output /tmp/review.md
    python3 run_review.py --all --diff /tmp/review.patch --output /tmp/combined.md
"""

import argparse
import shutil
import subprocess
import sys
import os
import json
from datetime import datetime
from pathlib import Path

# Review focus area descriptions
FOCUS_AREAS = {
    "security": "Security vulnerabilities (injection, auth bypass, data exposure, XSS, CSRF)",
    "performance": "Performance problems (N+1 queries, unnecessary re-renders, memory leaks, blocking calls)",
    "logic": "Logic errors (off-by-one, race conditions, null handling, edge cases)",
    "style": "Code style and consistency (naming, formatting, patterns used in the rest of the codebase)",
    "architecture": "Architectural concerns (coupling, separation of concerns, scalability, maintainability)",
    "testing": "Test coverage and quality (missing tests, flaky test patterns, untested edge cases)",
    "accessibility": "Accessibility issues (missing ARIA labels, keyboard navigation, screen reader support)",
}

# Tool-specific invocation configs
TOOL_CONFIGS = {
    "claude": {
        "command": "claude",
        "build_args": lambda prompt, diff_path: [
            "claude", "-p", prompt
        ],
        "input_mode": "stdin",  # pipe diff via stdin
    },
    "codex": {
        "command": "codex",
        "build_args": lambda prompt, diff_path: [
            "codex", "-q", prompt
        ],
        "input_mode": "inline",  # diff is embedded in prompt
    },
    "gemini": {
        "command": "gemini",
        "build_args": lambda prompt, diff_path: [
            "gemini"
        ],
        "input_mode": "stdin",  # pipe full prompt + diff via stdin
    },
    "opencode": {
        "command": "opencode",
        "build_args": lambda prompt, diff_path: [
            "opencode"
        ],
        "input_mode": "stdin",
    },
}


def build_review_prompt(diff_content: str, focus_areas: list[str], context: str = "") -> str:
    """Build the review prompt from diff and options."""
    focus_text = "\n".join(
        f"- **{area}**: {FOCUS_AREAS.get(area, area)}"
        for area in focus_areas
    )

    # Truncate very large diffs
    max_diff_chars = 50000
    if len(diff_content) > max_diff_chars:
        diff_content = diff_content[:max_diff_chars] + "\n\n... [diff truncated due to size] ..."

    context_section = ""
    if context:
        context_section = f"""## Project context
{context}

"""

    return f"""You are a senior code reviewer performing a thorough, specific review.

{context_section}## Diff to review
```diff
{diff_content}
```

## Review focus areas
{focus_text}

## Instructions
For each issue found, provide:
- **Severity**: critical / warning / suggestion
- **File**: filename and line number (from the diff headers)
- **Issue**: clear, specific description
- **Fix**: suggested fix or approach

At the end, provide:
- **Overall assessment**: 1-2 sentence summary
- **Confidence**: your confidence in this review (1-10)
- **Top 3 concerns**: the most important things to address

Be specific. Reference exact file names and line numbers from the diff. Do not give vague generic advice."""


def run_tool(tool: str, prompt: str, diff_content: str, diff_path: str, timeout: int = 120) -> dict:
    """Run a single AI tool and capture output."""
    if tool not in TOOL_CONFIGS:
        return {"tool": tool, "success": False, "error": f"Unknown tool: {tool}", "output": ""}

    config = TOOL_CONFIGS[tool]

    if not shutil.which(config["command"]):
        return {"tool": tool, "success": False, "error": f"{tool} not found in PATH", "output": ""}

    try:
        args = config["build_args"](prompt, diff_path)
        stdin_data = None

        if config["input_mode"] == "stdin":
            if tool == "claude":
                # Claude -p reads the prompt from args, diff from stdin
                stdin_data = diff_content
            else:
                # Other tools: pipe the full prompt + diff
                stdin_data = prompt
        # For "inline" mode, the prompt already contains the diff

        proc = subprocess.run(
            args,
            input=stdin_data,
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=os.getcwd(),
        )

        output = proc.stdout or ""
        if proc.returncode != 0 and proc.stderr:
            output += f"\n\n[stderr]: {proc.stderr[:500]}"

        return {
            "tool": tool,
            "success": proc.returncode == 0,
            "output": output.strip(),
            "error": None if proc.returncode == 0 else f"Exit code {proc.returncode}",
        }

    except subprocess.TimeoutExpired:
        return {"tool": tool, "success": False, "error": f"Timed out after {timeout}s", "output": ""}
    except Exception as e:
        return {"tool": tool, "success": False, "error": str(e), "output": ""}


def format_single_review(result: dict) -> str:
    """Format a single tool's review result as markdown."""
    header = f"## Review by {result['tool'].title()}"

    if not result["success"]:
        return f"{header}\n\n> ⚠️ Review failed: {result['error']}\n"

    return f"{header}\n\n{result['output']}\n"


def format_combined_report(results: list[dict], diff_stat: str) -> str:
    """Format multiple review results into a combined report."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")

    successful = [r for r in results if r["success"]]
    failed = [r for r in results if not r["success"]]

    report = f"""# AI Code Review Report
_Generated: {timestamp}_

## Summary
- **Tools used**: {', '.join(r['tool'] for r in successful)}
{f"- **Failed**: {', '.join(r['tool'] + ' (' + r['error'] + ')' for r in failed)}" if failed else ""}
- **Files changed**:
```
{diff_stat}
```

---

"""

    for result in results:
        report += format_single_review(result) + "\n---\n\n"

    if len(successful) > 1:
        report += """## Cross-tool analysis

> Compare the reviews above. Issues flagged by multiple tools are higher confidence.
> Disagreements between tools are worth investigating — they often reveal nuance.
"""

    return report


def main():
    parser = argparse.ArgumentParser(description="AI Code Review Runner")
    parser.add_argument("--tool", type=str, help="Which AI tool to use (claude, codex, gemini, opencode)")
    parser.add_argument("--all", action="store_true", help="Run with all available tools")
    parser.add_argument("--diff", type=str, required=True, help="Path to diff file")
    parser.add_argument("--focus", type=str, default="security,performance,logic,style",
                        help="Comma-separated focus areas")
    parser.add_argument("--output", type=str, help="Output file path (default: stdout)")
    parser.add_argument("--context", type=str, help="Path to context file (README, architecture doc)")
    parser.add_argument("--timeout", type=int, default=120, help="Timeout per tool in seconds")
    parser.add_argument("--json", action="store_true", help="Output results as JSON")

    args = parser.parse_args()

    if not args.tool and not args.all:
        parser.error("Specify --tool or --all")

    # Read diff
    diff_path = Path(args.diff)
    if not diff_path.exists():
        print(f"Error: diff file not found: {args.diff}", file=sys.stderr)
        sys.exit(1)

    diff_content = diff_path.read_text()
    if not diff_content.strip():
        print("Error: diff file is empty", file=sys.stderr)
        sys.exit(1)

    # Get diff stat
    try:
        diff_stat = subprocess.run(
            ["git", "diff", "--stat"], capture_output=True, text=True
        ).stdout.strip() or "(diff stat unavailable)"
    except Exception:
        diff_stat = "(diff stat unavailable)"

    # Read context if provided
    context = ""
    if args.context:
        ctx_path = Path(args.context)
        if ctx_path.exists():
            context = ctx_path.read_text()[:10000]  # Cap at 10k chars

    # Determine focus areas
    focus_areas = [f.strip() for f in args.focus.split(",")]

    # Build prompt
    prompt = build_review_prompt(diff_content, focus_areas, context)

    # Determine which tools to run
    if args.all:
        tools = [key for key, cfg in TOOL_CONFIGS.items() if shutil.which(cfg["command"])]
        if not tools:
            print("Error: no AI CLI tools found. Install at least one of: claude, codex, gemini, opencode",
                  file=sys.stderr)
            sys.exit(1)
        print(f"Running review with {len(tools)} tools: {', '.join(tools)}", file=sys.stderr)
    else:
        tools = [args.tool]

    # Run reviews
    results = []
    for tool in tools:
        print(f"  → Running {tool}...", file=sys.stderr)
        result = run_tool(tool, prompt, diff_content, str(diff_path), args.timeout)
        results.append(result)
        status = "✓" if result["success"] else f"✗ ({result['error']})"
        print(f"  {status} {tool}", file=sys.stderr)

    # Format output
    if args.json:
        output = json.dumps(results, indent=2)
    elif len(results) == 1:
        output = format_single_review(results[0])
    else:
        output = format_combined_report(results, diff_stat)

    # Write output
    if args.output:
        Path(args.output).write_text(output)
        print(f"\nReview saved to: {args.output}", file=sys.stderr)
    else:
        print(output)


if __name__ == "__main__":
    main()
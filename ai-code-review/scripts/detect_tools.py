#!/usr/bin/env python3
"""Detect which AI CLI tools are available on the system."""

import shutil
import subprocess
import json
import sys

TOOLS = {
    "claude": {
        "command": "claude",
        "name": "Claude Code",
        "version_flag": "--version",
        "description": "Anthropic's CLI agent. Supports -p for non-interactive prompts.",
    },
    "codex": {
        "command": "codex",
        "name": "OpenAI Codex CLI",
        "version_flag": "--version",
        "description": "OpenAI's CLI agent. Supports -q for quiet mode.",
    },
    "gemini": {
        "command": "gemini",
        "name": "Gemini CLI",
        "version_flag": "--version",
        "description": "Google's Gemini CLI tool.",
    },
    "opencode": {
        "command": "opencode",
        "name": "OpenCode",
        "version_flag": "--version",
        "description": "Terminal-based AI coding assistant.",
    },
}


def detect_tool(key: str, info: dict) -> dict:
    """Check if a tool is available and get its version."""
    path = shutil.which(info["command"])
    result = {
        "key": key,
        "name": info["name"],
        "available": path is not None,
        "path": path,
        "version": None,
        "description": info["description"],
    }

    if path and info.get("version_flag"):
        try:
            proc = subprocess.run(
                [info["command"], info["version_flag"]],
                capture_output=True,
                text=True,
                timeout=10,
            )
            version_output = (proc.stdout or proc.stderr).strip()
            # Take first line only
            if version_output:
                result["version"] = version_output.split("\n")[0][:100]
        except (subprocess.TimeoutExpired, FileNotFoundError, OSError):
            pass

    return result


def main():
    output_json = "--json" in sys.argv
    results = []

    for key, info in TOOLS.items():
        results.append(detect_tool(key, info))

    if output_json:
        print(json.dumps(results, indent=2))
        return

    available = [r for r in results if r["available"]]
    unavailable = [r for r in results if not r["available"]]

    print("=== AI Code Review Tool Detection ===\n")

    if available:
        print(f"Available ({len(available)}):")
        for r in available:
            version = f" ({r['version']})" if r["version"] else ""
            print(f"  ✓ {r['name']}{version}")
            print(f"    {r['description']}")
    else:
        print("No AI CLI tools detected.")

    if unavailable:
        print(f"\nNot found ({len(unavailable)}):")
        for r in unavailable:
            print(f"  ✗ {r['name']} — install to enable: {r['key']}")

    print(f"\n{len(available)}/{len(results)} tools available for code review.")


if __name__ == "__main__":
    main()
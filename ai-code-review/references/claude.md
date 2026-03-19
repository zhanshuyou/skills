# Claude Code Review Reference

## Non-interactive review

Claude Code's `-p` (print) flag runs a single prompt without entering interactive mode — perfect for automated review:

```bash
# Basic: pipe diff and ask for review
git diff | claude -p "Review this diff for bugs and security issues. Be specific with file names and line numbers."

# With system prompt for structured output
git diff | claude -p \
  --system "You are a senior code reviewer. Output findings as a markdown list with severity, file, and fix." \
  "Review this diff thoroughly."

# Review specific files in project context
claude -p "Review src/auth/permissions.ts for security vulnerabilities. Check if there are any ways to bypass the permission checks."
```

## Using with the review script

```bash
python3 scripts/run_review.py --tool claude --diff /tmp/review.patch --output /tmp/review.md
```

## Tips for Claude Code reviews

- Claude Code has access to the full project via its tools, so it can look up referenced files, check types, and understand broader context — use this by asking it to "also check the files that import the changed modules".
- For large diffs, ask it to focus on specific files or aspects rather than reviewing everything at once.
- Claude Code respects `CLAUDE.md` — if you have project conventions documented there, the review will follow them.
- Use `--allowedTools` to restrict what Claude can do (e.g., read-only review with no file edits):
  ```bash
  git diff | claude -p --allowedTools "View,Bash(git diff*)" "Review this diff."
  ```

## Useful patterns

**Review a PR branch:**
```bash
git diff main..feature-branch | claude -p "Review this feature branch diff. Focus on: correctness, security, test coverage."
```

**Review with project context:**
```bash
echo "Project: $(cat README.md | head -20)\n\nDiff:\n$(git diff)" | claude -p "Review this in the context of the project described above."
```

**Structured output for CI:**
```bash
git diff | claude -p "Review this diff. Output ONLY a JSON array of findings: [{severity, file, line, issue, fix}]. No other text." > /tmp/findings.json
```
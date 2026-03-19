# OpenAI Codex CLI Review Reference

## Non-interactive review

Codex CLI supports a quiet mode (`-q`) for scripted usage:

```bash
# Basic review
codex -q "Review this code diff for bugs and security issues: $(cat /tmp/review.patch)"

# With approval mode set to never modify
codex --approval-mode suggest -q "Review this diff, suggest improvements but do not modify any files: $(cat /tmp/review.patch)"
```

## Using with the review script

```bash
python3 scripts/run_review.py --tool codex --diff /tmp/review.patch --output /tmp/review.md
```

## Tips for Codex reviews

- Codex runs in a sandbox by default, so it won't accidentally modify your files during review.
- The `-q` (quiet) flag suppresses the interactive TUI and prints output directly — essential for scripted workflows.
- Codex has strong security analysis capabilities — it's particularly good at catching auth/authz issues and injection vulnerabilities.
- For large diffs, consider splitting them by file and running multiple review passes.
- Use `--model` to specify which OpenAI model to use for the review.

## Useful patterns

**Review with specific model:**
```bash
codex --model o3 -q "Review this diff for correctness: $(cat /tmp/review.patch)"
```

**File-scoped review:**
```bash
codex -q "Look at src/auth.ts and review the authentication logic for security issues."
```

**Review + suggest tests:**
```bash
codex -q "Review this diff and suggest unit tests that should be written: $(cat /tmp/review.patch)"
```
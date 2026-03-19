# Gemini CLI Review Reference

## Non-interactive review

Gemini CLI can accept piped input for non-interactive use:

```bash
# Basic review via pipe
cat /tmp/review.patch | gemini -p "You are a senior code reviewer. Review this diff for bugs, security issues, and architectural concerns."

# With specific model
cat /tmp/review.patch | gemini -p --model gemini-2.5-pro "Review this diff thoroughly."
```

## Using with the review script

```bash
python3 scripts/run_review.py --tool gemini --diff /tmp/review.patch --output /tmp/review.md
```

## Tips for Gemini CLI reviews

- Gemini has a very large context window, making it excellent for reviewing large diffs or including extensive project context.
- It's particularly strong at architectural-level analysis — how changes fit into the broader system design.
- Use `--model` to pick between Gemini Flash (faster, cheaper) and Gemini Pro (more thorough).
- Gemini can read files from the filesystem, so you can reference project files directly in your prompt.

## Useful patterns

**Large diff with project context:**
```bash
{
  echo "# Project context"
  cat README.md
  echo -e "\n# Architecture"
  cat docs/architecture.md
  echo -e "\n# Diff to review"
  cat /tmp/review.patch
} | gemini -p "Review this diff in the context of the project architecture. Focus on whether the changes are consistent with the existing patterns."
```

**Architectural review:**
```bash
cat /tmp/review.patch | gemini -p "Analyze this diff from an architectural perspective. Does it increase coupling? Does it follow separation of concerns? Are there scalability implications?"
```

**Review with sandbox:**
```bash
gemini -p --sandbox "Review the recent changes in this project. Run any tests if available and report issues." 
```
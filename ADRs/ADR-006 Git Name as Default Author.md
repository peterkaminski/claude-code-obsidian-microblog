# ADR-006: Git Name as Default Author

_AI generated in dialogue with humans. Not fully reviewed._

## Status

Accepted

## Context

Each microblog post needs an author name in its frontmatter. We need a way for Claude Code to determine the poster's name without asking every time.

Options considered:
- **Ask the user each time.** High friction, defeats the purpose.
- **Require manual configuration.** A setup step before first use — e.g., writing a config file. Adds friction and a failure mode.
- **Read from Git config.** Every participant has `git config user.name` set as part of their Git setup (required for committing). Claude Code can read this automatically.

## Decision

Use `git config user.name` as the default author name. No configuration needed — it just works on first use.

An optional override is available via the `author` field in `.claude/microblog-state.json`, for cases where someone's Git name doesn't match what they want displayed on posts.

## Consequences

- **Zero configuration.** Posting works immediately for anyone who has Git set up (which is everyone in this course).
- **Fallback available.** If someone's Git name is "jsmith" but they want "Jane Smith" on posts, they can set `author` in the state file.
- **Git name may be surprising.** Some people set their Git name to a username rather than a display name. The first time they post, Claude Code could mention what name it's using and offer to change it.

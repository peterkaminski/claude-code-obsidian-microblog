# ADR-005: Read State in `.claude/` Directory

_AI generated in dialogue with humans. Not fully reviewed._

## Status

Accepted

## Context

We need to store per-user "last read" state for the microblog so Claude Code can show only new posts. This state must be local (not in Git) since it's personal to each user.

Options considered:

| Location | Pros | Cons |
|---|---|---|
| `.obsidian/` | Already gitignored | Semantically wrong — not Obsidian config |
| `.claude/` | Claude Code's own directory; already partially gitignored | Need to add a gitignore entry for the state file |
| `.microblog/` | Semantically clean | Yet another hidden directory to create and gitignore |

## Decision

Store read state in `.claude/microblog-state.json`. This file is gitignored.

The state file also stores an optional `author` display name override (see [[ADR-006 Git Name as Default Author]]).

## Consequences

- **Reuses existing infrastructure.** The `.claude/` directory already exists on every participant's machine.
- **Semantically appropriate.** This is Claude Code state — Claude Code reads and writes it.
- **Requires gitignore entry.** `.claude/microblog-state.json` added to `.gitignore`.
- **Graceful cold start.** If the file doesn't exist (first-time user), Claude Code treats all posts as unread and creates the file after the first read.

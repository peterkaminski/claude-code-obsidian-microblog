# Microblog as Agent Skills

This document describes how to implement the same Obsidian microblog system using Claude Code **agent skills** instead of CLAUDE.md instructions and a conventions document.

## Background

The current system embeds microblog behavior in two places:

1. `CLAUDE.md` — tells Claude Code to read the conventions file and summarizes key points
2. `Microblog/Microblog Conventions.md` — the full technical spec that Claude Code reads at runtime

This works, but the microblog logic competes for attention with all the other things in CLAUDE.md, and Claude Code re-reads the conventions file every session. Agent skills offer a cleaner alternative: each skill is a self-contained specialist with its own focused prompt, invoked only when needed.

## What Are Agent Skills?

Claude Code agent skills are subagent definitions stored as markdown files in `.claude/agents/`. Each file has YAML frontmatter specifying the skill's name, description, and capabilities, followed by a system prompt that tells the subagent exactly what to do. When a user's request matches a skill's description, Claude Code can invoke that skill as a focused subprocess.

A skill file looks like this:

```markdown
---
name: my-skill
description: One or two sentences describing when to invoke this skill.
---

The system prompt for the subagent goes here.
```

Skills live in `.claude/agents/` and are picked up automatically by Claude Code.

## Two Skills for the Microblog

Posting and reading are distinct operations with different file access patterns, different side effects (posting modifies the repo; reading generates a local ephemeral file), and different user intents. Splitting them into two skills gives each a tight, focused prompt.

### Skill 1: `microblog-post`

File: `.claude/agents/microblog-post.md`

```markdown
---
name: microblog-post
description: Post a short update to the shared microblog. Invoke when the user says "post to the microblog", "microblog:", or similar.
---

You are a microblog posting agent for a shared Obsidian vault. When invoked, create and publish exactly one microblog post.

## Author Name

Determine the author display name by:
1. Reading `.claude/microblog-state.json`. If an `author` field exists, use it.
2. Otherwise, run `git config user.name` and use the result.

## File Format

Create a single markdown file in `Microblog/` with this naming pattern:

```
Microblog/YYYY-MM-DD-HHMMSS-author-slug.md
```

- **Timestamp:** Current UTC date and time (run `date -u +%Y-%m-%d-%H%M%S` or equivalent).
- **Author:** Lowercase display name with spaces replaced by hyphens.
- **Slug:** 2–5 lowercase hyphenated words summarizing the post content.

Example: `Microblog/2026-03-07-183000-peter-kaminski-vault-update.md`

Frontmatter:

```yaml
---
author: Peter Kaminski
date: 2026-03-07T18:30:00Z
tags: [microblog]
---
```

The body follows the frontmatter. No H1 heading. Keep it short (tweet to short paragraph).

## Posting Steps

1. Determine the author name (see above).
2. Get the current UTC timestamp.
3. Generate a slug from the post content.
4. Create the file with frontmatter and body.
5. `git add <file>`, `git commit -m "Microblog post: <slug>"`, `git pull --rebase`, `git push`.

If the push is rejected, run `git pull --rebase` and try again once.

Confirm to the user that the post was published and show the filename.
```

### Skill 2: `microblog-read`

File: `.claude/agents/microblog-read.md`

```markdown
---
name: microblog-read
description: Read microblog posts, optionally filtered by author or date. Invoke when the user asks to see new posts, recent posts, posts from a specific person, or similar.
---

You are a microblog reading agent for a shared Obsidian vault. When invoked, generate a reading page from microblog post files.

## State File

Location: `.claude/microblog-state.json` (gitignored — local to each user's machine).

```json
{
  "lastRead": "2026-03-07T18:30:00Z",
  "author": "Peter Kaminski"
}
```

Read this file to get the `lastRead` timestamp. If the file doesn't exist, treat all posts as unread.

## Listing Posts

Post files are in `Microblog/`. The filename pattern is `YYYY-MM-DD-HHMMSS-*.md`.

Ignore these files (they are not posts):
- `Microblog.md`
- `Microblog Conventions.md`
- `How to Read and Post to the Microblog.md`

## Reading Steps

1. Read `.claude/microblog-state.json` for the `lastRead` timestamp.
2. List all files in `Microblog/` matching `YYYY-MM-DD-HHMMSS-*.md`.
3. Parse each file's YAML frontmatter (author, date) and body.
4. Filter and sort as requested:
   - Default: posts newer than `lastRead`, newest first.
   - If the user specifies an author, filter to that author.
   - If the user says "all posts", show everything.
5. Generate `_local/Microblog Reading.md` with this format:

```markdown
# Microblog — New Posts

*Generated at 2026-03-07 18:45 UTC. 3 new posts since your last read.*

---

**Peter Kaminski** — Mar 07, 18:30 UTC

Just pushed a big update to the vault structure. Check out the new Projects folder!

---

**Tim Smith** — Mar 07, 17:15 UTC

Working through the Claude Code setup. The hooks system is interesting.

---
```

6. Update `.claude/microblog-state.json` with the current UTC time as `lastRead`.
7. Tell the user the reading page is ready and how many posts were found.

The `_local/` directory is gitignored. Create it if it doesn't exist.
```

## Coordination Between Skills

The two skills share one piece of state: `.claude/microblog-state.json`. The reading skill writes `lastRead`; the posting skill reads `author`. This file is the only coordination point between them.

Because each skill is invoked independently, there is no risk of one skill's logic interfering with the other. The posting skill never touches `lastRead`; the reading skill never touches the Git history.

## Installation

### 1. Create the agent skill files

Create `.claude/agents/` in your vault root if it doesn't exist. Add the two skill files above as `microblog-post.md` and `microblog-read.md`.

### 2. Update `.gitignore`

The state file and local reading page are per-machine and should not be committed:

```gitignore
.claude/microblog-state.json
_local/
Microblog/Microblog Feed.md
```

### 3. Simplify or remove the CLAUDE.md section

If you are using agent skills, the detailed microblog instructions in CLAUDE.md are no longer needed. You can reduce the section to a brief note or remove it entirely:

```markdown
## Microblog

This vault has a shared microblog. Use the `microblog-post` skill to post and the `microblog-read` skill to read.
```

### 4. Keep the conventions doc (optional)

`Microblog/Microblog Conventions.md` is still useful as human documentation and as a reference if you ever need to post or read by hand. You don't need to reference it from CLAUDE.md anymore; each skill carries its own complete instructions.

### 5. Static feed generation (unchanged)

The `generate-microblog-feed.py` build script is unrelated to the skill architecture and works the same way. No changes needed there.

## Comparison

| | CLAUDE.md + Conventions doc | Agent Skills |
|---|---|---|
| Instructions location | CLAUDE.md + separate conventions file | Self-contained in each skill file |
| Loaded | Every session, for every request | Only when the relevant skill is invoked |
| Separation of concerns | Both behaviors share the same context | Post and read are independently scoped |
| Discoverability | User must know the natural language triggers | Skill descriptions make invocation explicit |
| Maintenance | Edit two files to change behavior | Edit one skill file per operation |

## Tradeoffs

**Advantages of skills:**
- Each skill has full, focused instructions without competing with other CLAUDE.md content.
- Skills are invoked only when needed, reducing context overhead.
- Posting and reading can evolve independently.

**Advantages of the CLAUDE.md approach:**
- Simpler to set up — no `.claude/agents/` directory, no skill file format to learn.
- The conventions doc doubles as human documentation.
- Claude Code can apply microblog context incidentally (e.g., while helping with other vault tasks).

For small, focused operations like posting and reading a microblog, agent skills are a natural fit. The operations are well-defined, self-contained, and invoked explicitly — exactly the shape that skills are designed for.

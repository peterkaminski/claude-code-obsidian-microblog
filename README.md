# Claude Code Obsidian Microblog

A microblog for collaborative Obsidian vaults, powered by Claude Code.

Users post and read short updates by chatting with Claude Code in natural language. No plugins, no templates, no special UI. The dynamic reading surface is an Obsidian note that Claude Code customizes for you, including keeping track of highwater/read mark. Posts are plain markdown files that publish to your static site automatically.

## Prerequisites

- An [Obsidian](https://obsidian.md/) vault shared via Git among collaborators
- [Claude Code](https://claude.ai/code) running in each participant's Obsidian sidebar (via Derek Larson's [Obsidian Claude Sidebar plugin](https://github.com/derek-larson14/obsidian-claude-sidebar) or similar)
- A static site generator that publishes the vault (e.g., [MarkPub](https://markpub.org/)) — optional, but needed for the web feed
- Python 3.10+ in the build environment (for the feed generation script)

## What You Get

- **Zero-friction posting.** Users say "post to the microblog: ..." and Claude Code handles file creation, frontmatter, commit, and push.
- **Comfortable reading.** Claude Code generates an ephemeral reading page in Obsidian's main editor pane — no squinting at the sidebar.
- **Read/unread tracking.** A local highwater mark so users only see new posts.
- **No merge conflicts.** Each post is its own file. Concurrent posts from different users never conflict.
- **Static web feed.** A build-time script generates a chronological feed page for your published site.

## Installation

Customize and tweak these instructions to fit your needs.

### 1. Copy files into your vault

Copy these files and folders into your Obsidian vault:

```
your-vault/
├── Microblog/
│   ├── Microblog.md                              ← folder readme
│   ├── Microblog Conventions.md                   ← technical spec (Claude Code reads this)
│   └── How to Read and Post to the Microblog.md   ← user documentation
└── (your build directory, e.g. .markpub/)
    └── generate-microblog-feed.py                 ← feed generation script
```

These files are provided in the `files/` directory of this repository.

### 2. Update your CLAUDE.md

Add the following to your vault's `CLAUDE.md` (create one if it doesn't exist):

```markdown
## Git Hygiene

This is a multi-user repository. Always practice good Git hygiene:

- **Pull before pushing.** Always `git pull --rebase` before `git push` to integrate others' changes. If the push is rejected, pull and try again.
- **Stash if needed.** If you have uncommitted changes and need to pull, use `git stash`, then `git pull --rebase`, then `git stash pop`.
- **Commit before pulling.** If you have staged changes, commit them before pulling to avoid messy merge states.
- **Small, frequent commits.** Commit logical units of work rather than batching many unrelated changes.
- **Pull at the start of work.** When beginning a new task, pull to make sure you have the latest changes.

## Microblog

This vault has a microblog — a shared space for short updates from participants. The full technical spec is in `Microblog/Microblog Conventions.md`. Key points:

- **To post:** Create a file in `Microblog/` following the naming pattern `YYYY-MM-DD-HHMMSS-author-slug.md` with YAML frontmatter (author, date, tags). Get the author name from `.claude/microblog-state.json` or fall back to `git config user.name`. Commit and push after posting.
- **To read:** Generate an ephemeral reading page at `_local/Microblog Reading.md` with posts formatted for comfortable reading. Track read state via `.claude/microblog-state.json`.
- **Important:** Always read `Microblog/Microblog Conventions.md` for the full spec before posting or reading for the first time in a session.
```

### 3. Update your .gitignore

Add these lines:

```gitignore
# Microblog local state (per-machine, not shared)
.claude/microblog-state.json

# Local ephemeral files (per-machine, not shared)
_local/

# Generated at build time by generate-microblog-feed.py
Microblog/Microblog Feed.md
```

### 4. Update your build command

The feed generation script needs to run before your static site build. Add `python generate-microblog-feed.py &&` before your build command.

**Netlify** (`netlify.toml`):

```toml
command = "python generate-microblog-feed.py && markpub build -i .. -o ./output --lunr --commits"
```

**Cloudflare Pages** (dashboard > Settings > Builds & deployments > Build command):

```
git fetch --unshallow && pip3 install -U pip && pip install -r requirements.txt && python generate-microblog-feed.py && markpub build -i .. -o ./output --lunr --commits
```

Adjust the `markpub build` part to match your own build tool and arguments.

### 5. Link the feed (optional)

Add a link to `[[Microblog Feed]]` in your site's navigation or home page so readers can find it.

## Usage

### Posting

Tell Claude Code:

> "Post to the microblog: just figured out how to use Claude Code hooks, pretty cool"

### Reading

Ask Claude Code:

> "Show me new microblog posts"

> "Any microblog posts since I last checked?"

> "Show me posts from Tim"

## How It Works

Each microblog post is a standalone markdown file in `Microblog/` with YAML frontmatter:

```markdown
---
author: Jane Smith
date: 2026-03-07T18:30:00Z
tags: [microblog]
---
Just pushed a big update to the vault. Check out the new Projects folder!
```

- **Claude Code creates the file** following conventions in `Microblog/Microblog Conventions.md` and `CLAUDE.md`.
- **Author name** comes from `git config user.name` by default (zero config), with an optional override in `.claude/microblog-state.json`.
- **Read/unread tracking** uses a `lastRead` timestamp in `.claude/microblog-state.json` (gitignored, local to each machine).
- **Reading pages** are generated as ephemeral markdown in `_local/` (gitignored), rendered in Obsidian's main pane.
- **The web feed** is generated at build time by a Python script (stdlib only, no dependencies).

## Architecture Decisions

This project was designed around specific constraints:

1. **One file per post** — avoids merge conflicts with concurrent users
2. **Claude Code as client** — no plugins to install, zero setup per participant
3. **Build-time feed generation** — feed page never exists in Git, can't conflict
4. **Ephemeral local reading page** — comfortable reading without repo noise
5. **Read state in `.claude/`** — reuses existing infrastructure
6. **Git name as default author** — works on first use with no configuration

For the full reasoning behind each decision, see the [ADRs](./ADRs/) in this repository.

## Acknowledgments

This system was developed as part of Peter Kaminski's [Agentic AI with Pete](https://learn.peterkaminski.ai/) course, where it's used daily by course participants. The [Obsidian Claude Sidebar plugin](https://github.com/derek-larson14/obsidian-claude-sidebar) by Derek Larson is a key piece of the puzzle — it puts Claude Code right inside Obsidian where this all comes together. [MarkPub](https://markpub.org/), developed by Peter Kaminski and Bill Anderson, handles the static site publishing that makes the web feed possible.

## License

MIT

# ADR-001: One File Per Post

_AI generated in dialogue with humans. Not fully reviewed._

## Status

Accepted

## Context

We need to store microblog posts in the shared Git-backed Obsidian vault. Two main options:

1. **One file per post** — e.g., `Microblog/2026-03-07-183000-peter-kaminski-vault-update.md`
2. **One file per person per day** — e.g., `Microblog/Peter Kaminski, 2026-03-07.md`

With ~23 participants potentially posting concurrently, Git merge conflicts are a primary concern.

## Decision

One file per post.

## Consequences

- **No merge conflicts.** Two people posting at the same time create two different files. A shared file would conflict on every concurrent edit.
- **Granular read tracking.** We can track which individual posts have been seen. A daily file makes this ambiguous — did you read all the posts, or just some?
- **Clean MarkPub rendering.** Each post is a standalone page on the published site.
- **More files.** The `Microblog/` folder will accumulate many small files over time. This is fine for Git and Obsidian but worth noting.

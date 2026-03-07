# ADR-004: Ephemeral Local Reading Page

_AI generated in dialogue with humans. Not fully reviewed._

## Status

Accepted

## Context

Claude Code runs in a narrow sidebar with a monospaced font — not a great experience for reading multiple microblog posts. We needed a way to present posts comfortably.

Options considered:
- **Read in the sidebar.** Functional but uncomfortable — small font, narrow width, monospaced text.
- **Checked-in reading pages.** Each user's reading page committed to Git. With 23 participants, this would create enormous noise in the repo.
- **Ephemeral local page.** Claude Code writes a temporary markdown file that Obsidian renders in the main editor pane.

## Decision

Claude Code generates an ephemeral reading page at `_local/Microblog Reading.md`. The `_local/` directory is:

- **Visible to Obsidian** — no dot prefix, so Obsidian shows it in the file explorer and can render it in the main pane.
- **Gitignored** — personal ephemeral content, not shared.
- **Private per machine** — each person's `_local/` contains only their own generated files.

## Consequences

- **Comfortable reading.** Posts render with full proportional fonts, headings, and images in Obsidian's main pane.
- **No repo noise.** Ephemeral files never enter Git.
- **Requires `_local/` in `.gitignore`.** Done.
- **File may go stale.** The reading page is a snapshot. If the user wants to see newer posts, they ask Claude Code again. This is fine — it's how any "refresh" works.

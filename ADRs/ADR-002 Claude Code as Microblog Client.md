# ADR-002: Claude Code as Microblog Client

_AI generated in dialogue with humans. Not fully reviewed._

## Status

Accepted

## Context

We considered several approaches for the microblog interface:

- **Obsidian-only (Dataview + templates)** — requires participants to install the Dataview plugin and learn template conventions.
- **Custom Obsidian plugin** — requires building, distributing, and installing a plugin on every participant's machine.
- **Web application** — requires deploying and maintaining a separate service with authentication.
- **Claude Code** — every onboarded participant already has Claude Code running in an Obsidian sidebar.

A design goal is to keep Obsidian lightweight for participants: minimal or no extra plugins.

## Decision

Use Claude Code as the microblog client. Users post and read by chatting with Claude Code in natural language. Claude Code follows instructions in `CLAUDE.md` and `Microblog/Microblog Conventions.md` to handle all file creation, formatting, and Git operations.

## Consequences

- **Zero-friction posting.** Users type "post to the microblog: ..." and Claude Code handles everything.
- **No plugins required.** Obsidian stays vanilla.
- **Zero setup per participant.** Claude Code reads the conventions file and just works.
- **Dependent on Claude Code availability.** If Claude Code is down or a participant hasn't onboarded yet, they can't easily post (though they could manually create a file following the conventions). The MarkPub static site provides read-only access for the not-yet-onboarded.
- **Behavior is convention-driven.** Claude Code follows written instructions, which means behavior can drift or vary. The conventions file must be precise.

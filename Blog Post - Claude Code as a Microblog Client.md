# Claude Code as a Microblog Client

_AI generated in dialogue with humans. Not fully reviewed._

I'm running a course on agentic AI with about 23 participants. We use a shared Obsidian vault — synced via Git, published to a password-protected static site — as our knowledge base. I needed a way for people to post short updates (think tweets, not essays) without fragmenting the conversation across Discord, Signal, and email.

The obvious answers were an Obsidian plugin, a web app, or just a convention around Dataview queries. I explored all of those. Then I realized something: every onboarded participant already has Claude Code running in an Obsidian sidebar — thanks to Derek Larson's excellent [Obsidian Claude Sidebar plugin](https://github.com/derek-larson14/obsidian-claude-sidebar), which docks Claude Code right into the Obsidian interface.

Claude Code is the microblog client.

## How It Works

**Posting.** You tell Claude Code what you want to post:

> "Post to the microblog: just figured out how to use Claude Code hooks, pretty cool"

Claude Code creates a markdown file with the right frontmatter, commits it, and pushes. The user types one sentence. Claude Code handles the filename, the YAML, the Git operations — all the stuff that would be "friction" in a convention-based approach.

**Reading.** You ask Claude Code to show you what's new:

> "Show me new microblog posts"

Here's where it gets interesting. Claude Code's sidebar is a narrow pane with a monospaced font — not a great reading experience. So instead of dumping text into the chat, Claude Code generates a temporary markdown file and opens it in Obsidian's main editor pane. You read posts in the same comfortable environment you'd read any note: proportional fonts, proper headings, embedded images.

The temporary file lives in a gitignored `_local/` folder, so it never enters the repository. Each person's reading page is private to their machine.

**Tracking what you've read.** Claude Code stores a `lastRead` timestamp in `.claude/microblog-state.json` (also gitignored). Next time you ask for new posts, it only shows what's arrived since your last read.

## The Design Decisions

A few things that fell out of the constraints:

**One file per post.** With 23 people potentially posting at the same time, merge conflicts are the enemy. Each post is its own file (`Microblog/2026-03-07-183000-peter-kaminski-vault-update.md`), so concurrent posts never touch the same file. We considered one-file-per-person-per-day, but that would conflict constantly and break per-post read tracking.

**Git name as default identity.** Every participant already has `git config user.name` set. Claude Code reads it to get the author name for posts — zero configuration, works on first use. There's an optional override in the state file if someone's Git name doesn't match their preferred display name.

**Build-time feed generation.** The vault is published to a static site via MarkPub. We want a feed page on the website, but we can't check a feed file into Git (concurrent posts would conflict on it). So a small Python script runs at build time, reads all the post files, and generates the feed fresh. The script uses only stdlib — no dependencies to install.

**Convention-driven behavior.** Claude Code doesn't have special microblog code. It reads a `Microblog Conventions.md` file that describes the filename pattern, frontmatter format, posting workflow, and reading workflow. This is the same file a human could read to understand the system. Claude Code follows the written instructions. This is fragile in theory (an LLM might drift from the spec) but works well in practice because the conventions are simple and specific.

## What I Like About This

**No new software to deploy.** The microblog is just markdown files, a CLAUDE.md section, a conventions doc, and a 100-line Python script. There's no server, no database, no plugin to distribute, no accounts to provision.

**Zero onboarding for participants.** If you have Claude Code in your sidebar (which you do, because that's how the course works), you can post and read immediately. There's nothing to install, configure, or learn beyond "tell Claude Code what you want."

**The AI is infrastructure, not content.** Claude Code isn't writing the microblog posts — the humans are. Claude Code is handling the busywork: file creation, naming conventions, YAML frontmatter, Git operations, feed formatting. It's a tool, not an author.

**It degrades gracefully.** If Claude Code is down, you can still create a markdown file by hand. If you're not onboarded yet, you can read posts on the published website. The underlying format is just files and folders — the simplest possible data model.

## Try It Yourself

The whole system is packaged as a distributable kit: [claude-code-obsidian-microblog](https://github.com/peterkaminski/claude-code-obsidian-microblog).

It works with any collaborative Obsidian vault that has:
- Git for syncing
- Claude Code in participants' sidebars
- A static site generator (optional, for the web feed)

Drop the files into your vault, add a section to your CLAUDE.md, update your .gitignore, and you're done.

## The Bigger Pattern

This is a small project, but it illustrates something I think is underexplored: using an LLM agent as the interface layer for a system that's just files. No API, no database, no UI framework. The data model is markdown in a Git repo. The "application logic" is a conventions document that the LLM reads and follows. The "UI" is natural language conversation.

It's not right for everything. But for small collaborative tools in environments where everyone already has an AI assistant running? It's surprisingly effective.

## Acknowledgments

This project wouldn't work without Derek Larson's [Obsidian Claude Sidebar plugin](https://github.com/derek-larson14/obsidian-claude-sidebar), which makes it trivial to have Claude Code running right inside Obsidian. It's the key piece that makes "just tell Claude Code" a viable interface — the AI assistant is always right there, in context, ready to go. Thanks, Derek.

# Microblog Conventions

_AI generated in dialogue with humans. Not fully reviewed._

This document is the technical spec for how Claude Code creates and reads microblog posts. It is referenced from CLAUDE.md.

## Post File Format

Each post is a single markdown file in the `Microblog/` folder.

### Filename Pattern

```
Microblog/YYYY-MM-DD-HHMMSS-author-slug.md
```

- **Timestamp:** UTC date and time (use `date -u` or equivalent)
- **Author:** Lowercase, hyphens for spaces (e.g., `peter-kaminski`)
- **Slug:** A short, lowercase, hyphenated summary of the post content (2-5 words)

Example: `Microblog/2026-03-07-183000-peter-kaminski-vault-update.md`

### Frontmatter

```yaml
---
author: Peter Kaminski
date: 2026-03-07T18:30:00Z
tags: [microblog]
---
```

- **author:** Display name. Determine by: (1) checking `.claude/microblog-state.json` for an `author` field, or (2) falling back to `git config user.name`.
- **date:** ISO 8601 UTC timestamp of when the post was created.
- **tags:** Always include `microblog`. Additional tags are optional.

### Body

The post body follows the frontmatter. It should be plain markdown — no H1 heading (the frontmatter and filename identify the post). Keep it short: tweet-length to a short paragraph. Images are welcome using standard markdown image syntax.

## Posting Workflow

When a user asks to post to the microblog:

1. Determine the author name (see above).
2. Get the current UTC timestamp.
3. Generate a slug from the post content.
4. Create the file with frontmatter and body.
5. Git add, commit with message `Microblog post: <slug>`, and push.

## Reading Workflow

When a user asks to read microblog posts:

1. Read `.claude/microblog-state.json` to get the `lastRead` timestamp (if it exists).
2. List files in `Microblog/` matching the post filename pattern (ignore `Microblog.md`, `Microblog Conventions.md`, `How to Read and Post to the Microblog.md`, and any other non-post files).
3. Parse frontmatter from each post file.
4. Filter and sort as requested (default: all posts newer than `lastRead`, sorted newest first).
5. Generate a reading page at `_local/Microblog Reading.md` containing the posts, nicely formatted with author, date, and content for each post.
6. Update `.claude/microblog-state.json` with the current timestamp as the new `lastRead`.

### Reading Page Format

The generated `_local/Microblog Reading.md` should look like:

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

## State File

Location: `.claude/microblog-state.json` (gitignored — local to each user's machine).

```json
{
  "lastRead": "2026-03-07T18:30:00Z",
  "author": "Peter Kaminski"
}
```

- **lastRead:** UTC timestamp of when the user last read the microblog. Updated after generating a reading page.
- **author:** Optional display name override. If absent, use `git config user.name`.

If the file doesn't exist, treat everything as unread and create it after the first read.

## Static Feed on the Published Site

The published website has a Microblog Feed page generated at build time by `.markpub/generate-microblog-feed.py`. This script reads all post files, parses frontmatter, sorts by date, and writes `Microblog/Microblog Feed.md` into the build output. The generated file is gitignored — it only exists on the published site.

The script uses only Python stdlib (no extra dependencies).

### Build Configuration

The feed script needs to run before `markpub build` in whatever hosting platform is in use.

**Netlify** — configured in `netlify.toml`:

```toml
command = "python generate-microblog-feed.py && markpub build -i .. -o ./output --lunr --commits"
```

**Cloudflare Pages** — configured in the dashboard (Settings > Builds & deployments > Build command). Add `python generate-microblog-feed.py &&` before the `markpub build` step. Full example:

```
git fetch --unshallow && pip3 install -U pip && pip install -r requirements.txt && python generate-microblog-feed.py && markpub build -i .. -o ./output --lunr --commits
```

The build base directory is `.markpub/` in both cases, so the script path is just `generate-microblog-feed.py`.

## Files That Are NOT Posts

The following files in `Microblog/` are not posts and should be ignored when listing/reading:

- `Microblog.md` (Folder README)
- `Microblog Conventions.md` (this file)
- `How to Read and Post to the Microblog.md` (user documentation)

Posts are identified by matching the filename pattern `YYYY-MM-DD-HHMMSS-*.md`.

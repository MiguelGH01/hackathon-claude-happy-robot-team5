---
name: push
description: Commit straight to main and push, fast (hackathon, no PRs) - checks the working tree, pulls the latest main with rebase, resolves conflicts keeping everyone's work, and pushes. Use on "commit", "push", "commit and push", "ship this", "sube esto".
---

# Push to main (hackathon: no PRs)

The whole team commits directly to `main`. Everyone has write access; `main`
is not protected. Never force-push.

1. **Check what goes in.** `git status`. Never commit `.env`, keys or
   transcripts/recordings with lead data. Stage only the files of this task
   (`git add <paths>`), not stray files.
2. **Be on main.** If on another branch, commit there, then
   `git checkout main` and `git merge <branch>` (or cherry-pick).
3. **Commit** with a one-line message in English: what changed and why.
4. **Get up to date:** `git pull --rebase origin main`.
5. **Resolve conflicts** if the rebase stops:
   - Read both sides. Keep everyone's work: combine them, never drop a
     teammate's change to make yours apply.
   - `CHANGELOG.md`: keep every entry, newest first; renumber `vN` if two
     entries collide.
   - Skills / `CLAUDE.md`: merge the rules; if both sides changed the same
     rule in different ways, stop and ask which one wins.
   - Code: make it run with both changes.
   - `git add <file>` then `git rebase --continue`. If it gets messy,
     `git rebase --abort` and ask.
6. **Subagent review (mandatory, CLAUDE.md → Git).** Launch three reviewers
   in parallel with the Agent tool on `git diff origin/main...HEAD`:
   correctness, secrets & privacy, hackathon rules. Fix blocking findings
   and amend or add a commit; end the commit message with
   `Reviewed by subagents: correctness <ok|fixed …>, secrets <…>, rules <…>`.
   No review, no push.
7. **Push:** `git push origin main`. Rejected because someone pushed meanwhile
   → back to step 4 (review again only if the rebase changed your diff).

On Migui's machine, prefix git push with the MiguelGH01 token (Claude's Bash
doesn't load direnv):

```bash
GH_TOKEN=$(gh auth token --user MiguelGH01) git -c credential.helper= -c 'credential.helper=!gh auth git-credential' push origin main
```

Teammates push with their own GitHub credentials.

8. **Report** in one line: commit hash and what went in. Say if a conflict
   was resolved and how.

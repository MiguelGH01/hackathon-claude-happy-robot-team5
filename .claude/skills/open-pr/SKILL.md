---
name: open-pr
description: Commit everything on the current branch, push it and open a GitHub PR with a short plain-language description, fast (hackathon). Use on "open a PR", "commit and PR", "ship this". Doesn't merge.
---

# Open PR (hackathon version)

1. Not on `main`: if you are, create `feat/<short-name>` first.
2. `git status` — never commit `.env`, keys or recordings with lead data.
3. Commit with a one-line message in English (what the user/judge gets).
4. **Subagent review (mandatory, see CLAUDE.md → Git).** Launch three
   reviewers in parallel with the Agent tool on `git diff origin/main...HEAD`
   (or the remote branch if it exists): correctness, secrets & privacy,
   hackathon rules. Fix blocking findings and commit the fixes. No review,
   no push.
5. Push and open the PR as MiguelGH01:
   ```bash
   GH_TOKEN=$(gh auth token --user MiguelGH01) git -c credential.helper= -c 'credential.helper=!gh auth git-credential' push -u origin HEAD
   GH_TOKEN=$(gh auth token --user MiguelGH01) gh pr create --fill-first --body "<body>"
   ```
6. Body, ≤12 lines:
   ```
   ## What it does
   - …
   ## How to see it
   - on HappyRobot: workflow / run ids, or the command to run the reviewer
   ## Not done
   - …
   Reviewed by subagents: correctness <ok|fixed: …>, secrets <ok|fixed: …>, rules <ok|fixed: …>
   ```
No unit tests required, but the subagent review is. Don't merge unless told.

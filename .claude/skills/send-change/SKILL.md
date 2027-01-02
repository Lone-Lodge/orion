---
name: send-change
description: Send a change to Orion - branch, proof, the words of the pull request, merge, mend a red dev, raise the version. Use when work in this repository is ready for a pull request, when a check of the words or a gate is red, or when the user says "open a PR", "merge it", "release", "skicka in", "öppna en PR", "slå ihop", "ny version".
---

CONTRIBUTING.md is the rule. This is the order to do it in, and what goes wrong.

## Steps
1. Branch from the newest `dev`: `git fetch origin dev`. One pull request is one thing.
2. Prove what you touched while you work, and once at the end: `bash tools/gates.sh --touched`. Not the whole suite.
   Changed only words in `.md`? Then there is nothing to build, and say so.
3. See whether the same thing is under way: `gh api 'repos/Lone-Lodge/orion/pulls?state=open' --jq '.[].title'`.
4. Try the words before you open it: `bash tools/cl.sh check "title" "text"`.
   - title: `!Add`, `!Update` or `!Del`, a capital letter, at most 72 characters, no full stop
   - text: a few points that say what it is or why, then tags, and only then a heading, `## What proves it`
5. Push and open it against `dev`. With `#Slow` in the text, push after you have written it.
6. Merge with `bash tools/cl.sh merge <number>` and never with the button, when the checks are green and the person has said that it may go in.
7. `dev` is tried after the merge. Is it red by your change, mend it or `bash tools/cl.sh undo <number>` before anything else.
   The title of a mend begins `!Update Mend dev`.

## Is the repository private?
Then GitHub runs no gates: push, and `bash tools/prove.sh` in place of `--touched`. It writes its answer in the pull request, and `merge` asks for it.

## Gotchas
- `CHANGELOG.md` and the version of an orb are made by `tools/cl.sh`, never by hand.
- A red gate that calls a file stale names the script that makes it again. Run that, and read the diff.
- A gate that fails on `dev` too is not yours: show that it does, and leave it out of your change.
- Never move a limit in `tools/*.txt` to get green without saying why.
- `main` is for releases, and only the maintainer's.

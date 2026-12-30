#!/usr/bin/env bash
# dev_is_green.sh ["title of the pull request" ["its text"]] - did the last whole run on `dev` go well?
#
# Every gate runs on `dev` after a merge, not before, so a fault can come in. Then nothing
# more goes in on top of it: `quick` asks this for each pull request, and only one whose title
# says "!Update Mend dev", or with the tag #Undo, passes while it is red. Macs are not asked, there may be none,
# and a run that still goes on is read as soon as both systems have an answer, or one is red.
# Needs `gh` and GITHUB_REPOSITORY, as on a runner.
set -u
runs="repos/$GITHUB_REPOSITORY/actions/workflows/green.yml/runs?branch=dev&event=push&per_page=20"
for run in $(gh api "$runs" --jq '.workflow_runs[].id'); do
    said="$(gh api "repos/$GITHUB_REPOSITORY/actions/runs/$run/jobs?per_page=100" --jq '.jobs[] | select(.name | test("whole on (Linux|Windows)$")) | .conclusion // "none yet"' | tr '\n' ' ')"
    case "$said" in
        "success success ") echo "dev is green: https://github.com/$GITHUB_REPOSITORY/actions/runs/$run"; exit 0 ;;
        *failure*)
            echo "dev is RED: https://github.com/$GITHUB_REPOSITORY/actions/runs/$run"
            case "${1:-}" in "!Update Mend dev"*|"!Update CL-"*" Mend dev"*) echo "this one mends it"; exit 0 ;; esac
            bash "$(dirname "$0")/cl.sh" tags "${2:-}" | grep -q '^#Undo CL-' && { echo "this one takes something back"; exit 0; }
            echo "Mend it, or take back what broke it, in a pull request whose title begins with \"!Update Mend dev\" or that has the tag #Undo."
            exit 1 ;;
    esac
    # Cut short, or not there yet: the one before it knows.
done
echo "no whole run of dev has ended yet"

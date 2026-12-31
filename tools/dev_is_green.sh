#!/usr/bin/env bash
# dev_is_green.sh ["title of the pull request" ["its text"]] - did the last whole run on `dev` go well?
#
# Every gate runs on `dev` after a merge, not before, so a fault can come in. Then nothing
# more goes in on top of it: `quick` asks this for each pull request, and only one whose title
# says "!Update Mend dev", or with the tag #Undo, passes while it is red. Macs are not asked, there may be none,
# and a run that still goes on is read as soon as both systems have an answer, or one is red.
# In a private repository no such run is made: there it is what `tools/prove.sh dev` said last on each system.
# Needs `gh` and GITHUB_REPOSITORY, as on a runner.
set -u
red() {
    echo "dev is RED: $1"
    case "$title" in "!Update Mend dev"*|"!Update CL-"*" Mend dev"*) echo "this one mends it"; exit 0 ;; esac
    bash "$(dirname "$0")/cl.sh" tags "$text" | grep -q '^#Undo CL-' && { echo "this one takes something back"; exit 0; }
    echo "Mend it, or take back what broke it, in a pull request whose title begins with \"!Update Mend dev\" or that has the tag #Undo."
    exit 1
}
title="${1:-}" text="${2:-}"
if [ "$(gh api "repos/$GITHUB_REPOSITORY" --jq .private)" = true ]; then
    left="Linux Windows"
    for commit in $(gh api "repos/$GITHUB_REPOSITORY/commits?sha=dev&per_page=40" --jq '.[].sha'); do
        for system in $left; do
            case "$(bash "$(dirname "$0")/prove.sh" answer "$commit" "whole on $system")" in
                success) left="${left/$system/}" ;;
                failure) red "$system, $commit" ;;
            esac
        done
        [ -n "${left// /}" ] || { echo "dev is green on both"; exit 0; }
    done
    echo "dev is not red; no answer in its last 40 commits from:$left"
    exit 0
fi
runs="repos/$GITHUB_REPOSITORY/actions/workflows/green.yml/runs?branch=dev&event=push&per_page=20"
for run in $(gh api "$runs" --jq '.workflow_runs[].id'); do
    said="$(gh api "repos/$GITHUB_REPOSITORY/actions/runs/$run/jobs?per_page=100" --jq '.jobs[] | select(.name | test("whole on (Linux|Windows)$")) | .conclusion // "none yet"' | tr '\n' ' ')"
    case "$said" in
        "success success ") echo "dev is green: https://github.com/$GITHUB_REPOSITORY/actions/runs/$run"; exit 0 ;;
        *failure*)
            red "https://github.com/$GITHUB_REPOSITORY/actions/runs/$run" ;;
    esac
    # Cut short, or not there yet: the one before it knows.
done
echo "no whole run of dev has ended yet"

#!/usr/bin/env bash
# Publish exactly the requested animation family; preserve every other output file.
set -euo pipefail
kind="${1:-}"
case "$kind" in
  snake) names=(github-contribution-grid-snake.svg github-contribution-grid-snake-dark.svg);;
  pacman) names=(pacman-contribution-graph.svg pacman-contribution-graph-dark.svg);;
  *) echo "Expected snake or pacman" >&2; exit 2;;
esac
root="$(git rev-parse --show-toplevel)"
cd "$root"
# Fail safely before changing the output worktree if any generated file is missing.
python3 - "${names[@]}" <<'PY'
import pathlib, sys, xml.etree.ElementTree as ET
for name in sys.argv[1:]:
    f=pathlib.Path("dist")/name
    assert f.is_file() and f.stat().st_size>0, f"Missing {f}"
    assert ET.parse(f).getroot().tag.split("}")[-1]=="svg", f"Invalid SVG: {f}"
PY
git fetch --no-tags origin refs/heads/output:refs/remotes/origin/output
work="$(mktemp -d "${RUNNER_TEMP:-/tmp}/profile-arcade.XXXXXX")"
cleanup(){ git worktree remove --force "$work" >/dev/null 2>&1 || true; }
trap cleanup EXIT
git worktree add --detach "$work" refs/remotes/origin/output
for name in "${names[@]}"; do cp -- "dist/$name" "$work/$name"; done
git -C "$work" add -- "${names[@]}"
if git -C "$work" diff --cached --quiet; then
  echo "No changes to $kind output."
  exit 0
fi
git -C "$work" -c user.name='github-actions[bot]' -c user.email='41898282+github-actions[bot]@users.noreply.github.com' commit -m "Refresh $kind contribution animation"
# No force push. If another writer changes the branch, this push rejects safely.
git -C "$work" push origin HEAD:refs/heads/output

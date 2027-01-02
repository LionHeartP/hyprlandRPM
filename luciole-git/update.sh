#!/usr/bin/env bash
# Run in the checked-out packaging repository. Only Git, Bash and core utilities are needed.
set -euo pipefail
spec=${1:-luciole-git.spec}
upstream=https://github.com/noctalia-dev/pollen.git
paths=(
    luciole toolkit third_party/meson.build third_party/wuffs
    protocols/wayland protocols/shell-completion brand/logo/luciole.svg
    meson.build meson.options VERSION LICENSE
)
die() { printf 'Error: %s\n' "$*" >&2; exit 1; }
[[ -f $spec && ! -L $spec ]] || die "Missing or nonregular spec: $spec"
git ls-files --error-unmatch -- "$spec" >/dev/null
git diff --quiet HEAD -- "$spec" || die "Spec already has local changes"
branch=$(git symbolic-ref --quiet --short HEAD) || die "Check out the packaging branch first"
tracking=$(git rev-parse --symbolic-full-name '@{upstream}') || die "No tracking branch"
[[ $tracking == "refs/remotes/origin/$branch" ]] || die "Expected origin/$branch as upstream"
[[ $(git rev-parse HEAD) == "$(git rev-parse '@{upstream}')" ]] || die "Checkout is out of sync"
# Plain git push must have the ordinary single-branch behavior.
[[ $(git config --get push.default || echo simple) == simple ]] || die "Expected push.default=simple"
if git config --get-regexp '^(remote\.pushdefault|branch\..*\.pushremote|remote\.origin\.push)$' >/dev/null; then
    die "Custom push destination configured. Review the CI checkout"
fi

old=$(awk '$1=="%global" && $2=="commit" {print $3}' "$spec")
version=$(awk '$1=="Version:" {print $2}' "$spec")
[[ $old =~ ^[0-9a-f]{40}$ ]] || die "Invalid commit macro"
pattern='^([0-9][0-9A-Za-z.+_~]*)\^([0-9]{1,12})\.%\{shortcommit\}$'
[[ $version =~ $pattern ]] || die "Unexpected snapshot version: $version"
base=${BASH_REMATCH[1]}
next=$((10#${BASH_REMATCH[2]} + 1))

# Compare complete trees, including deleted paths. No GitHub compare file limit.
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
git clone --quiet --bare --filter=blob:none --single-branch --no-tags --branch main "$upstream" "$tmp/pollen"
pollen_git() { git -C "$tmp/pollen" "$@"; }
head=$(pollen_git rev-parse HEAD)
if [[ $old == "$head" ]]; then
    echo "Already up to date"
    exit 0
fi
pollen_git merge-base --is-ancestor "$old" "$head" || die "Pinned Pollen revision is missing or history diverged"
if pollen_git diff --quiet --no-renames "$old" "$head" -- "${paths[@]}"; then
    echo "No Luciole or shared input changes"
    exit 0
else
    status=$?
    [[ $status == 1 ]] || die "Cannot compare upstream trees"
fi

# VERSION is a build input. Keep the existing RPM base and advance its counter.
awk -v sha="$head" -v version="$base^$next.%{shortcommit}" '
    $1=="%global" && $2=="commit" { $0="%global commit          " sha }
    $1=="Version:" { $0="Version:\t" version }
    $1=="Release:" { $0="Release:\t1%{?dist}" }
    {print}
' "$spec" > "$tmp/spec"

# Refuse to publish from a stale checkout or recreate a missing remote branch.
remote=$(git ls-remote --exit-code --heads origin "refs/heads/$branch")
[[ ${remote%%[[:space:]]*} == "$(git rev-parse HEAD)" ]] || die "Remote branch moved. Rerun CI"
cat "$tmp/spec" > "$spec"
git -c user.name="${GIT_AUTHOR_NAME:-github-actions[bot]}" \
    -c user.email="${GIT_AUTHOR_EMAIL:-41898282+github-actions[bot]@users.noreply.github.com}" \
    commit --only -m "up rev luciole-git-$base^$next+${head:0:7}" -- "$spec"
git push

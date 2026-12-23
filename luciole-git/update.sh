#!/usr/bin/env bash
set -euo pipefail

SPEC_FILE="${1:-luciole-git.spec}"
UPSTREAM_REPO="noctalia-dev/luciole"
UPSTREAM_BRANCH="main"
API_URL="https://api.github.com/repos/${UPSTREAM_REPO}"

if [[ ! -f "${SPEC_FILE}" ]]; then
    printf 'Error: spec file not found: %s\n' "${SPEC_FILE}" >&2
    exit 1
fi

for command in curl jq awk tr git; do
    if ! command -v "${command}" >/dev/null 2>&1; then
        printf 'Error: required command not found: %s\n' "${command}" >&2
        exit 1
    fi
done

if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    echo "Error: this script must run inside the package repository's Git worktree." >&2
    exit 1
fi
if ! git remote get-url origin >/dev/null 2>&1; then
    echo "Error: Git remote 'origin' is not configured." >&2
    exit 1
fi

oldCommit="$(awk '$1 == "%global" && $2 == "commit" { print $3; exit }' "${SPEC_FILE}")"
oldVersion="$(awk '$1 == "Version:" { print $2; exit }' "${SPEC_FILE}")"

if [[ -z "${oldCommit}" || -z "${oldVersion}" ]]; then
    printf 'Error: could not read %%global commit or Version from %s\n' "${SPEC_FILE}" >&2
    exit 1
fi

curl_args=(--fail --silent --show-error --location
    -H 'Accept: application/vnd.github+json'
    -H 'X-GitHub-Api-Version: 2022-11-28')
if [[ -n "${GITHUB_TOKEN:-}" ]]; then
    curl_args+=(-H "Authorization: Bearer ${GITHUB_TOKEN}")
fi

newCommit="$(curl "${curl_args[@]}" "${API_URL}/commits/${UPSTREAM_BRANCH}" | jq -er '.sha')"
newVersion="$(curl --fail --silent --show-error --location \
    "https://raw.githubusercontent.com/${UPSTREAM_REPO}/${newCommit}/VERSION" | tr -d '[:space:]')"

if [[ ! "${newCommit}" =~ ^[0-9a-f]{40}$ ]]; then
    printf 'Error: GitHub returned an invalid commit SHA: %s\n' "${newCommit}" >&2
    exit 1
fi
if [[ ! "${newVersion}" =~ ^[0-9A-Za-z.+~_-]+$ ]]; then
    printf 'Error: upstream VERSION has an unexpected value: %s\n' "${newVersion}" >&2
    exit 1
fi

oldVersionBase="${oldVersion%%^*}"
oldSnapshot=0
if [[ "${oldVersion}" =~ \^([0-9]+)\. ]]; then
    oldSnapshot="${BASH_REMATCH[1]}"
fi

if [[ "${oldCommit}" == "${newCommit}" && "${oldVersionBase}" == "${newVersion}" ]]; then
    echo "No changes detected in upstream ${UPSTREAM_BRANCH}; nothing to commit."
    exit 0
fi

if [[ "${oldVersionBase}" == "${newVersion}" ]]; then
    newSnapshot=$((oldSnapshot + 1))
    echo "New upstream ${UPSTREAM_BRANCH} snapshot; incrementing snapshot counter to ${newSnapshot}."
else
    newSnapshot=1
    printf 'Upstream VERSION changed from %s to %s; resetting snapshot counter.\n' \
        "${oldVersionBase}" "${newVersion}"
fi

newRpmVersion="${newVersion}^${newSnapshot}.%{shortcommit}"
tmpFile="$(mktemp)"
trap 'rm -f "${tmpFile}"' EXIT

awk -v version="${newRpmVersion}" -v commit="${newCommit}" '
    $1 == "Version:" { $0 = "Version:\t" version }
    $1 == "Release:" { $0 = "Release:\t1%{?dist}" }
    $1 == "%global" && $2 == "commit" { $0 = "%global commit          " commit }
    { print }
' "${SPEC_FILE}" > "${tmpFile}"
cat "${tmpFile}" > "${SPEC_FILE}"

git add -- "${SPEC_FILE}"
if git diff --cached --quiet -- "${SPEC_FILE}"; then
    echo "The spec file has no staged changes; nothing to commit."
    exit 0
fi

commit_message="chore: update luciole-git to ${newVersion}^${newSnapshot}+${newCommit:0:7}"
git \
    -c user.name="${GIT_AUTHOR_NAME:-github-actions[bot]}" \
    -c user.email="${GIT_AUTHOR_EMAIL:-41898282+github-actions[bot]@users.noreply.github.com}" \
    commit --only -m "${commit_message}" -- "${SPEC_FILE}"

git push
echo "Updated ${SPEC_FILE}, committed it, and pushed using the current branch's Git push configuration."

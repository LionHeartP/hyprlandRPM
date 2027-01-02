#!/usr/bin/env bash
set -euo pipefail

SPEC_FILE="${1:-luciole-git.spec}"
UPSTREAM_REPO="noctalia-dev/pollen"
UPSTREAM_BRANCH="main"
API_URL="https://api.github.com/repos/${UPSTREAM_REPO}"

if [[ ! -f "${SPEC_FILE}" ]]; then
    printf 'Error: spec file not found: %s\n' "${SPEC_FILE}" >&2
    exit 1
fi

for command in curl jq awk tr git sort; do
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

tmpCompare="$(mktemp)"
tmpSpec="$(mktemp)"
trap 'rm -f "${tmpCompare}" "${tmpSpec}"' EXIT

newCommit="$(curl "${curl_args[@]}" "${API_URL}/commits/${UPSTREAM_BRANCH}" | jq -er '.sha')"
if [[ ! "${newCommit}" =~ ^[0-9a-f]{40}$ ]]; then
    printf 'Error: GitHub returned an invalid commit SHA: %s\n' "${newCommit}" >&2
    exit 1
fi

newVersion="$(curl "${curl_args[@]}" \
    "https://raw.githubusercontent.com/${UPSTREAM_REPO}/${newCommit}/VERSION" | tr -d '[:space:]')"
if [[ ! "${newVersion}" =~ ^[0-9A-Za-z.+~_-]+$ ]]; then
    printf 'Error: Pollen VERSION has an unexpected value: %s\n' "${newVersion}" >&2
    exit 1
fi

# Luciole has its own luciole/meson.build, but it is included by the root
# Meson project and relies on variables and dependencies created by toolkit/
# and protocols/. Only these paths (plus packaged root docs/licence/version)
# should trigger a Luciole COPR rebuild.
path_change_relevant=1
if [[ "${oldCommit}" =~ ^[0-9a-f]{40}$ && "${oldCommit}" != "${newCommit}" ]]; then
    if curl "${curl_args[@]}" \
        "${API_URL}/compare/${oldCommit}...${newCommit}" \
        --output "${tmpCompare}"; then
        if jq -e '.files | type == "array"' "${tmpCompare}" >/dev/null 2>&1; then
            changed_file_count="$(jq '.files | length' "${tmpCompare}")"
            if (( changed_file_count >= 300 )); then
                # The compare endpoint caps the returned file list. Rebuild
                # conservatively rather than risk overlooking a relevant path.
                path_change_relevant=1
            else
                path_change_relevant=0
                while IFS= read -r changed_path; do
                    case "${changed_path}" in
                        luciole/*|toolkit/*|third_party/*|\
                        protocols/wayland/*|protocols/shell-completion/*|\
                        brand/logo/luciole.svg|\
                        meson.build|meson.options|VERSION|LICENSE|README.md|PACKAGING.md)
                            path_change_relevant=1
                            printf 'Relevant upstream change: %s\n' "${changed_path}"
                            break
                            ;;
                    esac
                done < <(jq -r '.files[].filename' "${tmpCompare}")
            fi
        else
            echo "Warning: GitHub compare response had no file list; rebuilding conservatively."
            path_change_relevant=1
        fi
    else
        # This is expected on the first run after moving from the standalone
        # luciole repository to Pollen, because the old SHA is not in Pollen's
        # history. It can also happen after an upstream history rewrite.
        echo "Warning: could not compare the previous SHA with Pollen; rebuilding conservatively."
        path_change_relevant=1
    fi
fi

oldVersionBase="${oldVersion%%^*}"
oldSnapshot=0
if [[ "${oldVersion}" =~ \^([0-9]+)\. ]]; then
    oldSnapshot="${BASH_REMATCH[1]}"
fi

if [[ "${oldCommit}" == "${newCommit}" && "${oldVersionBase}" == "${newVersion}" ]]; then
    echo "No changes detected in Pollen ${UPSTREAM_BRANCH}; nothing to commit."
    exit 0
fi

if (( path_change_relevant == 0 )) && [[ "${oldVersionBase}" == "${newVersion}" ]]; then
    echo "Pollen changed, but none of the Luciole build/package paths changed; skipping rebuild."
    exit 0
fi

if [[ "${oldVersionBase}" == "${newVersion}" ]]; then
    newSnapshot=$((oldSnapshot + 1))
    echo "Relevant Luciole/Pollen dependency change; incrementing snapshot counter to ${newSnapshot}."
else
    newSnapshot=1
    printf 'Pollen VERSION changed from %s to %s; resetting snapshot counter.\n' \
        "${oldVersionBase}" "${newVersion}"
fi

newRpmVersion="${newVersion}^${newSnapshot}.%{shortcommit}"
awk -v version="${newRpmVersion}" -v commit="${newCommit}" '
    $1 == "Version:" { $0 = "Version:\t" version }
    $1 == "Release:" { $0 = "Release:\t1%{?dist}" }
    $1 == "%global" && $2 == "commit" { $0 = "%global commit          " commit }
    { print }
' "${SPEC_FILE}" > "${tmpSpec}"
cat "${tmpSpec}" > "${SPEC_FILE}"

# Commit only the updated spec to the checked-out packaging-repo branch.
# Plain `git push` follows that branch's configured push/upstream settings.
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

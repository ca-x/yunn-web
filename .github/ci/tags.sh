#!/usr/bin/env bash
# Never forward this key to a compiler, package manager or release step.
set -euo pipefail
umask 077
keys=$(mktemp -d)
trap 'rm -r "$keys"' EXIT
printf '%s\n' "$SRC_DEPLOY_KEY" >"$keys/id"
unset SRC_DEPLOY_KEY
curl -fsS --retry 3 https://api.github.com/meta | jq -er '.ssh_keys[] | select(startswith("ssh-ed25519 ")) | "github.com " + .' >"$keys/known"
export GIT_SSH_COMMAND="ssh -o BatchMode=yes -o IdentitiesOnly=yes -o StrictHostKeyChecking=yes -o UserKnownHostsFile=$keys/known -i $keys/id"
git ls-remote --tags git@github.com:ca-x/yunn.git >"$RUNNER_TEMP/tags"

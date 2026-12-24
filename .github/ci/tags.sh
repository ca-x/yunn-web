#!/usr/bin/env bash
# Never forward this key to a compiler, package manager or release step.
set -euo pipefail
umask 077
keys=$(mktemp -d)
trap 'rm -r "$keys"' EXIT
printf '%s\n' "$SRC_DEPLOY_KEY" >"$keys/id"
unset SRC_DEPLOY_KEY
# Pin GitHub's published Ed25519 host key; shared runners can exhaust anonymous /meta requests.
# https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/githubs-ssh-key-fingerprints
printf '%s\n' 'github.com ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIOMqqnkVzrm0SdG6UOoqKLsabgH5C9okWi0dh2l9GKJl' >"$keys/known"
export GIT_SSH_COMMAND="ssh -o BatchMode=yes -o IdentitiesOnly=yes -o StrictHostKeyChecking=yes -o UserKnownHostsFile=$keys/known -i $keys/id"
git ls-remote --tags git@github.com:ca-x/yunn.git >"$RUNNER_TEMP/tags"

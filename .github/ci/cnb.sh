#!/usr/bin/env bash
# Copy an entire published OCI index; don't flatten it through the runner's platform.
set -euo pipefail
umask 077
operation=${1:-}; version=${2:-}
[[ $operation == publish || $operation == verify ]] || exit 2
part='(0|[1-9][0-9]*)'
[[ $version =~ ^${part}\.${part}\.${part}$ && ${#version} -le 96 ]] || exit 2
src=ghcr.io/ca-x/yunn-core
dst=docker.cnb.cool/dot-me/ca-x/yunn-core:$version
platforms=(linux/amd64 linux/arm64)
work=$(mktemp -d "${RUNNER_TEMP:-/tmp}/cnb.XXXXXXXX")
trap 'rm -rf -- "$work"' EXIT
login=${CNB_TOKEN:-}
unset CNB_TOKEN
isolate() {
  export HOME="$work/$1"
  export DOCKER_CONFIG="$HOME/docker" REGCTL_CONFIG="$HOME/regctl.json"
  mkdir -p "$DOCKER_CONFIG"
}
isolate anonymous
reg=$work/regctl
curl --fail --silent --show-error --location --retry 3 --max-time 90 \
  https://github.com/regclient/regclient/releases/download/v0.12.1/regctl-linux-amd64 -o "$reg"
echo "8dce4cda2c628b0eda89665f7dbaf7fbbeeef0a9cd4b248a31d310ecad447fe6  $reg" | sha256sum --check --status
chmod 700 "$reg"
manifest() { "$reg" manifest get "$1" --format raw-body | sha256sum | awk '{print "sha256:" $1}'; }
inspect() {
  local ref=$1 platform actual
  for platform in "${platforms[@]}"; do
    actual=$("$reg" image inspect "$ref" --platform "$platform" --format '{{.OS}}/{{.Architecture}}') || return 1
    [[ $actual == "$platform" ]] || return 1
  done
}
# Only explicit manifest-not-found is permission to create a tag. Never
# overwrite a different digest, even on a retry after an interrupted upload.
exists() {
  local found
  if found=$("$reg" manifest head "$dst" 2>"$work/head.err"); then
    if [[ $found != "$digest" ]]; then echo "Conflicting immutable tag: $dst" >&2; exit 1; fi
    return 0
  fi
  if grep -Fq 'not found [http 404]' "$work/head.err"; then return 1; fi
  cat "$work/head.err" >&2; exit 1
}
digest=$("$reg" manifest head "$src:$version")
[[ $digest =~ ^sha256:[0-9a-f]{64}$ ]]
if [[ $operation == publish ]]; then
  [[ -n $login ]] || { echo 'CNB_TOKEN is not available to this repository.' >&2; exit 1; }
  inspect "$src@$digest"
  isolate push
  printf '%s' "$login" | "$reg" registry login docker.cnb.cool -u cnb --pass-stdin
  unset login
  "$reg" registry set docker.cnb.cool --blob-chunk 8388608 --blob-max 8388608
  if ! exists; then
    # Stage locally first. Reuse completed layers across retries on a slow link.
    stage="ocidir://$work/stage:validated"
    for delay in 0 5 20; do
      sleep "$delay"
      if "$reg" image copy "$src@$digest" "$stage"; then break; fi
    done
    [[ $(manifest "$stage") == "$digest" ]]
    for delay in 0 10 30; do
      sleep "$delay"
      if exists || "$reg" image copy "$stage" "$dst"; then break; fi
    done
    exists
  fi
  isolate anonymous
fi
# Run from a clean home, without either registry login. Check the exact
# manifest bytes and platform configurations, not just the presence of a tag.
verified=false
for delay in 0 4 12; do
  sleep "$delay"
  if [[ $(manifest "$dst") == "$digest" ]] && inspect "$dst"; then verified=true; break; fi
  if [[ $operation == verify ]]; then break; fi
done
[[ $verified == true && $("$reg" manifest head "$src:$version") == "$digest" ]]
if [[ $operation == publish ]]; then
  for platform in "${platforms[@]}"; do
    docker pull --quiet --platform "$platform" "$dst"
  done
fi
echo "Verified $dst $digest (${platforms[*]})"

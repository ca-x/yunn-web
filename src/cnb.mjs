// Resolved at build time by Pages; never send registry credentials to visitors.
/** @param {string | null | undefined} version */
export function cnBImage(version) {
  if (!version || !/^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$/.test(version)) return null;
  return process.env.CNB_VERIFIED_VERSION === version
    ? `docker.cnb.cool/dot-me/ca-x/yunn-core:${version}`
    : null;
}

import { execFileSync } from "node:child_process";
import { coreVersion } from "./core-version.mjs";

const read = (url, ...options) =>
  JSON.parse(
    execFileSync(
      "curl",
      ["-fsSL", "--max-time", "15", "--retry", "2", ...options, url],
      { encoding: "utf8" },
    ),
  );
const path = "ca-x/yunn-core";
const { token } = read(
  `https://ghcr.io/token?scope=repository:${path}:pull&service=ghcr.io`,
);
const registry = (endpoint) =>
  read(
    `https://ghcr.io/v2/${path}/${endpoint}`,
    "-H",
    `Authorization: Bearer ${token}`,
    "-H",
    "Accept: application/vnd.oci.image.index.v1+json,application/vnd.docker.distribution.manifest.list.v2+json",
  );
export const version = coreVersion(registry);

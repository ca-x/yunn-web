import { execFileSync } from "node:child_process";
import { gateway, plans } from "./prices.mjs";
const read = (url, ...options) =>
  JSON.parse(
    execFileSync(
      "curl",
      ["-fsSL", "--max-time", "15", "--retry", "2", ...options, url],
      { encoding: "utf8" },
    ),
  );
export let offers = [];
try {
  offers = plans(read(gateway));
} catch {
  console.warn("CherryStore unavailable");
}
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
export const version = registry("tags/list")
  .tags.filter((v) => /^\d+\.\d+\.\d+$/.test(v))
  .sort((a, b) => b.localeCompare(a, "en", { numeric: true }))
  .find((v) => {
    const list = registry("manifests/" + v).manifests;
    return ["amd64", "arm64"].every((arch) =>
      list?.some(
        ({ platform: p }) => p?.os === "linux" && p.architecture === arch,
      ),
    );
  });
if (!version) throw Error("No public multi-platform Core image");

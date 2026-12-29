import assert from "node:assert/strict";
import test from "node:test";
import { coreVersion } from "../src/core-version.mjs";

const page = [
  "0.3.44",
  ...Array.from({ length: 98 }, (_, i) => `build-${i}`),
  "0.3.45-amd64",
];
const amd64 = { platform: { os: "linux", architecture: "amd64" } };
const arm64 = { platform: { os: "linux", architecture: "arm64" } };

test("a newer complete Core can be beyond the first 100 raw tags", () => {
  const responses = new Map([
    ["tags/list?n=100", { tags: page }],
    [
      "tags/list?n=100&last=0.3.45-amd64",
      { tags: ["0.3.45", "0.3.99", "0.3.101-rc1", "0.3.100", "0.3.101"] },
    ],
    ["manifests/0.3.101", { manifests: [amd64] }],
    ["manifests/0.3.100", { manifests: [arm64, amd64] }],
  ]);
  assert.equal(coreVersion((path) => responses.get(path)), "0.3.100");
});

test("an exact full page can end with an empty page", () => {
  for (const end of [null, []]) {
    const version = coreVersion((path) => {
      if (path === "manifests/0.3.44") return { manifests: [amd64, arm64] };
      return { tags: path.includes("last=") ? end : page };
    });
    assert.equal(version, "0.3.44");
  }
});

test("fail the build rather than loop or publish a partial result", () => {
  assert.throws(() => coreVersion(() => ({ tags: page })), /did not advance/);
  assert.throws(() => coreVersion(() => ({})), /Invalid GHCR/);
  assert.throws(() => coreVersion(() => ({ tags: [] })), /No public/);
});

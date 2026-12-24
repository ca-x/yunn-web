import { execFileSync } from "node:child_process";
export const repo = "https://github.com/ca-x/yunn-web/releases";
const desktop = [
  "windows-amd64.zip",
  "macos-arm64.tar.gz",
  "macos-amd64.tar.gz",
  "linux-amd64.tar.gz",
  "linux-arm64.tar.gz",
  "windows-arm64.zip",
];
const endpoints = [
  "x86_64-pc-windows-msvc",
  "aarch64-apple-darwin",
  "x86_64-apple-darwin",
  "x86_64-unknown-linux-gnu",
  "aarch64-unknown-linux-gnu",
];
const systems = [
  "Windows x64",
  "macOS Apple Silicon",
  "macOS Intel",
  "Linux x64",
  "Linux ARM64",
  "Windows ARM64",
];
const api = (...args) =>
  JSON.parse(
    execFileSync("gh", ["api", ...args], {
      encoding: "utf8",
      maxBuffer: 32 * 1024 * 1024,
    }),
  );
export const releases = api(
  "--paginate",
  "--slurp",
  "repos/ca-x/yunn-web/releases?per_page=100",
)
  .flat()
  .filter(
    (r) =>
      !r.draft &&
      !r.prerelease &&
      /^(desktop|core|bridge|android|ipados|ios)-v\d+\.\d+\.\d+$/.test(r.tag_name),
  )
  .sort((a, b) =>
    b.tag_name
      .split("-v")[1]
      .localeCompare(a.tag_name.split("-v")[1], "en", { numeric: true }),
  );
export const groups = ["client", "bridge"].map((kind, i) => {
  const files = i
    ? endpoints.map((t) => `yunn-bridge-${t}.tar.gz`)
    : desktop.map((t) => "yunn-client-" + t);
  const checksum = i ? "BRIDGE-SHA256SUMS" : "SHA256SUMS";
  const release = releases.find(
    (r) =>
      (i ? /^(core|bridge)-/ : /^(desktop|core)-/).test(r.tag_name) &&
      [...(i ? files : files.slice(0, 4)), checksum].every((f) =>
        r.assets.some(
          (a) => a.name === f && a.state === "uploaded" && a.size > 0,
        ),
      ),
  );
  if (!release) throw Error("No complete release for " + kind);
  const tag = release.tag_name,
    base = `${repo}/download/${tag}/`;
  return {
    kind,
    version: tag.split("-v")[1],
    hash: base + checksum,
    links: files.map((f, j) => ({
      url: base + f,
      label: systems[j],
      ext: f.endsWith(".zip") ? "ZIP" : "TAR.GZ",
    })).filter((link) => release.assets.some((a) => a.state === "uploaded" && a.size > 0 && link.url === base + a.name)),
  };
});

export const mobile = ["android", "ipados", "ios"].flatMap((platform) => {
  const ext = platform === "android" ? "apk" : "ipa";
  const file = `yunn-client-${platform}-arm64.${ext}`;
  const sums = `${platform.toUpperCase()}-SHA256SUMS`;
  const release = releases.find(
    (r) =>
      r.tag_name.startsWith(platform + "-v") &&
      [file, sums].every((name) =>
        r.assets.some(
          (a) => a.name === name && a.state === "uploaded" && a.size > 0,
        ),
      ),
  );
  if (!release) return [];
  const base = `${repo}/download/${release.tag_name}/`;
  return [
    {
      platform,
      version: release.tag_name.split("-v")[1],
      url: base + file,
      hash: base + sums,
    },
  ];
});
export const android = mobile.find((item) => item.platform === "android");

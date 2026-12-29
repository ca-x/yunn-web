// GHCR paginates over all tags, including architecture-specific images.
// Advance on the last raw tag, not the last release that survived filtering.
export function coreVersion(registry) {
  const tags = new Set();
  const pageSize = 100;
  const query = new URLSearchParams({ n: String(pageSize) });
  for (;;) {
    const { tags: page } = registry(`tags/list?${query}`);
    if (page === null) break; // GHCR returns null after an exact full page.
    if (!Array.isArray(page)) throw Error("Invalid GHCR tag page");
    if (!page.length) break;
    const last = page.at(-1);
    if (tags.has(last)) throw Error("GHCR tag pagination did not advance");
    for (const tag of page) tags.add(tag);
    if (page.length < pageSize) break;
    query.set("last", last);
  }

  const version = [...tags]
    .filter((v) => /^\d+\.\d+\.\d+$/.test(v))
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
  return version;
}

import { mobile } from "../catalog.mjs";
// Only version identifiers leave the catalog. Core constructs its own trusted links.
export function GET() {
  return Response.json(
    Object.fromEntries(
      mobile.map(({ platform, version }) => [platform, version]),
    ),
  );
}

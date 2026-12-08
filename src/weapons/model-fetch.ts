// R5 load time (Paul, 2026-12-08: "why so long to load Blasters"). The
// blaster models are about 4.2 MB of plain .glb, and Cloudflare does not
// compress that file type, so every byte crossed the wire as is. The build
// writes a gzipped copy beside each one (tools/gzip-models.mjs, about a
// fifth of the size) and the page unzips it with the browser's own
// DecompressionStream. Anything wrong with the copy (missing, which the
// site answers with its 200 page, or not gzip) falls back to the plain file.

type Fetcher = (url: string) => Promise<Response>;

/** The model's bytes. `gz` asks for the gzipped copy first (the built
 *  game); the dev server and the tests read the plain file. */
export async function fetchModel(url: string, gz: boolean, fetcher: Fetcher = (u) => fetch(u)): Promise<ArrayBuffer> {
  if (gz && typeof DecompressionStream !== "undefined") {
    try {
      const r = await fetcher(`${url}.gz`);
      if (r.ok && r.body) {
        return await new Response(r.body.pipeThrough(new DecompressionStream("gzip"))).arrayBuffer();
      }
    } catch {
      // Not gzip: read the plain file below.
    }
  }
  const r = await fetcher(url);
  if (!r.ok) throw new Error(`${url}: ${r.status}`);
  return r.arrayBuffer();
}

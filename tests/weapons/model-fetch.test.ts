import { describe, it, expect } from "vitest";
import { fetchModel } from "../../src/weapons/model-fetch";

// R5 load time: the blaster models ship gzipped beside the plain file
// (Cloudflare does not compress .glb), and the page unzips them itself.

const plain = new Uint8Array([1, 2, 3, 4, 5, 6, 7, 8]);
async function gzip(b: Uint8Array): Promise<Uint8Array> {
  const out = new Response(new Blob([b as BlobPart]).stream().pipeThrough(new CompressionStream("gzip")));
  return new Uint8Array(await out.arrayBuffer());
}
function server(files: Record<string, Uint8Array | string>) {
  const asked: string[] = [];
  const fetcher = async (url: string) => {
    asked.push(url);
    const body = files[url];
    if (body === undefined) return new Response("<html>not found page</html>", { status: 200 });
    return new Response(body as BodyInit, { status: 200 });
  };
  return { asked, fetcher };
}

describe("fetchModel", () => {
  it("reads the gzipped copy when asked to and it exists", async () => {
    const s = server({ "/m/B01.glb.gz": await gzip(plain), "/m/B01.glb": plain });
    const buf = await fetchModel("/m/B01.glb", true, s.fetcher);
    expect(new Uint8Array(buf)).toEqual(plain);
    expect(s.asked).toEqual(["/m/B01.glb.gz"]);
  });
  it("falls back to the plain file when the gzipped copy is not gzip (a 200 page)", async () => {
    const s = server({ "/m/B01.glb": plain });
    const buf = await fetchModel("/m/B01.glb", true, s.fetcher);
    expect(new Uint8Array(buf)).toEqual(plain);
    expect(s.asked).toEqual(["/m/B01.glb.gz", "/m/B01.glb"]);
  });
  it("asks only for the plain file when not using the gzipped copies (dev, tests)", async () => {
    const s = server({ "/m/B01.glb": plain });
    await fetchModel("/m/B01.glb", false, s.fetcher);
    expect(s.asked).toEqual(["/m/B01.glb"]);
  });
});

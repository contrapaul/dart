import { existsSync, mkdirSync, readdirSync, readFileSync, rmSync, statSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import type { Plugin } from "vite";
import { DISK_ID, joinLevel, splitLevel } from "../src/level/disk-format";
import type { Level } from "../src/level/format";

// LVL-DISK: the dev server reads and writes levels as folders in the repo's
// levels/ (src/level/disk-format.ts has the folder's shape). `apply:
// "serve"`: only `npm run dev` has these routes, so the deployed site and
// its editor never do.
//   GET /__levels          the folders: [{ id, name, saved }]
//   GET /__levels/<id>     one level, with its GLBs back as data: URLs
//   PUT /__levels/<id>     writes one level (the body is the level JSON)

export function levelsDisk(root: string): Plugin {
  const levels = join(root, "levels");
  return {
    name: "dart-levels-disk",
    apply: "serve",
    configureServer(server) {
      server.middlewares.use("/__levels", (req, res) => {
        const send = (status: number, body: unknown) => {
          res.statusCode = status;
          res.setHeader("Content-Type", "application/json");
          res.end(JSON.stringify(body));
        };
        const id = (req.url ?? "/").replace(/^\/+|\/+$/g, "").split("?")[0]!;
        try {
          if (!id && req.method === "GET") {
            if (!existsSync(levels)) return send(200, []);
            const list = readdirSync(levels)
              .filter((d) => DISK_ID.test(d) && existsSync(join(levels, d, "level.json")))
              .map((d) => {
                const file = join(levels, d, "level.json");
                const level = JSON.parse(readFileSync(file, "utf8")) as Level;
                return { id: d, name: level.meta?.name ?? d, saved: statSync(file).mtimeMs };
              });
            return send(200, list);
          }
          if (!DISK_ID.test(id)) return send(400, { error: `${id} is not a level folder name` });
          const dir = join(levels, id);
          if (req.method === "GET") {
            if (!existsSync(join(dir, "level.json"))) return send(404, { error: `no level ${id}` });
            return send(200, joinLevel(readFileSync(join(dir, "level.json"), "utf8"), (p) => readFileSync(join(dir, p))));
          }
          if (req.method === "PUT") {
            const chunks: Buffer[] = [];
            req.on("data", (c: Buffer) => chunks.push(c));
            req.on("end", () => {
              try {
                const { json, files } = splitLevel(JSON.parse(Buffer.concat(chunks).toString("utf8")) as Level);
                mkdirSync(join(dir, "models"), { recursive: true });
                // A model the level no longer has leaves the folder too.
                const keep = new Set(files.map((f) => f.path));
                for (const name of readdirSync(join(dir, "models"))) {
                  if (!keep.has(`models/${name}`)) rmSync(join(dir, "models", name));
                }
                for (const f of files) writeFileSync(join(dir, f.path), f.bytes);
                writeFileSync(join(dir, "level.json"), json);
                send(200, { id });
              } catch (e) {
                send(400, { error: (e as Error).message });
              }
            });
            return;
          }
          send(405, { error: "GET or PUT" });
        } catch (e) {
          send(500, { error: (e as Error).message });
        }
      });
    },
  };
}

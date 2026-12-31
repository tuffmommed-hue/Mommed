// node render.mjs <outdir> <dur> <fps> <worker> <workers> <scale> [t,t,...]   (needs three + playwright)
import { createRequire } from "module"; import http from "http"; import fs from "fs"; import path from "path";
const [, , out, dur, fps, wi, wn, sc, ts] = process.argv, here = path.dirname(new URL(import.meta.url).pathname), three = process.env.THREE;
const { chromium } = createRequire(import.meta.url)("playwright");
const srv = http.createServer((q, r) => { if (q.url.split("?")[0] == "/") { r.setHeader("content-type", "text/html"); return r.end(`<body style="margin:0"><script>const SC=${sc}</script><script type="importmap">{"imports":{"three":"/three.js"}}</script><script type="module" src="/scene.js"></script>`); }
  const f = q.url == "/three.js" ? three : path.join(here, path.basename(q.url)); r.setHeader("content-type", f.endsWith("js") ? "text/javascript" : "application/json"); fs.createReadStream(f).on("error", () => r.end()).pipe(r); }).listen(0);
const b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] }), p = await b.newPage({ viewport: { width: Math.round(1080 * sc), height: Math.round(1920 * sc) } });
p.on("console", m => m.type() == "error" && console.log(m.text().slice(0, 600))); p.on("pageerror", e => console.log("ERR", e.message));
await p.goto(`http://localhost:${srv.address().port}/?loc=${process.env.LOC || ""}`); await p.waitForFunction("window.ready", { timeout: 90000 });
const N = ts ? ts.split(",").map(Number) : [...Array(Math.round(dur * fps)).keys()].filter(i => i % wn == wi), t0 = Date.now();
for (let k = 0; k < N.length; k++) { const f = path.join(out, (ts ? "s" + k : String(N[k]).padStart(5, "0")) + ".jpg"); if (!ts && fs.existsSync(f)) continue;
  const d = await p.evaluate(t => shot(t), ts ? N[k] : N[k] / fps); fs.writeFileSync(f, Buffer.from(d.split(",")[1], "base64")); }
console.log("done", N.length, ((Date.now() - t0) / N.length).toFixed(0), "ms/frame"); await b.close(); srv.close();

// node render-chunk.mjs --timeline work/timeline.json --a 0 --b 449 --out work/chunks/chunk_0000.mp4 [--concurrency 2] [--still 120 --out x.jpg]
import { renderFrames, renderMedia, renderStill, selectComposition } from "@remotion/renderer";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";

const arg = (k, d) => { const i = process.argv.indexOf("--" + k); return i > 0 ? process.argv[i + 1] : d; };
const timelinePath = arg("timeline", "work/timeline.json");
const timeline = JSON.parse(fs.readFileSync(timelinePath, "utf8"));
const serveUrl = path.resolve(arg("build", "build"));
const out = arg("out", "out.mp4");
const gl = arg("gl", "swiftshader");
const crf = Number(arg("crf", "17"));
const concurrency = Math.max(1, Math.min(Number(arg("concurrency", process.env.STUDIO_CONCURRENCY || "2")), os.cpus().length));
fs.mkdirSync(path.dirname(path.resolve(out)), { recursive: true });
const opts = { chromiumOptions: { gl }, timeoutInMilliseconds: 600000, browserExecutable: arg("browser", process.env.STUDIO_BROWSER) || null };

const comp = await selectComposition({ serveUrl, id: "Story", inputProps: { timeline }, ...opts });
if (arg("still") !== undefined) {
  await renderStill({ serveUrl, composition: comp, inputProps: { timeline }, frame: Number(arg("still")), output: out, imageFormat: "jpeg", jpegQuality: 92, ...opts });
  process.exit(0);
}
if (arg("sequence") !== undefined) {
  await renderFrames({ serveUrl, composition: comp, inputProps: { timeline }, outputDir: arg("sequence"), imageFormat: "jpeg", jpegQuality: 92, concurrency: 1, onFrameUpdate: () => {}, ...opts });
  process.exit(0);
}
const a = Number(arg("a", "0")), b = Number(arg("b", String(comp.durationInFrames - 1)));
const t0 = Date.now();
let last = 0;
await renderMedia({
  serveUrl, composition: comp, inputProps: { timeline }, codec: "h264", crf, pixelFormat: "yuv420p", x264Preset: "medium",
  imageFormat: "jpeg", jpegQuality: 92, frameRange: [a, b], outputLocation: out, muted: true, concurrency, ...opts,
  onProgress: ({ renderedFrames }) => {
    if (renderedFrames - last >= 20) { last = renderedFrames; console.log(`frames ${renderedFrames}/${b - a + 1} ${((Date.now() - t0) / 1000).toFixed(0)}s`); }
  },
});
fs.writeFileSync(out.replace(/\.mp4$/, ".json"), JSON.stringify({ frames: b - a + 1, seconds: (Date.now() - t0) / 1000 }));
console.log(`done ${b - a + 1} frames in ${((Date.now() - t0) / 1000).toFixed(1)}s (${((Date.now() - t0) / (b - a + 1) / 1000).toFixed(2)} s/frame)`);
process.exit(0);

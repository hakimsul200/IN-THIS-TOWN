// node render-chunk.mjs --timeline work/timeline.json --a 0 --b 449 --out work/chunks/chunk_0000.mp4 [--concurrency 2]
//   also: --still <frame> --out x.jpg   |   --sequence <dir>   (tests)
// Software GL modes are tried one after the other (newer Chrome builds dropped some of them): swangle, angle, swiftshader.
import { renderFrames, renderMedia, renderStill, selectComposition } from "@remotion/renderer";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";

const arg = (k, d) => { const i = process.argv.indexOf("--" + k); return i > 0 ? process.argv[i + 1] : d; };
const timeline = JSON.parse(fs.readFileSync(arg("timeline", "work/timeline.json"), "utf8"));
const serveUrl = path.resolve(arg("build", "build"));
const out = arg("out", "out.mp4");
const crf = Number(arg("crf", "17"));
const concurrency = Math.max(1, Math.min(Number(arg("concurrency", process.env.STUDIO_CONCURRENCY || "2")), os.cpus().length));
const modes = String(arg("gl", process.env.STUDIO_GL || "swangle,angle,swiftshader")).split(",").map((s) => s.trim()).filter(Boolean);
fs.mkdirSync(path.dirname(path.resolve(out)), { recursive: true });

const attempt = async (gl) => {
  const opts = { chromiumOptions: { gl }, timeoutInMilliseconds: 900000, browserExecutable: arg("browser", process.env.STUDIO_BROWSER) || null };
  const comp = await selectComposition({ serveUrl, id: "Story", inputProps: { timeline }, ...opts });
  if (arg("still") !== undefined) {
    await renderStill({ serveUrl, composition: comp, inputProps: { timeline }, frame: Number(arg("still")), output: out, imageFormat: "jpeg", jpegQuality: 92, ...opts });
    return;
  }
  if (arg("sequence") !== undefined) {
    await renderFrames({ serveUrl, composition: comp, inputProps: { timeline }, outputDir: arg("sequence"), imageFormat: "jpeg", jpegQuality: 92, concurrency: 1, onFrameUpdate: () => {}, ...opts });
    return;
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
  fs.writeFileSync(out.replace(/\.mp4$/, ".json"), JSON.stringify({ frames: b - a + 1, seconds: (Date.now() - t0) / 1000, gl }));
  console.log(`done ${b - a + 1} frames in ${((Date.now() - t0) / 1000).toFixed(1)}s (${((Date.now() - t0) / (b - a + 1) / 1000).toFixed(2)} s/frame) with gl=${gl}`);
};

let ok = false;
for (const gl of modes) {
  try {
    console.log(`trying gl=${gl}`);
    await attempt(gl);
    ok = true;
    break;
  } catch (e) {
    console.error(`Error: gl=${gl} failed: ${String(e && e.message ? e.message : e).split("\n").slice(0, 6).join(" | ")}`);
  }
}
process.exit(ok ? 0 : 1);

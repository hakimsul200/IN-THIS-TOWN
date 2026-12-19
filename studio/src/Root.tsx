import React from "react";
import { Composition } from "remotion";
import { Story } from "./story/Player";
import type { Timeline } from "./story/types";

const DEMO: Timeline = {
  fps: 30, width: 720, height: 1280, frames: 60, lang: "en", samples: 0,
  story: { cast: { a: { look: { skin: "#e4a878", shirt: "#3a86ff", pants: "#222831", shoes: "#f4f4f2", sole: "#e8402a", hair: "#4a2a14", hairStyle: "shaggy", accent: "#ffd166", print: "star", cheeks: "freckles", acc: {} } } }, objects: {}, places: { demo: { items: [{ part: "tree", pos: [3, -4] }] } } },
  shots: [{ t0: 0, t1: 2, id: "s0", place: "demo", mood: "day", cam: { focus: "a", size: "medium" }, actors: { a: { at: [0, 0], act: "wave", emo: "happy" } } }],
  captions: [{ t0: 0, t1: 2, text: "DEMO" }],
  caption_style: { font_family: "CapFont", size_pct_of_width: 5.8, top_pct: 17.6, color: "#ffffff", outline_color: "#000000", outline_px_at_720: 3, shadow_px_at_720: 3, max_width_pct: 88, italic: true, weight: 800, letter_spacing_em: 0 },
};

export const Root: React.FC = () => (
  <Composition
    id="Story"
    component={Story as React.FC<Record<string, unknown>>}
    durationInFrames={DEMO.frames}
    fps={DEMO.fps}
    width={DEMO.width}
    height={DEMO.height}
    defaultProps={{ timeline: DEMO } as Record<string, unknown>}
    calculateMetadata={({ props }) => {
      const tl = (props as unknown as { timeline: Timeline }).timeline;
      (globalThis as unknown as { __MSAA?: number }).__MSAA = tl.samples;
      return { durationInFrames: tl.frames, fps: tl.fps, width: tl.width, height: tl.height };
    }}
  />
);

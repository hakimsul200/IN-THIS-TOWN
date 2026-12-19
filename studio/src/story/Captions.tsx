// All-caps captions, always the same font and place. The text arrives already upper-cased (language aware) in the timeline.
import React from "react";
import { continueRender, delayRender, staticFile } from "remotion";
import type { CaptionStyle, TCaption } from "./types";

const FILES: [string, string, string, string][] = [
  // family, file, unicode-range, style
  ["CapFont", "fonts/montserrat-latin-800-italic.woff", "U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+2074,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD", "italic"],
  ["CapFont", "fonts/montserrat-latin-ext-800-italic.woff", "U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF", "italic"],
  ["CapFont", "fonts/montserrat-cyrillic-800-italic.woff", "U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116", "italic"],
  ["CapFont", "fonts/cairo-arabic-800-normal.woff", "U+0600-06FF,U+0750-077F,U+0870-088E,U+0890-0891,U+0897-08E1,U+08E3-08FF,U+200C-200E,U+2010-2011,U+204F,U+2E41,U+FB50-FDFF,U+FE70-FE74,U+FE76-FEFC", "normal"],
];
let loaded: Promise<void> | null = null;
const loadFonts = () => {
  if (!loaded)
    loaded = Promise.all(
      FILES.map(async ([fam, file, range, style]) => {
        const ff = new FontFace(fam, `url(${staticFile(file)})`, { weight: "800", style, unicodeRange: range });
        await ff.load();
        document.fonts.add(ff);
      }),
    ).then(() => undefined);
  return loaded;
};
export const useCaptionFonts = () => {
  const [h] = React.useState(() => delayRender("caption fonts"));
  React.useEffect(() => {
    loadFonts().then(() => continueRender(h), () => continueRender(h));
  }, [h]);
};

export const Captions: React.FC<{ caps: TCaption[]; t: number; st: CaptionStyle; width: number; height: number }> = ({ caps, t, st, width, height }) => {
  const c = caps.find((x) => t >= x.t0 && t < x.t1);
  if (!c) return null;
  const k = width / 720;
  const o = st.outline_px_at_720 * k, sh = st.shadow_px_at_720 * k;
  const ring = Array.from({ length: 16 }, (_, i) => {
    const a = (i / 16) * Math.PI * 2;
    return `${(Math.cos(a) * o).toFixed(1)}px ${(Math.sin(a) * o).toFixed(1)}px 0 ${st.outline_color}`;
  });
  ring.push(`0 ${sh}px 0 ${st.outline_color}`, `0 ${sh * 1.4}px ${sh * 1.2}px rgba(0,0,0,.45)`);
  return (
    <div style={{ position: "absolute", left: 0, width, top: height * (st.top_pct / 100), transform: "translateY(-50%)", display: "flex", justifyContent: "center", pointerEvents: "none" }}>
      <div dir="auto" style={{ maxWidth: width * (st.max_width_pct / 100), textAlign: "center", fontFamily: `${st.font_family}, "DejaVu Sans", Arial, sans-serif`, fontWeight: st.weight, fontStyle: st.italic ? "italic" : "normal", fontSize: width * (st.size_pct_of_width / 100), letterSpacing: `${st.letter_spacing_em}em`, color: st.color, textShadow: ring.join(","), lineHeight: 1.12 }}>
        {c.text}
      </div>
    </div>
  );
};

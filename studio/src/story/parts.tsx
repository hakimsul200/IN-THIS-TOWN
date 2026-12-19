// The parts catalogue: generic building blocks that story.json places by name. Nothing here is a story-specific place.
import React from "react";
import * as THREE from "three";
import { mulberry } from "../engine/mat/paint";
import { canvasTexture, geoOf, plastic } from "../rig/mat";
import { Box, Bush, concrete, Fence, grassMap, GRASS, Hydrant, House, Lamp, Mailbox, Tree } from "../rig/World";
import type { V3 } from "../rig/motion";
import type { Item, ObjectDef, P3, PlaceDef, Pos, Prim } from "./types";

const D2R = Math.PI / 180;
const v3 = (p: Pos | undefined, y0 = 0): V3 => (!p ? [0, y0, 0] : p.length === 2 ? [p[0], y0, p[1]] : [p[0], p[1], p[2]]);
const num = (x: unknown, d: number) => (typeof x === "number" ? x : d);
const str = (x: unknown, d: string) => (typeof x === "string" ? x : d);
const arr = <T,>(x: unknown, d: T[]) => (Array.isArray(x) ? (x as T[]) : d);

// ------------------------------------------------------------------ primitives
const geoFor = (p: Prim) => {
  const s = p.size;
  switch (p.shape) {
    case "box":
      return geoOf(`pb${s.join("|")}|${p.round ?? 0}`, () => (p.round ? rbox(s[0], s[1], s[2], p.round) : new THREE.BoxGeometry(s[0], s[1], s[2])));
    case "sphere":
      return geoOf("psph", () => new THREE.SphereGeometry(1, 24, 16));
    case "cylinder":
      return geoOf(`pcy${s[0]}|${s[1]}`, () => new THREE.CylinderGeometry(s[0], s[0], s[1], 20));
    default:
      return geoOf(`pco${s[0]}|${s[1]}`, () => new THREE.ConeGeometry(s[0], s[1], 20));
  }
};
import { rbox } from "../rig/mat";
export const PrimMesh: React.FC<{ p: Prim }> = ({ p }) => {
  const pos = v3(p.pos);
  const scale: V3 = p.shape === "sphere" ? (p.size.length === 1 ? [p.size[0], p.size[0], p.size[0]] : [p.size[0], p.size[1], p.size[2] ?? p.size[0]]) : [1, 1, 1];
  const mat = plastic(p.color, { rough: p.rough ?? 0.6, emissive: p.emissive, ei: p.ei, transparent: p.opacity !== undefined && p.opacity < 1, opacity: p.opacity });
  return <mesh geometry={geoFor(p)} material={mat} position={pos} rotation={p.rot ? [p.rot[0] * D2R, p.rot[1] * D2R, p.rot[2] * D2R] : undefined} scale={scale} castShadow={p.opacity === undefined || p.opacity > 0.9} receiveShadow />;
};
export const ObjectMesh: React.FC<{ def: ObjectDef }> = ({ def }) => (
  <>
    {def.parts.map((p, i) => (
      <PrimMesh key={i} p={p} />
    ))}
    {def.light ? <pointLight color={def.light.color} intensity={def.light.intensity ?? 2} distance={def.light.dist ?? 6} decay={2} /> : null}
  </>
);

// ------------------------------------------------------------------ ground & flat things
const GROUNDS: Record<string, string> = { grass: GRASS, sand: "#ecd49a", snow: "#eef4ff", dirt: "#8a6a45", concrete: "#9a9ca2", asphalt: "#34363c", floor: "#c9a77a", carpet: "#a35a5a", water: "#3d9ad6", stone: "#8a8f98", tile: "#d9dde3", mud: "#5a4430", moss: "#4a6a35" };
export const Ground: React.FC<{ g?: PlaceDef["ground"] }> = ({ g }) => {
  const type = g?.type ?? "grass";
  const color = g?.color ?? GROUNDS[type] ?? GRASS;
  const size = g?.size ?? 320;
  if (type === "grass")
    return <mesh geometry={geoOf(`gg${size}`, () => new THREE.PlaneGeometry(size, size))} material={plastic(color, { rough: 0.9, map: grassMap() })} rotation={[-Math.PI / 2, 0, 0]} receiveShadow />;
  if (type === "concrete" || type === "stone")
    return <mesh geometry={geoOf(`gc${size}`, () => new THREE.PlaneGeometry(size, size))} material={plastic(color, { rough: 0.85, map: concrete() })} rotation={[-Math.PI / 2, 0, 0]} receiveShadow />;
  return <Box s={[size, 0.3, size]} p={[0, -0.15, 0]} c={color} rough={type === "water" ? 0.15 : 0.95} cast={false} />;
};
const Patch: React.FC<{ it: Item }> = ({ it }) => {
  const size = arr<number>(it.size, [2, 2]);
  const y = num(it.y, 0.025);
  return <Box s={[size[0], 0.04, size[1]]} p={[v3(it.pos)[0], y, v3(it.pos)[2]]} r={[0, num(it.yaw, 0) * D2R, 0]} c={str(it.color, "#cccccc")} rough={num(it.rough, 0.9)} cast={false} />;
};
const Disc: React.FC<{ it: Item }> = ({ it }) => {
  const r = num(it.r, 1), c = str(it.color, "#3d9ad6");
  return <mesh geometry={geoOf(`disc${r}`, () => new THREE.CylinderGeometry(r, r, 0.05, 40))} material={plastic(c, { rough: num(it.rough, 0.3) })} position={[v3(it.pos)[0], num(it.y, 0.03), v3(it.pos)[2]]} receiveShadow />;
};

// ------------------------------------------------------------------ buildings
const winTex = (lit: number, seed: number, cols: number) =>
  canvasTexture(`win${lit}|${seed}|${cols}`, 128, 512, (g, W, H) => {
    const r = mulberry(seed);
    g.fillStyle = "#4a5568";
    g.fillRect(0, 0, W, H);
    const step = Math.floor(W / cols);
    for (let y = 6; y < H - 10; y += 22) for (let x = 6; x < W - 10; x += step) {
      g.fillStyle = r() < lit ? "#ffd987" : "#27364a";
      g.fillRect(x, y, Math.max(8, step - 8), 14);
    }
  });
const Building: React.FC<{ it: Item; seed: number }> = ({ it, seed }) => {
  const w = num(it.w, 6), h = num(it.h, 20), d = num(it.d, w), p = v3(it.pos);
  return <mesh geometry={geoOf(`bld${w}|${h}|${d}`, () => new THREE.BoxGeometry(w, h, d))} material={plastic(str(it.color, "#9fb4cf"), { rough: 0.35, map: winTex(num(it.lit, 0.55), seed, Math.max(2, Math.round(w / 1.6))) })} position={[p[0], h / 2, p[2]]} rotation={[0, num(it.yaw, 0) * D2R, 0]} castShadow receiveShadow />;
};

// ------------------------------------------------------------------ nature
const Leafy: React.FC<{ p: V3; s: number; c: [string, string, string]; seed: number }> = ({ p, s, c, seed }) => (
  <group position={p} scale={s} rotation={[0, seed, 0]}>
    <PrimMesh p={{ shape: "cylinder", size: [0.16, 2.2], pos: [0, 1.1, 0], color: "#6a3f22" }} />
    <PrimMesh p={{ shape: "sphere", size: [1.25], pos: [0, 2.9, 0], color: c[0] }} />
    <PrimMesh p={{ shape: "sphere", size: [0.85], pos: [0.7, 2.5, 0.3], color: c[1] }} />
    <PrimMesh p={{ shape: "sphere", size: [0.8], pos: [-0.6, 2.4, -0.3], color: c[2] }} />
  </group>
);
const Pine: React.FC<{ p: V3; s: number; snow: boolean; c: string }> = ({ p, s, snow, c }) => (
  <group position={p} scale={s}>
    <PrimMesh p={{ shape: "cylinder", size: [0.2, 1.4], pos: [0, 0.7, 0], color: "#6b4226" }} />
    {[0, 1, 2, 3].map((i) => (
      <group key={i}>
        <PrimMesh p={{ shape: "cone", size: [1.5 - i * 0.3, 1.6], pos: [0, 1.8 + i * 0.95, 0], color: snow ? "#f4f8ff" : i % 2 ? c : "#235c2d" }} />
        {snow ? <PrimMesh p={{ shape: "cone", size: [1.42 - i * 0.3, 1.5], pos: [0, 1.65 + i * 0.95, 0], color: "#2a6f35" }} /> : null}
      </group>
    ))}
  </group>
);
const Palm: React.FC<{ p: V3; s: number; lean: number }> = ({ p, s, lean }) => (
  <group position={p} scale={s} rotation={[0, 0, lean]}>
    <PrimMesh p={{ shape: "cylinder", size: [0.16, 3.4], pos: [0, 1.7, 0], color: "#a9774a" }} />
    {Array.from({ length: 7 }, (_, i) => (
      <group key={i} position={[0, 3.4, 0]} rotation={[0, (i / 7) * Math.PI * 2, 0.9]}>
        <PrimMesh p={{ shape: "box", size: [1.5, 0.05, 0.4], pos: [0.75, 0, 0], color: i % 2 ? "#2f9a43" : "#3fae4f" }} />
      </group>
    ))}
  </group>
);
const Flower: React.FC<{ p: V3; c: string; s: number }> = ({ p, c, s }) => (
  <group position={p} scale={s}>
    <PrimMesh p={{ shape: "cylinder", size: [0.015, 0.45], pos: [0, 0.225, 0], color: "#3f8f35" }} />
    <PrimMesh p={{ shape: "sphere", size: [0.08], pos: [0, 0.48, 0], color: c }} />
    <PrimMesh p={{ shape: "sphere", size: [0.035], pos: [0, 0.5, 0.05], color: "#ffd23a" }} />
  </group>
);
const Cactus: React.FC<{ p: V3; s: number }> = ({ p, s }) => (
  <group position={p} scale={s}>
    <PrimMesh p={{ shape: "cylinder", size: [0.2, 1.8], pos: [0, 0.9, 0], color: "#3f8f4a" }} />
    <PrimMesh p={{ shape: "sphere", size: [0.2], pos: [0, 1.8, 0], color: "#3f8f4a" }} />
    <PrimMesh p={{ shape: "box", size: [0.5, 0.22, 0.22], pos: [-0.3, 0.9, 0], color: "#3f8f4a", round: 0.08 }} />
    <PrimMesh p={{ shape: "cylinder", size: [0.12, 0.6], pos: [-0.5, 1.1, 0], color: "#3f8f4a" }} />
  </group>
);
const Rock: React.FC<{ p: V3; s: number; c: string }> = ({ p, s, c }) => (
  <mesh geometry={geoOf("rockd", () => new THREE.DodecahedronGeometry(1, 0))} material={plastic(c, { rough: 0.85, flat: true })} position={[p[0], p[1] + 0.4 * s, p[2]]} scale={[s, s * 0.7, s * 0.9]} rotation={[0.2, 0.6, 0.1]} castShadow receiveShadow />
);
const Mountain: React.FC<{ p: V3; r: number; h: number; c: string; snow: boolean }> = ({ p, r, h, c, snow }) => (
  <group position={p}>
    <PrimMesh p={{ shape: "cone", size: [r, h], pos: [0, h / 2, 0], color: c }} />
    {snow ? <PrimMesh p={{ shape: "cone", size: [r * 0.42, h * 0.38], pos: [0, h * 0.81, 0], color: "#f4f8ff" }} /> : null}
  </group>
);
const Hill: React.FC<{ p: V3; r: number; c: string }> = ({ p, r, c }) => (
  <mesh geometry={geoOf("hillS", () => new THREE.SphereGeometry(1, 20, 10))} material={plastic(c, { rough: 1 })} position={[p[0], -r * 0.62, p[2]]} scale={[r * 1.6, r, r]} />
);

// ------------------------------------------------------------------ street & yard
const Bench: React.FC<{ c: string }> = ({ c }) => (
  <group>
    <Box s={[1.6, 0.08, 0.5]} p={[0, 0.5, 0]} c={c} />
    <Box s={[1.6, 0.5, 0.07]} p={[0, 0.82, -0.22]} c={c} />
    <Box s={[0.08, 0.5, 0.45]} p={[-0.7, 0.25, 0]} c="#2b2f36" />
    <Box s={[0.08, 0.5, 0.45]} p={[0.7, 0.25, 0]} c="#2b2f36" />
  </group>
);
const Bin: React.FC<{ c: string }> = ({ c }) => (
  <group>
    <PrimMesh p={{ shape: "cylinder", size: [0.26, 0.8], pos: [0, 0.4, 0], color: c, rough: 0.5 }} />
    <PrimMesh p={{ shape: "cylinder", size: [0.28, 0.06], pos: [0, 0.83, 0], color: "#3a3f46" }} />
    <PrimMesh p={{ shape: "cylinder", size: [0.04, 0.08], pos: [0, 0.9, 0], color: "#3a3f46" }} />
  </group>
);
const Car: React.FC<{ c: string }> = ({ c }) => (
  <group>
    <Box s={[3.6, 0.7, 1.6]} p={[0, 0.65, 0]} c={c} round={0.15} />
    <Box s={[1.9, 0.6, 1.45]} p={[-0.2, 1.2, 0]} c={c} round={0.15} />
    <Box s={[1.7, 0.4, 1.5]} p={[-0.2, 1.25, 0]} c="#8fd0f0" rough={0.2} />
    {[[-1.1, 0.8], [1.1, 0.8], [-1.1, -0.8], [1.1, -0.8]].map(([x, z], i) => (
      <PrimMesh key={i} p={{ shape: "cylinder", size: [0.32, 0.25], pos: [x, 0.32, z], rot: [90, 0, 0], color: "#1f2227" }} />
    ))}
    <Box s={[0.1, 0.2, 1.2]} p={[1.8, 0.7, 0]} c="#fff6c8" />
  </group>
);
const Sign: React.FC<{ it: Item }> = ({ it }) => (
  <group>
    <Box s={[0.1, num(it.h, 2), 0.1]} p={[0, num(it.h, 2) / 2, 0]} c="#6a4a2a" />
    <Box s={[num(it.w, 1.4), 0.7, 0.07]} p={[0, num(it.h, 2) - 0.2, 0.05]} c={str(it.color, "#e8c24a")} round={0.04} />
  </group>
);
const Tent: React.FC<{ c: string }> = ({ c }) => (
  <group>
    <PrimMesh p={{ shape: "cone", size: [1.5, 1.7], pos: [0, 0.85, 0], rot: [0, 45, 0], color: c }} />
    <Box s={[0.55, 1.0, 0.05]} p={[0, 0.5, 1.02]} c="#1f2430" />
  </group>
);
const Campfire: React.FC = () => (
  <group>
    {Array.from({ length: 8 }, (_, i) => (
      <PrimMesh key={i} p={{ shape: "sphere", size: [0.14], pos: [Math.cos(i * 0.785) * 0.7, 0.12, Math.sin(i * 0.785) * 0.7], color: "#8f8c86" }} />
    ))}
    <PrimMesh p={{ shape: "box", size: [0.9, 0.12, 0.14], pos: [0, 0.15, 0], rot: [0, 30, 10], color: "#6b4226" }} />
    <PrimMesh p={{ shape: "box", size: [0.9, 0.12, 0.14], pos: [0, 0.15, 0], rot: [0, -30, -10], color: "#6b4226" }} />
    <PrimMesh p={{ shape: "cone", size: [0.28, 0.7], pos: [0, 0.55, 0], color: "#ff7a1a", emissive: "#ff5a00", ei: 1.4 }} />
    <PrimMesh p={{ shape: "cone", size: [0.16, 0.5], pos: [0, 0.5, 0], color: "#ffd23a", emissive: "#ffb300", ei: 1.6 }} />
    <pointLight position={[0, 0.9, 0]} color="#ff9a4a" intensity={6} distance={10} decay={2} />
  </group>
);
const Snowman: React.FC<{ hat: string }> = ({ hat }) => (
  <group>
    <PrimMesh p={{ shape: "sphere", size: [0.55], pos: [0, 0.5, 0], color: "#fafcff" }} />
    <PrimMesh p={{ shape: "sphere", size: [0.4], pos: [0, 1.25, 0], color: "#fafcff" }} />
    <PrimMesh p={{ shape: "sphere", size: [0.28], pos: [0, 1.8, 0], color: "#fafcff" }} />
    <PrimMesh p={{ shape: "cone", size: [0.04, 0.35], pos: [0, 1.78, 0.4], rot: [90, 0, 0], color: "#ff7a1a" }} />
    <PrimMesh p={{ shape: "cylinder", size: [0.2, 0.28], pos: [0, 2.17, 0], color: hat }} />
  </group>
);
const Umbrella: React.FC<{ a: string; b: string }> = ({ a, b }) => (
  <group rotation={[0, 0, 0.12]}>
    <PrimMesh p={{ shape: "cylinder", size: [0.03, 2.1], pos: [0, 1.05, 0], color: "#f1f1f1" }} />
    <PrimMesh p={{ shape: "cone", size: [1.3, 0.5], pos: [0, 2.2, 0], color: a }} />
    <PrimMesh p={{ shape: "cone", size: [1.31, 0.49], pos: [0, 2.21, 0], rot: [0, 45, 0], color: b }} />
  </group>
);
const Balloon: React.FC<{ c: string; h: number }> = ({ c, h }) => (
  <group>
    <PrimMesh p={{ shape: "cylinder", size: [0.01, h], pos: [0, h / 2, 0], color: "#ffffff" }} />
    <PrimMesh p={{ shape: "sphere", size: [0.32, 0.37, 0.32], pos: [0, h + 0.3, 0], color: c, rough: 0.3 }} />
  </group>
);

// ------------------------------------------------------------------ indoors
const Bed: React.FC<{ it: Item }> = ({ it }) => {
  const w = num(it.w, 1.6), d = num(it.d, 2.1);
  return (
    <group>
      <Box s={[w + 0.1, 0.35, d + 0.1]} p={[0, 0.2, 0]} c={str(it.frame, "#8a5a34")} />
      <Box s={[w, 0.25, d]} p={[0, 0.5, 0]} c={str(it.sheet, "#f4efe4")} round={0.08} />
      <Box s={[w, 0.12, d * 0.6]} p={[0, 0.68, d * 0.2]} c={str(it.blanket, "#3a86ff")} round={0.06} />
      <Box s={[w + 0.1, 0.9, 0.12]} p={[0, 0.65, -d / 2 - 0.02]} c={str(it.frame, "#8a5a34")} />
      <Box s={[w * 0.55, 0.14, 0.4]} p={[0, 0.7, -d / 2 + 0.35]} c={str(it.pillow, "#ffffff")} round={0.06} />
    </group>
  );
};
const Table: React.FC<{ it: Item }> = ({ it }) => {
  const w = num(it.w, 1.4), d = num(it.d, 0.8), h = num(it.h, 0.75), c = str(it.color, "#a87a4a");
  return (
    <group>
      <Box s={[w, 0.07, d]} p={[0, h, 0]} c={c} />
      {[[-1, -1], [1, -1], [-1, 1], [1, 1]].map(([x, z], i) => (
        <Box key={i} s={[0.07, h, 0.07]} p={[(x * (w - 0.1)) / 2, h / 2, (z * (d - 0.1)) / 2]} c={c} />
      ))}
    </group>
  );
};
const Chair: React.FC<{ c: string }> = ({ c }) => (
  <group>
    <Box s={[0.5, 0.06, 0.5]} p={[0, 0.5, 0]} c={c} />
    <Box s={[0.5, 0.55, 0.06]} p={[0, 0.8, -0.22]} c={c} />
    {[[-1, -1], [1, -1], [-1, 1], [1, 1]].map(([x, z], i) => (
      <Box key={i} s={[0.05, 0.5, 0.05]} p={[x * 0.22, 0.25, z * 0.22]} c={c} />
    ))}
  </group>
);
const Wall: React.FC<{ it: Item }> = ({ it }) => {
  const a = arr<number>(it.from, [0, 0]), b = arr<number>(it.to, [4, 0]), h = num(it.h, 3), th = num(it.thick, 0.2);
  const len = Math.hypot(b[0] - a[0], b[1] - a[1]);
  return <Box s={[len, h, th]} p={[(a[0] + b[0]) / 2, h / 2, (a[1] + b[1]) / 2]} r={[0, -Math.atan2(b[1] - a[1], b[0] - a[0]), 0]} c={str(it.color, "#efe6d6")} rough={0.9} />;
};
const WindowFrame: React.FC<{ it: Item }> = ({ it }) => {
  const w = num(it.w, 1.2), h = num(it.h, 1.4);
  return (
    <group>
      <Box s={[w + 0.16, h + 0.16, 0.08]} p={[0, h / 2, 0]} c="#f4f4f2" />
      <Box s={[w, h, 0.1]} p={[0, h / 2, 0.01]} c={str(it.glass, "#9fd4f5")} rough={0.15} cast={false} />
      <Box s={[0.05, h, 0.12]} p={[0, h / 2, 0.02]} c="#f4f4f2" />
      <Box s={[w, 0.05, 0.12]} p={[0, h / 2, 0.02]} c="#f4f4f2" />
    </group>
  );
};

// ------------------------------------------------------------------ the item dispatcher
export type Ctx = { objects: Record<string, ObjectDef>; seed: number };
const Fenced: React.FC<{ it: Item }> = ({ it }) => {
  const a = arr<number>(it.from, [-4, 0]), b = arr<number>(it.to, [4, 0]);
  const len = Math.hypot(b[0] - a[0], b[1] - a[1]);
  return (
    <group position={[a[0], 0, a[1]]} rotation={[0, -Math.atan2(b[1] - a[1], b[0] - a[0]), 0]}>
      <Fence x0={0} x1={len} z={0} />
    </group>
  );
};
export const PartView: React.FC<{ it: Item; ctx: Ctx; k: number }> = ({ it, ctx, k }) => {
  const rnd = mulberry(ctx.seed * 131 + k * 7 + 1);
  const p = v3(it.pos);
  const s = num(it.s, 1);
  const c = str(it.color, "");
  let node: React.ReactNode = null;
  const wrap = (n: React.ReactNode) => (
    <group position={p} rotation={[0, num(it.yaw, 0) * D2R, 0]} scale={s}>
      {n}
    </group>
  );
  if (it.obj) {
    const def = ctx.objects[it.obj];
    return def ? wrap(<ObjectMesh def={def} />) : null;
  }
  switch (it.part) {
    case "patch": return <Patch it={it} />;
    case "disc": return <Disc it={it} />;
    case "house":
      return <House p={p} yaw={num(it.yaw, 0) * D2R} w={num(it.w, 7)} h={num(it.h, 3.4)} d={num(it.d, 6)} wall={str(it.wall, "#f2d36b")} roof={str(it.roof, "#7a3b2e")} trim={str(it.trim, "#ffffff")} door={str(it.door, "#2f6fb6")} garage={!!it.garage} tex={it.tex === "brick" ? "brick" : "siding"} />;
    case "building": return <Building it={it} seed={ctx.seed + k} />;
    case "tree": {
      const kind = str(it.kind, "round");
      if (kind === "pine") node = <Pine p={[0, 0, 0]} s={1} snow={!!it.snow} c={str(it.leaf, "#2a6f35")} />;
      else if (kind === "palm") node = <Palm p={[0, 0, 0]} s={1} lean={num(it.lean, (rnd() - 0.5) * 0.3)} />;
      else if (kind === "leafy") {
        const cc = arr<string>(it.leaves, ["#3f8c2c", "#2f7a26", "#22501c"]);
        node = <Leafy p={[0, 0, 0]} s={1} c={[cc[0], cc[1] ?? cc[0], cc[2] ?? cc[0]]} seed={rnd() * 6} />;
      } else node = <Tree p={[0, 0, 0]} s={1} seed={rnd() * 6} />;
      return wrap(node);
    }
    case "bush": return <Bush p={p} s={s} c={c || "#3f9a36"} />;
    case "flower": return <Flower p={p} c={c || ["#ff5a7a", "#ffd23a", "#ffffff", "#9a6bff", "#ff9a3a"][Math.floor(rnd() * 5)]} s={s} />;
    case "rock": return <Rock p={p} s={s} c={c || "#8f8c86"} />;
    case "mountain": return <Mountain p={p} r={num(it.r, 20)} h={num(it.h, 30)} c={c || "#7a8896"} snow={it.snow !== false} />;
    case "hill": return <Hill p={p} r={num(it.r, 30)} c={c || "#6aa860"} />;
    case "cactus": return <Cactus p={p} s={s} />;
    case "lamp": return <Lamp p={p} />;
    case "mailbox": return <Mailbox p={p} c={c || "#3a86ff"} yaw={num(it.yaw, 0) * D2R} />;
    case "hydrant": return <Hydrant p={p} />;
    case "fence": return <Fenced it={it} />;
    case "bench": return wrap(<Bench c={c || "#8a5a34"} />);
    case "bin": return wrap(<Bin c={c || "#4a8a5a"} />);
    case "car": return wrap(<Car c={c || "#e63946"} />);
    case "sign": return wrap(<Sign it={it} />);
    case "tent": return wrap(<Tent c={c || "#e63946"} />);
    case "campfire": return wrap(<Campfire />);
    case "snowman": return wrap(<Snowman hat={c || "#e63946"} />);
    case "umbrella": return wrap(<Umbrella a={str(it.a, "#e63946")} b={str(it.b, "#ffffff")} />);
    case "balloon": return wrap(<Balloon c={c || "#e63946"} h={num(it.h, 3)} />);
    case "bed": return wrap(<Bed it={it} />);
    case "table": return wrap(<Table it={it} />);
    case "chair": return wrap(<Chair c={c || "#8a5a34"} />);
    case "wall": return <Wall it={it} />;
    case "window": return wrap(<WindowFrame it={it} />);
    case "light": return <pointLight position={p} color={str(it.color, "#ffd9a0")} intensity={num(it.intensity, 4)} distance={num(it.dist, 12)} decay={2} />;
    case "box": case "sphere": case "cylinder": case "cone":
      return <PrimMesh p={{ shape: it.part, size: arr<number>(it.size, [1, 1, 1]), pos: it.pos, rot: it.rot as P3 | undefined, color: c || "#cccccc", rough: num(it.rough, 0.6), round: num(it.round, 0), emissive: it.emissive as string | undefined, ei: it.ei as number | undefined, opacity: it.opacity as number | undefined }} />;
    default: return null;
  }
};

/** expands scatter / row operators into plain items (deterministic) */
export const expand = (items: Item[]): Item[] => {
  const out: Item[] = [];
  for (const it of items) {
    if (it.scatter) {
      const sc = it.scatter;
      const r = mulberry((sc.seed ?? 1) * 977 + 13);
      let made = 0, tries = 0;
      while (made < sc.count && tries < sc.count * 20) {
        tries++;
        const x = sc.area[0] + r() * (sc.area[2] - sc.area[0]);
        const z = sc.area[1] + r() * (sc.area[3] - sc.area[1]);
        if (sc.avoid?.some((a) => x > a[0] && x < a[2] && z > a[1] && z < a[3])) continue;
        const o: Item = { ...it, scatter: undefined, pos: [x, z], yaw: r() * 360, s: (it.s ?? 1) * (sc.scale ? sc.scale[0] + r() * (sc.scale[1] - sc.scale[0]) : 1) };
        for (const [kk, vals] of Object.entries(sc.vary ?? {})) o[kk] = vals[Math.floor(r() * vals.length)];
        out.push(o);
        made++;
      }
    } else if (it.row) {
      const { from, to, count, align } = it.row;
      for (let i = 0; i < count; i++) {
        const u = count === 1 ? 0.5 : i / (count - 1);
        out.push({ ...it, row: undefined, pos: [from[0] + (to[0] - from[0]) * u, from[1] + (to[1] - from[1]) * u], yaw: align ? (-Math.atan2(to[1] - from[1], to[0] - from[0]) * 180) / Math.PI + (it.yaw ?? 0) : it.yaw });
      }
    } else out.push(it);
  }
  return out;
};

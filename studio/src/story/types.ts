// story.json -> timeline.json types. Positions are metres [x, z] or [x, y, z]; angles in degrees; y is up; +z is towards the default camera.
import type { Look } from "../rig/Blocky";

export type P2 = [number, number];
export type P3 = [number, number, number];
export type Pos = P2 | P3;

export type Prim = {
  shape: "box" | "sphere" | "cylinder" | "cone";
  /** box: [w,h,d] | sphere: [rx,ry,rz] or [r] | cylinder/cone: [r,h] */
  size: number[];
  pos?: Pos;
  rot?: P3; // degrees
  color: string;
  rough?: number;
  round?: number; // box corner radius
  emissive?: string;
  ei?: number; // emissive intensity
  opacity?: number;
};
export type ObjectDef = {
  parts: Prim[];
  /** stems (lower case) of the spoken words that mean this object; the camera is cut to it on that word */
  words?: string[];
  /** optional soft light that travels with the object */
  light?: { color: string; intensity?: number; dist?: number };
};

export type Item = {
  part?: string;
  obj?: string;
  pos?: Pos;
  yaw?: number;
  s?: number;
  scatter?: { count: number; area: [number, number, number, number]; seed?: number; scale?: [number, number]; vary?: Record<string, unknown[]>; avoid?: [number, number, number, number][] };
  row?: { from: P2; to: P2; count: number; align?: boolean };
  [k: string]: unknown;
};

export type PlaceDef = {
  ground?: { type?: string; color?: string; size?: number };
  mood?: Mood;
  items?: Item[];
  /** the camera never leaves this box [x0, z0, x1, z1, maxY] (rooms: keeps it inside the walls) */
  bounds?: [number, number, number, number, number?];
};
export type Mood = "day" | "golden" | "dusk" | "night" | "cold" | "lamp";

export type CamSpec = {
  /** an actor id | "obj:<id>" | [x,y,z] | "center" */
  focus?: string | number[];
  size?: "extreme_close" | "close" | "medium" | "full" | "wide" | "establishing";
  angle?: string; // front | left | right | back | low | high | over_shoulder | side | az:<deg>
  move?: string; // push | pull | orbit_left | orbit_right | pan_left | pan_right | rise | fall | drift | handheld
  /** extra vertical aim shift (m) */
  lift?: number;
};
export type ActorSpec = {
  at?: Pos;
  to?: Pos;
  face?: string | number; // cam | left | right | away | toward | <deg> | <actor id>
  act?: string;
  emo?: string;
  hold?: string;
  hand?: "L" | "R";
  vis?: boolean;
};
export type ShotObj = { id: string; at?: Pos; to?: Pos; yaw?: number; s?: number; fly?: boolean };
export type Shot = { place?: string; mood?: Mood; cam?: CamSpec; actors?: Record<string, ActorSpec>; objects?: ShotObj[]; on?: string; note?: string };
export type Line = { text: string; shots: Shot[] };
export type Story = {
  version?: number;
  title?: string;
  lang?: string;
  cast: Record<string, { look: Look; scale?: number; words?: string[] }>;
  objects?: Record<string, ObjectDef>;
  places: Record<string, PlaceDef>;
  lines: Line[];
};

// ---- timeline.json (made by pipeline/prepare.py, played by Player.tsx)
export type TShot = Shot & { t0: number; t1: number; id: string; place: string; mood: Mood; cam: CamSpec };
export type TCaption = { t0: number; t1: number; text: string };
export type CaptionStyle = {
  font_family: string;
  size_pct_of_width: number;
  top_pct: number;
  color: string;
  outline_color: string;
  outline_px_at_720: number;
  shadow_px_at_720: number;
  max_width_pct: number;
  italic: boolean;
  weight: number;
  letter_spacing_em: number;
  uppercase?: boolean;
};
export type Timeline = {
  fps: number;
  width: number;
  height: number;
  frames: number;
  lang: string;
  samples: number;
  story: Pick<Story, "cast" | "objects" | "places">;
  shots: TShot[];
  captions: TCaption[];
  caption_style: CaptionStyle;
  /** test only: frame i shows shot preview[i].shot at progress preview[i].u */
  preview?: { shot: number; u: number }[];
};

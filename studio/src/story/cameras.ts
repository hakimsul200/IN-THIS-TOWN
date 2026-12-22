// The camera never stops: every shot gets a base drift plus the requested move. Subject = actor, object or point.
import { aim } from "../engine/core/rig";
import type { Cam } from "../engine/core/View";
import type { V3 } from "../rig/motion";
import type { CamSpec } from "./types";

const SIZES = { extreme_close: { d: 1.8, fov: 40 }, close: { d: 2.4, fov: 42 }, medium: { d: 3.8, fov: 46 }, full: { d: 5.4, fov: 48 }, wide: { d: 9, fov: 54 }, establishing: { d: 15, fov: 58 } } as const;
const ANGLES: Record<string, { az: number; h: number }> = {
  front: { az: 0, h: 0.12 }, left: { az: -0.7, h: 0.12 }, right: { az: 0.7, h: 0.12 }, side: { az: 1.5, h: 0.1 }, back: { az: Math.PI, h: 0.15 },
  over_shoulder: { az: Math.PI - 0.45, h: 0.2 }, low: { az: 0.25, h: -0.3 }, high: { az: 0.25, h: 0.75 }, top: { az: 0, h: 1.8 },
};

export type Box3 = [number, number, number, number, number, number]; // x0 y0 z0 x1 y1 z1

export const camAt = (spec: CamSpec, focus: V3, focusYaw: number | null, u: number, tg: number, bounds?: [number, number, number, number, number?], obstacles?: Box3[], onObject = false): Cam => {
  const sz = SIZES[spec.size === "extreme_close" ? "close" : spec.size ?? "medium"] ?? SIZES.medium;
  const ang = spec.angle ?? "front";
  let az = 0, h = 0.12;
  if (ang.startsWith("az:")) az = (parseFloat(ang.slice(3)) * Math.PI) / 180;
  else {
    const a = ANGLES[ang] ?? ANGLES.front;
    az = a.az; h = a.h;
  }
  if (focusYaw !== null && !ang.startsWith("az:")) az += focusYaw;
  // keep the camera on the viewer's side of the set (never behind a wall) unless a back view was asked for
  if (ang !== "back" && ang !== "over_shoulder") {
    az = Math.atan2(Math.sin(az), Math.cos(az));
    az = Math.max(-0.9, Math.min(0.9, az));
  }
  let d = onObject ? Math.max(sz.d, 2.6) : sz.d, lift = 0, pan = 0;
  const mv = spec.move ?? "drift";
  // base drift: always on
  az += 0.09 * u;
  d *= 1 - 0.035 * u;
  switch (mv) {
    case "push": d *= 1 - 0.22 * u; break;
    case "pull": d *= 1 + 0.2 * u; break;
    case "orbit_left": az -= 0.42 * u; break;
    case "orbit_right": az += 0.42 * u; break;
    case "pan_left": pan = -0.7 * (u - 0.5); break;
    case "pan_right": pan = 0.7 * (u - 0.5); break;
    case "rise": lift = 0.55 * u; break;
    case "fall": lift = -0.4 * u; break;
    case "handheld": az += 0.025 * Math.sin(tg * 7.3); lift += 0.02 * Math.sin(tg * 9.1); break;
    default: break;
  }
  const f: V3 = [focus[0] + Math.cos(az) * pan, focus[1] + (spec.lift ?? 0), focus[2] - Math.sin(az) * pan];
  const hh = h * d + lift;
  const pos: V3 = [f[0] + Math.sin(az) * d, Math.max(0.3, f[1] + hh), f[2] + Math.cos(az) * d];
  if (bounds) {
    const m = 0.35;
    pos[0] = Math.min(bounds[2] - m, Math.max(bounds[0] + m, pos[0]));
    pos[2] = Math.min(bounds[3] - m, Math.max(bounds[1] + m, pos[2]));
    if (bounds[4] !== undefined) pos[1] = Math.min(bounds[4] - 0.3, pos[1]);
  }
  // never inside a house, car or tree: step out along the shortest way
  for (let k = 0; k < 5 && obstacles; k++) {
    let moved = false;
    for (const b of obstacles) {
      const m = 0.45;
      if (pos[0] > b[0] - m && pos[0] < b[3] + m && pos[1] > b[1] - m && pos[1] < b[4] + m && pos[2] > b[2] - m && pos[2] < b[5] + m) {
        const dx = Math.min(pos[0] - (b[0] - m), b[3] + m - pos[0]), dz = Math.min(pos[2] - (b[2] - m), b[5] + m - pos[2]), dy = b[4] + m - pos[1];
        if (dz <= dx && dz <= dy * 1.5) pos[2] = pos[2] - (b[2] - m) < b[5] + m - pos[2] ? b[2] - m : b[5] + m;
        else if (dx <= dy * 1.5) pos[0] = pos[0] - (b[0] - m) < b[3] + m - pos[0] ? b[0] - m : b[3] + m;
        else pos[1] = b[4] + m;
        moved = true;
      }
    }
    if (!moved) break;
  }
  return aim(pos, f, sz.fov, 0.5);
};

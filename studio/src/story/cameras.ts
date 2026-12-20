// The camera never stops: every shot gets a base drift plus the requested move. Subject = actor, object or point.
import { aim } from "../engine/core/rig";
import type { Cam } from "../engine/core/View";
import type { V3 } from "../rig/motion";
import type { CamSpec } from "./types";

const SIZES = { extreme_close: { d: 1.0, fov: 38 }, close: { d: 1.7, fov: 42 }, medium: { d: 3.0, fov: 46 }, full: { d: 4.8, fov: 48 }, wide: { d: 8.5, fov: 54 }, establishing: { d: 15, fov: 58 } } as const;
const ANGLES: Record<string, { az: number; h: number }> = {
  front: { az: 0, h: 0.12 }, left: { az: -0.7, h: 0.12 }, right: { az: 0.7, h: 0.12 }, side: { az: 1.5, h: 0.1 }, back: { az: Math.PI, h: 0.15 },
  over_shoulder: { az: Math.PI - 0.45, h: 0.2 }, low: { az: 0.25, h: -0.3 }, high: { az: 0.25, h: 0.75 }, top: { az: 0, h: 1.8 },
};

export const camAt = (spec: CamSpec, focus: V3, focusYaw: number | null, u: number, tg: number): Cam => {
  const sz = SIZES[spec.size ?? "medium"] ?? SIZES.medium;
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
    az = Math.max(-1.35, Math.min(1.35, az));
  }
  let d = sz.d, lift = 0, pan = 0;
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
  const pos: V3 = [f[0] + Math.sin(az) * d, Math.max(0.22, f[1] + hh), f[2] + Math.cos(az) * d];
  return aim(pos, f, sz.fov, 0.5);
};

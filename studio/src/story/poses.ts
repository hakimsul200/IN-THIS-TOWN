// Actor actions -> Blocky pose. Pure functions of (shot progress u, global time tg).
import { L, SIT, lerp, ss } from "../rig/motion";
import type { Emotion, Pose, V3 } from "../rig/motion";
import type { ActorSpec, Pos } from "./types";

const PI = Math.PI;
const EMOS: Emotion[] = ["happy", "shock", "sad", "joy", "sly", "love", "curious"];
const EMO_ALIAS: Record<string, Emotion> = { angry: "sly", scared: "shock", surprised: "shock", excited: "joy", laugh: "joy", smile: "happy", cry: "sad", worried: "curious", shy: "love", proud: "joy", neutral: "happy", sleepy: "happy" };
export const emotionOf = (e?: string): Emotion => (e && (EMOS as string[]).includes(e) ? (e as Emotion) : e && EMO_ALIAS[e] ? EMO_ALIAS[e] : "happy");

const base = (x: number, z: number, yaw: number): Pose => ({ x, y: L - 0.015, z, yaw, pitch: 0.02, legL: 0.05, legR: -0.05, armL: 0.1, armR: 0.1, outL: 0.08, outR: 0.08, headPitch: 0, headYaw: 0 });
const MOVING = new Set(["walk", "run", "sneak", "skip"]);
export const ACTS = ["idle", "walk", "run", "sneak", "skip", "wave", "cheer", "jump", "sit", "sleep", "lie", "point", "bend", "shock", "sad", "think", "clap", "dance", "fall", "hold", "play", "drum", "hug", "shrug", "hide", "kneel"] as const;

export type Placed = { pose: Pose; emo: Emotion; p: V3 };

const xz = (p: Pos | undefined, d: [number, number]): [number, number] => (!p ? d : p.length === 2 ? [p[0], p[1]] : [p[0], p[2]]);

/** where the actor stands at progress u (also used by the camera to find its subject) */
export const actorPos = (a: ActorSpec, u: number, dur: number): [number, number] => {
  const f = xz(a.at, [0, 0]);
  const act = a.act ?? (a.to ? "walk" : "idle");
  let t = xz(a.to, f);
  if (!a.to && MOVING.has(act)) {
    const speed = act === "run" ? 3.6 : act === "sneak" ? 0.7 : 1.5;
    const yaw = typeof a.face === "number" ? (a.face * PI) / 180 : 0;
    t = [f[0] + Math.sin(yaw) * speed * dur, f[1] + Math.cos(yaw) * speed * dur];
  }
  const e = u * u * (3 - 2 * u) * 0.35 + u * 0.65; // mostly linear, a little ease
  return [lerp(f[0], t[0], e), lerp(f[1], t[1], e)];
};

export const poseFor = (a: ActorSpec, u: number, dur: number, tg: number, camPos: V3, others: Record<string, [number, number]>): Placed => {
  const act = a.act ?? (a.to ? "walk" : "idle");
  const [x, z] = actorPos(a, u, dur);
  const f = xz(a.at, [0, 0]);
  const to = xz(a.to, f);
  const mdx = to[0] - f[0], mdz = to[1] - f[1];
  const dist = Math.hypot(mdx, mdz);
  // facing
  let yaw: number;
  const face = a.face;
  const toward = (tx: number, tz: number) => Math.atan2(tx - x, tz - z);
  if (typeof face === "number") yaw = (face * PI) / 180;
  else if (face === "left") yaw = -PI / 2;
  else if (face === "right") yaw = PI / 2;
  else if (face === "away") yaw = PI;
  else if (face === "cam") yaw = toward(camPos[0], camPos[2]);
  else if (face === "toward" && dist > 0.01) yaw = Math.atan2(mdx, mdz);
  else if (typeof face === "string" && others[face]) yaw = toward(others[face][0], others[face][1]);
  else if (dist > 0.05 || MOVING.has(act)) yaw = dist > 0.05 ? Math.atan2(mdx, mdz) : 0;
  else yaw = toward(camPos[0], camPos[2]) * 0.8;
  const emo = emotionOf(a.emo);
  const P = base(x, z, yaw);
  const breathe = 0.012 * Math.sin(tg * 2.4);
  const speed = dur > 0 ? dist / dur : 0;
  const cyc = (hz: number) => Math.sin(tg * hz * 2 * PI);
  let p: Pose = { ...P, headPitch: breathe };

  switch (act) {
    case "walk": case "sneak": case "skip": {
      const hz = Math.min(2.4, Math.max(0.9, speed / 0.85 || 1.3)), amp = act === "sneak" ? 0.3 : 0.55, s = cyc(hz);
      p = { ...P, legL: amp * s, legR: -amp * s, armL: -amp * 0.7 * s, armR: amp * 0.7 * s, y: P.y + 0.03 * Math.abs(s), pitch: 0.06 + (act === "sneak" ? 0.25 : 0), bob: -0.02 * (0.5 + 0.5 * Math.cos(tg * hz * 4 * PI)), sway: 0.04 * s, twist: 0.08 * s };
      if (act === "skip") p.y += 0.07 * Math.abs(cyc(hz));
      break;
    }
    case "run": {
      const hz = Math.min(3.2, Math.max(1.8, speed / 1.2 || 2.2)), s = cyc(hz);
      p = { ...P, legL: 0.95 * s, legR: -0.95 * s, armL: -1.0 * s, armR: 1.0 * s, y: P.y + 0.07 * Math.abs(s), pitch: 0.28, outL: 0.1, outR: 0.1, bob: -0.03 };
      break;
    }
    case "wave": p = { ...P, armR: 1.2, outR: 1.0 + 0.3 * cyc(2.2), headPitch: -0.05, pitch: 0.0 }; break;
    case "cheer": { const h = 0.12 * Math.abs(cyc(1.6)); p = { ...P, y: P.y + h, armL: 2.5, armR: 2.5, outL: 0.8, outR: 0.8, legL: h > 0.04 ? 0.25 : 0.05, legR: h > 0.04 ? -0.25 : -0.05, headPitch: -0.12 }; break; }
    case "jump": { const h = 0.45 * Math.sin(PI * ((u * 2) % 1)); p = { ...P, y: P.y + h, legL: 0.5, legR: -0.3, armL: 1.6, armR: 1.6, outL: 0.5, outR: 0.5 }; break; }
    case "sit": p = { ...P, y: SIT.y + 0.004, legL: PI / 2 + 0.05, legR: PI / 2 + 0.05, armL: 0.5, armR: 0.5, outL: 0.2, outR: 0.2, headPitch: 0.05 + breathe }; break;
    case "sleep": case "lie": p = { ...P, y: 0.22, pitch: -PI / 2 + 0.05, legL: 0.0, legR: 0.0, armL: 0.0, armR: 0.0, outL: 0.25, outR: 0.25, headPitch: 0, x: x - Math.sin(yaw) * 0.7, z: z - Math.cos(yaw) * 0.7 }; break;
    case "kneel": p = { ...P, y: P.y - 0.3, legL: 1.35, legR: 0.4, pitch: 0.1, armL: 0.6, armR: 0.6 }; break;
    case "point": p = { ...P, armR: 1.55, outR: 0.12, headYaw: -0.1, pitch: 0.0 }; break;
    case "bend": { const b = Math.sin(PI * Math.min(1, u * 1.2)); p = { ...P, pitch: 0.15 + 0.6 * b, armL: 0.7 * b + 0.1, armR: 0.7 * b + 0.1, y: P.y - 0.05 * b, legL: 0.1 + 0.2 * b, legR: -0.1 - 0.1 * b, headPitch: -0.25 * b }; break; }
    case "shock": p = { ...P, pitch: -0.12, armL: 0.9, armR: 0.9, outL: 0.7, outR: 0.7, headPitch: -0.2, y: P.y + 0.04 * Math.abs(cyc(5)) }; break;
    case "sad": p = { ...P, pitch: 0.14, headPitch: 0.38 + breathe, armL: 0.0, armR: 0.0, outL: 0.04, outR: 0.04 }; break;
    case "think": p = { ...P, armR: 2.1, outR: -0.2, headPitch: 0.1, headYaw: 0.2, pitch: 0.04 }; break;
    case "clap": { const o = 0.18 + 0.16 * cyc(3); p = { ...P, armL: 1.3, armR: 1.3, outL: -0.05 + o * 0.5, outR: -0.05 + o * 0.5 }; break; }
    case "dance": { const s = cyc(1.8); p = { ...P, y: P.y + 0.08 * Math.abs(s), armL: 1.9 + 0.6 * s, armR: 1.9 - 0.6 * s, outL: 0.5, outR: 0.5, legL: 0.3 * s, legR: -0.3 * s, twist: 0.35 * s, sway: 0.1 * s }; break; }
    case "fall": { const k = ss(0, 0.6, u); p = { ...P, pitch: 1.45 * k, y: lerp(P.y, 0.2, k), armL: 2.5 * k, armR: 2.5 * k, outL: 0.5, outR: 0.5, legL: 0.4 * k, legR: -0.2 * k }; break; }
    case "hold": p = { ...P, armR: 0.95, outR: 0.05, headPitch: 0.05 + breathe }; break;
    case "play": { const s = cyc(2.6); p = { ...P, armL: 1.15, armR: 0.95 + 0.12 * s, outL: 0.05, outR: 0.1, pitch: 0.08, twist: 0.05 * s, sway: 0.03 * s, headPitch: 0.12 }; break; }
    case "drum": { const s = cyc(3.2); p = { ...P, y: P.y - 0.06, legL: 1.0, legR: 1.0, armL: 1.0 + 0.5 * s, armR: 1.0 - 0.5 * s, outL: 0.3, outR: 0.3, pitch: 0.08, headPitch: 0.1 }; break; }
    case "hug": p = { ...P, armL: 1.6, armR: 1.6, outL: 0.5, outR: 0.5, pitch: 0.08 }; break;
    case "shrug": p = { ...P, armL: 0.5, armR: 0.5, outL: 0.8, outR: 0.8, headYaw: 0.25, headPitch: 0.1 }; break;
    case "hide": p = { ...P, y: P.y - 0.25, legL: 0.9, legR: 0.9, pitch: 0.35, armL: 1.9, armR: 1.9, outL: 0.0, outR: 0.0, headPitch: 0.2 }; break;
    default: break; // idle
  }
  if (a.hold && act === "idle") p = { ...p, armR: 0.95 };
  if (emo === "sad" && act === "idle") p = { ...p, pitch: 0.1, headPitch: 0.32 + breathe };
  if (emo === "shock" && act === "idle") p = { ...p, pitch: -0.08, outL: 0.5, outR: 0.5, armL: 0.5, armR: 0.5 };
  return { pose: p, emo, p: [p.x, 0, p.z] };
};

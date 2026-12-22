// Plays a timeline: hard cuts between shots, continuous camera, actors from poses, captions on top.
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { View } from "../engine/core/View";
import { MOODS } from "../engine/core/moods";
import { Blocky } from "../rig/Blocky";
import { moodForShot, softMood } from "../rig/mood";
import type { V3 } from "../rig/motion";
import { camAt } from "./cameras";
import type { Box3 } from "./cameras";
import { Captions, useCaptionFonts } from "./Captions";
import { Ground, ObjectMesh, PartView, expand } from "./parts";
import { actorPos, poseFor } from "./poses";
import type { ActorSpec, ObjectDef, Pos, TShot, Timeline } from "./types";

const PI = Math.PI;
const v3 = (p: Pos | undefined, y0 = 0): V3 => (!p ? [0, y0, 0] : p.length === 2 ? [p[0], y0, p[1]] : [p[0], p[1], p[2]]);
const findShot = (shots: TShot[], t: number) => {
  let lo = 0, hi = shots.length - 1;
  while (lo < hi) {
    const mid = (lo + hi + 1) >> 1;
    if (shots[mid].t0 <= t) lo = mid;
    else hi = mid - 1;
  }
  return lo;
};
/** facing that does not depend on the camera (null = faces the camera) */
const yawNoCam = (a: ActorSpec, where: Record<string, [number, number]>, me?: [number, number]): number | null => {
  const f = a.face;
  if (typeof f === "string" && me && where[f]) return Math.atan2(where[f][0] - me[0], where[f][1] - me[1]);
  if (typeof f === "number") return (f * PI) / 180;
  if (f === "left") return -PI / 2;
  if (f === "right") return PI / 2;
  if (f === "away") return PI;
  const fr = a.at ?? [0, 0], to = a.to ?? fr;
  const dx = (to.length === 2 ? to[0] : to[0]) - fr[0], dz = (to.length === 2 ? to[1] : to[2]) - (fr.length === 2 ? fr[1] : fr[2]);
  if (f === undefined || f === "toward") return Math.hypot(dx, dz) > 0.05 ? Math.atan2(dx, dz) : null;
  return null;
};

export const Story: React.FC<{ timeline: Timeline }> = ({ timeline: tl }) => {
  useCaptionFonts();
  const frame = useCurrentFrame();
  const pv = tl.preview?.[frame];
  const si = pv ? pv.shot : findShot(tl.shots, frame / tl.fps);
  const shot = tl.shots[si];
  const dur = Math.max(0.05, shot.t1 - shot.t0);
  const t = pv ? shot.t0 + pv.u * dur : frame / tl.fps;
  const u = Math.min(1, Math.max(0, (t - shot.t0) / dur));
  const place = tl.story.places[shot.place] ?? { items: [] };
  const objects = tl.story.objects ?? {};
  const items = React.useMemo(() => expand(place.items ?? []), [shot.place]); // eslint-disable-line react-hooks/exhaustive-deps
  const ctx = React.useMemo(() => ({ objects, seed: 7 + shot.place.length }), [shot.place]); // eslint-disable-line react-hooks/exhaustive-deps

  // things the camera must never end up inside
  const obstacles = React.useMemo<Box3[]>(() => {
    const out: Box3[] = [];
    for (const it of items) {
      const p = v3(it.pos), n = (k: string, d: number) => (typeof it[k] === "number" ? (it[k] as number) : d);
      if (it.part === "house") out.push([p[0] - n("w", 7) / 2, 0, p[2] - n("d", 6), p[0] + n("w", 7) / 2, n("h", 3.4) + 1.6, p[2]]);
      else if (it.part === "building") out.push([p[0] - n("w", 6) / 2, 0, p[2] - n("d", n("w", 6)) / 2, p[0] + n("w", 6) / 2, n("h", 20), p[2] + n("d", n("w", 6)) / 2]);
      else if (it.part === "car") { const sw = Math.abs(Math.round(n("yaw", 0) / 90)) % 2 === 1; out.push([p[0] - (sw ? 0.9 : 1.9), 0, p[2] - (sw ? 1.9 : 0.9), p[0] + (sw ? 0.9 : 1.9), 1.7, p[2] + (sw ? 1.9 : 0.9)]); }
      else if (it.part === "tree") out.push([p[0] - 1.1 * n("s", 1), 0, p[2] - 1.1 * n("s", 1), p[0] + 1.1 * n("s", 1), 4.6 * n("s", 1), p[2] + 1.1 * n("s", 1)]);
      else if (it.part === "mountain" || it.part === "hill") out.push([p[0] - n("r", 20) * 0.6, 0, p[2] - n("r", 20) * 0.6, p[0] + n("r", 20) * 0.6, n("h", n("r", 20) * 0.4), p[2] + n("r", 20) * 0.6]);
    }
    return out;
  }, [items]);

  // actor positions first (the camera needs them), then the camera, then the real poses
  const actors = Object.entries(shot.actors ?? {}).filter(([, a]) => a.vis !== false);
  const where: Record<string, [number, number]> = {};
  for (const [id, a] of actors) where[id] = actorPos(a, u, dur);
  const shotObjs = shot.objects ?? [];
  const objPos = (id: string): V3 | null => {
    const so = shotObjs.find((o) => o.id === id);
    if (so) {
      const a = v3(so.at), b = so.to ? v3(so.to) : a;
      return [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u];
    }
    const pi = items.find((i) => i.obj === id || i.part === id);
    return pi ? v3(pi.pos) : null;
  };
  const fs = shot.cam.focus;
  let focus: V3 = [0, 0.9, 0], focusYaw: number | null = null;
  if (Array.isArray(fs)) focus = [fs[0], fs[1] ?? 0.9, fs[2] ?? 0];
  else if (typeof fs === "string" && fs.startsWith("obj:")) {
    const p = objPos(fs.slice(4)) ?? [0, 0.4, 0];
    focus = [p[0], p[1] + 0.3, p[2]];
  } else if (typeof fs === "string" && where[fs]) {
    const sc = tl.story.cast[fs]?.scale ?? 1;
    const act = shot.actors![fs].act ?? "idle";
    // low poses: look where the body is, not where a standing head would be
    const low = act === "lie" || act === "sleep" || act === "fall" ? 0.3 : act === "sit" ? 0.55 : act === "kneel" || act === "hide" ? 0.75 : 1;
    const fy = ({ extreme_close: 1.45, close: 1.3, medium: 1.1 } as Record<string, number>)[shot.cam.size ?? "medium"] ?? 0.9;
    focus = [where[fs][0], (low < 1 ? 0.45 * (low + 0.3) + 0.1 : fy) * sc, where[fs][1]];
    focusYaw = yawNoCam(shot.actors![fs], where, where[fs]);
  } else if (actors.length) {
    const [id] = actors[0];
    focus = [where[id][0], 0.9, where[id][1]];
    focusYaw = yawNoCam(actors[0][1], where, where[id]);
  }
  const onObject = typeof fs === "string" && fs.startsWith("obj:");
  const cam = camAt(shot.cam, focus, focusYaw, u, t, place.bounds, obstacles, onObject);
  const mood = (shot.mood !== "day" && softMood(shot.mood, MOODS)) || moodForShot(`s${si}`, cam);

  return (
    <AbsoluteFill style={{ background: "#6aa6f2" }}>
      <View mood={mood} cam={cam} t={t} blur={0} width={tl.width} height={tl.height}>
        <Ground g={place.ground} />
        {items.map((it, i) => (
          <PartView key={`${shot.place}-${i}`} it={it} ctx={ctx} k={i} />
        ))}
        {shotObjs.map((o, i) => {
          const def: ObjectDef | undefined = objects[o.id];
          const p = objPos(o.id)!;
          const bob = o.fly ? 0.06 * Math.sin(t * 9 + i) : 0;
          return def ? (
            <group key={`o${i}`} position={[p[0], p[1] + bob, p[2]]} rotation={[0, ((o.yaw ?? 0) * PI) / 180, 0]} scale={o.s ?? 1}>
              <ObjectMesh def={def} />
            </group>
          ) : null;
        })}
        {actors.map(([id, a]) => {
          const c = tl.story.cast[id];
          if (!c) return null;
          const r = poseFor(a, u, dur, t, cam.pos as V3, where);
          const def = a.hold ? objects[a.hold] : undefined;
          const held = def ? { side: (a.hand ?? "R") as "L" | "R", node: <ObjectMesh def={def} /> } : undefined;
          return <Blocky key={id} pose={r.pose} look={c.look} emotion={r.emo} held={held} scale={c.scale ?? 1} />;
        })}
      </View>
      <Captions caps={tl.captions} t={t} st={tl.caption_style} width={tl.width} height={tl.height} />
    </AbsoluteFill>
  );
};

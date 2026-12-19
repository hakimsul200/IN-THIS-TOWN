// Contact shadows ("AO" spots): soft dark discs 9 mm above the grass under soles, bodies on the ground, the rock and
// tree trunks, so nothing hovers (a shoe with a detached shadow reads as floating). Pure functions of the poses.
import React from "react";
import * as THREE from "three";
import { clamp } from "./motion";
import type { V3 } from "./motion";
import { canvasTexture, geoOf } from "./mat";

const blobAlpha = () =>
  canvasTexture(
    "blobAlpha",
    256,
    256,
    (g, W) => {
      const gr = g.createRadialGradient(W / 2, W / 2, 0, W / 2, W / 2, W / 2);
      gr.addColorStop(0, "#ffffff");
      gr.addColorStop(0.45, "#b0b0b0");
      gr.addColorStop(1, "#000000");
      g.fillStyle = gr;
      g.fillRect(0, 0, W, W);
    },
    false,
  );
const mats = new Map<number, THREE.MeshBasicMaterial>();
const blobMat = (op: number) => {
  const k = Math.round(clamp(op) * 20) / 20;
  let m = mats.get(k);
  if (!m) {
    m = new THREE.MeshBasicMaterial({ color: "#0e1a08", alphaMap: blobAlpha(), transparent: true, opacity: k, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 });
    mats.set(k, m);
  }
  return m;
};
export const Blob: React.FC<{ p: V3; sx: number; sz: number; yaw?: number; op: number }> = ({ p, sx, sz, yaw = 0, op }) =>
  op < 0.03 ? null : (
    <mesh geometry={geoOf("blob", () => new THREE.CircleGeometry(0.5, 32))} material={blobMat(op)} position={[p[0], 0.009, p[2]]} rotation={[-Math.PI / 2, 0, yaw]} scale={[sx, sz, 1]} renderOrder={2} userData={{ outline: false }} />
  );


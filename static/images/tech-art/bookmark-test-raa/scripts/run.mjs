import fs from "node:fs";
import * as THREE from "three";
import { buildNodeRigFromGLB, readAccessor } from "/home/user/dl/raa/repo/tools/node_glb_loader.mjs";
import { HumanoidRetargeter } from "/home/user/dl/raa/repo/src/retarget/retargeter.js";
import { makeMixamoSpec } from "/home/user/dl/raa/repo/src/retarget/mapping.js";

export function gltfClips(rig) {
  const { json, bin, decodedViews, nodes } = rig;
  return (json.animations || []).map((a) => {
    const tracks = [];
    for (const ch of a.channels) {
      const s = a.samplers[ch.sampler];
      const t = readAccessor(json, bin, s.input, decodedViews).data;
      const v = readAccessor(json, bin, s.output, decodedViews).data;
      const node = nodes[ch.target.node];
      const p = ch.target.path;
      if (p === "weights") continue;
      const prop = p === "translation" ? "position" : p === "rotation" ? "quaternion" : "scale";
      const T = p === "rotation" ? THREE.QuaternionKeyframeTrack : THREE.VectorKeyframeTrack;
      tracks.push(new T(`${node.name}.${prop}`, Float32Array.from(t), Float32Array.from(v)));
    }
    return new THREE.AnimationClip(a.name, -1, tracks);
  });
}

export function loadTarget(path, mod) {
  const rig = buildNodeRigFromGLB(path);
  if (mod) mod(rig);
  rig.root.updateMatrixWorld(true);
  return rig;
}

// "monster" variant: shorten legs, lengthen arms, widen torso by moving bone rest positions
export function monsterize(rig) {
  const by = new Map(rig.nodes.map((n) => [n.name, n]));
  const sc = (name, f) => { const b = by.get(name); if (b) b.position.multiplyScalar(f); };
  for (const s of ["Left", "Right"]) {
    sc(`mixamorig${s}Leg`, 0.55); sc(`mixamorig${s}Foot`, 0.55);
    sc(`mixamorig${s}ForeArm`, 1.45); sc(`mixamorig${s}Hand`, 1.45);
    sc(`mixamorig${s}Arm`, 1.6);
  }
  sc("mixamorigSpine1", 1.5); sc("mixamorigSpine2", 1.5); sc("mixamorigNeck", 0.6);
}

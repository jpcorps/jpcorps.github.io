import fs from "node:fs";
import * as THREE from "three";
import * as SkeletonUtils from "three/examples/jsm/utils/SkeletonUtils.js";
import { buildNodeRigFromGLB } from "/home/user/dl/raa/repo/tools/node_glb_loader.mjs";
import { HumanoidRetargeter } from "/home/user/dl/raa/repo/src/retarget/retargeter.js";
import { makeMixamoSpec } from "/home/user/dl/raa/repo/src/retarget/mapping.js";
import { gltfClips, loadTarget, monsterize } from "./run.mjs";
const RENDER = { Walk: [0, 6, 12, 18, 24, 30], Run: [0, 4, 8, 12, 16, 20] };
const wp = (o) => o.getWorldPosition(new THREE.Vector3());
function skinnedTris(root) {
  root.updateMatrixWorld(true);
  const tris = []; const v = new THREE.Vector3();
  root.traverse((m) => {
    if (!m.isSkinnedMesh) return;
    const g = m.geometry, n = g.attributes.position.count;
    const P = new Array(n * 3);
    const mats = m.skeleton.bones.map((b, j) => new THREE.Matrix4().multiplyMatrices(b.matrixWorld, m.skeleton.boneInverses[j]));
    const pos = g.attributes.position, si = g.attributes.skinIndex, sw = g.attributes.skinWeight; const tmp = new THREE.Vector3(), base = new THREE.Vector3();
    for (let i = 0; i < n; i++) { base.fromBufferAttribute(pos, i); v.set(0,0,0); let ws=0;
      for (let k = 0; k < 4; k++) { const w = sw.getComponent(i, k); if (!w) continue; ws+=w; tmp.copy(base).applyMatrix4(mats[si.getComponent(i, k)]).multiplyScalar(w); v.add(tmp); }
      if (ws>0) v.multiplyScalar(1/ws); else v.copy(base).applyMatrix4(m.matrixWorld);
      P[i*3]=+v.x.toFixed(4); P[i*3+1]=+v.y.toFixed(4); P[i*3+2]=+v.z.toFixed(4); }
    tris.push({ P, I: g.index ? Array.from(g.index.array) : [...Array(n).keys()] });
  });
  return tris;
}
const minYof = (tris) => { let m = Infinity; for (const t of tris) for (let i = 1; i < t.P.length; i += 3) m = Math.min(m, t.P[i]); return m; };

function run(label, path, mod) {
  const src = buildNodeRigFromGLB("/home/user/dl/assets/Soldier.glb");
  const clips = gltfClips(src);
  const tgt = loadTarget(path, mod);
  const r = new HumanoidRetargeter(src.root, tgt.root, { sourceSpec: makeMixamoSpec("mixamorig"), includeFingers: false });
  const R = r.mapping.targetRoles, S = r.mapping.sourceRoles;
  const snap = (root) => { const m = new Map(); root.traverse(o => m.set(o, [o.position.clone(), o.quaternion.clone(), o.scale.clone()])); return m; };
  const srcBind = snap(src.root), tgtBind = snap(tgt.root);
  const reset = () => { for (const M of [srcBind, tgtBind]) for (const [o, [p, q, s]] of M) { o.position.copy(p); o.quaternion.copy(q); o.scale.copy(s); } src.root.updateMatrixWorld(true); tgt.root.updateMatrixWorld(true); };
  reset();
  const legLen = wp(R.leftUpperLeg).distanceTo(wp(R.leftLowerLeg)) + wp(R.leftLowerLeg).distanceTo(wp(R.leftFoot));
  const restTris = skinnedTris(tgt.root); const restMin = minYof(restTris);
  const restFootY = (wp(R.leftFoot).y + wp(R.rightFoot).y) / 2;
  const srcHipY = wp(S.hips).y, tgtHipY = wp(R.hips).y;
  const names = {}; for (const [role, tb] of Object.entries(R)) if (S[role] && tb) names[tb.name] = S[role].name;
  const out = { label, legLen, restMin, rest: restTris, legScale: r.calibration.legScale, clips: {} };
  for (const c of clips.filter(c => ["Walk", "Run"].includes(c.name))) {
    reset();
    const { clip, diagnostics: d } = r.bakeClip(c, { sampleRate: 30, inPlace: false, footIK: true, groundClamp: true });
    reset();
    // baseline: rest-delta world-rotation copy (standard simple retarget), hips offset scaled by hip-height ratio,
    // root moved forward at source speed scaled by hip-height ratio. No IK, no calibration.
    const Cs = r.sourceFrame.toCanonicalQuat.clone(), Ct = r.targetFrame.toCanonicalQuat.clone();
    const M = Ct.clone().invert().multiply(Cs), Mi = M.clone().invert();
    const roleList = Object.keys(R).filter(k => R[k] && S[k]).sort((a, b) => { const dep = o => { let n = 0; while (o.parent) { n++; o = o.parent; } return n; }; return dep(R[a]) - dep(R[b]); });
    reset();
    const restS = {}, restT = {}; for (const k of roleList) { restS[k] = S[k].getWorldQuaternion(new THREE.Quaternion()); restT[k] = R[k].getWorldQuaternion(new THREE.Quaternion()); }
    const sHip0 = wp(S.hips), tHip0 = wp(R.hips), hr = tHip0.y / sHip0.y;
    const fwd = new THREE.Vector3(0, 0, 1).applyQuaternion(Ct.clone().invert()); // canonical forward (+Z) in target world
    const baseline = (t) => {
      for (const k of roleList) {
        const ds = S[k].getWorldQuaternion(new THREE.Quaternion()).multiply(restS[k].clone().invert());
        const dt = M.clone().multiply(ds).multiply(Mi);
        const wq = dt.multiply(restT[k]);
        const pq = R[k].parent.getWorldQuaternion(new THREE.Quaternion());
        R[k].quaternion.copy(pq.invert().multiply(wq)); R[k].updateMatrixWorld(true);
      }
      const off = wp(S.hips).sub(sHip0).applyQuaternion(M).multiplyScalar(hr);
      const target = tHip0.clone().add(off).addScaledVector(fwd, d.synthSrcForwardSpeed * hr * t);
      R.hips.parent.updateWorldMatrix(true, false); R.hips.position.copy(R.hips.parent.worldToLocal(target)); R.hips.updateMatrixWorld(true);
    };
    const N = d.frameCount; const C = { left: d.leftContacts, right: d.rightContacts };
    const res = {};
    for (const method of ["base", "raa"]) {
      reset();
      const sm = new THREE.AnimationMixer(src.root); sm.clipAction(c).play();
      const tm = new THREE.AnimationMixer(tgt.root); if (method === "raa") tm.clipAction(clip).play();
      const fr = []; const renders = {};
      for (let f = 0; f < N; f++) {
        const t = f / 30; sm.setTime(t); src.root.updateMatrixWorld(true);
        if (method === "raa") tm.setTime(t); else baseline(t);
        tgt.root.updateMatrixWorld(true);
        const e = {}; for (const s of ["left", "right"]) e[s] = wp(R[s + "Foot"]).toArray();
        const ang = [];
        for (const [a, b] of [["leftUpperArm","leftLowerArm"],["leftLowerArm","leftHand"],["rightUpperArm","rightLowerArm"],["rightLowerArm","rightHand"],["leftUpperLeg","leftLowerLeg"],["leftLowerLeg","leftFoot"],["rightUpperLeg","rightLowerLeg"],["rightLowerLeg","rightFoot"]]) {
          const ds = wp(S[b]).sub(wp(S[a])).applyQuaternion(r.sourceFrame.toCanonicalQuat).normalize(), dt = wp(R[b]).sub(wp(R[a])).applyQuaternion(r.targetFrame.toCanonicalQuat).normalize();
          ang.push(THREE.MathUtils.radToDeg(Math.acos(THREE.MathUtils.clamp(ds.dot(dt), -1, 1))));
        }
        e.ang = ang; fr.push(e);
        if (RENDER[c.name].includes(f)) { const tr = skinnedTris(tgt.root); renders[f] = { tris: tr, minY: minYof(tr) }; if (method === "raa") renders[f].src = skinnedTris(src.root); }
      }
      let slide = 0, maxStance = 0;
      for (const s of ["left", "right"]) for (const seg of C[s] || []) {
        let st = 0; for (let f = seg.start + 1; f <= Math.min(seg.end, N - 1); f++) { const a = fr[f-1][s], b = fr[f][s]; st += Math.hypot(b[0]-a[0], b[2]-a[2]); }
        slide += st; maxStance = Math.max(maxStance, st);
      }
      const footY = fr.flatMap(e => [e.left[1], e.right[1]]);
      res[method] = {
        maxStanceSlideRel: maxStance / legLen, totalSlideRel: slide / legLen,
        footBelowRestRel: (restFootY - Math.min(...footY)) / legLen,
        meshBelowFloorRel: (restMin - Math.min(...Object.values(renders).map(x => x.minY))) / legLen,
        meanLimbErrDeg: fr.reduce((s, e) => s + e.ang.reduce((a, b) => a + b, 0) / 8, 0) / N,
        maxLimbErrDeg: Math.max(...fr.flatMap(e => e.ang)), renders, feet: fr.map(e=>[e.left,e.right]),
      };
      console.log(label, c.name, method, JSON.stringify(Object.fromEntries(Object.entries(res[method]).filter(([k]) => !["renders","feet"].includes(k)).map(([k, v]) => [k, +v.toFixed(3)]))));
    }
    out.clips[c.name] = { N, contacts: C, diag: { srcSpeed: d.synthSrcForwardSpeed, tgtSpeed: d.synthTgtForwardSpeed, maxPenMm: d.maxGroundPenetrationMm, maxFloatMm: d.maxGroundFloatMm, slideL: d.maxFootSlideLeftMm, slideR: d.maxFootSlideRightMm, seam: d.loopSeamMaxAngleDeg }, ...res };
    console.log("   diag", JSON.stringify(out.clips[c.name].diag));
  }
  fs.writeFileSync(`out2_${label}.json`, JSON.stringify(out));
}
const t0 = Date.now();
run("xbot", "/home/user/dl/assets/Xbot.glb");
run("vrm", "/home/user/dl/assets/vrm1.vrm");
run("monster", "/home/user/dl/assets/Xbot.glb", monsterize);
console.log("total ms", Date.now() - t0);

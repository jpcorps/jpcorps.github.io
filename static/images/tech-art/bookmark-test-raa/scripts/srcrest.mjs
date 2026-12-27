import fs from "node:fs"; import * as THREE from "three";
import { buildNodeRigFromGLB } from "/home/user/dl/raa/repo/tools/node_glb_loader.mjs";
const r = buildNodeRigFromGLB("/home/user/dl/assets/Soldier.glb"); r.root.updateMatrixWorld(true);
const tris=[]; const v=new THREE.Vector3();
r.root.traverse(m=>{ if(!m.isSkinnedMesh) return; const g=m.geometry,n=g.attributes.position.count; const P=[]; const mats=m.skeleton.bones.map((b,j)=>new THREE.Matrix4().multiplyMatrices(b.matrixWorld,m.skeleton.boneInverses[j])); const pos=g.attributes.position,si=g.attributes.skinIndex,sw=g.attributes.skinWeight,tmp=new THREE.Vector3(),b0=new THREE.Vector3();
 for(let i=0;i<n;i++){b0.fromBufferAttribute(pos,i);v.set(0,0,0);for(let k=0;k<4;k++){const w=sw.getComponent(i,k);if(!w)continue;tmp.copy(b0).applyMatrix4(mats[si.getComponent(i,k)]).multiplyScalar(w);v.add(tmp);}P.push(+v.x.toFixed(4),+v.y.toFixed(4),+v.z.toFixed(4));} tris.push({P,I:Array.from(g.index.array)});});
fs.writeFileSync("src_rest.json", JSON.stringify(tris));

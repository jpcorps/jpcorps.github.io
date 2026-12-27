"""Offline plan (guide sections 2, 2b, 6). Input: T3D only. Output: Out/plan.json"""
import matlib as M, json, itertools, collections, time
T0=time.time(); g=M.parse('../Out/clean_0_dup.t3d'); N=g['nodes']; lv=M.live(g); orph=sorted(set(N)-lv)
cone={}
for r,t in g['roots'].items():
    s=set(); st=[t[0]]
    while st:
        n=st.pop()
        if n not in s: s.add(n); st+=[q[0] for q in N[n]['ins'].values()]
    cone[r]=s
TITLES=['1. SHARED INPUTS | UVs, warp, base / detail / macro noise, height','2. MASKS | moss, cavity, wear, dust','3. BASE COLOR | rock, tint, metal, dust, moss','4. ROUGHNESS + METALLIC + SPECULAR','5. NORMAL | two normal maps, moss flatten','6. EMISSIVE | crack glow and rim','7. AMBIENT OCCLUSION']
def band(n):
    s={r for r in cone if n in cone[r]}
    if len(s)==7: return 0
    if len(s)>1: return 1 if not s<={'Roughness','Metallic','Specular'} else 3
    return {'BaseColor':2,'Roughness':3,'Metallic':3,'Specular':3,'Normal':4,'EmissiveColor':5,'AmbientOcclusion':6}[next(iter(s))]
B={n:band(n) for n in lv}; E=[(a,b) for a,b,_,_ in M.edges(g) if b in lv]
DX,DY=340,200; hgt=lambda n:max(DY,M.size(N[n])[1]+40); pos={}
secs={}; PAD=dict(l=80,t=150,r=380,b=300)
for b in range(7):
    V=[n for n in B if B[n]==b]; ie=[(a,c) for a,c in E if B[a]==b==B[c]]; P=collections.defaultdict(set); C=collections.defaultdict(set)
    for a,c in ie: P[c].add(a); C[a].add(c)
    lay={}
    def f(n):
        if n not in lay: lay[n]=max([f(p)+1 for p in P[n]] or [0])
        return lay[n]
    for n in V: f(n)
    top=max(lay.values())
    for n in sorted(V,key=lambda n:-lay[n]): lay[n]=min([lay[c] for c in C[n]] or [top+1])-1        # pull-right
    cols=collections.defaultdict(list)
    for n in sorted(V): cols[lay[n]].append(n)
    y={}
    for c in cols.values():
        q=0
        for n in c: y[n]=q; q+=hgt(n)
    for it in range(12):                                                                        # barycenter + collision
        for k in sorted(cols,reverse=it%2==0):
            c=cols[k]; want={n:(sum(y[m] for m in (C[n]|P[n]))/len(C[n]|P[n]) if C[n]|P[n] else y[n]) for n in c}; c.sort(key=lambda n:want[n]); q=-1e9
            for n in c: y[n]=max(want[n],q); q=y[n]+hgt(n)
            d=sum(y[n]-want[n] for n in c)/len(c)
            for n in c: y[n]-=d
    vals=sorted(set(y.values())); sh=0; mp={}                                                   # compact empty gaps
    for i,v in enumerate(vals):
        if i and v-vals[i-1]>600: sh+=v-vals[i-1]-400
        mp[v]=v-sh
    for n in V: pos[n]=[lay[n]*DX,round(mp[y[n]]/16)*16]
    # rounding must not create overlaps
    for c in cols.values():
        q=-1e9
        for n in sorted(c,key=lambda n:pos[n][1]): pos[n][1]=int(max(pos[n][1],q)); q=pos[n][1]+hgt(n)
    x0=min(pos[n][0] for n in V); y0=min(pos[n][1] for n in V)
    secs[b]=dict(minx=x0,miny=y0,w=max(pos[n][0] for n in V)-x0+PAD['l']+PAD['r'],h=max(pos[n][1] for n in V)-y0+PAD['t']+PAD['b'])
dep={(B[a],B[c]) for a,c in E if B[a]!=B[c]}; cross=sum(B[a]!=B[c] for a,c in E); GAP=300
def layout(a,nc):
    cs=[[s for s in secs if a[s]==c] for c in range(nc)]
    if any(not c for c in cs): return None
    p={}; x=0
    for c in cs:
        y=0
        for s in c: p[s]=(x,y); y+=secs[s]['h']+GAP
        x+=max(secs[s]['w'] for s in c)+GAP
    return p,x-GAP,max(sum(secs[s]['h'] for s in c)+GAP*(len(c)-1) for c in cs)
best=None
for nc in (3,4,5):
    for combo in itertools.product(range(nc),repeat=len(secs)):
        a=dict(zip(secs,combo))
        if any(a[p]>a[c] for p,c in dep): continue
        L=layout(a,nc)
        if not L: continue
        p,W,H=L; sc=abs(W/H-16/9)*2e8+(W*H-sum(s['w']*s['h'] for s in secs.values()))+sum(a[p]==a[c] for p,c in dep)*4e7
        if best is None or sc<best[0]: best=(sc,p,W,H,a)
_,sp,W,H,a=best; RIGHT=-1100; bands=[]
for s,(bx,by) in sp.items():
    X,Y=int(RIGHT-W+bx),int(by-H/2+200)        # root node cannot be moved on 5.2 (stays at 0,0): centre the grid on it instead
    for n in B:
        if B[n]==s: pos[n]=[int(pos[n][0]-secs[s]['minx']+X+PAD['l']),int(pos[n][1]-secs[s]['miny']+Y+PAD['t'])]
    bands.append(dict(title=TITLES[s],x=X,y=Y,w=secs[s]['w'],h=secs[s]['h'],nodes=sum(v==s for v in B.values())))
json.dump(dict(orphans=orph,live=sorted(lv),roots={r:t[0] for r,t in g['roots'].items()},pos=pos,bands=bands,cross_band_edges=cross,cross_pairs=len({(x,B[c]) for x,c in E if B[x]!=B[c]}),declarations_needed=len({x for x,c in E if B[x]!=B[c]})+7),open('../Out/plan.json','w'),indent=1)
print('orphans',len(orph),'bands',[b['nodes'] for b in bands],'cross',cross,'cols',a,'W/H %.0f/%.0f=%.2f'%(W,H,W/H),'%.1fs'%(time.time()-T0))
for n in pos: N[n]['x'],N[n]['y']=pos[n]
for n in orph: del N[n]
print(M.metrics(g)); M.draw(g,'../Out/_plan.png',bands=bands)

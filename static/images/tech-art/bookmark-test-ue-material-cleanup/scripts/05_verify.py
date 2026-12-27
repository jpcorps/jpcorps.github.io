"""Edge diff, roots, node properties, parameters, metrics. Includes a self-test: a deliberately broken edge must be caught."""
import matlib as M, json, copy
a=M.parse('../Out/messy.t3d'); b=M.parse('../Out/clean_positions.t3d')
def E(g):
    lv=M.live(g); d={('ROOT',r):t for r,t in g['roots'].items()}
    for n in lv:
        for p,t in g['nodes'][n]['ins'].items(): d[(n,p)]=t
    return d
def diff(x,y): return dict(missing=len(x.keys()-y.keys()),added=len(y.keys()-x.keys()),changed=sum(x[k]!=y[k] for k in x.keys()&y.keys()))
ea,eb=E(a),E(b); R=dict(edges_compared=len(ea),edge_diff=diff(ea,eb))
br=dict(eb); k=sorted(br)[5]; br[k]=('X',)+br[k][1:]; R['selftest_broken_edge_detected']=diff(ea,br)['changed']==1
IG={'MaterialExpressionEditorX','MaterialExpressionEditorY','Material'}
pr=lambda g,n:{k:v for k,v in g['nodes'][n]['props'].items() if k not in IG}
lv=M.live(a); R['live_nodes_with_changed_properties']=sum(pr(a,n)!=pr(b,n) for n in lv)
pa={v['param'] for v in a['nodes'].values()}-{''}; pb={v['param'] for v in b['nodes'].values()}-{''}; R['parameters']=[len(pa),len(pb),'lost:'+str(sorted(pa-pb))]
plan=json.load(open('../Out/plan.json')); bd={}
for i,q in enumerate(plan['bands']):
    for n,(x,y) in plan['pos'].items():
        if q['x']<=x<=q['x']+q['w'] and q['y']<=y<=q['y']+q['h']: bd[n]=i
N=b['nodes']; lg=[(x,c) for x,c,_,_ in M.edges(b) if M.dist(N[x],N[c])>1200]; R['long_wires_in_clean']=dict(inside_band=sum(bd[x]==bd[c] for x,c in lg),cross_band=sum(bd[x]!=bd[c] for x,c in lg),into_output=M.metrics(b)['of_which_root'])
R['cross_band_edges']=plan['cross_band_edges']; R['named_reroute_declarations_the_guide_would_need']=plan['declarations_needed']
for n,f in (('messy','messy'),('builtin_layout','builtin_layout'),('orphans_removed','clean_orphans'),('clean','clean_positions')): R[n]=M.metrics(M.parse('../Out/%s.t3d'%f))
json.dump(R,open('../Out/metrics.json','w'),indent=1); print(json.dumps(R,indent=1))

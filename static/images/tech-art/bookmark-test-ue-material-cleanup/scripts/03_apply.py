"""One cleanup step on M_Clean per process (MC_STEP = orphans | positions | comments). Reads Out/plan.json, saves, exports T3D."""
import unreal, json, os, time
T0=time.time(); L=unreal.MaterialEditingLibrary; EAL=unreal.EditorAssetLibrary; STEP=os.environ['MC_STEP']; NAME='M_CommentTest' if STEP=='comments' else 'M_Clean'; P='/Game/Cleanup/'+NAME
if STEP=='comments':   # comments are unusable on 5.2 (zero size), so they only go on a separate copy as evidence
    if EAL.does_asset_exist(P): EAL.delete_asset(P)
    EAL.duplicate_asset('/Game/Cleanup/M_Clean',P)
plan=json.load(open('C:/gfxtest/MaterialCleanup/Out/plan.json')); m=unreal.load_asset(P); assert m
MP=unreal.MaterialProperty; MPS=dict(BaseColor=MP.MP_BASE_COLOR,Metallic=MP.MP_METALLIC,Specular=MP.MP_SPECULAR,Roughness=MP.MP_ROUGHNESS,EmissiveColor=MP.MP_EMISSIVE_COLOR,Normal=MP.MP_NORMAL,AmbientOcclusion=MP.MP_AMBIENT_OCCLUSION)
node=lambda n: unreal.find_object(None,P+'.'+NAME+':'+n)
def roots(): return {k:(lambda e:e.get_name() if e else None)(L.get_material_property_input_node(m,p)) for k,p in MPS.items()}
R0=roots(); assert R0==plan['roots'],R0; n0=L.get_num_material_expressions(m)
if STEP=='orphans':
    st=[node(n) for n in R0.values()]; seen=set()          # independent API walk, must agree with the T3D walk
    while st:
        e=st.pop()
        if e is None or e.get_name() in seen: continue
        seen.add(e.get_name()); st+=list(L.get_inputs_for_material_expression(m,e))
    assert seen==set(plan['live']),'API and T3D disagree'
    for n in plan['orphans']:
        e=node(n); assert e and n not in seen; L.delete_material_expression(m,e)
    n1=L.get_num_material_expressions(m); assert n1==n0-len(plan['orphans']),(n0,n1)
elif STEP=='positions':
    for n,(x,y) in plan['pos'].items():
        e=node(n); e.set_editor_property('material_expression_editor_x',x); e.set_editor_property('material_expression_editor_y',y)
elif STEP=='comments':
    # 5.2: no add_comment_box, size is protected -> created with size 0, shows as a dot. Credit text as the guide asks.
    COL=[(.10,.25,.5),(.5,.22,.08),(.15,.45,.15),(.5,.1,.15),(.4,.12,.4),(.45,.38,.05),(.05,.4,.4)]
    for i,b in enumerate(sorted(plan['bands'],key=lambda b:b['title'])):
        c=L.create_material_expression(m,unreal.MaterialExpressionComment,b['x']+80,b['y']); c.set_editor_property('text',b['title']); c.set_editor_property('comment_color',unreal.LinearColor(*COL[i],1)); c.set_editor_property('font_size',28)
    c=L.create_material_expression(m,unreal.MaterialExpressionComment,0,-164); c.set_editor_property('text','Graph cleaned up by skills provided by @SpankySully'); c.set_editor_property('comment_color',unreal.LinearColor(1,1,0,1)); c.set_editor_property('font_size',10)
assert roots()==R0
ok=EAL.save_loaded_asset(m,False)
k=unreal.AssetExportTask(); k.object=m; k.filename='C:/gfxtest/MaterialCleanup/Out/%s.t3d'%('comment_test' if STEP=='comments' else 'clean_'+STEP); k.automated=True; k.prompt=False; k.replace_identical=True; assert unreal.Exporter.run_asset_export_task(k)
unreal.log('APPLY %s: %d -> %d nodes, saved=%s, %.2fs'%(STEP,n0,L.get_num_material_expressions(m),ok,time.time()-T0))

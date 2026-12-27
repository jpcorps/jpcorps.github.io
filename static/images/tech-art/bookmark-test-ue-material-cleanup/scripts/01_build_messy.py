"""Builds M_Messy (deterministic, seed 7) and duplicates it to M_Clean. All later work touches M_Clean only."""
import unreal, random, time
T0=time.time(); random.seed(7)
L=unreal.MaterialEditingLibrary; EAL=unreal.EditorAssetLibrary; U=unreal; D='/Game/Cleanup'
for n in ('M_Clean','M_BuiltinLayout','M_Messy'):
    if EAL.does_asset_exist(D+'/'+n): EAL.delete_asset(D+'/'+n)
m=U.AssetToolsHelpers.get_asset_tools().create_asset('M_Messy',D,U.Material,U.MaterialFactoryNew())
S=dict(ox=0,oy=0,i=0,n=0); LOG=[]
def module(ox,oy): S.update(ox=ox,oy=oy,i=0)
def E(cls,**p):
    # zig-zag dump with jitter: typical "script put it somewhere" placement
    x=S['ox']+(S['i']%5)*random.choice((90,150,260))+random.randint(-60,60); y=S['oy']+(S['i']//5)*110+random.randint(-70,70); S['i']+=1; S['n']+=1
    e=L.create_material_expression(m,getattr(U,'MaterialExpression'+cls),int(x),int(y))
    for k,v in p.items(): e.set_editor_property(k,v)
    LOG.append((e,cls,p)); return e
def ln(a,b,pin):
    a,o=a if isinstance(a,tuple) else (a,'')
    if not L.connect_material_expressions(a,o,b,pin): raise RuntimeError('link %s.%s -> %s.%s'%(a.get_name(),o,b.get_name(),pin))
def op(cls,*ins,**p):
    pins={'LinearInterpolate':('A','B','Alpha'),'Power':('Base','Exp'),'SmoothStep':('Min','Max','Value')}.get(cls,('A','B') if len(ins)>1 else ('',))
    e=E(cls,**p)
    for a,q in zip(ins,pins): ln(a,e,q)
    return e
mul=lambda a,b:op('Multiply',a,b); add=lambda a,b:op('Add',a,b); sub=lambda a,b:op('Subtract',a,b); lerp=lambda a,b,t:op('LinearInterpolate',a,b,t)
sat=lambda a:op('Saturate',a); inv=lambda a:op('OneMinus',a); pw=lambda a,b:op('Power',a,b); app=lambda a,b:op('AppendVector',a,b); sstep=lambda a,b,c:op('SmoothStep',a,b,c)
C=lambda v:E('Constant',r=v); SP=lambda n,v:E('ScalarParameter',parameter_name=n,default_value=v)
VP=lambda n,r,g,b:E('VectorParameter',parameter_name=n,default_value=U.LinearColor(r,g,b,1))
mask=lambda a,ch:op('ComponentMask',a,**{k:(k in ch) for k in 'rgba'})
def tex(path,uv,normal=False):
    t=U.load_asset(path)
    if not t: raise RuntimeError(path)
    e=E('TextureSample',texture=t); e.set_editor_property('sampler_type',U.MaterialSamplerType.SAMPLERTYPE_NORMAL if normal else (U.MaterialSamplerType.SAMPLERTYPE_COLOR if t.get_editor_property('srgb') else U.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)); ln(uv,e,'UVs'); return e
NOISE='/Engine/MapTemplates/TilingNoise05'; NOISE2='/Engine/MaterialTemplates/Textures/T_Noise01'; MOSS='/Engine/StarterContent/Textures/T_ground_Moss_D'
N1='/Engine/Engine_MI_Shaders/T_Base_Tile_Normal'; N2='/Engine/EngineMaterials/PaperNormal'
def dup_stack(k):
    """Leaves an unused copy of the last k nodes at exactly the same position (the guide calls this the common tell)."""
    src=LOG[-k:]
    for e,cls,p in list(src):
        c=E(cls,**p); c.set_editor_property('material_expression_editor_x',e.get_editor_property('material_expression_editor_x')); c.set_editor_property('material_expression_editor_y',e.get_editor_property('material_expression_editor_y'))
        if cls=='TextureSample': c.set_editor_property('sampler_type',e.get_editor_property('sampler_type'))
        cp[e.get_name()]=c
cp={}
# ---- UVs
module(-5200,2600)
tc=E('TextureCoordinate'); uv=mul(tc,SP('Tiling',3.0)); uv=add(uv,app(SP('OffsetU',0.13),SP('OffsetV',0.27)))
warp=tex(NOISE,mul(tc,SP('WarpTiling',1.5))); w=mul(sub(app((warp,'R'),(warp,'G')),C(0.5)),SP('WarpAmount',0.06)); uvw=add(uv,w)
uvd=mul(uvw,SP('DetailTiling',4.0)); uvm=mul(tc,SP('MacroTiling',0.6))
# ---- height / noise layers
def layer(name,path,uvs,lo,hi,po,ch='R'):
    t=tex(path,uvs); a=sstep(SP(name+'_Min',lo),SP(name+'_Max',hi),(t,ch)); return pw(a,SP(name+'_Power',po)),t
module(300,3300); base,tb=layer('BaseNoise',NOISE,uvw,0.0,0.45,0.8)
module(-1400,-2600); det,td=layer('Detail',NOISE2,uvd,0.05,0.6,0.8)
module(-5000,-900); mac,tm=layer('Macro',NOISE,uvm,0.0,0.5,1.0)
module(-2600,900); h=add(mul(base,C(0.55)),mul(det,C(0.3))); h=add(h,mul(mac,C(0.15))); h=sat(h)
cav=sat(mul(sub(SP('CavityLevel',0.45),h),SP('CavitySharp',4.0))); dup_stack(7)
# ---- masks
module(-700,1500); vn=E('VertexNormalWS'); up=mask(vn,'b'); up=sat(add(mul(up,SP('MossSlope',1.4)),SP('MossBias',-0.25)))
moss=sat(mul(mul(up,add(h,C(0.35))),SP('MossAmount',1.3))); moss=sstep(C(0.35),C(0.75),moss)
module(-4300,400); wear=sat(mul(sub(h,SP('WearLevel',0.62)),SP('WearSharp',5.0))); wear=mul(wear,inv(moss)); wear=mul(wear,SP('WearAmount',0.8))
module(-2500,950); dust=mul(mul(mac,inv(cav)),SP('DustAmount',0.35)); dust=sat(mul(dust,inv(moss)))
crack=sstep(SP('CrackMin',0.72),SP('CrackMax',0.9),inv(h)); crack=mul(crack,inv(moss)); crack=sat(crack); dup_stack(8)
# ---- base colour
module(600,-1900); c1=VP('RockDark',.07,.065,.06); c2=VP('RockLight',.34,.30,.25); rock=lerp(c1,c2,h); rock=mul(rock,add(C(0.7),mul(det,C(0.6))))
tint=lerp(VP('MacroTintA',.85,.95,1.05),VP('MacroTintB',1.1,1.0,.85),mac); rock=mul(rock,tint)
mt=tex(MOSS,uv); mossc=mul((mt,'RGB'),VP('MossTint',.8,1.1,.5)); mossc=mul(mossc,add(C(0.6),h))
module(-3700,-2300); bc=lerp(rock,VP('MetalColor',.72,.52,.30),wear); bc=lerp(bc,VP('DustColor',.45,.40,.33),dust); bc=lerp(bc,mossc,moss)
bc=mul(bc,lerp(C(1.0),SP('CavityDarken',0.35),cav)); lum=op('DotProduct',bc,E('Constant3Vector',constant=U.LinearColor(.3,.59,.11))); bc=lerp(lum,bc,SP('Saturation',1.1)); bc=sat(mul(bc,SP('Brightness',1.0)))
# ---- metallic / roughness / specular
module(1500,1200); metal=sat(mul(wear,SP('MetalAmount',1.0))); metal=mul(metal,inv(dust))
module(-5600,-2500); r=lerp(SP('RoughMin',0.45),SP('RoughMax',0.9),h); r=lerp(r,SP('RoughMetal',0.28),wear); r=lerp(r,SP('RoughMoss',0.95),moss); r=lerp(r,SP('RoughDust',0.85),dust); r=add(r,mul(sub(det,C(0.5)),SP('RoughDetail',0.15)))
r=op('Clamp',r); spec=mul(lerp(C(0.5),C(0.2),cav),inv(mul(moss,C(0.5)))); dup_stack(9)
# ---- normal
module(2200,2500)
def nrm(t,s): return app(mul(mask((t,'RGB'),'rg'),s),mask((t,'RGB'),'b'))
na=nrm(tex(N1,uvw,True),SP('NormalStrength',1.1)); nb=nrm(tex(N2,uvd,True),SP('DetailNormalStrength',0.8))
nxy=add(mask(na,'rg'),mask(nb,'rg')); nz=mul(mask(na,'b'),mask(nb,'b')); n=op('Normalize',app(nxy,nz)); n=lerp(n,E('Constant3Vector',constant=U.LinearColor(0,0,1)),mul(moss,SP('MossNormalFlatten',0.6))); n=op('Normalize',n)
# ---- emissive
module(-6200,1500); fr=E('Fresnel',exponent=3.0); g=mul(crack,SP('GlowIntensity',2.5)); g=mul(g,add(C(0.6),mac)); em=mul(lerp(VP('GlowA',1,.18,.02),VP('GlowB',1,.55,.08),crack),g)
em=add(em,mul(mul(fr,VP('RimColor',.1,.25,.5)),mul(SP('RimAmount',0.15),inv(moss))))
# ---- AO
module(2500,-900); ao=lerp(C(1.0),SP('AOStrength',0.4),cav); ao=mul(ao,lerp(C(1.0),h,C(0.35))); ao=sat(ao)
# ---- abandoned experiments: they read live nodes, nothing reads them
module(-3200,3600); o=mul(tb,VP('RockDark',.07,.065,.06)); o=add(o,mul(h,C(2.0))); o=sat(pw(o,C(1.7))); o=lerp(o,bc,C(0.5))
o2=op('Normalize',add(E('PixelNormalWS'),vn)); o2=mask(o2,'rg'); o2=mul(o2,SP('Tiling',3.0)); o3=tex(NOISE2,o2); o3=inv(sat(mul((o3,'G'),C(3.0))))
module(700,-3600); o4=mul(op('Sine',add(E('Time'),mac)),C(0.5)); o4=add(o4,C(0.5)); o4=mul(o4,VP('GlowA',1,.18,.02)); o5=sub(inv(r),C(0.1)); o6=mul(o5,o4)
MP=U.MaterialProperty
for e,p in ((bc,MP.MP_BASE_COLOR),(metal,MP.MP_METALLIC),(spec,MP.MP_SPECULAR),(r,MP.MP_ROUGHNESS),(em,MP.MP_EMISSIVE_COLOR),(n,MP.MP_NORMAL),(ao,MP.MP_AMBIENT_OCCLUSION)):
    if not L.connect_material_property(e,'',p): raise RuntimeError(str(p))
L.recompile_material(m); EAL.save_loaded_asset(m)
c=EAL.duplicate_asset(D+'/M_Messy',D+'/M_Clean'); EAL.save_loaded_asset(c)
c=EAL.duplicate_asset(D+'/M_Messy',D+'/M_BuiltinLayout'); 
def export(a,f):
    k=U.AssetExportTask(); k.object=a; k.filename='C:/gfxtest/MaterialCleanup/Out/'+f; k.automated=True; k.prompt=False; k.replace_identical=True; assert U.Exporter.run_asset_export_task(k)
export(m,'messy.t3d'); export(EAL.load_asset(D+'/M_Clean'),'clean_0_dup.t3d')
L.layout_material_expressions(c); EAL.save_loaded_asset(c); export(c,'builtin_layout.t3d')
U.log('MC built %d nodes, num=%d, %.1fs'%(S['n'],L.get_num_material_expressions(m),time.time()-T0))

"""Compiles the listed materials and records get_statistics + parameter names. Asset list comes from the MC_ASSETS env var."""
import unreal, os, json
L=unreal.MaterialEditingLibrary; R={}
for n in os.environ['MC_ASSETS'].split(','):
    m=unreal.load_asset('/Game/Cleanup/'+n); L.recompile_material(m); s=L.get_statistics(m)
    R[n]={k:s.get_editor_property(k) for k in ('num_pixel_shader_instructions','num_vertex_shader_instructions','num_samplers','num_pixel_texture_samples','num_vertex_texture_samples','num_uv_scalars','num_interpolator_scalars')}
    R[n]['params']=sorted(str(x) for f in (L.get_scalar_parameter_names,L.get_vector_parameter_names) for x in f(m)); unreal.log('STATS %s %s'%(n,{k:v for k,v in R[n].items() if k!='params'}))
json.dump(R,open('C:/gfxtest/MaterialCleanup/Out/%s.json'%os.environ['MC_OUT'],'w'),indent=1)

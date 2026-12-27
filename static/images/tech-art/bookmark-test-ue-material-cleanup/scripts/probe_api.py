"""Which calls named in the guide (section 3) exist here? Tries the reflection route on a throwaway material. No ctypes."""
import unreal, json
L=unreal.MaterialEditingLibrary; R={'engine':unreal.SystemLibrary.get_engine_version(),'api':{},'try':{}}
for n in '''create_named_reroute_declaration create_named_reroute_usage set_named_reroute_declaration get_named_reroute_declaration get_named_reroute_usages update_named_reroute_declaration
add_comment_box add_comment_box_around_nodes resize_comment_box get_comment_box_bounds get_comment_boxes remove_comment_box set_material_root_node_position get_material_root_node_position
get_material_expressions get_material_expression_input_names get_material_expression_output_names get_input_node_output_names_for_material_expression get_inputs_for_material_expression get_material_property_input_node
create_material_expression connect_material_expressions connect_material_property delete_material_expression delete_all_material_expressions duplicate_material_expression layout_material_expressions recompile_material get_statistics get_num_material_expressions'''.split():
    R['api'][n]=hasattr(L,n)
def t(name,f):
    try: R['try'][name]=repr(f())
    except Exception as e: R['try'][name]='EXC %s: %s'%(type(e).__name__,str(e)[:300])
    unreal.log('PROBE %s = %s'%(name,R['try'][name]))
p='/Game/Probe/M_Probe'
if unreal.EditorAssetLibrary.does_asset_exist(p): unreal.EditorAssetLibrary.delete_asset(p)
m=unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_Probe','/Game/Probe',unreal.Material,unreal.MaterialFactoryNew())
c=L.create_material_expression(m,unreal.MaterialExpressionConstant,-800,0)
d=L.create_material_expression(m,unreal.MaterialExpressionNamedRerouteDeclaration,-600,0)
t('connect decl',lambda:L.connect_material_expressions(c,'',d,''))
t('decl.name',lambda:(d.set_editor_property('name','Foo'),d.get_editor_property('name')))
u=L.create_material_expression(m,unreal.MaterialExpressionNamedRerouteUsage,-300,0)
t('usage.declaration set',lambda:(u.set_editor_property('declaration',d),u.get_editor_property('declaration')))
t('usage.declaration_guid set',lambda:u.set_editor_property('declaration_guid',unreal.Guid()))
b=L.create_material_expression(m,unreal.MaterialExpressionComment,-900,-300)
t('comment created',lambda:b)
if b:
    t('comment.text',lambda:(b.set_editor_property('text','1. TEST | label'),b.get_editor_property('text')))
    t('comment.color',lambda:b.set_editor_property('comment_color',unreal.LinearColor(.1,.3,.5,1)))
    t('comment.font',lambda:b.set_editor_property('font_size',28))
    t('comment.size_x',lambda:b.set_editor_property('size_x',900))
t('root editor_x',lambda:m.set_editor_property('editor_x',10))
t('find by path',lambda:unreal.find_object(None,p+'.M_Probe:'+c.get_name()))
t('expressions prop',lambda:m.get_editor_property('expressions'))
t('num',lambda:L.get_num_material_expressions(m))
out='C:/gfxtest/MaterialCleanup/Out/probe_'+R['engine'][:3]
k=unreal.AssetExportTask(); k.object=m; k.filename=out+'.t3d'; k.automated=True; k.prompt=False; k.replace_identical=True
t('export t3d',lambda:unreal.Exporter.run_asset_export_task(k))
json.dump(R,open(out+'.json','w'),indent=1); unreal.log('PROBE DONE')

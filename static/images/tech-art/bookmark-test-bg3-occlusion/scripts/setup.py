"""Builds MPC, materials and three maps for the occlusion cutout test (UE 5.2)."""
import unreal, traceback, math
D = '/Game/Cutout'
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
MP = unreal.MaterialProperty
V, Rot = unreal.Vector, unreal.Rotator

CAM = V(-900, 0, 650); TARGET = V(0, 0, 90); FOV = 60.0; ASPECT = 16 / 9.0

def project(p, cam=CAM, target=TARGET):
    """World point -> (viewport u, v, scene depth), pinhole, no roll."""
    f = target - cam; f = f * (1.0 / f.length())
    r = V(-f.y, f.x, 0); r = r * (1.0 / r.length())
    u = V(f.y*r.z - f.z*r.y, f.z*r.x - f.x*r.z, f.x*r.y - f.y*r.x)
    if u.z < 0: u = u * -1.0
    d = p - cam; z = d.dot(f); t = math.tan(math.radians(FOV / 2))
    return 0.5 + d.dot(r)/z/t/2, 0.5 - d.dot(u)/z/t*ASPECT/2, z

def new(name, cls, fac):
    p = D + '/' + name
    if eal.does_asset_exist(p): eal.delete_asset(p)
    return at.create_asset(name, D, cls, fac)

def make_mpc():
    mpc = new('MPC_Cutout', unreal.MaterialParameterCollection, unreal.MaterialParameterCollectionFactoryNew())
    u, v, z = project(TARGET)
    sc = []
    for n, val in [('Enable', 1.0), ('Radius', 0.17), ('Softness', 0.45), ('CharDepth', z), ('DepthBias', 60.0)]:
        s = unreal.CollectionScalarParameter(); s.set_editor_property('parameter_name', n); s.set_editor_property('default_value', val); sc.append(s)
    vp = unreal.CollectionVectorParameter(); vp.set_editor_property('parameter_name', 'CharUV'); vp.set_editor_property('default_value', unreal.LinearColor(u, v, 0, 0))
    mpc.set_editor_property('scalar_parameters', sc); mpc.set_editor_property('vector_parameters', [vp])
    eal.save_loaded_asset(mpc); unreal.log('CUTOUT uv %.3f %.3f depth %.1f' % (u, v, z)); return mpc

def make_mat(name, mpc, mode, shadow_fix=False, translucent=False):
    """mode: 'opaque' | 'hard' | 'dither'"""
    m = new(name, unreal.Material, unreal.MaterialFactoryNew())
    E = lambda c, x, y: mel.create_material_expression(m, c, x, y)
    def link(a, ao, b, bi):
        if not mel.connect_material_expressions(a, ao, b, bi): raise RuntimeError('%s: link %s.%s -> %s.%s' % (name, a.get_class().get_name(), ao, b.get_class().get_name(), bi))
    def P(n, x, y):
        e = E(unreal.MaterialExpressionCollectionParameter, x, y); e.set_editor_property('collection', mpc); e.set_editor_property('parameter_name', n)
        return e
    col = E(unreal.MaterialExpressionVectorParameter, -400, -300); col.set_editor_property('parameter_name', 'Color'); col.set_editor_property('default_value', unreal.LinearColor(0.45, 0.32, 0.2, 1))
    mel.connect_material_property(col, '', MP.MP_BASE_COLOR)
    ro = E(unreal.MaterialExpressionConstant, -400, -80); ro.set_editor_property('r', 0.85); mel.connect_material_property(ro, '', MP.MP_ROUGHNESS)
    if mode != 'opaque':
        m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_TRANSLUCENT if translucent else unreal.BlendMode.BLEND_MASKED)
        code = E(unreal.MaterialExpressionCustom, -1000, 100)
        code.set_editor_property('description', 'CircleMask + DepthTest')
        code.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT1)
        code.set_editor_property('code',
            '// 1 = keep wall, 0 = hole\n'
            'float2 d = (ScreenUV - CharUV.xy) * float2(ViewSize.x / ViewSize.y, 1);\n'
            'float dist = length(d);                 // in viewport heights\n'
            + ('float keep = smoothstep(Radius * (1 - Softness), Radius, dist);\n' if mode == 'dither' else 'float keep = step(Radius, dist);\n') +
            'float inFront = step(Depth, CharDepth - DepthBias);  // only pixels nearer than character\n'
            'return lerp(1, keep, inFront * Enable);')
        names = ['ScreenUV', 'CharUV', 'ViewSize', 'Radius', 'Softness', 'Depth', 'CharDepth', 'DepthBias', 'Enable']
        ins = []
        for n in names:
            i = unreal.CustomInput(); i.set_editor_property('input_name', n); ins.append(i)
        code.set_editor_property('inputs', ins)
        src = {'ScreenUV': E(unreal.MaterialExpressionScreenPosition, -1500, -100), 'ViewSize': E(unreal.MaterialExpressionViewProperty, -1500, 150),
               'Depth': E(unreal.MaterialExpressionPixelDepth, -1500, 450)}
        src['ViewSize'].set_editor_property('property', unreal.MaterialExposedViewProperty.MEVP_VIEW_SIZE)
        for n, y in [('CharUV', 20), ('Radius', 270), ('Softness', 360), ('CharDepth', 530), ('DepthBias', 620), ('Enable', 710)]:
            src[n] = P(n, -1500, y)
        for n in names: link(src[n], '', code, n)
        last, lo = code, ''
        if mode == 'dither' and not translucent:
            f = E(unreal.MaterialExpressionMaterialFunctionCall, -650, 100)
            f.set_editor_property('material_function', unreal.load_asset('/Engine/Functions/Engine_MaterialFunctions02/Utility/DitherTemporalAA'))
            ok = [i for i in ('Alpha Threshold', 'AlphaThreshold', '') if mel.connect_material_expressions(code, '', f, i)]
            if not ok: raise RuntimeError('dither input')
            unreal.log('CUTOUT dither pin %r' % ok[0]); last = f
        if shadow_fix:
            one = E(unreal.MaterialExpressionConstant, -450, 350); one.set_editor_property('r', 1.0)
            s = E(unreal.MaterialExpressionShadowReplace, -250, 150)
            link(last, '', s, 'Default'); link(one, '', s, 'Shadow'); last = s
        if not mel.connect_material_property(last, '', MP.MP_OPACITY if translucent else MP.MP_OPACITY_MASK): raise RuntimeError('mask pin')
    mel.recompile_material(m); eal.save_loaded_asset(m); return m

def make_mi(name, parent, c):
    mi = new(name, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, parent); mel.set_material_instance_vector_parameter_value(mi, 'Color', unreal.LinearColor(*c)); eal.save_loaded_asset(mi); return mi

COL = {'A': (0.45, 0.30, 0.18, 1), 'B': (0.18, 0.30, 0.42, 1), 'Side': (0.22, 0.42, 0.2, 1), 'Back': (0.45, 0.16, 0.16, 1)}
# name: (location of centre, scale of 100cm cube)
WALLS = {'A': (V(-220, 0, 160), V(0.3, 7, 3.2)), 'B': (V(-420, -230, 190), V(0.3, 3.6, 3.8)),
         'Side': (V(130, 170, 140), V(2.6, 0.3, 2.8)), 'Back': (V(300, 0, 150), V(0.3, 9, 3.0))}

def build_map(suffix, mats):
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    p = D + '/Map_' + suffix
    if eal.does_asset_exist(p): eal.delete_asset(p)
    if not les.new_level(p): raise RuntimeError('new_level')
    def sm(label, mesh, loc, scale, mat):
        a = eas.spawn_actor_from_class(unreal.StaticMeshActor, loc); a.set_actor_label(label); a.set_actor_scale3d(scale)
        c = a.static_mesh_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_static_mesh(unreal.load_asset(mesh)); c.set_material(0, mat); return a
    floor = eal.load_asset(D + '/MI_Floor')
    sm('Floor', '/Engine/BasicShapes/Cube', V(0, 0, -50), V(40, 40, 1), floor)
    for k, (l, s) in WALLS.items(): sm('Wall_' + k, '/Engine/BasicShapes/Cube', l, s, mats[k])
    ch = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, V(0, 0, 0), Rot(0, 0, 90)); ch.set_actor_label('Character')
    c = ch.skeletal_mesh_component; c.set_skinned_asset_and_update(unreal.load_asset('/Game/Characters/Mannequins/Meshes/SKM_Manny'))
    c.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
    c.override_animation_data(unreal.load_asset('/Game/Characters/Mannequins/Animations/Manny/MM_Idle'), True, True, 0.0, 1.0)
    sun = eas.spawn_actor_from_class(unreal.DirectionalLight, V(0, 0, 800), Rot(0, -48, -40)); sun.set_actor_label('Sun')
    lc = sun.light_component; lc.set_mobility(unreal.ComponentMobility.MOVABLE); lc.set_intensity(6.0); lc.set_editor_property('atmosphere_sun_light', True)
    eas.spawn_actor_from_class(unreal.SkyAtmosphere, V(0, 0, 0))
    sk = eas.spawn_actor_from_class(unreal.SkyLight, V(0, 0, 500)); sk.light_component.set_mobility(unreal.ComponentMobility.MOVABLE); sk.light_component.set_editor_property('real_time_capture', True)
    pp = eas.spawn_actor_from_class(unreal.PostProcessVolume, V(0, 0, 0)); pp.set_editor_property('unbound', True)
    s = pp.get_editor_property('settings')
    for k, val in [('override_auto_exposure_method', True), ('auto_exposure_method', unreal.AutoExposureMethod.AEM_HISTOGRAM), ('override_auto_exposure_min_brightness', True), ('auto_exposure_min_brightness', 1.5),
                   ('override_auto_exposure_max_brightness', True), ('auto_exposure_max_brightness', 1.5), ('override_auto_exposure_bias', True), ('auto_exposure_bias', -0.6), ('override_motion_blur_amount', True), ('motion_blur_amount', 0.0), ('override_vignette_intensity', True), ('vignette_intensity', 0.0)]:
        s.set_editor_property(k, val)
    pp.set_editor_property('settings', s)
    cam = eas.spawn_actor_from_class(unreal.CameraActor, CAM, unreal.MathLibrary.find_look_at_rotation(CAM, TARGET)); cam.set_actor_label('Cam')
    cam.camera_component.set_field_of_view(FOV); cam.camera_component.set_aspect_ratio(ASPECT); cam.set_editor_property('auto_activate_for_player', unreal.AutoReceiveInput.PLAYER0)
    les.save_current_level()

def main():
    eal.make_directory(D)
    mpc = make_mpc()
    kinds = {'Opaque': ('opaque', False, False), 'Hard': ('hard', False, False), 'Dither': ('dither', False, False),
             'HardShadowFix': ('hard', True, False), 'DitherShadowFix': ('dither', True, False), 'Translucent': ('dither', False, True)}
    for k, (mode, fix, tr) in kinds.items():
        m = make_mat('M_Wall_' + k, mpc, mode, fix, tr)
        for w, c in COL.items(): make_mi('MI_%s_%s' % (k, w), m, c)
    make_mi('MI_Floor', eal.load_asset(D + '/M_Wall_Opaque'), (0.32, 0.32, 0.34, 1))
    # Nanite cube
    p = D + '/SM_CubeNanite'
    if eal.does_asset_exist(p): eal.delete_asset(p)
    sm = eal.duplicate_asset('/Engine/BasicShapes/Cube', p); ns = sm.get_editor_property('nanite_settings'); ns.enabled = True
    unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).set_nanite_settings(sm, ns, True); eal.save_loaded_asset(sm)
    for k in ('Opaque', 'Hard', 'Dither'): build_map(k, {w: eal.load_asset(D + '/MI_%s_%s' % (k, w)) for w in COL})
    unreal.log('CUTOUT SETUP OK')

try: main()
except Exception: unreal.log_error('CUTOUT FAIL ' + traceback.format_exc())
unreal.SystemLibrary.quit_editor()

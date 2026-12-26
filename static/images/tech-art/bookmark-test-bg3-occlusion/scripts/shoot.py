"""Takes the comparison screenshots in one editor session, then quits."""
import unreal, time, os, traceback
D='/Game/Cutout'; OUT='C:/gfxtest/OcclusionCutout/Shots/'
eal=unreal.EditorAssetLibrary; ML=unreal.MaterialLibrary
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
try: unreal.get_default_object(unreal.EditorPerformanceSettings).set_editor_property('throttle_cpu_when_not_foreground', False)
except Exception as e: unreal.log_warning('CUTOUT throttle %s'%e)
les.load_level(D+'/Map_Hard')
world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
A={a.get_actor_label():a for a in eas.get_all_level_actors()}
mpc=eal.load_asset(D+'/MPC_Cutout'); cam=A['Cam']
A['Character'].skeletal_mesh_component.set_update_animation_in_editor(True)
CUBE=unreal.load_asset('/Engine/BasicShapes/Cube'); NAN=eal.load_asset(D+'/SM_CubeNanite')
cmd=lambda c: unreal.SystemLibrary.execute_console_command(world,c)
cmd('r.HighResScreenshotDelay 24')
BASE=dict(Enable=1.0,Radius=0.17,Softness=0.45,DepthBias=60.0)
# name, material kind, MPC overrides, nanite, AA method
SHOTS=[('01_no_hole','Hard',dict(Enable=0.0),0,4),('02_hard_cut','Hard',{},0,4),('03_dither_cut','Dither',{},0,4),
 ('04_radius_small','Dither',dict(Radius=0.09),0,4),('05_radius_large','Dither',dict(Radius=0.32),0,4),
 ('06a_sidewall_depthtest_on','Hard',dict(Radius=0.32),0,4),('06b_sidewall_depthtest_off','Hard',dict(Radius=0.32,DepthBias=-100000.0),0,4),
 ('07a_shadow_fix_hard','HardShadowFix',{},0,4),('07b_shadow_fix_dither','DitherShadowFix',{},0,4),
 ('07c_shadow_naive_no_hole_ref','HardShadowFix',dict(Enable=0.0),0,4),('08_dither_AA_off','Dither',{},0,0),('09a_nanite_hard','Hard',{},1,4),('09b_nanite_dither','Dither',{},1,4),('10_translucent','Translucent',{},0,4)]
S=dict(i=0,phase='set',t=0,task=None)
def apply(s):
    for k,v in {**BASE,**s[2]}.items(): ML.set_scalar_parameter_value(world,mpc,k,v)
    for w in ('A','B','Side','Back'):
        c=A['Wall_'+w].static_mesh_component; c.set_static_mesh(NAN if s[3] else CUBE); c.set_material(0,eal.load_asset(D+'/MI_%s_%s'%(s[1],w)))
    cmd('r.AntiAliasingMethod %d'%s[4])
def tick(dt):
    try:
        now=unreal.SystemLibrary.get_frame_count()  # rendered frames: slate also ticks inside loading dialogs
        if S['phase']=='set':
            if S['i']>=len(SHOTS):
                unreal.unregister_slate_post_tick_callback(H); unreal.log('CUTOUT SHOTS DONE'); unreal.SystemLibrary.quit_editor(); return
            apply(SHOTS[S['i']]); S.update(phase='wait',t=now+(400 if S['i']==0 else 120))
        elif S['phase']=='wait' and now>S['t']:
            f=OUT+SHOTS[S['i']][0]+'.png'
            if os.path.exists(f): os.remove(f)
            S['task']=unreal.AutomationLibrary.take_high_res_screenshot(1920,1080,f,cam); S.update(phase='shot',t=now+1500)
        elif S['phase']=='shot':
            f=OUT+SHOTS[S['i']][0]+'.png'
            if (S['task'].is_task_done() and os.path.exists(f)) or now>S['t']:
                unreal.log('CUTOUT shot %s ok=%s'%(SHOTS[S['i']][0],os.path.exists(f))); S['i']+=1; S['phase']='set'
    except Exception:
        unreal.log_error('CUTOUT FAIL '+traceback.format_exc()); unreal.unregister_slate_post_tick_callback(H); unreal.SystemLibrary.quit_editor()
H=unreal.register_slate_post_tick_callback(tick)

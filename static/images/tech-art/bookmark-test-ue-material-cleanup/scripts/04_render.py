"""Two identical spheres: original left / cleaned right, a control repeat, then the materials swapped. Unsaved level."""
import unreal, os, time, traceback
O='C:/gfxtest/MaterialCleanup/Out/'; V=unreal.Vector; R=unreal.Rotator
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); MAP='/Game/Cleanup/Map_%d'%int(time.time()); ok=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).new_level(MAP); assert ok  # an existing map makes this fail and leaves the startup map open
sp=eas.spawn_actor_from_class; w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); cmd=lambda c:unreal.SystemLibrary.execute_console_command(w,c)
sun=sp(unreal.DirectionalLight,V(0,0,500),R(0,-40,35)); sun.light_component.set_intensity(6); sp(unreal.SkyAtmosphere,V(0,0,0)); sk=sp(unreal.SkyLight,V(0,0,300)); sk.light_component.set_editor_property('real_time_capture',True)
def mesh(a,p,s,m):
    x=sp(unreal.StaticMeshActor,p); x.set_mobility(unreal.ComponentMobility.MOVABLE); x.static_mesh_component.set_static_mesh(unreal.load_asset(a)); x.set_actor_scale3d(V(*s))
    if m: x.static_mesh_component.set_material(0,m)
    return x
A,B=[unreal.load_asset('/Game/Cleanup/'+n) for n in ('M_Messy','M_Clean')]
mesh('/Engine/BasicShapes/Plane',V(0,0,-100),(900,900,1),unreal.load_asset('/Engine/BasicShapes/BasicShapeMaterial')); l=mesh('/Engine/BasicShapes/Sphere',V(0,-115,0),(2,2,2),A); r=mesh('/Engine/BasicShapes/Sphere',V(0,115,0),(2,2,2),B)
cam=sp(unreal.CameraActor,V(-640,0,90),R(0,-8,0)); cam.camera_component.set_editor_property('field_of_view',42.0); cmd('r.HighResScreenshotDelay 24')
SH=['_warmup','render_A1','render_A2','render_swap1','render_swap2']; S=dict(i=0,ph='set',t=0)
def tick(dt):
    try:
        f=unreal.SystemLibrary.get_frame_count()
        if S['ph']=='set':
            if S['i']==5: unreal.unregister_slate_post_tick_callback(H); unreal.log('RENDER DONE'); unreal.SystemLibrary.quit_editor(); return
            if S['i']==3: l.static_mesh_component.set_material(0,B); r.static_mesh_component.set_material(0,A)
            S.update(ph='wait',t=f+(500 if S['i']==0 else 300))
        elif S['ph']=='wait' and f>S['t']: 
            p=O+SH[S['i']]+'.png'; os.path.exists(p) and os.remove(p); S['task']=unreal.AutomationLibrary.take_high_res_screenshot(1600,900,p,cam); S.update(ph='shot',t=f+1500)
        elif S['ph']=='shot' and (os.path.exists(O+SH[S['i']]+'.png') and S['task'].is_task_done() or f>S['t']): unreal.log('RENDER %s left=%s right=%s file=%s'%(SH[S['i']],l.static_mesh_component.get_material(0).get_name(),r.static_mesh_component.get_material(0).get_name(),os.path.exists(O+SH[S['i']]+'.png'))); S['i']+=1; S['ph']='set'
    except Exception: unreal.log_error(traceback.format_exc()); unreal.unregister_slate_post_tick_callback(H); unreal.SystemLibrary.quit_editor()
H=unreal.register_slate_post_tick_callback(tick)

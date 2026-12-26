"""Opens three material editors in turn (docked in the main window) for capture_window.ps1."""
import unreal
N=['M_Wall_Dither','M_Wall_Hard','M_Wall_DitherShadowFix']; sub=unreal.get_editor_subsystem(unreal.AssetEditorSubsystem)
import time
S=dict(i=0,t=0)
def tick(dt):
    if time.time()<S['t']: return
    if S['i']>=len(N): unreal.unregister_slate_post_tick_callback(H); unreal.SystemLibrary.quit_editor(); return
    sub.open_editor_for_assets([unreal.load_asset('/Game/Cutout/'+N[S['i']])]); unreal.log('CUTOUT GRAPH '+N[S['i']]); S['i']+=1; S['t']=time.time()+9
H=unreal.register_slate_post_tick_callback(tick)

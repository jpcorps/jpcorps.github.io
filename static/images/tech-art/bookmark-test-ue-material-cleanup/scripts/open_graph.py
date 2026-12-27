"""Opens one material editor and quits after MC_WAIT seconds; graph_window.ps1 captures it from outside."""
import unreal, os, time
a=unreal.load_asset('/Game/Cleanup/'+os.environ['MC_ASSETS']); S=dict(o=0,t=time.time()+4)
def tick(dt):
    if time.time()<S['t']: return
    if not S['o']:
        unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).open_editor_for_assets([a]); unreal.log('GRAPH OPEN'); S.update(o=1,t=time.time()+float(os.environ.get('MC_WAIT','60'))); return
    if S['o']==1: unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).close_all_editors_for_asset(a); S.update(o=2,t=time.time()+2); return  # quitting with the tab open crashed 5.2
    unreal.unregister_slate_post_tick_callback(H); unreal.SystemLibrary.quit_editor()
H=unreal.register_slate_post_tick_callback(tick)

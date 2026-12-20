import unreal, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib, bp_paths; importlib.reload(bp_paths)
PROJ = 'C:/D/GAME/gameN114c441'
out = []
for n in ['BP_GI','BP_Player','BP_Coin','BP_Cannon','BP_Cannonball','BP_Enemy','BP_NPC','BP_Exit','BP_GameHUD','BP_SideGM','BP_DefeatBubble']:
    bp = unreal.load_asset(bp_paths.path(n))
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    try: st = bp.get_editor_property('status')
    except Exception as e: st = 'n/a ' + str(e)
    out.append(n + ' ' + str(st))
open(PROJ + '/Saved/claude_log.txt', 'w').write('\n'.join(out))
unreal.log_warning('CLAUDE_CHECK_DONE')

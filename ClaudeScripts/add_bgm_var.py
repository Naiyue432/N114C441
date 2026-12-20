import unreal, traceback
out = []
try:
    bp = unreal.load_asset('/Game/Side/BP_Player')
    BEL = unreal.BlueprintEditorLibrary
    out.append(' '.join([d for d in dir(BEL) if not d.startswith('_')]))
    t = BEL.get_basic_type_by_name('object') if hasattr(BEL, 'get_basic_type_by_name') else unreal.EdGraphPinType()
    try:
        t.set_editor_property('pin_category', 'object')
        t.set_editor_property('pin_sub_category_object', unreal.AudioComponent.static_class())
    except Exception as e: out.append('pt ' + str(e))
    out.append('add ' + str(BEL.add_member_variable(bp, 'BGM', t)))
except Exception:
    out.append(traceback.format_exc())
open('C:/D/GAME/gameN114c441/Saved/claude_log.txt', 'w').write('\n'.join(out))

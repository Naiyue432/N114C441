import unreal
L = unreal.load_asset
m = {'SPR_Guide': 'SPR_LabelGuide', 'SPR_Merchant': 'SPR_LabelMerchant', 'SPR_WiseMan': 'SPR_LabelWiseMan'}
out = []
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if 'NPC' not in a.get_class().get_name(): continue
    cs = {c.get_name(): c for c in a.get_components_by_class(unreal.PaperSpriteComponent)}
    por = cs['Portrait'].get_editor_property('source_sprite').get_name()
    lab = cs['LabelArt']
    lab.modify()
    ok = lab.set_sprite(L('/Game/Art/V2/' + m[por]))
    lab.set_editor_property('source_sprite', L('/Game/Art/V2/' + m[por]))
    out.append(por + ' -> ' + lab.get_editor_property('source_sprite').get_name() + ' ' + str(ok))
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
open('C:/D/GAME/gameN114c441/Saved/claude_log.txt', 'w', encoding='utf-8').write('\n'.join(out))

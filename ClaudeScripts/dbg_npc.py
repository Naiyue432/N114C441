import unreal
out = []
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if 'NPC' in a.get_class().get_name():
        parts = []
        for c in a.get_components_by_class(unreal.PaperSpriteComponent):
            sp = c.get_editor_property('source_sprite')
            parts.append(c.get_name() + '=' + (sp.get_name() if sp else 'None'))
        out.append(a.get_actor_label() + ' | ' + ' ; '.join(parts))
for n in ['SPR_LabelGuide', 'SPR_LabelMerchant', 'SPR_LabelWiseMan']:
    sp = unreal.load_asset('/Game/Art/V2/' + n)
    out.append(n + ' tex=' + str(sp.get_editor_property('source_texture').get_name()))
open('C:/D/GAME/gameN114c441/Saved/claude_log.txt', 'w', encoding='utf-8').write('\n'.join(out))

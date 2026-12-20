import unreal
out = []
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if 'BP_Enemy' in a.get_class().get_name():
        l = a.get_actor_location()
        out.append('%s x=%.0f z=%.0f range=%s speed=%s dir=%s' % (a.get_actor_label(), l.x, l.z, a.get_editor_property('Range'), a.get_editor_property('Speed'), a.get_editor_property('Dir')))
open('C:/D/GAME/gameN114c441/Saved/claude_log.txt', 'w').write('\n'.join(out))

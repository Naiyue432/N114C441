import unreal, traceback
out = []
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    for a in ar.get_assets_by_path('/Engine/EngineFonts', recursive=True):
        out.append(str(a.package_name) + ' ' + str(a.asset_class_path.asset_name))
    f = unreal.load_asset('/Engine/EngineFonts/Roboto')
    out.append('cache ' + str(f.get_editor_property('font_cache_type')))
    out.append('legacy ' + str(f.get_editor_property('legacy_font_size')))
    cf = f.get_editor_property('composite_font')
    out.append('fallback ' + str(cf.get_editor_property('fallback_typeface')))
    out.append('subs ' + str(len(cf.get_editor_property('sub_typefaces'))))
    for s in cf.get_editor_property('sub_typefaces'):
        out.append('  sub ' + str(s.get_editor_property('character_ranges'))[:200])
        out.append('  sub tf ' + str(s.get_editor_property('typeface'))[:300])
    eng = unreal.get_default_object(unreal.Engine) if hasattr(unreal, 'Engine') else None
except Exception:
    out.append(traceback.format_exc())
open('C:/D/GAME/gameN114c441/Saved/claude_log.txt', 'w', encoding='utf-8').write('\n'.join(out))

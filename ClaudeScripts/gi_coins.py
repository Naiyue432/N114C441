import unreal, sys
bp = unreal.load_asset('/Game/Side/BP_GI')
cdo = unreal.get_default_object(bp.generated_class())
cdo.set_editor_property('Coins', int(sys.argv[1]))
unreal.BlueprintEditorLibrary.compile_blueprint(bp); unreal.EditorAssetLibrary.save_loaded_asset(bp)
unreal.log_warning('CLAUDE coins ' + sys.argv[1])

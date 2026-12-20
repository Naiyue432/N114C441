# usage from console: py ".../prep.py" BP_Name step [index]
import sys, os, json, uuid, unreal
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib, claude_util as cu; importlib.reload(cu)
ROOT = os.path.dirname(os.path.abspath(__file__))
bp_name, step = sys.argv[1], sys.argv[2]
import bp_paths; importlib.reload(bp_paths); full = bp_paths.path(bp_name)
def var_text(name, cat, default, objpath=None):
    sub, so = '', 'None'
    if cat == 'object': so = ('"' + objpath + '"') if objpath.startswith('/Script/') else ('"/Script/Engine.BlueprintGeneratedClass\'' + objpath + '\'"')
    if cat == 'real': sub = 'double'
    if cat == 'vector': cat, so = 'struct', '"/Script/CoreUObject.ScriptStruct\'/Script/CoreUObject.Vector\'"'
    return (f'BPVar(VarName="{name}",VarGuid={uuid.uuid4().hex.upper()},'
            f'VarType=(PinCategory="{cat}",PinSubCategory="{sub}",PinSubCategoryObject={so}),'
            f'FriendlyName="{name}",Category=NSLOCTEXT("KismetSchema", "Default", "Default"),'
            f'PropertyFlags=5,DefaultValue="{default}")')
if step == 'open':
    cu.open_bp(full)
elif step == 'var':
    i = int(sys.argv[3])
    v = json.load(open(os.path.join(ROOT, 'vars.json')))[bp_name][i]
    cu.set_clipboard(var_text(*v))
    unreal.log_warning('CLAUDE_VAR ' + v[0])
elif step == 'graph':
    cu.clip_file('G_' + (sys.argv[3] if len(sys.argv) > 3 else bp_name) + '.t3d')
elif step == 'compile':
    bp = unreal.load_asset(full)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    unreal.EditorAssetLibrary.save_loaded_asset(bp)
    unreal.log_warning('CLAUDE_COMPILED ' + bp_name)

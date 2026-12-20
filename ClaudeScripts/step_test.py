import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib, claude_util as cu; importlib.reload(cu)
import unreal
cu.make_bp('/Game/Side', 'BP_PasteTest', unreal.Actor)
cu.open_bp('/Game/Side/BP_PasteTest')
cu.clip_file('test.t3d')
